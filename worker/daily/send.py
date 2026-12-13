"""매일판 발송 — 받는 사람 모으기 · 현지 아침 7시 · 사람마다 하루 한 번 · 메일 보내기 · 기록.

받는 사람 = 매일판 받기를 켠(user_preferences.daily_edition_at) Pro·Pro+ 회원.
- 플랜이 free 로 내려가면 켠 값은 두고 발송만 멈춘다 (다시 올리면 저절로 다시 받는다).
- 탈퇴(status=deleted)·이메일 없는 회원은 뺀다.
- 언어는 주간판과 같은 판정(worker/weekly/send.decide_user_lang, language_source 포함)으로 10개 언어 중 하나.
  메일의 언어 링크로 고른 사람은 그대로.
- 팔로우 나라는 회원의 관심 지역(user_areas, 켜진 것) 중 나라 코드, 최대 MAX_FOLLOW 개.

발송 시각 (12/13 전수 검토 S8: 화면이 약속한 "매일 아침 7시, 내 시간"):
  worker.tasks.send_daily_edition_due 가 매시 정각에 돌며, 그 사람 시간대(user_preferences.timezone)로
  지금이 아침 7시인 사람에게만 보낸다.
  시간대를 모르는 사람은 매일 11:00 UTC (예전 영어판 시각). "모른다"는 칸이 비었거나 틀린 값,
  또는 칸 기본값(Asia/Seoul)인데 한국어 사용자가 아니고 매일판을 켤 때 기기 시간대를 보낸 적도 없는 경우다.
  주간판이 그 사람의 같은 날짜에 나가면(한국어 일요일 22:00 UTC, 그 밖의 언어 월요일 11:00 UTC)
  주간판을 받는 사람은 그날 매일판에서 뺀다 (하루 두 통 방지).

안전장치
- Redis daily:auto_send 가 "0" 이면 멈춘다 (관리자 긴급 정지).
- Redis daily:sent:u:{회원}:{현지 날짜} 를 SET NX 로 잡아 한 사람에게 같은 날 두 번 보내지 않는다
  (재시도·beat 중복·관리자 수동 발송이 겹쳐도).
- 오늘 바뀐 것이 0건이면 보내지 않는다.
- sender 를 바꿔 끼울 수 있다. 테스트는 가짜 발송기를 쓴다.
"""
from __future__ import annotations

import asyncio
import hmac
import json
import logging
import time
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from typing import Callable
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

PAID_PLANS = ("pro", "pro_plus", "business")  # core/entitlements.py PAID_PLANS
MAX_FOLLOW = 5                     # Pro 팔로우 상한과 같게. Pro+ 무제한이어도 메일 길이 때문에 5개까지
LOCAL_HOUR = 7                     # 화면 약속: 매일 아침 7시 (내 시간)
FALLBACK_UTC_HOUR = 11             # 시간대를 모르는 사람 (예전 영어판 시각, 영국 정오·미 동부 07시)
DEFAULT_TZ = "Asia/Seoul"          # user_preferences.timezone 칸 기본값
TZ_SET_KEY = "daily:tz_set"        # 매일판을 켤 때 기기 시간대를 보낸 회원 id (기본값 Asia/Seoul 과 진짜 서울을 가른다)
# 주간판이 나가는 UTC 요일·시 (월=0 … 일=6), celery_app.py 일정과 같다. 한국어 밖의 9개 언어는 영어 발송에 함께 나간다
WEEKLY_SLOT = {"ko": (6, 22), "other": (0, 11)}
SENT_TTL = 36 * 3600
SEND_GAP = 0.6                     # Resend 초당 2건 (주간판과 같다)
TR_KEY = "daily:tr:{lang}"         # 매일판에서 옮긴 제목 캐시 (Redis 해시, 영어 제목 sha1 → 번역)
TR_TTL = 3 * 86400


@dataclass
class DailyRecipient:
    user_id: str
    email: str
    lang: str
    token: str
    follow: list[str] = field(default_factory=list)
    tz: str | None = None          # 보낼 때 쓰는 시간대. None = 모름 (11:00 UTC 에 보낸다)


