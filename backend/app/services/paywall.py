"""
결제 단계 기록과 단계별 숫자 (요금제 개편 PRD P0-2, B-1).

단계 이름(action)은 아래로 고정한다. 화면(lib/v2/pricing)과 서버가 같은 이름을 쓴다.
로그인 전에도 적는다: user_id 는 비우고 브라우저 세션 id(session_id)로 묶는다.
"""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import String, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.paywall_event import PaywallEvent

logger = logging.getLogger(__name__)

ACTIONS = (
    "shown", "click", "login_required", "resume", "trial", "checkout_open", "checkout_close",
    "purchase", "business_click", "business_view", "inquiry",
)
# 옛 화면이 보내던 이름 (그대로 받아 둔다)
LEGACY_ACTIONS = ("dismissed", "clicked_upgrade")

PAYWALL_FUNNEL = ("shown", "click", "login_required", "resume", "checkout_open", "purchase")
BUSINESS_FUNNEL = ("business_click", "business_view", "inquiry")
PLANS = ("pro", "travel_pass", "business", "pro_plus")


def _clip(v: Optional[str], n: int) -> Optional[str]:
    if v is None:
        return None
    v = str(v).strip()
    return v[:n] or None


async def log_paywall(
    db: AsyncSession,
    action: str,
    *,
    user_id: Optional[uuid.UUID] = None,
    plan: Optional[str] = None,
    trigger: Optional[str] = None,
    source: Optional[str] = "server",
    session_id: Optional[str] = None,
    meta: Optional[dict] = None,
) -> Optional[PaywallEvent]:
    """한 줄 적는다. 모르는 단계 이름은 적지 않는다(None). 기록 실패가 결제를 막지 않도록 호출하는 쪽은 예외를 삼킨다."""
    if action not in ACTIONS and action not in LEGACY_ACTIONS:
        return None
    pe = PaywallEvent(
        user_id=user_id,
        trigger=_clip(trigger, 64) or action,
        action=action,
        source=_clip(source, 64),
        plan=_clip(plan, 16),
        session_id=_clip(session_id, 64),
        meta=_safe_meta(meta),
    )
    db.add(pe)
    return pe


def _safe_meta(meta: Optional[dict]) -> Optional[dict]:
    """덧붙일 값은 짧은 글자·숫자만 10개까지 (개인정보나 큰 값이 들어오지 않게)."""
    if not isinstance(meta, dict):
        return None
    out: dict = {}
    for k, v in list(meta.items())[:10]:
        if not isinstance(k, str) or len(k) > 32:
            continue
        if isinstance(v, bool) or isinstance(v, (int, float)):
            out[k] = v
        elif isinstance(v, str):
            out[k] = v[:64]
    return out or None


async def funnel(db: AsyncSession, actions: tuple[str, ...], days: int = 30,
                 plan: Optional[str] = None) -> dict:
    """단계별 '서로 다른 세션 수'(세션 id 가 없으면 사용자 id, 둘 다 없으면 줄마다 1)와 앞 단계 대비 비율."""
    since = datetime.now(timezone.utc) - timedelta(days=days)
    who = func.coalesce(PaywallEvent.session_id, cast(PaywallEvent.user_id, String), cast(PaywallEvent.id, String))
    q = (select(PaywallEvent.action, func.count(func.distinct(who)))
         .where(PaywallEvent.created_at >= since, PaywallEvent.action.in_(actions))
         .group_by(PaywallEvent.action))
    if plan:
        q = q.where(PaywallEvent.plan == plan)
    counts = {a: 0 for a in actions}
    for action, n in (await db.execute(q)).all():
        counts[action] = int(n or 0)
    steps = []
    prev = None
    for a in actions:
        n = counts[a]
        steps.append({"action": a, "sessions": n,
                      "rate_from_prev": round(n / prev, 4) if prev else None})
        prev = n if n else prev
    by_trigger = {}
    rows = (await db.execute(
        select(PaywallEvent.trigger, func.count(func.distinct(who)))
        .where(PaywallEvent.created_at >= since, PaywallEvent.action == actions[0])
        .group_by(PaywallEvent.trigger)
    )).all()
    for trig, n in rows:
        by_trigger[trig or ""] = int(n or 0)
    return {"days": days, "since": since.isoformat(), "plan": plan, "steps": steps,
            "first_step_by_trigger": by_trigger}
