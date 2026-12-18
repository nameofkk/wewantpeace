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

    return {
        "admin_granted": granted,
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
        store_name = "Google Play" if sub.platform == "android" else "App Store"
        manage_url = (
            "https://play.google.com/store/account/subscriptions"
            if sub.platform == "android"
            else "https://apps.apple.com/account/subscriptions"
        )
        return {"status": "store_resume_required", "code": "STORE_RESUME_REQUIRED",
                "store": store_name, "manage_url": manage_url, "platform": sub.platform}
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
