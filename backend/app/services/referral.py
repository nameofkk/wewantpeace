"""
친구 추천 보상 (PRD: "3명 추천 시 Pro 1개월").

- 가입한 친구(피추천인): 지금처럼 바로 Pro 7일.
- 추천인: 친구 3명이 가입할 때마다 Pro 30일. 1~2명일 때는 아직 보상 없음(진행 중으로 보인다).
- 남은 추천 Pro 기간은 최대 90일까지만 쌓인다(가짜 계정으로 무한히 늘리는 것 방지).
- 2026-12 이전 규칙(1명당 7일, 'pro_7d')으로 이미 준 보상은 그대로 둔다. 새 규칙은 'pro_30d_per_3' 줄만 센다.

referral_rewards 표는 ORM 모델이 없어서(0027 마이그레이션) 기존 코드처럼 SQL 로 다룬다.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.user import User

REWARD_TYPE = "pro_30d_per_3"
INVITES_PER_REWARD = 3
REWARD_DAYS = 30
REFEREE_DAYS = 7
MAX_REFERRAL_PRO_DAYS = 90


def _aware(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


async def _upgrade_to_pro(user: User, db: AsyncSession) -> None:
    if user.plan == "free":
        user.plan = "pro"
        from backend.app.services.area_activation import sync_area_activation
        await sync_area_activation(user.id, "pro", db)


def extend_referral_pro(current: datetime | None, days: int, now: datetime) -> datetime:
    """추천 Pro 만료일을 days 만큼 늘린다. 이미 지났으면 지금부터. 지금부터 90일을 넘지 않는다."""
    current = _aware(current)
    start = current if current and current > now else now
    return min(start + timedelta(days=days), now + timedelta(days=MAX_REFERRAL_PRO_DAYS))


async def apply_referral(db: AsyncSession, referrer: User, referee: User, code: str,
                         now: datetime | None = None) -> bool:
    """가입 시 추천 코드 처리. 보상을 새로 줬으면(추천인 3명 채움) True."""
    now = now or datetime.now(timezone.utc)

    referee.referred_by_code = code
    referee.referral_pro_expires_at = extend_referral_pro(referee.referral_pro_expires_at, REFEREE_DAYS, now)
    await _upgrade_to_pro(referee, db)

    await db.execute(text("""
        INSERT INTO referral_rewards (referrer_id, referee_id, code, reward_type, referee_activated_at, created_at)
        VALUES (:referrer_id, :referee_id, :code, :reward_type, :now, :now)
    """), {"referrer_id": str(referrer.id), "referee_id": str(referee.id), "code": code,
           "reward_type": REWARD_TYPE, "now": now})

    pending = (await db.execute(text("""
        SELECT id FROM referral_rewards
        WHERE referrer_id = :referrer_id AND reward_type = :reward_type AND rewarded_at IS NULL
        ORDER BY created_at, id
    """), {"referrer_id": str(referrer.id), "reward_type": REWARD_TYPE})).scalars().all()

    if len(pending) < INVITES_PER_REWARD:
        return False

    batch = [str(i) for i in pending[:INVITES_PER_REWARD]]
    for rid in batch:
        await db.execute(text("UPDATE referral_rewards SET rewarded_at = :now WHERE id = :id"),
                         {"now": now, "id": rid})
    referrer.referral_pro_expires_at = extend_referral_pro(referrer.referral_pro_expires_at, REWARD_DAYS, now)
    await _upgrade_to_pro(referrer, db)
    return True


def progress(pending_count: int) -> dict:
    """/me/referral 에 붙는 진행 상황: 다음 보상까지 몇 명 남았나."""
    toward = pending_count % INVITES_PER_REWARD
    return {
        "invites_per_reward": INVITES_PER_REWARD,
        "reward_days": REWARD_DAYS,
        "toward_next": toward,
        "remaining_for_next": INVITES_PER_REWARD - toward,
    }
