"""플랫폼 통합 구독 관리 서비스 레이어."""
from __future__ import annotations
import logging
from datetime import datetime, timezone, timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.subscription import Subscription, PaymentHistory
from backend.app.models.user import User
from backend.app.core.store_products import (
    google_product_to_plan, apple_product_to_plan, PLAN_AMOUNTS, plan_to_base,
)
from backend.app.services.area_activation import sync_area_activation

logger = logging.getLogger(__name__)


def _parse_store_timestamp(value) -> datetime | None:
    """스토어 웹훅의 시각 값을 timezone-aware datetime으로 파싱한다.

    구글/애플은 시각을 밀리초 epoch 정수(또는 그 문자열)나 ISO8601 문자열로 준다.
    파싱 실패하거나 값이 없으면 None을 돌려서 호출부가 now() 기본값으로 폴백하게 한다.
    """
    if value is None:
        return None
    # 밀리초 epoch (int 또는 숫자 문자열)
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(value / 1000, tz=timezone.utc)
        except (ValueError, OSError, OverflowError):
            return None
    if isinstance(value, str):
        s = value.strip()
        if not s:
            return None
        if s.isdigit():
            try:
                return datetime.fromtimestamp(int(s) / 1000, tz=timezone.utc)
            except (ValueError, OSError, OverflowError):
                return None
        try:
            dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        except ValueError:
            return None
    return None


def _store_event_paid_at(platform: str, raw_payload: dict, event_type: str) -> datetime | None:
    """스토어 웹훅 페이로드에서 실제 결제(이벤트 발생) 시각을 뽑는다.

    PaymentHistory.created_at에 '처리 시각'(DB now) 대신 실제 결제시각을 넣어서,
    웹훅이 늦게 도착해도 매출 집계 날짜가 안 밀리게 한다. 못 뽑으면 None → now() 폴백.

    애플(V2): data.transactionInfo.purchaseDate(ms)가 그 거래의 결제시각.
              환불이면 revocationDate(ms)를 우선 사용.
    구글(RTDN): pubsub 메시지의 eventTimeMillis(ms)가 알림(=갱신/결제) 발생 시각.
    """
    if not isinstance(raw_payload, dict):
        return None
    if platform == "ios":
        tx_info = (raw_payload.get("data") or {}).get("transactionInfo") or {}
        if event_type == "REFUND":
            return _parse_store_timestamp(
                tx_info.get("revocationDate") or tx_info.get("purchaseDate")
            )
        return _parse_store_timestamp(tx_info.get("purchaseDate"))
    if platform == "android":
        return _parse_store_timestamp(raw_payload.get("eventTimeMillis"))
    return None


def _normalize_tx_id(pg_transaction_id: str | None) -> str | None:
    """tx id를 정규화한다 — 빈 문자열·공백만 있는 값은 전부 None 하나로 모은다.

    멱등 키로 못 쓰는 값('', '   ', None)을 None 한 가지로 통일하는 이유:
    payment_history엔 (platform, pg_transaction_id, status) 부분 유니크 인덱스가
    'WHERE pg_transaction_id IS NOT NULL'로 걸려 있다. 그런데 빈 문자열 ''은 NULL이
    아니라서 인덱스가 '진짜 키'로 잡는다. 그러면 tx id 없이 들어오는 서로 다른 갱신
    결제들이 전부 같은 '' 키로 충돌해서, 멱등 사전체크는 스킵되는데(아래 not 가드) DB
    인덱스는 막아버리는 엇갈린 상태가 된다. 정규화로 ''→None을 만들어서 '키 없는 결제'는
    인덱스에서도 일관되게 빠지게(IS NULL) 하고, 멱등 체크도 똑같이 스킵되게 맞춘다.
    """
    if pg_transaction_id is None:
        return None
    stripped = pg_transaction_id.strip()
    return stripped or None


