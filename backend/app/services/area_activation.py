"""관심국가 활성/비활성 동기화 헬퍼."""
from __future__ import annotations

import logging
import uuid
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.user import UserArea

logger = logging.getLogger(__name__)

from backend.app.core.entitlements import limits_for as _limits_for

# 요금제별 관심 장소 개수 (core/entitlements.py 가 기준. 2026-12-14 개편: free 2, pro 10, business 50)
PLAN_LIMITS: dict[str, int | None] = {
    "free": _limits_for("free").places,
    "pro": _limits_for("pro").places,
    "pro_plus": _limits_for("pro_plus").places,
    "business": _limits_for("business").places,
}


TRIP_EXPIRE_DAYS = 30


def trip_expired(area: UserArea, today: date | None = None) -> bool:
    """여행 날짜가 달린 장소가 끝난 지 TRIP_EXPIRE_DAYS 일이 지났는지."""
    ends = getattr(area, "ends_on", None)
    if ends is None:
        return False
    today = today or datetime.now(timezone.utc).date()
    return ends + timedelta(days=TRIP_EXPIRE_DAYS) < today


async def sync_area_activation(
    user_id: uuid.UUID,
    plan: str,
    db: AsyncSession,
) -> None:
    """플랜에 맞게 관심국가 is_active 플래그를 동기화.

    created_at 오름차순으로 정렬 후,
    플랜 한도 초과분을 is_active=False 처리.
    """
    result = await db.execute(
        select(UserArea)
        .where(UserArea.user_id == user_id)
        .order_by(UserArea.created_at.asc())
    )
    all_areas = result.scalars().all()
    limit = PLAN_LIMITS.get((plan or "free").lower(), PLAN_LIMITS["free"])

    # 끝난 지 TRIP_EXPIRE_DAYS 일이 지난 여행 장소는 꺼 두고 개수에서 뺀다 (지우지는 않음, PRD H-1)
    today = datetime.now(timezone.utc).date()
    changed = 0
    i = 0
    for area in all_areas:
        if trip_expired(area, today):
            should_be_active = False
        else:
            should_be_active = limit is None or i < limit
            i += 1
        if area.is_active != should_be_active:
            area.is_active = should_be_active
            changed += 1

    if changed:
        logger.info(
            "sync_area_activation: user=%s plan=%s total=%d changed=%d",
            user_id, plan, len(all_areas), changed,
        )
    await db.flush()
