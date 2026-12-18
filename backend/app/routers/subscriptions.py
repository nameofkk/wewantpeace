"""
/subscriptions/* 구독 API (스토어 IAP 전용, Toss 제거됨)
"""
from __future__ import annotations
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_current_user, get_db
from backend.app.models.user import User
from backend.app.models.subscription import Subscription
from backend.app.services.area_activation import sync_area_activation
from backend.app.services import dodo_cancel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])

PROMO_CODES = {
    "PRODUCTHUNT": {"plan": "pro", "days": 7, "description": "Product Hunt launch offer"},
    "THREADS": {"plan": "pro", "days": 14, "description": "Threads 친구들 전용 Pro 2주 체험"},
    "TESTERFORYOU": {"plan": "pro", "days": 30, "description": "테스터 전용 Pro 1개월"},
    "WWPRANKED1": {"plan": "pro", "days": 14, "description": "Pro 2주 체험"},
}

# 옛 기능 목록(10/50 알림, 390/690 금액)은 2026-12-14 요금제 개편으로 지웠다.
# 요금제 표는 core/entitlements.py CATALOG 한 곳이 기준이고, GET /plans 와 이 길이 같은 값을 준다.


# ── 스키마 ────────────────────────────────────────────────────────────────────

class CancelBody(BaseModel):
    reason: str = "사용자 요청"


class RedeemPromoBody(BaseModel):
    code: str


class CycleBody(BaseModel):
    interval: str  # "monthly" | "annual" (웹 정기 결제의 결제 주기)


# ── Dodo 해지 헬퍼 ───────────────────────────────────────────────────────────

async def _dodo_cancel_at_period_end(dodo_subscription_id: str) -> str:
    """Dodo 정기 결제를 '이번 결제 기간이 끝나면 해지'로 바꾼다. 이미 낸 기간은 그대로 쓴다.
    Dodo 가 해지 예약을 확인해 줘야 돌아온다 (아니면 dodo_cancel.DodoCancelError). 자세한 건 services/dodo_cancel.py."""
    return await dodo_cancel.cancel_at_period_end(dodo_subscription_id)


async def _dodo_resume_renewal(dodo_subscription_id: str) -> None:
    """'기간 끝나면 해지'를 되돌려 Dodo 정기 결제를 다시 이어지게 한다 (해지 취소)."""
    import asyncio
    from backend.app.routers.dodopayments import _get_dodo_client

    def _call():
        client = _get_dodo_client()
        return client.subscriptions.update(dodo_subscription_id, cancel_at_next_billing_date=False)

    await asyncio.to_thread(_call)


def _store_info(platform: str) -> dict:
    """앱 스토어 구독: 스토어 이름과 구독 관리 주소 (해지·주기 변경은 거기서만 된다)."""
    android = platform == "android"
    return {
        "store": "Google Play" if android else "App Store",
        "manage_url": "https://play.google.com/store/account/subscriptions" if android
        else "https://apps.apple.com/account/subscriptions",
        "platform": platform,
    }


# 결제 주기 바꾸기 (2026-12-18). 웹(Dodo) 정기 결제만.
#  - 월간 → 연간: 지금 바꾼다. 이번 달 남은 날만큼 빼고 연간 요금을 오늘 결제하고, 다음 결제일은 1년 뒤
#    (Dodo prorated_immediately). 결제가 안 되면 바꾸지 않는다(prevent_change). DB 는 subscription.plan_changed 웹훅이 바꾼다.
#  - 연간 → 월간: 지금은 아무것도 결제하지 않고, 이미 낸 연간 기간이 끝나는 날부터 월간 (effective_at next_billing_date).
#  - 같은 주기를 다시 고르면 예약해 둔 변경을 취소한다.
CYCLES = ("monthly", "annual")


def _cycle_product(interval: str) -> str | None:
    # Pro+ 는 판매 중단(12/14)이라 바꿀 때는 Pro 상품으로 옮긴다 (권한은 같다)
    from backend.app.routers.dodopayments import _plan_to_dodo_product
    return _plan_to_dodo_product("pro", interval) or None


def _dodo_interval_of(product_id: str | None) -> str | None:
    from backend.app.routers.dodopayments import _dodo_product_to_billing_interval
    return _dodo_product_to_billing_interval(product_id) if product_id else None