def resolve_tz(pref_tz: str | None, lang: str, confirmed: bool = False) -> str | None:
    """user_preferences.timezone 값 중 믿을 수 있는 것만. 못 믿으면 None.

    칸 기본값이 Asia/Seoul 이라, 한국어가 아닌 사람의 Asia/Seoul 은 고른 값인지 기본값인지 모른다.
    매일판을 켤 때 기기 시간대를 보냈으면(confirmed) 그대로 믿는다.
    """
    name = (pref_tz or "").strip()
    if not name:
        return None
    try:
        ZoneInfo(name)
    except Exception:
        return None
    if name == DEFAULT_TZ and lang != "ko" and not confirmed:
        return None
    return name


def _zone(r: DailyRecipient):
    return ZoneInfo(r.tz) if r.tz else timezone.utc


def is_due(r: DailyRecipient, now: datetime) -> bool:
    """지금(정시 실행 기준) 이 사람에게 보낼 시각인가."""
    if r.tz is None:
        return now.astimezone(timezone.utc).hour == FALLBACK_UTC_HOUR
    return now.astimezone(ZoneInfo(r.tz)).hour == LOCAL_HOUR


def local_date(r: DailyRecipient, now: datetime) -> date:
    return now.astimezone(_zone(r)).date()


def weekly_at(lang: str, now: datetime) -> datetime:
    """이 언어의 주간판 발송 시각 중 now 에 가장 가까운 것 (UTC)."""
    wd, hour = WEEKLY_SLOT["ko" if lang == "ko" else "other"]
    now = now.astimezone(timezone.utc)
    at = now.replace(hour=hour, minute=0, second=0, microsecond=0) + timedelta(days=wd - now.weekday())
    if at - now > timedelta(days=3.5):
        at -= timedelta(days=7)
    elif now - at > timedelta(days=3.5):
        at += timedelta(days=7)
    return at


def weekly_same_day(r: DailyRecipient, now: datetime) -> bool:
    """이 사람 시간으로 오늘 주간판도 나가는가."""
    z = _zone(r)
    return weekly_at(r.lang, now).astimezone(z).date() == now.astimezone(z).date()


def sent_key(r: DailyRecipient, now: datetime) -> str:
    return f"daily:sent:u:{r.user_id}:{local_date(r, now).isoformat()}"


def _tz_confirmed_users() -> set[str]:
    try:
        from worker.ai_config import _get_redis_sync
        return {m if isinstance(m, str) else m.decode() for m in _get_redis_sync().smembers(TZ_SET_KEY)}
    except Exception:
        return set()


def daily_token(user_id) -> str:
    """매일판 끄기 링크 토큰. 주간판 수신거부 토큰과 섞이지 않게 'daily:' 를 붙여 만든다."""
    from backend.app.core.config import settings
    return hmac.new(settings.secret_key.encode(), f"daily:{user_id}".encode(), sha256).hexdigest()[:32]


def check_token(user_id, token: str) -> bool:
    return hmac.compare_digest(daily_token(user_id), token or "")


async def collect_daily_recipients(db: AsyncSession, *, explicit_lang: set[str] | None = None,
                                   tz_confirmed: set[str] | None = None) -> list[DailyRecipient]:
    from backend.app.models.user import User, UserArea, UserPreference
    from worker.weekly.send import _explicit_lang_users, decide_user_lang

    rows = (await db.execute(
        select(User, UserPreference).join(UserPreference, User.id == UserPreference.user_id)
        .where(UserPreference.daily_edition_at.isnot(None), User.plan.in_(PAID_PLANS),
               User.status != "deleted", User.email.isnot(None))
    )).all()
    if not rows:
        return []
    chosen = explicit_lang if explicit_lang is not None else _explicit_lang_users()
    confirmed = tz_confirmed if tz_confirmed is not None else _tz_confirmed_users()
    ids = [u.id for u, _ in rows]
    areas: dict = {}
    for uid, cc in (await db.execute(
        select(UserArea.user_id, UserArea.country_code)
        .where(UserArea.user_id.in_(ids), UserArea.is_active.is_(True), UserArea.country_code.isnot(None))
        .order_by(UserArea.id)
    )).all():
        lst = areas.setdefault(uid, [])
        if cc.upper() not in lst:
            lst.append(cc.upper())

    out: dict[str, DailyRecipient] = {}
    for user, pref in rows:
        email = user.email.strip().lower()
        if not email or email in out:
            continue
        lang = decide_user_lang(user.nickname, user.display_name, pref.language, explicit=str(user.id) in chosen,
                                source=getattr(pref, "language_source", None))  # 0075 뒤에 생기는 칸
        out[email] = DailyRecipient(
            user_id=str(user.id), email=email, token=daily_token(user.id), lang=lang,
            follow=areas.get(user.id, [])[:MAX_FOLLOW],
            tz=resolve_tz(pref.timezone, lang, confirmed=str(user.id) in confirmed),
        )
    return list(out.values())


