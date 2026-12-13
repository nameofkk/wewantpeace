"""매일판(daily edition) 한 호 만들기 — Pro 이상, 본인이 켠 사람에게 매일 아침 한 통.

PRD(피벗 PRD 5·7·8장): 무료는 주간 영어 브리핑, 매일판은 Pro. 형식은 "오늘 바뀐 것" 3~5개 +
팔로우한 나라 변화 + 정정 기록, 끝에 "You're caught up" 으로 끝이 있는 브리핑.

설계
- 호를 만들 때는 AI 를 쓰지 않는다. 제목은 이미 사건 묶음 표에 영어·한국어로 있고, 8개 언어는
  content_translations 에 쌓인 기계 번역을 붙인다. 그래서 매일 같은 시각에 확실히 만들어진다.
  (번역이 아직 없는 제목만 보낼 때 send.py 가 그 언어 받는 사람이 있을 때 한 번 옮긴다.)
- 숫자는 센 것만: 독립 출처 수, 확인됨 여부, 24시간 이슈 수. 0~100 점수(severity·kscore·긴장도 값)는
  순서를 정할 때만 안에서 쓰고 메일에는 싣지 않는다 (12/13 점수 숨김 확정).
- "오늘 바뀐 것"은 독립 출처 3곳 이상만 (PRD "확인됨" 기준과 같은 문턱), 나라당 1건.
- 정정 기록(PR #22)·긴장도 순위(PR #21)는 worker/daily/extras.py 로 다시 쓴다.

data 모양
  date            : 발행일 (YYYY-MM-DD, 발송 시각 UTC 기준)
  since, until    : 다룬 24시간 (ISO)
  stories[]       : 오늘 바뀐 것. cluster_id, cc, topic, n_sources, verified, last, en{headline}, ko{headline}
                    (+ 기계 번역이 있으면 zh·es·ar·pt·fr·ja·ru·id{headline, mt: True})
  countries       : {cc: {n: 24시간 이슈 수, top: stories 와 같은 모양 | None}} — 팔로우 칸
  ranks           : {cc: {rank, rank_30d_ago, rank_change, direction}} — 팔로우 칸 (PR #21 없으면 {})
  corrections     : {en: [...], ko: [...]} — /corrections 항목 모양 (PR #22 없으면 빈 목록)
  status_reason   : None | "no_stories" (이러면 보내지 않는다)
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

WINDOW = timedelta(hours=24)
MAX_STORIES = 5
MIN_STORIES = 3          # 이보다 적으면 있는 만큼만 싣는다 (0건이면 보내지 않음)
MIN_SOURCES = 3          # "오늘 바뀐 것" 문턱 = 확인됨 기준과 같은 독립 출처 3곳
MAX_SCAN = 2000          # 24시간 공개 묶음은 보통 수백 건


def _aware(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _public(IssueCluster):
    # 피드·티커·/changes 와 같은 기준: 살아 있고, 비활성(severity 0)이 아니고, 신고로 보류되지 않은 것
    return (IssueCluster.is_active == True,  # noqa: E712
            IssueCluster.severity > 0,
            IssueCluster.is_flagged == False)  # noqa: E712


def order_key(c) -> tuple:
    """확인된 것 먼저, 독립 출처 많은 순, 그다음 내부 중요도(값은 내보내지 않음), 최근 순."""
    last = _aware(c.last_event_at)
    return (not bool(c.is_verified), -(c.independent_sources or 0), -(c.kscore or 0.0),
            -(last.timestamp() if last else 0.0))


def item(c) -> dict:
    last = _aware(c.last_event_at)
    return {
        "cluster_id": str(c.id), "cc": c.country_code, "topic": c.topic,
        "n_sources": max(c.independent_sources or 0, 1), "verified": bool(c.is_verified),
        "last": last.isoformat() if last else None,
        "en": {"headline": c.title}, "ko": {"headline": c.title_ko or c.title},
    }


def pick_stories(clusters: list, n: int = MAX_STORIES) -> list:
    """독립 출처 3곳 이상, 사업 기사 제외, 나라당 1건 (나라 없는 묶음은 각각 따로)."""
    from worker.weekly.edition import BUSINESS_RE

    out, seen = [], set()
    for c in sorted(clusters, key=order_key):
        if (c.independent_sources or 0) < MIN_SOURCES or BUSINESS_RE.search(c.title or ""):
            continue
        if c.country_code and c.country_code in seen:
            continue
        if c.country_code:
            seen.add(c.country_code)
        out.append(c)
        if len(out) >= n:
            break
    return out


def by_country(clusters: list) -> dict:
    """{cc: {n, top}} — top 은 출처 수와 관계없이 그 나라에서 가장 앞선 묶음 1건."""
    out: dict = {}
    for c in sorted(clusters, key=order_key):
        if not c.country_code:
            continue
        entry = out.setdefault(c.country_code, {"n": 0, "top": None})
        entry["n"] += 1
        if entry["top"] is None:
            entry["top"] = item(c)
    return out


def _norm_title(t: str | None) -> str:
    return " ".join((t or "").lower().split())


async def sale_banned_ids(db: AsyncSession, clusters: list) -> set:
    """제목이 '판매 금지' 출처(RFE/RL·Eurasianet 등) 기사 제목을 그대로 쓴 묶음 id (12/13 전수 검토 S9).

    매일판은 Pro 전용(유료)이라 이런 출처의 제목·발췌를 실을 수 없다(services/source_terms.py free_text_required).
    묶음 제목은 보통 AI 가 여러 기사로 새로 쓴 우리 글이지만, AI 제목이 실패하면 첫 기사 제목을 그대로 쓴다.
    그 첫 기사가 판매 금지 출처면 그 묶음은 매일판에서 뺀다.
    """
    from backend.app.models.issue_cluster import ClusterEvent
    from backend.app.models.normalized_event import NormalizedEvent
    from backend.app.models.raw_event import RawEvent
    from backend.app.models.source_channel import SourceChannel
    from backend.app.services.source_terms import sale_banned

    titles = {c.id: _norm_title(c.title) for c in clusters}
    if not titles:
        return set()
    rows = (await db.execute(
        select(ClusterEvent.cluster_id, NormalizedEvent.title, RawEvent.raw_metadata, SourceChannel.feed_url)
        .join(NormalizedEvent, NormalizedEvent.id == ClusterEvent.event_id)
        .outerjoin(RawEvent, RawEvent.id == NormalizedEvent.raw_event_id)
        .outerjoin(SourceChannel, SourceChannel.id == RawEvent.source_channel_id)
        .where(ClusterEvent.cluster_id.in_(list(titles)))
    )).all()
    banned = set()
    for cid, title, meta, feed in rows:
        if cid in banned or _norm_title(title) != titles.get(cid):
            continue
        if sale_banned((meta or {}).get("link"), feed):
            banned.add(cid)
    return banned


def _hash(text: str | None) -> str:
    # worker/translate_tasks.source_hash 와 같은 계산 (그 모듈은 Celery 앱을 불러와 여기선 직접 쓴다)
    import hashlib
    return hashlib.sha1((text or "").strip().encode("utf-8")).hexdigest()


async def attach_translations(db: AsyncSession, items: list[dict]) -> int:
    """8개 언어 제목을 content_translations(PR #32 기계 번역 저장소)에서 붙인다. 붙인 개수를 돌려준다.

    지금 영어 제목과 같은 원문으로 옮긴 것(source_hash 일치)만 쓴다. 제목이 고쳐졌는데 옛 번역이 남아
    다른 뜻으로 나가는 일을 막는다. 없는 언어는 그대로 두고, 보낼 때 send.py 가 필요한 것만 옮기거나 영어로 보낸다.
    """
    from worker.daily.i18n import EXTRA
    try:
        from backend.app.models.content_translation import ContentTranslation
    except ImportError:
        return 0
    by_id: dict[str, list[dict]] = {}
    for it in items:
        if it and it.get("cluster_id"):
            by_id.setdefault(it["cluster_id"], []).append(it)
    if not by_id:
        return 0
    rows = (await db.execute(
        select(ContentTranslation.entity_id, ContentTranslation.lang, ContentTranslation.text,
               ContentTranslation.source_hash)
        .where(ContentTranslation.entity_type == "cluster", ContentTranslation.field == "title",
               ContentTranslation.lang.in_(EXTRA), ContentTranslation.entity_id.in_(list(by_id)))
    )).all()
    n = 0
    for eid, lang, text, h in rows:
        for it in by_id.get(eid, []):
            if text and h == _hash(it["en"]["headline"]):
                it[lang] = {"headline": text, "mt": True}
                n += 1
    return n


async def build_daily(db: AsyncSession, now: datetime | None = None, *, corrections_fn=None, ranks_fn=None) -> dict:
    """오늘 호 데이터. corrections_fn·ranks_fn 은 테스트에서 바꿔 끼우는 자리 (기본은 extras.py)."""
    from backend.app.models.issue_cluster import IssueCluster
    from worker.daily import extras

    now = now or datetime.now(timezone.utc)
    since = now - WINDOW
    corrections_fn = corrections_fn or extras.corrections_since
    ranks_fn = ranks_fn or extras.rank_table

    clusters = list((await db.execute(
        select(IssueCluster).where(IssueCluster.last_event_at >= since, *_public(IssueCluster))
        .order_by(IssueCluster.last_event_at.desc()).limit(MAX_SCAN)
    )).scalars())
    banned = await sale_banned_ids(db, clusters)
    if banned:
        logger.info("매일판: 판매 금지 출처 제목을 그대로 쓴 묶음 %d개 뺌", len(banned))
        clusters = [c for c in clusters if c.id not in banned]
    stories = [item(c) for c in pick_stories(clusters)]
    countries = by_country(clusters)
    try:
        await attach_translations(db, stories + [e["top"] for e in countries.values() if e.get("top")])
    except Exception:
        logger.exception("매일판: 기계 번역 제목 붙이기 실패 — 8개 언어는 영어 제목으로 나간다")

    return {
        "date": now.date().isoformat(),
        "since": since.isoformat(),
        "until": now.isoformat(),
        "generated_at": now.isoformat(),
        "stories": stories,
        "countries": countries,
        "ranks": await ranks_fn(db, now),
        "corrections": {lang: await corrections_fn(db, since, lang) for lang in ("en", "ko")},
        "status_reason": None if stories else "no_stories",
    }