async def _dodo_call(fn):
    import asyncio
    from backend.app.routers.dodopayments import _get_dodo_client

    def _call():
        return fn(_get_dodo_client())

    return await asyncio.wait_for(asyncio.to_thread(_call), timeout=20)


async def _dodo_scheduled_change(dodo_subscription_id: str) -> dict | None:
    """Dodo 에 예약된 요금제 변경 (연간 → 월간 등). 없거나 못 읽으면 None."""
    import asyncio
    from backend.app.core.config import settings
    from backend.app.routers.dodopayments import _get_dodo_client

    if not settings.dodo_api_key:
        return None

    def _call():
        return _get_dodo_client().subscriptions.retrieve(dodo_subscription_id)

    try:
        d = await asyncio.wait_for(asyncio.to_thread(_call), timeout=4)
    except Exception as e:  # 결제사가 느리거나 오류면 화면에 예약만 안 보일 뿐이다
        logger.warning("예약된 주기 변경 읽기 실패 dodo_sub=%s err=%s", dodo_subscription_id, e)
        return None
    sc = getattr(d, "scheduled_change", None)
    if not sc:
        return None
    interval = _dodo_interval_of(getattr(sc, "product_id", None))
    if interval not in CYCLES:
        return None
    at = getattr(sc, "effective_at", None)
    return {"interval": interval, "at": at.isoformat() if hasattr(at, "isoformat") else at}


async def _web_sub_for_cycle(user: User, db: AsyncSession):
    """주기를 바꿀 구독. 스토어 구독이면 dict(스토어 안내), 웹 정기 결제면 Subscription."""
    result = await db.execute(
        select(Subscription).where(
            Subscription.user_id == user.id,
            Subscription.status.in_(["active", "grace_period", "trial", "cancelled"]),
        ).order_by(Subscription.created_at.desc()).limit(1)
    )
    sub = result.scalar_one_or_none()
    if not sub:
        raise HTTPException(404, detail="바꿀 요금제가 없어요.")
    if sub.platform in ("android", "ios"):
        return {"status": "store_change_required", "code": "STORE_CHANGE_REQUIRED", **_store_info(sub.platform)}
    if sub.platform != "dodopayments" or sub.billing_interval not in CYCLES:
        raise HTTPException(409, detail="결제 주기를 바꿀 수 있는 정기 결제가 아니에요.")
    if sub.status == "cancelled" or sub.auto_renewing is False:
        raise HTTPException(409, detail={"code": "RESUME_FIRST", "message": "해지한 요금제는 먼저 해지를 취소해야 주기를 바꿀 수 있어요."})
    if sub.status != "active":
        raise HTTPException(409, detail={"code": "NOT_ACTIVE", "message": "결제가 정상일 때만 주기를 바꿀 수 있어요."})
    if not sub.dodo_subscription_id:
        logger.error("주기 변경 실패: dodo_subscription_id 없음 sub=%s user=%s", sub.id, user.id)
        raise HTTPException(502, detail="결제사 구독 정보를 찾지 못했어요. 고객지원에 문의해주세요.")
    return sub


# ── 엔드포인트 ────────────────────────────────────────────────────────────────

@router.get("/plans")
async def get_plans():
    """옛 주소. GET /plans 와 같은 요금제 표를 준다 (지금 화면은 쓰지 않음)."""
    from backend.app.core.entitlements import catalog
    return catalog()


@router.get("/my")
async def get_my_subscription(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(Subscription).where(
            Subscription.user_id == current_user.id,
            or_(
                Subscription.status.in_(["active", "trial", "grace_period"]),
                and_(
                    Subscription.status == "cancelled",
                    Subscription.expires_at > now,
                ),
            ),
        ).order_by(Subscription.created_at.desc()).limit(1)
    )
    sub = result.scalar_one_or_none()
    # admin_granted: 관리자가 직접 켠 등급(admin_plan_override). 돈이 나가지 않으니 화면은 '해지'를 보여 주지 않는다
    granted = bool(getattr(current_user, "admin_plan_override", False))
    if not sub:
        return {"plan": "free", "status": "free", "admin_granted": granted}

    # 예약된 주기 변경 (연간 → 월간은 결제일에 바뀐다). 웹 연간 정기 결제만 결제사에 물어본다
    scheduled = None
    if (sub.platform == "dodopayments" and sub.billing_interval == "annual" and sub.status == "active"
            and sub.auto_renewing is not False and sub.dodo_subscription_id):
        scheduled = await _dodo_scheduled_change(sub.dodo_subscription_id)

    return {
        "admin_granted": granted,
        "scheduled_interval": scheduled["interval"] if scheduled else None,
        "scheduled_at": scheduled["at"] if scheduled else None,
        "plan": sub.plan,
        "status": sub.status,
        "amount": sub.amount,
        "billing_interval": sub.billing_interval,
        "platform": sub.platform,
        "auto_renewing": sub.auto_renewing,
        "started_at": sub.started_at.isoformat(),
        "expires_at": sub.expires_at.isoformat() if sub.expires_at else None,
        "next_billing_at": sub.next_billing_at.isoformat() if sub.next_billing_at else None,
        "cancelled_at": sub.cancelled_at.isoformat() if sub.cancelled_at else None,
        "trial_end": sub.trial_end.isoformat() if sub.trial_end else None,
    }


