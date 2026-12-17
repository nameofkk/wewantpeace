"""이슈 제목 다국어 기계 번역 — Claude Message Batches(정가의 50%)로 몰아서 처리.

흐름 (30분마다 한 번):
1. 지난번에 보낸 묶음(batch) 중 끝난 것의 결과를 content_translations 에 저장한다.
2. 최근 48시간 안에 움직인 이슈 중 번역이 없거나 영어 원문이 바뀐 것을 모아 새 묶음으로 보낸다.

비용을 줄이는 장치
- 번역 대상 언어는 TRANSLATION_TARGET_LANGS 로만 켠다(기본 꺼짐). 화면이 못 보여 주는 언어는 번역하지 않는다.
- 이슈 하나당 요청 하나에 모든 언어를 한 번에 받는다(안내문·원문을 언어 수만큼 반복해 보내지 않음).
- 안내문은 모든 요청이 똑같아 프롬프트 캐싱이 걸린다.
- 이미 같은 원문(source_hash)으로 번역했거나 보내 둔 것은 다시 보내지 않는다.
- ANTHROPIC_API_KEY 가 없으면 아무 것도 하지 않는다.
"""
from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable, Optional

from worker.celery_app import app

logger = logging.getLogger(__name__)

_PENDING_KEY = "translate:claude_batches"
_INFLIGHT_PREFIX = "translate:inflight:"
_INFLIGHT_TTL = 26 * 3600  # 묶음은 최대 24시간 안에 끝난다
_MAX_PER_RUN = 500
_LOOKBACK_HOURS = 48

_SYSTEM = (
    "You translate headlines for a world conflict news app. "
    "The user message is JSON with an English headline and a list of target language codes. "
    "Translate the headline into each target language. Keep numbers, dates, casualty counts, "
    "and names of people, places and armed groups accurate; use the common local spelling of place names. "
    "Keep each headline short and neutral, in headline style. "
    'Return only a JSON object mapping each language code to its headline, e.g. {"es": "...", "ja": "..."}.'
)


def source_hash(text: str) -> str:
    return hashlib.sha1((text or "").strip().encode("utf-8")).hexdigest()


def build_user_message(title: str, langs: list[str]) -> str:
    return json.dumps({"headline": title, "targets": langs}, ensure_ascii=False)


def parse_translation_output(text: str, langs: Iterable[str]) -> dict[str, str]:
    """모델 답(JSON)에서 요청한 언어만, 비어 있지 않고 적당한 길이인 것만 꺼낸다."""
    from worker.claude_client import parse_json
    try:
        data = parse_json(text)
    except Exception:
        return {}
    if not isinstance(data, dict):
        return {}
    out: dict[str, str] = {}
    for code in langs:
        v = data.get(code)
        if isinstance(v, str):
            v = v.strip()
            if 1 <= len(v) <= 300:
                out[code] = v
    return out


def numbers_match(src: str, dst: str) -> bool:
    """사상자 수·날짜 같은 숫자가 번역에서 바뀌거나 빠지면 버린다(영어 원문으로 대체됨)."""
    import re
    # 아랍·페르시아 숫자는 0-9 로 바꾸고, 천 단위 구분(2,000 / 2.000 / 2 000)은 없애고 비교
    trans = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

    def nums(s: str) -> list[str]:
        s = (s or "").translate(trans)
        s = re.sub(r"(?<=\d)[,.\s\u00a0\u066c](?=\d{3}(?!\d))", "", s)
        return sorted(re.findall(r"\d+", s))

    # 원문의 숫자는 모두 번역에 있어야 한다. 번역에만 있는 숫자는 허용
    # ("December" → "12月"처럼 달 이름이 숫자로 바뀌는 언어가 있다)
    from collections import Counter
    return not (Counter(nums(src)) - Counter(nums(dst)))


def custom_id_for(cluster_id: str, h: str) -> str:
    # Claude 묶음 API 의 custom_id 는 영문·숫자·_·- 만, 64자까지 받는다 (^[a-zA-Z0-9_-]{1,64}$).
    # 예전엔 ":" 로 이어 붙여 묶음 제출이 전부 400 으로 거절됐다 (2026-12-17 운영 로그).
    # 이슈 id(UUID)에는 "_" 가 없으므로 "_" 로 잇고, 나눌 때는 split_custom_id 를 쓴다.
    return f"{cluster_id}_{h[:12]}"


def split_custom_id(custom_id: str) -> tuple[str, str]:
    """custom_id_for 의 반대: (이슈 id, 원문 해시 앞 12자리)."""
    cid, _, short_hash = custom_id.rpartition("_")
    return cid, short_hash


def _redis():
    from worker.ai_config import _get_redis_sync
    return _get_redis_sync()


