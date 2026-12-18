"""구글 플레이 환불(취소된 구매)을 결제 기록에 남긴다.

예전엔 구글에서 환불돼도 결제 기록(payment_history)에 '환불' 줄이 생기지 않았다. 그래서 관리자 결제 내역과
매출 요약에 환불된 결제가 '성공'으로 남았다(2026-12-03 Pro+ €9.99, 12-05 환불).
RTDN 의 SUBSCRIPTION_REVOKED 는 혜택만 끊고(handle_store_event), 환불 자체는 기록하지 않았다.

환불 소식이 오는 길은 둘이다. 둘 다 여기 record_google_refund 로 모인다.
1. RTDN voidedPurchaseNotification (구글이 환불·지불 거절 때 바로 보냄): store_subscriptions.google_rtdn_webhook
2. Voided Purchases API 목록 (최근 30일): sync_google_refunds. 알림을 놓쳐도 하루 한 번 맞춘다(worker),
   관리자 POST /admin/billing/sync-google-refunds 로 바로 돌릴 수도 있다.

같은 환불이 두 길로 와도 한 줄만 남는다(platform + 주문번호 + 'refunded' 유니크 인덱스).
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.subscription import PaymentHistory, Subscription
from backend.app.services.subscription_service import (
    _downgrade_if_no_other_paid,
    _parse_store_timestamp,
    _record_payment_idempotent,
)

logger = logging.getLogger(__name__)

PACKAGE_NAME = "com.wewantpeace.app"

# Voided Purchases API 의 숫자 값 → 읽을 수 있는 이름
# https://developers.google.com/android-publisher/api-ref/rest/v3/purchases.voidedpurchases
VOIDED_SOURCE = {0: "user", 1: "developer", 2: "google"}
VOIDED_REASON = {
    0: "other",
    1: "remorse",  # 단순 변심
    2: "not_received",
    3: "defective",
    4: "accidental_purchase",
    5: "fraud",
    6: "friendly_fraud",
    7: "chargeback",
    8: "unacknowledged_purchase",  # 3일 안에 구매 확인을 안 해서 자동 환불
}


def _aware(dt: datetime | None) -> datetime | None:
    """시간대 없는 시각은 UTC 로 본다 (DB·드라이버에 따라 시간대 없이 읽히는 경우가 있다)."""
    if dt is not None and dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def describe_voided(item: dict) -> dict:
    """API·알림 값을 사람이 읽을 이름으로 바꿔 함께 남긴다 (원래 값도 그대로 둔다)."""
    out = dict(item)
    src = item.get("voidedSource")
    rsn = item.get("voidedReason")
    if src is not None:
        out["voidedSourceName"] = VOIDED_SOURCE.get(int(src), f"unknown_{src}")
    if rsn is not None:
        out["voidedReasonName"] = VOIDED_REASON.get(int(rsn), f"unknown_{rsn}")
    return out


async def record_google_refund(
    db: AsyncSession,
    *,
    order_id: str | None,
    purchase_token: str | None,
    voided_at: datetime | None,
    detail: dict,
) -> dict:
    """구글 주문 하나가 환불(취소)됐다는 소식을 결제 기록과 구독에 반영한다. 여러 번 불러도 결과가 같다.

    - 결제 기록: 같은 주문번호의 '성공' 줄을 찾아 같은 금액의 '환불' 줄을 하나 더한다. 성공 줄을 지우지 않는다
      (언제 얼마를 받았다가 돌려줬는지 둘 다 남긴다). 성공 줄이 없으면 금액을 모르니 아무것도 만들지 않는다.
    - 구독: 환불된 주문이 그 구독의 마지막 결제면 혜택을 끝낸다(expired, 만료일 = 환불 시각, 다른 유효 구독이
      없으면 free). 예전 갱신분 하나만 환불된 경우엔 지금 기간은 그대로 둔다.
    """
    order_id = (order_id or "").strip() or None
    if not order_id:
        return {"status": "no_order_id"}
    voided_at = _aware(voided_at) or datetime.now(timezone.utc)

    paid = (await db.execute(
        select(PaymentHistory).where(
            PaymentHistory.platform == "android",
            PaymentHistory.pg_transaction_id == order_id,
            PaymentHistory.status == "success",
        ).order_by(PaymentHistory.created_at.desc()).limit(1)
    )).scalar_one_or_none()
    if paid is None:
        # 메시지에 'token=' 을 쓰면 로그 비밀값 가리기 필터(core/log_redaction)가 '%s' 까지 지워 로그가 깨진다
        logger.warning("google_refund: 결제 기록 없음 order=%s 구매토큰 앞자리 %s", order_id, (purchase_token or "")[:12])
        return {"status": "payment_not_found", "order_id": order_id}

    # 환불 줄의 pg_response 에 원래 결제 응답(청구 통화·금액)과 환불 정보를 같이 둔다.
    # 관리자 결제 내역의 '실제 청구액' 칸이 환불 줄에도 똑같이 보이게.
    pg_response = dict(paid.pg_response or {})
    pg_response["voided"] = detail

    recorded = await _record_payment_idempotent(
        db,
        user_id=paid.user_id,
        subscription_id=paid.subscription_id,
        amount=paid.amount,
        currency=paid.currency,
        status="refunded",
        platform="android",
        pg_transaction_id=order_id,
        pg_response=pg_response,
        paid_at=voided_at,
    )
    if not recorded:
        # 이미 기록된 환불(다른 길로 먼저 왔거나 손으로 넣은 줄). 환불 정보가 비어 있으면 채워 둔다.
        existing = (await db.execute(
            select(PaymentHistory).where(
                PaymentHistory.platform == "android",
                PaymentHistory.pg_transaction_id == order_id,
                PaymentHistory.status == "refunded",
            ).limit(1)
        )).scalar_one_or_none()
        if existing is not None:
            old = dict(existing.pg_response or {})
            merged = {**(old.get("voided") or {}), **detail}
            if merged != old.get("voided"):
                old["voided"] = merged
                existing.pg_response = old

    # 구독 혜택: 이 주문이 구독의 마지막 결제였으면 끝낸다
    sub = None
    if paid.subscription_id:
        sub = (await db.execute(select(Subscription).where(Subscription.id == paid.subscription_id))).scalar_one_or_none()
    if sub is None and purchase_token:
        sub = (await db.execute(
            select(Subscription).where(Subscription.store_original_transaction_id == purchase_token[:256])
            .order_by(Subscription.created_at.desc()).limit(1)
        )).scalar_one_or_none()

    ended = False
    if sub is not None:
        latest = (await db.execute(
            select(PaymentHistory.pg_transaction_id).where(
                PaymentHistory.subscription_id == sub.id,
                PaymentHistory.status == "success",
            ).order_by(PaymentHistory.created_at.desc()).limit(1)
        )).scalar_one_or_none()
        if latest == order_id or sub.store_transaction_id == order_id:
            now = datetime.now(timezone.utc)
            if sub.status != "expired":
                sub.status = "expired"
                sub.cancelled_at = sub.cancelled_at or now
            sub.auto_renewing = False
            if sub.expires_at is None or _aware(sub.expires_at) > voided_at:
                sub.expires_at = voided_at
            sub.next_billing_at = None
            sub.updated_at = now
            await _downgrade_if_no_other_paid(sub, db)
            ended = True

    await db.flush()
    logger.info(
        "google_refund: order=%s recorded=%s ended_subscription=%s source=%s reason=%s voided_at=%s",
        order_id, recorded, ended,
        detail.get("voidedSourceName", detail.get("voidedSource")),
        detail.get("voidedReasonName", detail.get("voidedReason")),
        voided_at.isoformat(),
    )
    return {
        "status": "recorded" if recorded else "already_recorded",
        "order_id": order_id,
        "ended_subscription": ended,
    }


async def list_voided_purchases(days: int = 30) -> list[dict]:
    """Voided Purchases API 로 최근 환불·취소된 구매를 가져온다 (구독 포함, 최대 30일).

    서비스 계정에 Play Console '재무 데이터 보기' 권한이 있어야 한다. 없으면 403 이 난다.
    """
    import asyncio

    from backend.app.services.google_play_billing import _get_android_publisher_service

    start_ms = int((datetime.now(timezone.utc) - timedelta(days=min(days, 30))).timestamp() * 1000)

    def _list() -> list[dict]:
        service = _get_android_publisher_service()
        items: list[dict] = []
        token = None
        while True:
            kwargs = {"packageName": PACKAGE_NAME, "startTime": start_ms, "type": 1, "maxResults": 1000}
            if token:
                kwargs["token"] = token
            res = service.purchases().voidedpurchases().list(**kwargs).execute()
            items.extend(res.get("voidedPurchases") or [])
            token = (res.get("tokenPagination") or {}).get("nextPageToken")
            if not token:
                return items

    return await asyncio.to_thread(_list)


async def sync_google_refunds(db: AsyncSession, days: int = 30) -> dict:
    """최근 환불 목록을 받아 결제 기록과 맞춘다. 결과(주문별 누가·왜 환불했는지)를 돌려준다."""
    items = await list_voided_purchases(days)
    results = []
    for item in items:
        detail = describe_voided({**item, "via": "voided_purchases_api"})
        res = await record_google_refund(
            db,
            order_id=item.get("orderId"),
            purchase_token=item.get("purchaseToken"),
            voided_at=_parse_store_timestamp(item.get("voidedTimeMillis")),
            detail=detail,
        )
        results.append({
            "order_id": item.get("orderId"),
            "purchased_at": (_parse_store_timestamp(item.get("purchaseTimeMillis")) or datetime.min).isoformat()
            if item.get("purchaseTimeMillis") else None,
            "voided_at": (_parse_store_timestamp(item.get("voidedTimeMillis")) or datetime.min).isoformat()
            if item.get("voidedTimeMillis") else None,
            "source": detail.get("voidedSourceName"),
            "reason": detail.get("voidedReasonName"),
            "result": res.get("status"),
            "ended_subscription": res.get("ended_subscription", False),
        })
    recorded = sum(1 for r in results if r["result"] == "recorded")
    logger.info("sync_google_refunds: 목록 %d건, 새로 기록 %d건", len(items), recorded)
    return {"checked": len(items), "recorded": recorded, "items": results}