def default_sender(to: str, subject: str, html: str, text: str, headers: dict) -> bool:
    from backend.app.core.mailer import send_email
    return send_email(to, subject, html, text=text, headers=headers)


def send_daily(data: dict, recipients: list[DailyRecipient], lang: str, *,
               sender: Callable[..., bool] | None = None, dry_run: bool = False,
               only: str | None = None, gap: float = SEND_GAP) -> dict:
    """lang 판을 받을 사람에게 보낸다 (동기, 사람마다 메일이 다르다: 팔로우 칸)."""
    from worker.daily.render import render_daily, settings_url, unsubscribe_url

    sender = sender or default_sender
    targets = [r for r in recipients if r.lang == lang and (only is None or r.email == only.lower())]
    sent = failed = 0
    subject = ""
    for r in targets:
        unsub = unsubscribe_url(r.user_id, r.token)
        mail = render_daily(data, lang, follow=r.follow or None, unsubscribe_url=unsub, settings_url=settings_url(lang))
        subject = mail["subject"]
        if dry_run:
            sent += 1
            continue
        ok = sender(r.email, mail["subject"], mail["html"], mail["text"], {
            "List-Unsubscribe": f"<{unsub}>",
            "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
        })
        sent += int(bool(ok))
        failed += int(not ok)
        if gap:
            time.sleep(gap)
    return {"lang": lang, "targets": len(targets), "sent": sent, "failed": failed, "subject": subject}


async def weekly_emails(db: AsyncSession) -> set[str]:
    """오늘 주간판을 받는 사람 (같은 아침 두 통 방지용)."""
    from worker.weekly.send import collect_recipients
    return {r.email for r in await collect_recipients(db)}


async def log_send(db: AsyncSession, data: dict, result: dict) -> None:
    from backend.app.models.community import MarketingEmailLog
    db.add(MarketingEmailLog(
        admin_id=None,
        subject=f"WeWantPeace Daily {data['date']} ({result['lang']}) — {result['subject'][:120]}",
        body=f"daily edition: targets={result['targets']} sent={result['sent']} failed={result['failed']} "
             f"skipped_weekly={result.get('skipped_weekly', 0)}",
        sent_count=result["sent"], failed_count=result["failed"],
        status="completed" if result["sent"] else "failed",
    ))
    await db.flush()


TR_SYSTEM = (
    "You translate news headlines for a daily world-conflict email from English into {target}. "
    'The user message is a JSON object {{"headlines": [...]}}. Return a JSON object {{"headlines": [...]}} '
    "with the same number of items in the same order, each headline translated. Keep numbers, dates, "
    "casualty counts and the names of people, places, outlets and armed groups accurate (use the usual "
    "{target} spelling of place names). Short, neutral headline style. No em dashes. Return only the JSON object."
)


def translate_headlines(titles: list[str], lang: str) -> list[str | None]:
    """영어 제목들을 lang 으로 (같은 순서). 못 옮긴 칸은 None. 주간 편지와 같은 Claude 호출을 쓴다."""
    from worker.translate_tasks import numbers_match
    from worker.weekly.letter.translate import NAMES, _call

    raw = _call(TR_SYSTEM.format(target=NAMES[lang]), json.dumps({"headlines": titles}, ensure_ascii=False),
                max_tokens=200 + 120 * len(titles), timeout=60.0)
    got = json.loads(raw).get("headlines")
    if not isinstance(got, list) or len(got) != len(titles):
        return [None] * len(titles)
    out: list[str | None] = []
    for src, dst in zip(titles, got):
        ok = isinstance(dst, str) and 1 <= len(dst.strip()) <= 300 and numbers_match(src, dst)
        out.append(dst.strip().replace("—", ", ") if ok else None)
    return out