async def _payment_already_recorded(
    db: AsyncSession, platform: str, pg_transaction_id: str | None, status: str
) -> bool:
    """이 거래(platform + pg_transaction_id + status)가 이미 적재됐는지 확인.

    스토어 웹훅은 재전송이 흔하고(구글/애플 둘 다 ack 못 받으면 같은 갱신 알림을 또 보냄),
    sync 백필이랑도 겹친다. payment_history엔 (platform, pg_transaction_id, status)
    부분 유니크 인덱스가 걸려 있어서, 같은 거래를 두 번 넣으려 하면 IntegrityError가 나고
    웹훅 처리 트랜잭션이 통째로 롤백돼서 500이 떨어진다. 그걸 사전에 막는 1차 방어선.
    """
    pg_transaction_id = _normalize_tx_id(pg_transaction_id)
    if not pg_transaction_id:
        return False
    result = await db.execute(
        select(PaymentHistory.id).where(
            PaymentHistory.platform == platform,
            PaymentHistory.pg_transaction_id == pg_transaction_id,
            PaymentHistory.status == status,
        ).limit(1)
    )
    return result.scalar_one_or_none() is not None


async def _record_payment_idempotent(
    db: AsyncSession,
    *,
    user_id,
    subscription_id,
    amount,
    status: str,
    platform: str,
    pg_transaction_id: str | None,
    pg_response: dict,
    paid_at: datetime | None = None,
    currency: str | None = None,
) -> bool:
    """PaymentHistory를 멱등하게 적재. 이미 있으면(또는 경합으로 막히면) 조용히 건너뜀.

    Dodo(dodopayments.py)랑 같은 2단 방어:
    1) 사전 중복체크 — 같은 거래가 이미 들어가 있으면 insert 자체를 안 한다.
    2) savepoint(begin_nested)로 감싼 insert — 사전 체크를 둘 다 통과한 동시 웹훅 경합으로
       유니크 인덱스가 걸려도 IntegrityError만 savepoint 안에서 롤백되고, 바깥 트랜잭션은
       살아남는다. 갱신 알림이 500 안 내고 멱등하게 넘어가게 하는 최종 방어선.

    paid_at는 실제 결제(이벤트) 시각. 주면 PaymentHistory.created_at에 그대로 박아서
    매출 집계가 '처리 시각'이 아닌 '실제 결제시각' 기준이 되게 한다. None이면 모델 기본값
    (now())이 적용된다.

    적재했으면 True, 중복이라 건너뛰었으면 False.
    """
    # 빈/공백 tx id는 None으로 정규화 — 멱등 사전체크와 DB 부분 유니크 인덱스가
    # '키 없는 결제'를 똑같이(IS NULL) 취급하게 맞춰서, tx id 빠진 갱신 결제가
    # 인덱스에 '' 키로 충돌하거나 매출이 부풀려지는 엇갈린 상태를 막는다.
    pg_transaction_id = _normalize_tx_id(pg_transaction_id)
    if await _payment_already_recorded(db, platform, pg_transaction_id, status):
        logger.info(
            "Webhook: 이미 기록된 결제 건너뜀 platform=%s tx=%s status=%s",
            platform, pg_transaction_id, status,
        )
        return False

    history = PaymentHistory(
        user_id=user_id,
        subscription_id=subscription_id,
        amount=amount,
        status=status,
        platform=platform,
        pg_transaction_id=pg_transaction_id,
        pg_response=pg_response,
    )
    # 통화: 안 주면 모델 기본값(USD). 환불 줄은 원래 결제 줄의 통화를 그대로 넘긴다.
    if currency:
        history.currency = currency
    # paid_at 없으면 모델 default(now())가 적용되도록 명시 설정을 건너뛴다.
    if paid_at is not None:
        history.created_at = paid_at
    try:
        async with db.begin_nested():
            db.add(history)
    except IntegrityError:
        logger.info(
            "Webhook: 동시 적재 경합 감지, 건너뜀 platform=%s tx=%s status=%s",
            platform, pg_transaction_id, status,
        )
        return False
    return True


def _billing_interval_of(plan_key: str) -> str:
    """상품 plan 키(pro_annual 등) → 결제 주기. 키 이름 끝으로 판단한다."""
    if plan_key.endswith("_lifetime"):
        return "lifetime"
    if plan_key.endswith("_annual"):
        return "annual"
    return "monthly"