@router.post("/cancel")
async def cancel_subscription(
    body: CancelBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Subscription).where(
            Subscription.user_id == current_user.id,
            Subscription.status.in_(["active", "grace_period", "trial"]),
        ).order_by(Subscription.created_at.desc()).limit(1)
    )
    sub = result.scalar_one_or_none()
    if not sub:
        raise HTTPException(404, detail="활성 구독이 없습니다.")

    # 스토어 구독은 스토어에서 직접 취소해야 함
    if sub.platform in ("android", "ios"):
        store_name = "Google Play" if sub.platform == "android" else "App Store"
        manage_url = (
            "https://play.google.com/store/account/subscriptions"
            if sub.platform == "android"
            else "https://apps.apple.com/account/subscriptions"
        )
        return {
            "status": "store_cancel_required",
            "code": "STORE_CANCEL_REQUIRED",
            "store": store_name,
            "manage_url": manage_url,
            "platform": sub.platform,
        }

    # 평생 이용권은 끊을 정기 결제가 없다. 예전엔 여기서 cancelled + 만료일 없음 → 즉시 free 가 돼서
    # 평생권을 산 사람이 '다운그레이드'를 누르면 평생권을 잃었다.
    if sub.billing_interval == "lifetime":
        raise HTTPException(409, detail="평생 이용권은 해지할 정기 결제가 없어요. 환불은 고객지원에 문의해주세요.")
    # 여행 패스(30일, 한 번 결제)도 끊을 정기 결제가 없다. 예전엔 아래 Dodo 분기로 내려가 구독 id 가 없다며 502 였다.
    if sub.billing_interval == "pass_30d":
        raise HTTPException(409, detail="여행 패스는 자동 결제가 없어요. 기간이 끝나면 저절로 끝나요.")

    # 웹(Dodo) 정기 구독은 Dodo 쪽 자동 결제부터 멈춰야 한다.
    # 예전엔 우리 DB 만 'cancelled' 로 바꿔서, 다음 달에도 카드 결제가 그대로 됐고
    # 그 갱신 웹훅(subscription.renewed)이 구독을 다시 active 로 되살렸다 → "해지했는데 돈이 나감".
    if sub.platform == "dodopayments":
        if not sub.dodo_subscription_id:
            logger.error("웹 해지 실패: dodo_subscription_id 없음 sub=%s user=%s", sub.id, current_user.id)
            raise HTTPException(502, detail="결제사 구독 정보를 찾지 못했어요. 고객지원에 문의해주세요.")
        try:
            outcome = await _dodo_cancel_at_period_end(sub.dodo_subscription_id)
        except Exception as e:  # 결제사 오류면 우리 DB 도 바꾸지 않는다 (해지된 줄 알고 돈이 나가는 일 방지)
            logger.error("웹 해지 실패: Dodo API 오류 sub=%s dodo_sub=%s err=%s",
                         sub.id, sub.dodo_subscription_id, e)
            raise HTTPException(502, detail="결제사에 해지 요청을 보내지 못했어요. 잠시 후 다시 시도해주세요.")
        logger.info("웹 해지: Dodo 확인 sub=%s dodo_sub=%s 결과=%s user=%s reason=%s",
                    sub.id, sub.dodo_subscription_id, outcome, current_user.id, body.reason)
        sub.auto_renewing = False

    # 우리 DB 해지 처리
    now = datetime.now(timezone.utc)
    sub.status = "cancelled"
    sub.cancelled_at = now
    # 만료일이 이미 지났으면 즉시 free 전환 + 관심국가 동기화
    expires_at = sub.expires_at
    if expires_at is not None and expires_at.tzinfo is None:  # SQLite 등 시간대 없는 값 방어 (Postgres 는 늘 있음)
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if not expires_at or expires_at <= now:
        current_user.plan = "free"
        await sync_area_activation(current_user.id, "free", db)
    await db.flush()

    return {
        "status": "cancelled",
        "code": "SUBSCRIPTION_CANCELLED",
        "expires_at": sub.expires_at.isoformat() if sub.expires_at else None,
    }