async def localize(data: dict, lang: str, group: list[DailyRecipient], redis=None, *, translate=None) -> int:
    """8개 언어 판: 이 사람들이 볼 기사 중 그 언어 제목이 없는 것만 옮겨 채운다. 채운 개수.

    content_translations 에 이미 있는 제목은 edition.py 가 붙였다. 남은 것은 Redis 캐시(daily:tr:{언어})를 먼저 보고,
    그래도 없으면 한 번에 모아 Claude 로 옮긴다 (한 언어에 하루 몇 번, 새 제목만). 실패하면 영어 제목으로 나간다.
    """
    from worker.daily.edition import _hash
    from worker.daily.i18n import EXTRA

    if lang not in EXTRA:
        return 0
    items = list(data.get("stories") or [])
    countries = data.get("countries") or {}
    for cc in dict.fromkeys(cc for r in group for cc in r.follow):
        top = (countries.get(cc) or {}).get("top")
        if top:
            items.append(top)
    todo = [it for it in items if not it.get(lang) and (it.get("en") or {}).get("headline")]
    if not todo:
        return 0
    key = TR_KEY.format(lang=lang)
    hashes = [_hash(it["en"]["headline"]) for it in todo]
    filled = 0
    if redis is not None:
        try:
            cached = await redis.hmget(key, hashes)
        except Exception:
            cached = [None] * len(todo)
        for it, c in zip(todo, cached):
            if c:
                it[lang] = {"headline": c if isinstance(c, str) else c.decode(), "mt": True}
                filled += 1
    rest = [(it, h) for it, h in zip(todo, hashes) if not it.get(lang)]
    if not rest:
        return filled
    titles = list(dict.fromkeys(it["en"]["headline"] for it, _ in rest))
    try:
        loop = asyncio.get_running_loop()
        got = await loop.run_in_executor(None, lambda: (translate or translate_headlines)(titles, lang))
    except Exception as e:
        logger.warning("매일판 %s 제목 번역 실패 — 영어 제목으로 보냄: %s", lang, str(e)[:200])
        return filled
    done = {t: g for t, g in zip(titles, got) if g}
    for it, h in rest:
        g = done.get(it["en"]["headline"])
        if g:
            it[lang] = {"headline": g, "mt": True}
            filled += 1
    if done and redis is not None:
        try:
            await redis.hset(key, mapping={_hash(t): g for t, g in done.items()})
            await redis.expire(key, TR_TTL)
        except Exception:
            pass
    return filled


def _get_redis(redis):
    if redis is not None:
        return redis
    try:
        from backend.app.core.redis import get_redis
        return get_redis()
    except Exception:
        return None


async def _send_groups(db: AsyncSession, data: dict, due: list[DailyRecipient], now: datetime, *, redis, sender,
                       dry_run: bool, test_mode: bool, only: str | None, gap: float, translate=None) -> dict:
    """사람마다 하루 한 번 표시를 잡고, (언어, 현지 날짜) 묶음마다 보낸다."""
    claimed: list[tuple[DailyRecipient, str]] = []
    already = 0
    for r in due:
        key = sent_key(r, now)
        if test_mode or redis is None or await redis.set(key, now.isoformat(), nx=True, ex=SENT_TTL):
            claimed.append((r, key))
        else:
            already += 1
    groups: dict[tuple[str, str], list[tuple[DailyRecipient, str]]] = {}
    for r, key in claimed:
        groups.setdefault((r.lang, local_date(r, now).isoformat()), []).append((r, key))

    results = []
    pending = [k for _, k in claimed]
    try:
        for (lang, day), members in sorted(groups.items()):
            people = [r for r, _ in members]
            gdata = {**data, "date": day}
            if not dry_run:
                await localize(gdata, lang, people, redis, translate=translate)
            loop = asyncio.get_running_loop()
            res = await loop.run_in_executor(None, lambda: send_daily(
                gdata, people, lang, sender=sender, dry_run=dry_run, only=only, gap=gap))
            res["date"] = day
            if not dry_run:
                await log_send(db, gdata, res)
            results.append(res)
            done = {k for _, k in members}
            pending = [k for k in pending if k not in done]
    except Exception:
        # 끝내지 못한 묶음의 표시는 지워 다시 보낼 수 있게 한다
        if not test_mode and redis is not None and pending:
            await redis.delete(*pending)
        raise
    return {
        "targets": sum(x["targets"] for x in results), "sent": sum(x["sent"] for x in results),
        "failed": sum(x["failed"] for x in results), "already_sent": already,
        "by_lang": {f"{x['lang']}:{x['date']}": x["sent"] for x in results},
        "subject": results[0]["subject"] if results else "",
    }


