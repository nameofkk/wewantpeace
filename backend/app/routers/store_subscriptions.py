"""
/subscriptions/store/* 스토어 IAP 구독 라우터 (Google Play / Apple App Store)
"""
from __future__ import annotations
import base64
import json
import logging
from datetime import datetime, timezone
from typing import Optional

import structlog
import hmac
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_current_user, get_db
from backend.app.core.config import settings
from backend.app.models.user import User
from backend.app.models.subscription import Subscription
from backend.app.services.subscription_service import activate_store_subscription, handle_store_event
from backend.app.core.store_products import google_product_to_plan, apple_product_to_plan
from backend.app.services.area_activation import sync_area_activation

logger = logging.getLogger(__name__)
slog = structlog.get_logger()

router = APIRouter(prefix="/subscriptions/store", tags=["store-subscriptions"])

PACKAGE_NAME = "com.wewantpeace.app"


# ── 스키마 ────────────────────────────────────────────────────────────────────

class GoogleVerifyBody(BaseModel):
    purchase_token: str
    product_id: str
    source: Optional[str] = None


class AppleVerifyBody(BaseModel):
    transaction_id: str
    product_id: str = ""
    source: Optional[str] = None


class RestoreBody(BaseModel):
    platform: str  # "android" | "ios"
    purchase_token: str = ""  # Google
    transaction_id: str = ""  # Apple


# ── Google Play 영수증 검증 ──────────────────────────────────────────────────