@router.post("/resume")
async def resume_subscription(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """해지 취소: 웹(Dodo)에서 해지했지만 아직 기간이 남은 구독을 다시 자동 갱신으로 돌린다.

    캐빈 요금제 창의 'Pro 계속 쓰기' 버튼. 스토어 구독은 스토어에서만 되돌릴 수 있고,
    기간이 이미 끝났으면 새로 결제해야 한다.
    """
    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(Subscription).where(
            Subscription.user_id == current_user.id,
            Subscription.status.in_(["cancelled", "active", "grace_period"]),
        ).order_by(Subscription.created_at.desc()).limit(1)
    )
    sub = result.scalar_one_or_none()
    expires = sub.expires_at if sub and sub.expires_at else None
    if expires is not None and expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if not sub or (sub.status == "cancelled" and (expires is None or expires <= now)):
        raise HTTPException(404, detail="되돌릴 해지가 없어요. 요금제에서 다시 고를 수 있어요.")
    if sub.status != "cancelled" and sub.auto_renewing is not False:
        return {"status": "active", "code": "ALREADY_ACTIVE"}  # 이미 갱신 중이면 그대로

    if sub.platform in ("android", "ios"):
        return {"status": "store_resume_required", "code": "STORE_RESUME_REQUIRED", **_store_info(sub.platform)}
    if sub.platform != "dodopayments" or sub.billing_interval in ("lifetime", "pass_30d"):
        raise HTTPException(409, detail="자동 갱신이 없는 이용권이라 되돌릴 해지가 없어요.")
    if not sub.dodo_subscription_id:
        logger.error("해지 취소 실패: dodo_subscription_id 없음 sub=%s user=%s", sub.id, current_user.id)
        raise HTTPException(502, detail="결제사 구독 정보를 찾지 못했어요. 고객지원에 문의해주세요.")
    try:
        await _dodo_resume_renewal(sub.dodo_subscription_id)
    except Exception as e:  # 결제사가 못 받으면 우리 DB 도 그대로 둔다 (갱신될 줄 알았는데 끊기는 일 방지)
        logger.error("해지 취소 실패: Dodo API 오류 sub=%s dodo_sub=%s err=%s", sub.id, sub.dodo_subscription_id, e)
        raise HTTPException(502, detail="결제사에 요청을 보내지 못했어요. 잠시 후 다시 시도해주세요.")

    sub.status = "active"
    sub.cancelled_at = None
    sub.auto_renewing = True
    sub.updated_at = now
    if current_user.plan == "free" and not getattr(current_user, "admin_plan_override", False):
        current_user.plan = sub.plan
        await sync_area_activation(current_user.id, sub.plan, db)
    await db.flush()
    logger.info("해지 취소: user=%s sub=%s dodo_sub=%s", current_user.id, sub.id, sub.dodo_subscription_id)
    return {
        "status": "active",
        "code": "SUBSCRIPTION_RESUMED",
        "expires_at": sub.expires_at.isoformat() if sub.expires_at else None,
        "next_billing_at": sub.next_billing_at.isoformat() if sub.next_billing_at else None,
    }