async def run_daily_due(db: AsyncSession, *, now: datetime | None = None, sender=None, redis=None,
                        dry_run: bool = False, build=None, gap: float = SEND_GAP, translate=None) -> dict:
    """매시 정각에 부른다. 지금이 현지 아침 7시(시간대를 모르면 11:00 UTC)인 사람에게만 오늘 판을 보낸다."""
    from worker.daily.edition import build_daily

    now = now or datetime.now(timezone.utc)
    redis = _get_redis(redis)
    if not dry_run and redis is not None and await redis.get("daily:auto_send") == "0":
        logger.info("매일판 자동 발송 꺼짐 (daily:auto_send=0)")
        return {"status": "auto_send_disabled"}

    due = [r for r in await collect_daily_recipients(db) if is_due(r, now)]
    if not due:
        return {"status": "none_due", "due": 0}
    skipped = 0
    if any(weekly_same_day(r, now) for r in due):
        weekly = await weekly_emails(db)
        keep = [r for r in due if not (weekly_same_day(r, now) and r.email in weekly)]
        skipped = len(due) - len(keep)
        due = keep
    if not due:
        return {"status": "none_due", "due": 0, "skipped_weekly": skipped}

    data = await (build or build_daily)(db, now)
    if data.get("status_reason"):
        logger.warning("매일판 %s: %s — 발송 안 함 (대상 %d명)", data["date"], data["status_reason"], len(due))
        return {"status": data["status_reason"], "date": data["date"], "due": len(due)}

    result = await _send_groups(db, data, due, now, redis=redis, sender=sender, dry_run=dry_run,
                                test_mode=dry_run, only=None, gap=gap, translate=translate)
    if not dry_run and not result["targets"] and result["already_sent"]:
        status = "already_sent"
    else:
        status = "dry_run" if dry_run else "sent"
    result.update({"status": status, "due": len(due), "skipped_weekly": skipped})
    logger.info("매일판 정시 발송 %s: %s", now.isoformat(timespec="minutes"), result)
    return result


async def run_daily(db: AsyncSession, lang: str, *, now: datetime | None = None, sender=None, redis=None,
                    dry_run: bool = False, only: str | None = None, build=None, gap: float = SEND_GAP,
                    translate=None) -> dict:
    """한 언어 판을 지금 바로 보낸다 (관리자 수동 발송·테스트용, 시각을 보지 않는다).

    정시 발송(run_daily_due)과 같은 '사람마다 하루 한 번' 표시를 쓰므로, 오늘 이미 받은 사람은 건너뛴다.
    only=이메일 하나에만 (관리자 테스트): 정지 토글·하루 한 번·주간판 겹침을 무시한다.
    dry_run=True: 메일을 실제로 보내지 않고 몇 통 나갈지만 센다 (하루 한 번 표시도 남기지 않는다).
    """
    from worker.daily.edition import build_daily
    from worker.daily.render import LANGS

    if lang not in LANGS:
        raise ValueError(f"lang must be one of {LANGS}: {lang}")
    now = now or datetime.now(timezone.utc)
    test_mode = bool(only) or dry_run
    redis = _get_redis(redis)

    if not test_mode and redis is not None:
        if await redis.get("daily:auto_send") == "0":
            logger.info("매일판 자동 발송 꺼짐 (daily:auto_send=0) — %s", lang)
            return {"status": "auto_send_disabled", "lang": lang}

    data = await (build or build_daily)(db, now)
    if data.get("status_reason"):
        logger.warning("매일판 %s %s: %s — 발송 안 함", data["date"], lang, data["status_reason"])
        return {"status": data["status_reason"], "lang": lang, "date": data["date"]}

    recipients = [r for r in await collect_daily_recipients(db)
                  if r.lang == lang and (only is None or r.email == only.lower())]
    skipped = 0
    if not only and any(weekly_same_day(r, now) for r in recipients):
        weekly = await weekly_emails(db)
        keep = [r for r in recipients if not (weekly_same_day(r, now) and r.email in weekly)]
        skipped = len(recipients) - len(keep)
        recipients = keep
    result = await _send_groups(db, data, recipients, now, redis=redis, sender=sender, dry_run=dry_run,
                                test_mode=test_mode, only=only, gap=gap, translate=translate)
    if not test_mode and not result["targets"] and result["already_sent"]:
        status = "already_sent"
    else:
        status = "dry_run" if dry_run else "sent"
    result.update({"status": status, "lang": lang, "date": data["date"], "skipped_weekly": skipped})
    logger.info("매일판 수동 발송 %s: %s", lang, result)
    return result
