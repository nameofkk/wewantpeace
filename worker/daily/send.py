"""매일판 발송 — 받는 사람 모으기 · 하루 한 번만 · 메일 보내기 · 기록.

받는 사람 = 매일판 받기를 켠(user_preferences.daily_edition_at) Pro·Pro+ 회원.
- 플랜이 free 로 내려가면 켠 값은 두고 발송만 멈춘다 (다시 올리면 저절로 다시 받는다).
- 탈퇴(status=deleted)·이메일 없는 회원은 뺀다.
- 언어는 주간판과 같은 판정(worker/weekly/send.decide_user_lang)을 쓴다. 메일의 언어 링크로 고른 사람은 그대로.
- 팔로우 나라는 회원의 관심 지역(user_areas, 켜진 것) 중 나라 코드, 최대 MAX_FOLLOW 개.

발송 시각 (등록은 worker/tasks.py·celery_app.py 담당 세션이 한다, PR 본문 참고):
  한국어판 매일 22:00 UTC(= 07:00 KST), 영어판 매일 11:00 UTC — 주간판과 같은 시각이다.
  그래서 주간판이 나가는 날(한국어 일요일 22시 UTC, 영어 월요일 11시 UTC)에는 주간판을 받는 사람을
  매일판에서 뺀다 (같은 아침 두 통 방지). 주간판을 안 받는 Pro 회원은 그날도 매일판을 받는다.

안전장치
- Redis daily:auto_send 가 "0" 이면 멈춘다 (관리자 긴급 정지).
- Redis daily:sent:{날짜}:{언어} 를 SET NX 로 잡아 같은 날 두 번 보내지 않는다 (재시도·beat 중복).
- 오늘 바뀐 것이 0건이면 보내지 않는다.
- sender 를 바꿔 끼울 수 있다. 테스트는 가짜 발송기를 쓴다.
"""
from __future__ import annotations

import asyncio
import hmac
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
from typing import Callable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

PAID_PLANS = ("pro", "pro_plus")
MAX_FOLLOW = 5                     # Pro 팔로우 상한과 같게. Pro+ 무제한이어도 메일 길이 때문에 5개까지
WEEKLY_SLOT = {"ko": 6, "en": 0}   # 주간판이 나가는 UTC 요일 (월=0 … 일=6), celery_app.py 일정과 같다
SENT_TTL = 36 * 3600
SEND_GAP = 0.6                     # Resend 초당 2건 (주간판과 같다)


@dataclass
class DailyRecipient:
    user_id: str
    email: str
    lang: str
    token: str
    follow: list[str] = field(default_factory=list)


def daily_token(user_id) -> str:
    """매일판 끄기 링크 토큰. 주간판 수신거부 토큰과 섞이지 않게 'daily:' 를 붙여 만든다."""
    from backend.app.core.config import settings
    return hmac.new(settings.secret_key.encode(), f"daily:{user_id}".encode(), sha256).hexdigest()[:32]


def check_token(user_id, token: str) -> bool:
    return hmac.compare_digest(daily_token(user_id), token or "")


async def collect_daily_recipients(db: AsyncSession, *, explicit_lang: set[str] | None = None) -> list[DailyRecipient]:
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
        out[email] = DailyRecipient(
            user_id=str(user.id), email=email, token=daily_token(user.id),
            lang=decide_user_lang(user.nickname, user.display_name, pref.language, explicit=str(user.id) in chosen),
            follow=areas.get(user.id, [])[:MAX_FOLLOW],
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


async def run_daily(db: AsyncSession, lang: str, *, now: datetime | None = None, sender=None, redis=None,
                    dry_run: bool = False, only: str | None = None, build=None, gap: float = SEND_GAP) -> dict:
    """한 언어 판을 오늘 한 번 보낸다. Celery 작업은 이것만 부르면 된다.

    only=이메일 하나에만 (관리자 테스트): 정지 토글·하루 한 번·주간판 겹침을 무시한다.
    dry_run=True: 메일을 실제로 보내지 않고 몇 통 나갈지만 센다 (하루 한 번 표시도 남기지 않는다).
    """
    from worker.daily.edition import build_daily

    if lang not in ("ko", "en"):
        raise ValueError(f"lang must be ko or en: {lang}")
    now = now or datetime.now(timezone.utc)
    test_mode = bool(only) or dry_run
    if redis is None:
        try:
            from backend.app.core.redis import get_redis
            redis = get_redis()
        except Exception:
            redis = None

    if not test_mode and redis is not None:
        if await redis.get("daily:auto_send") == "0":
            logger.info("매일판 자동 발송 꺼짐 (daily:auto_send=0) — %s", lang)
            return {"status": "auto_send_disabled", "lang": lang}

    data = await (build or build_daily)(db, now)
    if data.get("status_reason"):
        logger.warning("매일판 %s %s: %s — 발송 안 함", data["date"], lang, data["status_reason"])
        return {"status": data["status_reason"], "lang": lang, "date": data["date"]}

    sent_key = f"daily:sent:{data['date']}:{lang}"
    if not test_mode and redis is not None:
        if not await redis.set(sent_key, now.isoformat(), nx=True, ex=SENT_TTL):
            return {"status": "already_sent", "lang": lang, "date": data["date"]}

    try:
        recipients = await collect_daily_recipients(db)
        skipped = 0
        if not only and now.weekday() == WEEKLY_SLOT[lang]:
            weekly = await weekly_emails(db)
            before = len(recipients)
            recipients = [r for r in recipients if r.email not in weekly]
            skipped = before - len(recipients)
        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(None, lambda: send_daily(
            data, recipients, lang, sender=sender, dry_run=dry_run, only=only, gap=gap))
    except Exception:
        # 아무에게도 못 보낸 채 실패하면 다음 시도가 다시 보낼 수 있게 표시를 지운다
        if not test_mode and redis is not None:
            await redis.delete(sent_key)
        raise
    result.update({"status": "dry_run" if dry_run else "sent", "date": data["date"], "skipped_weekly": skipped})
    if not dry_run:
        await log_send(db, data, result)
    logger.info("매일판 발송 %s: %s", lang, result)
    return result