@router.post("/change-cycle/preview")
async def preview_change_cycle(
    body: CycleBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """결제 주기를 바꾸면 오늘 얼마를 내는지 (바꾸기 전 확인 창). 아무것도 바꾸지 않는다."""
    if body.interval not in CYCLES:
        raise HTTPException(422, detail="interval 은 monthly 또는 annual 이에요.")
    sub = await _web_sub_for_cycle(current_user, db)
    if isinstance(sub, dict):
        return sub
    if body.interval == sub.billing_interval:
        return {"status": "same", "code": "ALREADY_ON_INTERVAL", "interval": body.interval}
    if body.interval == "monthly":  # 연간 → 월간: 오늘은 0원, 연간이 끝나는 날부터 월간
        return {"status": "ok", "when": "next_billing_date", "interval": "monthly", "charge": 0,
                "currency": sub.currency, "at": sub.next_billing_at.isoformat() if sub.next_billing_at else None}
    product_id = _cycle_product("annual")
    if not product_id:
        raise HTTPException(500, detail="연간 상품 ID 가 설정되지 않았어요.")
    try:
        pv = await _dodo_call(lambda c: c.subscriptions.preview_change_plan(
            sub.dodo_subscription_id, product_id=product_id, quantity=1,
            proration_billing_mode="prorated_immediately", effective_at="immediately"))
    except Exception as e:
        logger.error("주기 변경 미리보기 실패 sub=%s dodo_sub=%s err=%s", sub.id, sub.dodo_subscription_id, e)
        raise HTTPException(502, detail="결제사에서 금액을 받아 오지 못했어요. 잠시 후 다시 시도해주세요.")
    summary = pv.immediate_charge.summary
    nb = getattr(pv.new_plan, "next_billing_date", None)
    return {"status": "ok", "when": "now", "interval": "annual", "charge": summary.total_amount,
            "currency": str(summary.currency), "next_billing_at": nb.isoformat() if hasattr(nb, "isoformat") else nb}


@router.post("/change-cycle")
async def change_cycle(
    body: CycleBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """웹 정기 결제의 결제 주기 바꾸기 (월간 ↔ 연간). 캐빈 요금제 창 '연간으로 바꾸기'·'월간으로 바꾸기'."""
    if body.interval not in CYCLES:
        raise HTTPException(422, detail="interval 은 monthly 또는 annual 이에요.")
    sub = await _web_sub_for_cycle(current_user, db)
    if isinstance(sub, dict):
        return sub
    dodo_id = sub.dodo_subscription_id
    if body.interval == sub.billing_interval:
        # 같은 주기를 고르면 예약해 둔 변경(연간 → 월간)을 취소한다
        if await _dodo_scheduled_change(dodo_id):
            try:
                await _dodo_call(lambda c: c.subscriptions.cancel_change_plan(dodo_id))
            except Exception as e:
                logger.error("주기 변경 예약 취소 실패 sub=%s dodo_sub=%s err=%s", sub.id, dodo_id, e)
                raise HTTPException(502, detail="결제사에 요청을 보내지 못했어요. 잠시 후 다시 시도해주세요.")
            logger.info("주기 변경 예약 취소: user=%s sub=%s", current_user.id, sub.id)
            return {"status": "active", "code": "CYCLE_CHANGE_CANCELLED", "interval": sub.billing_interval}
        return {"status": "active", "code": "ALREADY_ON_INTERVAL", "interval": sub.billing_interval}

    product_id = _cycle_product(body.interval)
    if not product_id:
        raise HTTPException(500, detail="상품 ID 가 설정되지 않았어요.")
    meta = {"user_id": str(current_user.id), "plan": "pro", "billing_interval": body.interval, "source": "change_cycle"}
    now_change = body.interval == "annual"
    try:
        if now_change:
            await _dodo_call(lambda c: c.subscriptions.change_plan(
                dodo_id, product_id=product_id, quantity=1, proration_billing_mode="prorated_immediately",
                effective_at="immediately", on_payment_failure="prevent_change", metadata=meta))
        else:
            await _dodo_call(lambda c: c.subscriptions.change_plan(
                dodo_id, product_id=product_id, quantity=1, proration_billing_mode="full_immediately",
                effective_at="next_billing_date", metadata=meta))
    except Exception as e:  # 결제사가 거절하면 우리 DB 는 그대로
        logger.error("주기 변경 실패 sub=%s dodo_sub=%s to=%s err=%s", sub.id, dodo_id, body.interval, e)
        raise HTTPException(502, detail="결제사에 요청을 보내지 못했어요. 잠시 후 다시 시도해주세요.")
    logger.info("주기 변경 요청: user=%s sub=%s %s -> %s", current_user.id, sub.id, sub.billing_interval, body.interval)
    if now_change:
        # 결제가 끝나면 subscription.plan_changed 웹훅이 DB 를 연간으로 바꾼다 (보통 몇 초)
        return {"status": "pending", "code": "CYCLE_CHANGE_PENDING", "interval": "annual"}
    return {"status": "scheduled", "code": "CYCLE_CHANGE_SCHEDULED", "interval": "monthly",
            "at": sub.next_billing_at.isoformat() if sub.next_billing_at else None}


class StartTrialBody(BaseModel):
    session_id: Optional[str] = None   # 결제 단계 기록용 브라우저 세션 id (요금제 개편 P0-2)
    trigger: Optional[str] = None


@router.post("/start-trial")
async def start_trial(
    body: Optional[StartTrialBody] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Pro 7일 무료 체험 (카드 없음). 무료 혜택 계정당 1회."""
    if current_user.plan != "free":
        raise HTTPException(409, detail="이미 유료 플랜을 사용 중입니다.")

    # 이전 trial 이력 확인 (trial_end IS NOT NULL)
    existing = await db.execute(
        select(Subscription).where(
            Subscription.user_id == current_user.id,
            Subscription.trial_end.isnot(None),
        ).limit(1)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(409, detail="이미 무료 체험을 사용하셨습니다.")

    # 프로모 이력 확인 — 무료 혜택은 계정당 총 1회
    promo_existing = await db.execute(
        select(Subscription).where(
            Subscription.user_id == current_user.id,
            Subscription.platform.like("promo:%"),
        ).limit(1)
    )
    if promo_existing.scalar_one_or_none():
        raise HTTPException(409, detail="이미 무료 혜택을 사용하셨습니다.")

    now = datetime.now(timezone.utc)
    trial_end = now + timedelta(days=7)

    sub = Subscription(
        user_id=current_user.id,
        plan="pro",
        status="trial",
        amount=0,
        platform="trial",
        started_at=now,
        trial_start=now,
        trial_end=trial_end,
        expires_at=trial_end,
    )
    db.add(sub)

    current_user.plan = "pro"
    current_user.admin_plan_override = False
    await sync_area_activation(current_user.id, "pro", db)
    try:
        from backend.app.services.paywall import log_paywall
        await log_paywall(db, "trial", user_id=current_user.id, plan="pro", source="server",
                          trigger=(body.trigger if body else None) or "trial",
                          session_id=body.session_id if body else None)
    except Exception:
        pass
    await db.flush()

    return {
        "status": "ok",
        "plan": "pro",
        "trial_end": trial_end.isoformat(),
    }


@router.post("/redeem-promo")
async def redeem_promo(
    body: RedeemPromoBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """프로모 코드로 Pro 활성화. 무료 혜택 계정당 1회."""
    code = body.code.strip().upper()
    promo = PROMO_CODES.get(code)
    if not promo:
        raise HTTPException(400, detail="유효하지 않은 프로모 코드입니다.")

    # 이미 유료 플랜이면 거부
    if current_user.plan != "free":
        raise HTTPException(409, detail="이미 유료 플랜을 사용 중입니다.")

    # 이미 같은 프로모 코드를 사용했으면 거부
    platform_tag = f"promo:{code}"
    existing = await db.execute(
        select(Subscription).where(
            Subscription.user_id == current_user.id,
            Subscription.platform == platform_tag,
        ).limit(1)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(409, detail="이미 사용한 프로모 코드입니다.")

    # trial 이력 확인 — 무료 혜택은 계정당 총 1회
    trial_existing = await db.execute(
        select(Subscription).where(
            Subscription.user_id == current_user.id,
            Subscription.trial_end.isnot(None),
        ).limit(1)
    )
    if trial_existing.scalar_one_or_none():
        raise HTTPException(409, detail="이미 무료 혜택을 사용하셨습니다.")

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=promo["days"])

    sub = Subscription(
        user_id=current_user.id,
        plan=promo["plan"],
        status="active",
        amount=0,
        platform=platform_tag,
        started_at=now,
        expires_at=expires_at,
        auto_renewing=False,
    )
    db.add(sub)

    current_user.plan = promo["plan"]
    current_user.admin_plan_override = False
    await sync_area_activation(current_user.id, promo["plan"], db)
    await db.flush()

    logger.info("promo redeemed: user=%s code=%s plan=%s expires=%s",
                current_user.id, code, promo["plan"], expires_at.isoformat())

    return {
        "status": "ok",
        "plan": promo["plan"],
        "expires_at": expires_at.isoformat(),
        "promo_code": code,
    }