async def _downgrade_if_no_other_paid(sub: Subscription, db: AsyncSession) -> None:
    """이 구독이 끝났을 때, 같은 회원에게 다른 유효 구독이 없으면 free 로 내린다."""
    other_active = await db.execute(
        select(Subscription).where(
            Subscription.user_id == sub.user_id,
            Subscription.id != sub.id,
            Subscription.status.in_(["active", "trial"]),
        ).limit(1)
    )
    if other_active.scalar_one_or_none():
        return
    user_result = await db.execute(select(User).where(User.id == sub.user_id))
    user = user_result.scalar_one_or_none()
    if user:
        user.plan = "free"
        await sync_area_activation(sub.user_id, "free", db)


async def _cancel_existing_active(user_id, db: AsyncSession) -> None:
    """기존 활성 구독 취소."""
    existing = await db.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.status == "active",
        )
    )
    for old_sub in existing.scalars().all():
        old_sub.status = "cancelled"
        old_sub.cancelled_at = datetime.now(timezone.utc)


async def activate_store_subscription(
    user_id,
    platform: str,
    product_id: str,
    transaction_id: str,
    original_transaction_id: str | None,
    expires_at: datetime | None,
    auto_renewing: bool,
    raw_response: dict,
    db: AsyncSession,
    is_trial: bool = False,
    canceled: bool = False,
) -> Subscription:
    """스토어 IAP 구독 활성화 (Google/Apple 공통).

    is_trial: 스토어 무료 체험 기간 — 돈이 안 나갔으니 결제로 적지 않는다(예전엔 체험 시작을 $6.99 결제로 적었다).
    canceled: 이미 자동 갱신을 끈 구독(복원 등) — 만료일까지는 쓸 수 있는 cancelled 로 둔다.
    """
    # 상품 → 플랜 매핑
    if platform == "android":
        plan_key = google_product_to_plan(product_id)
    elif platform == "ios":
        plan_key = apple_product_to_plan(product_id)
    else:
        raise ValueError(f"Unknown platform: {platform}")

    if not plan_key:
        raise ValueError(f"Unknown product_id: {product_id}")
    # 금액은 상품 키(pro_annual 등)로 찾고, DB 에는 기본 플랜(pro/pro_plus)만 적는다.
    # subscriptions.plan 과 users.plan 은 'pro'/'pro_plus' 만 받는 제약이 있어서,
    # 예전처럼 'pro_annual' 을 그대로 넣으면 연간·평생 앱 결제가 DB 오류(500)로 실패했다.
    plan = plan_to_base(plan_key)
    billing_interval = _billing_interval_of(plan_key)

    # 금액 매핑 누락 가드: GOOGLE_PRODUCTS/APPLE_PRODUCTS엔 plan이 있는데
    # PLAN_AMOUNTS엔 빠져 있으면(미래 상품 추가·금액 누락) .get(plan, 0)이
    # 0원 success를 박아서 매출이 조용히 누락된다. None이면 막고 큰 소리로 터뜨린다.
    amount = PLAN_AMOUNTS.get(plan_key)
    if amount is None:
        raise ValueError(
            f"PLAN_AMOUNTS에 금액 매핑 없음: plan={plan_key!r} "
            f"(platform={platform}, product_id={product_id}) — store_products.PLAN_AMOUNTS에 추가 필요"
        )
    now = datetime.now(timezone.utc)

    # 동일 original_transaction_id로 기존 구독 조회 (갱신인 경우)
    lookup_key = original_transaction_id or transaction_id
    existing_result = await db.execute(
        select(Subscription).where(
            Subscription.store_original_transaction_id == lookup_key,
        ).order_by(Subscription.created_at.desc()).limit(1)
    )
    existing_sub = existing_result.scalar_one_or_none()
    status = "cancelled" if canceled else ("trial" if is_trial else "active")

    if existing_sub:
        # 기존 구독 갱신 (플랜 변경 포함)
        existing_sub.status = status
        existing_sub.plan = plan
        existing_sub.store_product_id = product_id
        existing_sub.store_transaction_id = transaction_id
        existing_sub.expires_at = expires_at
        existing_sub.auto_renewing = auto_renewing
        existing_sub.updated_at = now
        existing_sub.next_billing_at = expires_at
        existing_sub.amount = amount
        existing_sub.billing_interval = billing_interval
        if not canceled:
            existing_sub.cancelled_at = None
        sub = existing_sub
    else:
        # 기존 활성 구독 취소
        await _cancel_existing_active(user_id, db)

        # 새 구독 생성
        sub = Subscription(
            user_id=user_id,
            plan=plan,
            status=status,
            platform=platform,
            store_product_id=product_id,
            store_transaction_id=transaction_id,
            store_original_transaction_id=lookup_key,
            auto_renewing=auto_renewing,
            amount=amount,
            billing_interval=billing_interval,
            started_at=now,
            expires_at=expires_at,
            next_billing_at=expires_at,
            trial_start=now if is_trial else None,
            trial_end=expires_at if is_trial else None,
        )
        db.add(sub)
        # 결제 기록 전에 flush해서 sub.id를 채운다.
        # id는 파이썬 default(uuid4)라 flush 전엔 None이라서, 안 하면 결제 행의
        # subscription_id가 NULL로 들어가 구독이랑 안 엮인다(환불 회수·매출 추적에 필요).
        await db.flush()

    # 결제 기록 (verify 재시도/웹훅 경합에도 멱등 — 같은 거래 중복이면 조용히 건너뜀)
    # 무료 체험은 돈이 안 나갔다 — 체험이 끝나 첫 결제가 되면 RENEWED 알림에서 적힌다
    if not is_trial:
        await _record_payment_idempotent(
            db,
            user_id=user_id,
            subscription_id=sub.id,
            amount=amount,
            status="success",
            platform=platform,
            pg_transaction_id=transaction_id,
            pg_response=raw_response,
        )

    # User.plan 업데이트
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    if user:
        user.plan = plan
        await sync_area_activation(user_id, plan, db)

    # 퍼널 계측: 유료전환 (최초 1회) — 무료 체험 시작은 유료전환이 아니다
    if not is_trial:
        from backend.app.services.funnel import log_funnel_event, EV_PAID
        await log_funnel_event(db, EV_PAID, user_id, props={"plan": plan, "platform": platform}, once=True)

    await db.flush()
    return sub