@router.post("/google/verify")
async def google_verify(
    body: GoogleVerifyBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Android 앱에서 구매 후 호출: purchase_token + product_id 검증."""
    from backend.app.services.google_play_billing import verify_subscription, acknowledge_subscription

    plan = google_product_to_plan(body.product_id)
    if not plan:
        raise HTTPException(422, detail="알 수 없는 상품 ID입니다.")

    result = await verify_subscription(PACKAGE_NAME, body.purchase_token)
    if not result.get("valid"):
        raise HTTPException(400, detail=f"구독 검증 실패: {result.get('error', 'invalid')}")

    # acknowledge 처리
    if result.get("acknowledgement_state", 0) == 0:
        await acknowledge_subscription(PACKAGE_NAME, body.product_id, body.purchase_token)

    # 만료 시간 파싱
    expiry_time = result.get("expiry_time", "")
    expires_at = None
    if expiry_time:
        try:
            expires_at = datetime.fromisoformat(expiry_time.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            pass

    sub = await activate_store_subscription(
        user_id=current_user.id,
        platform="android",
        product_id=body.product_id,
        # 거래번호(transaction_id)는 구글 orderId를 쓴다.
        # purchase_token은 구독 내내 고정이라 갱신 검증마다 같은 값이 들어가서
        # payment_history (platform, pg_transaction_id, status) 유니크 인덱스에 충돌했음.
        # orderId는 갱신마다 새로 발급돼서 충돌이 안 난다. 없으면 토큰으로 폴백.
        # 단, 구독 조회 키인 original_transaction_id는 토큰 그대로 둬야 매칭이 된다.
        transaction_id=(result.get("order_id") or body.purchase_token)[:200],
        original_transaction_id=body.purchase_token[:256],
        expires_at=expires_at,
        auto_renewing=result.get("auto_renewing", True),
        raw_response=result.get("raw", {}),
        db=db,
        is_trial=bool(result.get("in_free_trial")),
        canceled=bool(result.get("canceled")),
    )

    slog.info(
        "store_subscription_verified",
        platform="android",
        user_id=str(current_user.id),
        plan=sub.plan,
        product_id=body.product_id,
        source=body.source,
    )

    return {
        "status": "ok",
        "plan": sub.plan,
        "subscription_id": str(sub.id),
        "expires_at": sub.expires_at.isoformat() if sub.expires_at else None,
    }


# ── Apple 영수증 검증 ────────────────────────────────────────────────────────

@router.post("/apple/verify")
async def apple_verify(
    body: AppleVerifyBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """iOS 앱에서 구매 후 호출: transaction_id 검증."""
    from backend.app.services.apple_storekit import verify_transaction

    result = await verify_transaction(body.transaction_id)
    if not result.get("valid"):
        raise HTTPException(400, detail=f"거래 검증 실패: {result.get('error', 'invalid')}")

    product_id = result.get("product_id", body.product_id)
    plan = apple_product_to_plan(product_id)
    if not plan:
        raise HTTPException(422, detail="알 수 없는 상품 ID입니다.")

    # 만료 시간 파싱
    expires_date = result.get("expires_date")
    expires_at = None
    if expires_date:
        try:
            if isinstance(expires_date, (int, float)):
                expires_at = datetime.fromtimestamp(expires_date / 1000, tz=timezone.utc)
            else:
                expires_at = datetime.fromisoformat(str(expires_date).replace("Z", "+00:00"))
        except (ValueError, TypeError):
            pass

    sub = await activate_store_subscription(
        user_id=current_user.id,
        platform="ios",
        product_id=product_id,
        transaction_id=result.get("transaction_id", body.transaction_id),
        original_transaction_id=result.get("original_transaction_id", body.transaction_id),
        expires_at=expires_at,
        auto_renewing=result.get("auto_renew_status", 0) == 1,
        raw_response=result.get("raw", {}),
        db=db,
    )

    slog.info(
        "store_subscription_verified",
        platform="ios",
        user_id=str(current_user.id),
        plan=sub.plan,
        product_id=product_id,
        source=body.source,
    )

    return {
        "status": "ok",
        "plan": sub.plan,
        "subscription_id": str(sub.id),
        "expires_at": sub.expires_at.isoformat() if sub.expires_at else None,
    }


# ── 구매 복원 ────────────────────────────────────────────────────────────────

def _parse_iso(value) -> datetime | None:
    if not value:
        return None
    try:
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(value / 1000, tz=timezone.utc)
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (ValueError, TypeError, OSError):
        return None


async def _ensure_not_someone_elses(original_tx: str, current_user: User, db: AsyncSession) -> None:
    """같은 스토어 구독이 다른 회원에게 묶여 있으면 복원을 막는다 (계정 하나에 산 구독을 여러 계정이 나눠 쓰는 것 방지)."""
    existing = await db.execute(
        select(Subscription.user_id).where(
            Subscription.store_original_transaction_id == original_tx,
        ).order_by(Subscription.created_at.desc()).limit(1)
    )
    owner_id = existing.scalar_one_or_none()
    if owner_id is not None and owner_id != current_user.id:
        raise HTTPException(403, detail="해당 구독의 소유자가 아닙니다. 고객지원에 문의해주세요.")


@router.post("/restore")
async def restore_purchase(
    body: RestoreBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """기기 변경·재설치 시 구매 복원.

    스토어에 지금 상태를 다시 물어보고 그대로 반영한다.
    예전 동작의 문제 세 가지를 고쳤다:
    1) 스토어 상태와 상관없이 무조건 'active' 로 바꿨다 (해지 예약·체험 중인 구독도 active 로 둔갑).
    2) 만료일을 갱신하지 않았다.
    3) 우리 DB 에 기록이 없으면(앱이 결제 직후 서버 검증을 못 했을 때) 404 로 끝났다 → 돈 낸 사람이 복원 불가.
    지금은 activate_store_subscription 으로 처리해서, 기록이 있으면 갱신하고 없으면 새로 만든다(결제 기록은 멱등).
    """
    if body.platform == "android" and body.purchase_token:
        from backend.app.services.google_play_billing import verify_subscription
        result = await verify_subscription(PACKAGE_NAME, body.purchase_token)
        if not result.get("valid"):
            raise HTTPException(400, detail="유효하지 않거나 이미 끝난 구독입니다.")
        product_id = result.get("product_id", "")
        if not google_product_to_plan(product_id):
            raise HTTPException(422, detail="알 수 없는 상품 ID입니다.")

        original_tx = body.purchase_token[:256]
        await _ensure_not_someone_elses(original_tx, current_user, db)

        sub = await activate_store_subscription(
            user_id=current_user.id,
            platform="android",
            product_id=product_id,
            transaction_id=(result.get("order_id") or body.purchase_token)[:200],
            original_transaction_id=original_tx,
            expires_at=_parse_iso(result.get("expiry_time")),
            auto_renewing=result.get("auto_renewing", False),
            raw_response=result.get("raw", {}),
            db=db,
            is_trial=bool(result.get("in_free_trial")),
            canceled=bool(result.get("canceled")),
        )

    elif body.platform == "ios" and body.transaction_id:
        from backend.app.services.apple_storekit import verify_transaction
        result = await verify_transaction(body.transaction_id)
        if not result.get("valid"):
            raise HTTPException(400, detail="유효하지 않은 거래입니다.")
        product_id = result.get("product_id", "")
        if not apple_product_to_plan(product_id):
            raise HTTPException(422, detail="알 수 없는 상품 ID입니다.")
        expires_at = _parse_iso(result.get("expires_date"))
        if expires_at and expires_at <= datetime.now(timezone.utc):
            raise HTTPException(400, detail="이미 끝난 구독입니다.")

        original_tx = result.get("original_transaction_id", body.transaction_id)
        await _ensure_not_someone_elses(original_tx, current_user, db)

        auto_renewing = result.get("auto_renew_status", 0) == 1
        sub = await activate_store_subscription(
            user_id=current_user.id,
            platform="ios",
            product_id=product_id,
            transaction_id=result.get("transaction_id", body.transaction_id),
            original_transaction_id=original_tx,
            expires_at=expires_at,
            auto_renewing=auto_renewing,
            raw_response=result.get("raw", {}),
            db=db,
        )
    else:
        raise HTTPException(422, detail="platform과 token/transaction_id가 필요합니다.")

    current_user.admin_plan_override = False
    await db.flush()
    slog.info("store_subscription_restored", platform=body.platform,
              user_id=str(current_user.id), plan=sub.plan, status=sub.status)
    return {
        "status": "ok",
        "plan": sub.plan,
        "subscription_status": sub.status,
        "expires_at": sub.expires_at.isoformat() if sub.expires_at else None,
    }


# ── Google RTDN 웹훅 ─────────────────────────────────────────────────────────

@router.post("/google/rtdn")
async def google_rtdn_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Google Play Real-Time Developer Notifications (Pub/Sub push)."""
    # Pub/Sub push 인증: URL에 포함된 토큰 검증
    webhook_token = settings.google_rtdn_webhook_token
    if not webhook_token:
        logger.error("Google RTDN: GOOGLE_RTDN_WEBHOOK_TOKEN 미설정 — 웹훅 거부")
        raise HTTPException(403, detail="Webhook token not configured")
    request_token = request.query_params.get("token", "")
    if not request_token or not hmac.compare_digest(request_token.encode(), webhook_token.encode()):
        logger.warning("Google RTDN: 인증 실패 (잘못된 토큰)")
        raise HTTPException(403, detail="Forbidden")

    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(400, detail="잘못된 요청 형식입니다.")

    # Pub/Sub 메시지 디코딩
    message = payload.get("message", {})
    data_b64 = message.get("data", "")
    if not data_b64:
        return {"status": "no_data"}

    try:
        data = json.loads(base64.b64decode(data_b64))
    except Exception:
        raise HTTPException(400, detail="메시지 디코딩 실패")

    # 환불·지불 거절(구독·평생권 모두): 결제 기록에 '환불' 줄을 남기고, 마지막 결제였으면 혜택을 끝낸다.
    # 예전엔 not_subscription 으로 버려서 환불된 결제가 관리자 화면에 '성공'으로 남았다(2026-12-03 주문, 12-05 환불).
    voided = data.get("voidedPurchaseNotification")
    if voided:
        from backend.app.services.google_refunds import describe_voided, record_google_refund
        from backend.app.services.subscription_service import _parse_store_timestamp

        res = await record_google_refund(
            db,
            order_id=voided.get("orderId"),
            purchase_token=voided.get("purchaseToken"),
            voided_at=_parse_store_timestamp(data.get("eventTimeMillis")),
            detail=describe_voided({**voided, "via": "rtdn"}),
        )
        return {"status": "voided", "result": res.get("status")}

    notification = data.get("subscriptionNotification", {})
    if not notification:
        return {"status": "not_subscription"}

    notification_type = notification.get("notificationType", 0)
    purchase_token = notification.get("purchaseToken", "")
    subscription_id = notification.get("subscriptionId", "")

    if not purchase_token:
        return {"status": "no_token"}

    # Google API로 최신 상태 조회
    from backend.app.services.google_play_billing import verify_subscription

    result = await verify_subscription(PACKAGE_NAME, purchase_token)

    # notificationType → 이벤트 타입 매핑
    GOOGLE_NOTIFICATION_MAP = {
        1: "RECOVERED",
        2: "RENEWED",
        3: "CANCELED",
        4: "PURCHASED",
        5: "ON_HOLD",
        6: "IN_GRACE_PERIOD",
        7: "RESTARTED",
        12: "REVOKED",
        13: "EXPIRED",
    }
    event_type = GOOGLE_NOTIFICATION_MAP.get(notification_type, f"UNKNOWN_{notification_type}")

    # 만료 시간
    expiry_time = result.get("expiry_time", "")
    expires_at = None
    if expiry_time:
        try:
            expires_at = datetime.fromisoformat(expiry_time.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            pass

    # 거래번호(transaction_id)는 구글 orderId를 쓴다.
    # purchase_token은 구독 내내 고정이라 갱신마다 같은 값이 들어가서
    # payment_history (platform, pg_transaction_id, status) 유니크 인덱스에 충돌했음.
    # orderId는 갱신마다 새로 발급돼서 충돌이 안 난다. 없으면 토큰으로 폴백.
    # 단, 구독 조회 키인 original_transaction_id는 토큰 그대로 둬야 매칭이 된다.
    order_id = result.get("order_id") or purchase_token

    await handle_store_event(
        platform="android",
        event_type=event_type,
        original_transaction_id=purchase_token[:256],
        transaction_id=order_id[:200],
        product_id=result.get("product_id"),
        expires_at=expires_at,
        auto_renewing=result.get("auto_renewing", False),
        raw_payload=data,
        db=db,
    )

    return {"status": "ok"}


# ── Apple Server Notifications V2 ────────────────────────────────────────────

def _apple_event_type(notification_type: str, subtype: str) -> str:
    """애플 알림(종류+세부종류)을 handle_store_event 가 아는 이름으로 바꾼다.

    - DID_CHANGE_RENEWAL_STATUS: 자동 갱신 끔/켬. 예전엔 무시해서 애플 해지가 기록되지 않았다.
    - DID_FAIL_TO_RENEW + GRACE_PERIOD: 결제 실패지만 유예 기간이라 아직 쓸 수 있다.
      예전엔 바로 만료시켜서 유예 중인 손님의 Pro 를 끊었다. 세부종류 없으면 결제 재시도(보류) 상태.
    - GRACE_PERIOD_EXPIRED: 유예가 끝남 → 만료.
    """
    if notification_type == "DID_CHANGE_RENEWAL_STATUS":
        return "RESTARTED" if subtype == "AUTO_RENEW_ENABLED" else "CANCELED"
    if notification_type == "DID_FAIL_TO_RENEW":
        return "IN_GRACE_PERIOD" if subtype == "GRACE_PERIOD" else "ON_HOLD"
    if notification_type == "GRACE_PERIOD_EXPIRED":
        return "EXPIRED"
    return notification_type


@router.post("/apple/notifications")
async def apple_notifications_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Apple App Store Server Notifications V2."""
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(400, detail="잘못된 요청 형식입니다.")

    signed_payload = payload.get("signedPayload", "")
    if not signed_payload:
        return {"status": "no_payload"}

    from backend.app.services.apple_storekit import decode_apple_notification

    decoded = decode_apple_notification(signed_payload)
    if not decoded:
        raise HTTPException(400, detail="Notification 디코딩 실패")

    notification_type = decoded.get("notificationType", "")
    subtype = decoded.get("subtype", "")
    data = decoded.get("data", {})
    tx_info = data.get("transactionInfo", {})

    if not tx_info:
        return {"status": "no_transaction_info"}

    original_transaction_id = tx_info.get("originalTransactionId", "")
    transaction_id = tx_info.get("transactionId", "")
    product_id = tx_info.get("productId", "")
    expires_date = tx_info.get("expiresDate")

    expires_at = None
    if expires_date:
        try:
            if isinstance(expires_date, (int, float)):
                expires_at = datetime.fromtimestamp(expires_date / 1000, tz=timezone.utc)
            else:
                expires_at = datetime.fromisoformat(str(expires_date).replace("Z", "+00:00"))
        except (ValueError, TypeError):
            pass

    renewal_info = data.get("renewalInfo", {})
    auto_renewing = renewal_info.get("autoRenewStatus", 0) == 1

    event_type = _apple_event_type(notification_type, subtype)

    await handle_store_event(
        platform="ios",
        event_type=event_type,
        original_transaction_id=original_transaction_id,
        transaction_id=transaction_id,
        product_id=product_id,
        expires_at=expires_at,
        auto_renewing=auto_renewing,
        raw_payload=decoded,
        db=db,
    )

    return {"status": "ok"}