async def _collect_finished(client, model: str) -> int:
    """끝난 묶음의 결과를 저장. 저장한 번역 수를 돌려준다."""
    from sqlalchemy import select
    from sqlalchemy.dialects.postgresql import insert as pg_insert

    from backend.app.core.database import AsyncSessionLocal
    from backend.app.models.content_translation import ContentTranslation
    from backend.app.models.issue_cluster import IssueCluster

    r = _redis()
    saved = 0
    for raw in list(r.smembers(_PENDING_KEY) or []):
        try:
            meta = json.loads(raw)
            batch = client.messages.batches.retrieve(meta["id"])
        except Exception as e:
            logger.warning("번역 묶음 조회 실패: %s", str(e)[:120])
            continue
        if batch.processing_status != "ended":
            continue
        langs = meta.get("langs") or []
        results: dict[str, str] = {}
        for res in client.messages.batches.results(batch.id):
            if res.result.type != "succeeded":
                continue
            msg = res.result.message
            results[res.custom_id] = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        async with AsyncSessionLocal() as db:
            ids = [split_custom_id(cid)[0] for cid in results]
            clusters = {}
            if ids:
                import uuid
                rows = (await db.execute(
                    select(IssueCluster.id, IssueCluster.title).where(
                        IssueCluster.id.in_([uuid.UUID(i) for i in ids])
                    )
                )).all()
                clusters = {str(cid): title for cid, title in rows}
            now = datetime.now(timezone.utc)
            for cid_full, text in results.items():
                cid, short_hash = split_custom_id(cid_full)
                title = clusters.get(cid)
                if not title:
                    continue
                h = source_hash(title)
                if not h.startswith(short_hash):
                    continue  # 보낸 뒤 영어 원문이 바뀌었다 — 다음 회차에 다시 번역
                for lang, translated in parse_translation_output(text, langs).items():
                    if not numbers_match(title, translated):
                        logger.info("번역 숫자 불일치로 버림 (%s, %s)", cid, lang)
                        continue
                    stmt = pg_insert(ContentTranslation).values(
                        entity_type="cluster", entity_id=cid, field="title", lang=lang, text=translated,
                        source_hash=h, provider="claude", model=model, created_at=now, updated_at=now,
                    ).on_conflict_do_update(
                        constraint="uq_content_translation",
                        set_={"text": translated, "source_hash": h, "provider": "claude",
                              "model": model, "updated_at": now},
                    )
                    await db.execute(stmt)
                    saved += 1
            await db.commit()
        r.srem(_PENDING_KEY, raw)
        logger.info("번역 묶음 %s 저장: 이슈 %d건, 번역 %d개", batch.id, len(results), saved)
    return saved


async def _find_todo(langs: list[str]) -> list[tuple[str, str, list[str]]]:
    """[(cluster_id, title, 필요한 언어들)] — 번역이 없거나 원문이 바뀐 것만."""
    from sqlalchemy import select

    from backend.app.core.database import AsyncSessionLocal
    from backend.app.models.content_translation import ContentTranslation
    from backend.app.models.issue_cluster import IssueCluster

    since = datetime.now(timezone.utc) - timedelta(hours=_LOOKBACK_HOURS)
    async with AsyncSessionLocal() as db:
        clusters = (await db.execute(
            select(IssueCluster.id, IssueCluster.title)
            .where(IssueCluster.is_active.is_(True), IssueCluster.last_event_at >= since)
            .order_by(IssueCluster.kscore.desc())
            .limit(_MAX_PER_RUN * 2)
        )).all()
        if not clusters:
            return []
        id_strs = [str(c[0]) for c in clusters]
        have = (await db.execute(
            select(ContentTranslation.entity_id, ContentTranslation.lang, ContentTranslation.source_hash)
            .where(ContentTranslation.entity_type == "cluster", ContentTranslation.field == "title",
                   ContentTranslation.lang.in_(langs), ContentTranslation.entity_id.in_(id_strs))
        )).all()
    done = {(eid, lang): h for eid, lang, h in have}
    r = _redis()
    todo: list[tuple[str, str, list[str]]] = []
    for cid, title in clusters:
        if not title:
            continue
        cid = str(cid)
        h = source_hash(title)
        need = [l for l in langs if done.get((cid, l)) != h]
        if not need:
            continue
        if r.exists(_INFLIGHT_PREFIX + custom_id_for(cid, h)):
            continue
        todo.append((cid, title, need))
        if len(todo) >= _MAX_PER_RUN:
            break
    return todo


def _submit(client, model: str, todo: list[tuple[str, str, list[str]]], langs: list[str]) -> Optional[str]:
    from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
    from anthropic.types.messages.batch_create_params import Request

    system = [{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}]
    requests = []
    for cid, title, need in todo:
        requests.append(Request(
            custom_id=custom_id_for(cid, source_hash(title)),
            params=MessageCreateParamsNonStreaming(
                model=model,
                max_tokens=120 + 80 * len(need),
                system=system,
                thinking={"type": "disabled"},
                messages=[{"role": "user", "content": build_user_message(title, need)}],
            ),
        ))
    batch = client.messages.batches.create(requests=requests)
    r = _redis()
    r.sadd(_PENDING_KEY, json.dumps({"id": batch.id, "langs": langs}))
    for cid, title, _ in todo:
        r.set(_INFLIGHT_PREFIX + custom_id_for(cid, source_hash(title)), "1", ex=_INFLIGHT_TTL)
    return batch.id


@app.task(name="worker.translate_tasks.translate_cluster_titles", queue="process")
def translate_cluster_titles() -> dict[str, Any]:
    from backend.app.core.languages import translation_target_langs
    from worker.claude_client import CLAUDE_MODEL, USE_CLAUDE, ANTHROPIC_API_KEY
    from worker.tasks import run_async, _record_heartbeat

    _record_heartbeat("translate_cluster_titles")
    langs = translation_target_langs()
    if not langs or not USE_CLAUDE:
        return {"skipped": True, "langs": langs}

    import anthropic
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    saved = run_async(_collect_finished(client, CLAUDE_MODEL))
    todo = run_async(_find_todo(langs))
    batch_id = None
    if todo:
        try:
            batch_id = _submit(client, CLAUDE_MODEL, todo, langs)
            logger.info("번역 묶음 제출: 이슈 %d건 → %s (언어 %s)", len(todo), batch_id, ",".join(langs))
        except Exception as e:
            logger.warning("번역 묶음 제출 실패: %s", str(e)[:200])
    return {"saved": saved, "submitted": len(todo) if batch_id else 0, "batch_id": batch_id}