async def handle_store_event(
    platform: str,
    event_type: str,
    original_transaction_id: str,
    transaction_id: str | None,
    product_id: str | None,
    expires_at: datetime | None,
    auto_renewing: bool,
    raw_payload: dict,
    db: AsyncSession,
) -> dict:
    """스토어 웹훅 이벤트 처리 (갱신, 취소, 만료 등)."""
    result = await db.execute(
        select(Subscription).where(
            Subscription.store_original_transaction_id == original_transaction_id,
        ).order_by(Subscription.created_at.desc()).limit(1)
    )
    sub = result.scalar_one_or_none()
    if not sub:
        logger.warning("Webhook: 구독 없음 original_tx=%s", original_transaction_id)
        return {"status": "subscription_not_found"}

    now = datetime.now(timezone.utc)
    # 실제 결제(이벤트) 시각 — 결제 기록 created_at에 쓴다. 못 뽑으면 None → now() 폴백.
    paid_at = _store_event_paid_at(platform, raw_payload, event_type)

    # 이벤트 타입별 처리
    if event_type == "RESTARTED":
        # 해지 예약(자동 갱신 끔)을 다시 켰다 — 새 결제는 없다. 구글 RESTARTED, 애플 AUTO_RENEW_ENABLED.
        sub.status = "active"
        sub.auto_renewing = True
        sub.cancelled_at = None
        if expires_at:
            sub.expires_at = expires_at
            sub.next_billing_at = expires_at
        sub.updated_at = now
        user_result = await db.execute(select(User).where(User.id == sub.user_id))
        user = user_result.scalar_one_or_none()
        if user:
            user.plan = sub.plan
            await sync_area_activation(sub.user_id, sub.plan, db)

    elif event_type in ("RENEWED", "DID_RENEW", "SUBSCRIBED", "SUBSCRIPTION_STATE_ACTIVE",
                        "RECOVERED", "PURCHASED"):
        # RECOVERED: 결제 보류(ON_HOLD)였다가 결제가 다시 됐다. PURCHASED: 새 구매(앱 검증과 겹치면 멱등).
        sub.status = "active"
        if expires_at:
            sub.expires_at = expires_at
            sub.next_billing_at = expires_at
        if transaction_id:
            sub.store_transaction_id = transaction_id
        sub.auto_renewing = auto_renewing
        sub.cancelled_at = None
        sub.updated_at = now

        # 결제 기록 (재전송/경합에도 멱등 — 중복이면 조용히 건너뜀)
        await _record_payment_idempotent(
            db,
            user_id=sub.user_id,
            subscription_id=sub.id,
            amount=sub.amount,
            status="success",
            platform=platform,
            pg_transaction_id=transaction_id or original_transaction_id,
            pg_response=raw_payload,
            paid_at=paid_at,
        )

        # User.plan 갱신
        user_result = await db.execute(select(User).where(User.id == sub.user_id))
        user = user_result.scalar_one_or_none()
        if user:
            user.plan = sub.plan
            await sync_area_activation(sub.user_id, sub.plan, db)

        # 퍼널 계측: 유료전환 (최초 1회 — 갱신은 중복 적재 안 됨)
        from backend.app.services.funnel import log_funnel_event, EV_PAID
        await log_funnel_event(db, EV_PAID, sub.user_id, props={"plan": sub.plan, "platform": platform}, once=True)

    elif event_type == "CANCELED" and expires_at and expires_at > now:
        # 구글 SUBSCRIPTION_CANCELED = 자동 갱신을 껐다. 이미 낸 기간(expires_at)까지는 그대로 쓴다.
        # 만료일이 지나면 EXPIRED 알림이나 sync_store_subscriptions 가 만료 처리한다.
        sub.status = "cancelled"
        sub.auto_renewing = False
        sub.cancelled_at = now
        sub.updated_at = now
        sub.expires_at = expires_at

    elif event_type in ("CANCELED", "EXPIRED", "DID_FAIL_TO_RENEW", "REVOKE", "REVOKED",
                         "SUBSCRIPTION_STATE_EXPIRED", "SUBSCRIPTION_STATE_REVOKED"):
        # REVOKED: 구글이 구독을 회수(환불 등)했다. 예전엔 이 이름을 몰라서 무시했고, 환불받은 사람도 Pro 를 계속 썼다.
        sub.status = "expired"
        sub.auto_renewing = False
        sub.cancelled_at = now
        sub.updated_at = now

        # User.plan → free (다른 활성 구독이 없으면)
        await _downgrade_if_no_other_paid(sub, db)

    elif event_type in ("IN_GRACE_PERIOD", "SUBSCRIPTION_STATE_IN_GRACE_PERIOD"):
        sub.status = "grace_period"
        sub.auto_renewing = auto_renewing
        sub.updated_at = now

    elif event_type in ("ON_HOLD", "SUBSCRIPTION_STATE_ON_HOLD"):
        # 결제 보류(구글 계정 보류, 애플 결제 재시도): 두 스토어 모두 이 기간엔 혜택을 주지 않는다.
        # 구독 행은 billing_retry 로 남겨 두고(결제가 되면 RECOVERED/DID_RENEW 로 되살아남) 혜택만 내린다.
        sub.status = "billing_retry"
        sub.auto_renewing = False
        sub.updated_at = now
        await _downgrade_if_no_other_paid(sub, db)

    elif event_type == "REFUND":
        sub.status = "expired"
        sub.auto_renewing = False
        sub.updated_at = now
        await _record_payment_idempotent(
            db,
            user_id=sub.user_id,
            subscription_id=sub.id,
            amount=sub.amount,
            status="refunded",
            platform=platform,
            pg_transaction_id=transaction_id or original_transaction_id,
            pg_response=raw_payload,
            paid_at=paid_at,
        )
        # User.plan → free (다른 유효 구독이 있으면 그대로 둔다)
        await _downgrade_if_no_other_paid(sub, db)
    else:
        logger.info("Webhook: 미처리 이벤트 type=%s", event_type)
        return {"status": "ignored", "event_type": event_type}

    await db.flush()
    return {"status": "ok", "event_type": event_type, "subscription_id": str(sub.id)}
