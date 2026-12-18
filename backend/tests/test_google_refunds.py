"""구글 플레이 환불이 결제 기록·구독·매출·관리자 결제 내역에 바로 반영되는지.

배경 (2026-12-18 확인):
2026-12-03 독일 손님이 Pro+ 월간(€9.99)을 결제했고, 12-05 14:17 UTC 에 구글에서 환불됐다. 그런데
- RTDN 의 환불 알림(voidedPurchaseNotification)을 not_subscription 으로 버려서 '환불' 줄이 안 생겼고,
- 관리자 결제 내역과 이번 달 매출에는 그 결제가 '성공'으로 남았고,
- 구독은 cancelled 인 채로 만료일이 2027-01-03 이었다(환불됐는데 기간이 남은 것처럼 보임).
또 만료일이 몇 달 지난 프로모 코드 구독 6개가 'active' 로 남아 있었다(등급만 free 로 내리고 행은 그대로).
"""
import base64
import json
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select

import backend.app.services.google_refunds as gr
from backend.app.models.subscription import PaymentHistory, Subscription
from backend.app.models.user import User
from backend.tests.pricing_helpers import client

pytestmark = pytest.mark.asyncio

ORDER = "GPA.3348-0252-5658-26346"
TOKEN = "tok_refund_test_0001"


async def _paid(db, *, order=ORDER, token=TOKEN, plan="pro_plus", paid_days_ago=2, status="cancelled"):
    """구글 결제 한 건(성공 줄 + 구독). 독일 손님처럼 EUR 로 청구된 응답을 붙인다."""
    user = User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4().hex[:10]}", plan=plan)
    db.add(user)
    await db.flush()
    now = datetime.now(timezone.utc)
    sub = Subscription(user_id=user.id, plan=plan, status=status, platform="android", amount=999,
                       store_product_id="com.wewantpeace.proplus_monthly", store_transaction_id=order,
                       store_original_transaction_id=token, auto_renewing=False,
                       expires_at=now + timedelta(days=28), next_billing_at=now + timedelta(days=28))
    db.add(sub)
    await db.flush()
    pay = PaymentHistory(user_id=user.id, subscription_id=sub.id, amount=999, currency="USD", status="success",
                         platform="android", pg_transaction_id=order,
                         pg_response={"lineItems": [{"autoRenewingPlan": {"recurringPrice": {
                             "currencyCode": "EUR", "units": "9", "nanos": 990000000}}}]},
                         created_at=now - timedelta(days=paid_days_ago))
    db.add(pay)
    await db.flush()
    return user, sub, pay


async def _rows(db, order=ORDER, status=None):
    stmt = select(PaymentHistory).where(PaymentHistory.pg_transaction_id == order)
    if status:
        stmt = stmt.where(PaymentHistory.status == status)
    return (await db.execute(stmt.order_by(PaymentHistory.created_at))).scalars().all()


async def test_refund_adds_refunded_row_and_ends_subscription(db):
    user, sub, pay = await _paid(db)
    voided_at = datetime.now(timezone.utc) - timedelta(minutes=5)
    detail = gr.describe_voided({"voidedSource": 0, "voidedReason": 1, "via": "test"})
    res = await gr.record_google_refund(db, order_id=ORDER, purchase_token=TOKEN, voided_at=voided_at, detail=detail)

    assert res == {"status": "recorded", "order_id": ORDER, "ended_subscription": True}
    success, = await _rows(db, status="success")
    refunded, = await _rows(db, status="refunded")
    assert success.id == pay.id  # 성공 줄은 그대로 둔다
    assert refunded.amount == 999 and refunded.currency == "USD" and refunded.subscription_id == sub.id
    assert gr._aware(refunded.created_at) == voided_at  # 매출에서 빠지는 날 = 환불된 날
    # 관리자 '실제 청구액' 칸이 환불 줄에도 보이게 원래 응답을 같이 둔다
    assert refunded.pg_response["lineItems"][0]["autoRenewingPlan"]["recurringPrice"]["currencyCode"] == "EUR"
    assert refunded.pg_response["voided"]["voidedSourceName"] == "user"
    assert refunded.pg_response["voided"]["voidedReasonName"] == "remorse"
    assert sub.status == "expired" and sub.auto_renewing is False
    assert gr._aware(sub.expires_at) == voided_at and sub.next_billing_at is None
    assert user.plan == "free"


async def test_same_refund_twice_keeps_one_row_and_fills_reason(db):
    _, sub, _ = await _paid(db)
    t = datetime.now(timezone.utc) - timedelta(minutes=5)
    # 알림이 먼저 온다: 알림에는 누가·왜가 없다
    first = await gr.record_google_refund(db, order_id=ORDER, purchase_token=TOKEN, voided_at=t,
                                          detail=gr.describe_voided({"refundType": 1, "via": "rtdn"}))
    # 다음 날 목록 동기화: 같은 환불, 이번엔 누가·왜가 있다
    second = await gr.record_google_refund(db, order_id=ORDER, purchase_token=TOKEN, voided_at=t,
                                           detail=gr.describe_voided({"voidedSource": 2, "voidedReason": 8,
                                                                      "via": "voided_purchases_api"}))
    assert first["status"] == "recorded" and second["status"] == "already_recorded"
    refunded, = await _rows(db, status="refunded")
    v = refunded.pg_response["voided"]
    assert v["refundType"] == 1 and v["voidedSourceName"] == "google"
    assert v["voidedReasonName"] == "unacknowledged_purchase" and v["via"] == "voided_purchases_api"
    assert sub.status == "expired"


async def test_refund_of_older_renewal_keeps_current_period(db):
    """지난달 갱신분 하나만 환불되면 이번 달에 낸 기간은 그대로 쓴다."""
    user, sub, _ = await _paid(db, order="GPA.1111-2222-3333-44444", paid_days_ago=35, status="active")
    sub.store_transaction_id = "GPA.1111-2222-3333-44444..0"
    db.add(PaymentHistory(user_id=user.id, subscription_id=sub.id, amount=999, status="success", platform="android",
                          pg_transaction_id="GPA.1111-2222-3333-44444..0", pg_response={},
                          created_at=datetime.now(timezone.utc) - timedelta(days=5)))
    await db.flush()
    expires = sub.expires_at
    res = await gr.record_google_refund(db, order_id="GPA.1111-2222-3333-44444", purchase_token=TOKEN,
                                        voided_at=datetime.now(timezone.utc), detail={})
    assert res["status"] == "recorded" and res["ended_subscription"] is False
    assert sub.status == "active" and sub.expires_at == expires and user.plan == "pro_plus"


async def test_refund_without_payment_row_records_nothing(db):
    res = await gr.record_google_refund(db, order_id="GPA.0000-unknown", purchase_token="tok-x",
                                        voided_at=datetime.now(timezone.utc), detail={})
    assert res["status"] == "payment_not_found"
    assert await _rows(db, order="GPA.0000-unknown") == []
    assert (await gr.record_google_refund(db, order_id="  ", purchase_token=None, voided_at=None,
                                          detail={}))["status"] == "no_order_id"


async def test_rtdn_voided_notification_is_recorded(db, monkeypatch):
    from backend.app.core.config import settings
    monkeypatch.setattr(settings, "google_rtdn_webhook_token", "rtdn-secret")
    _, sub, _ = await _paid(db)
    event_ms = int((datetime.now(timezone.utc) - timedelta(minutes=3)).timestamp() * 1000)
    data = {"version": "1.0", "packageName": "com.wewantpeace.app", "eventTimeMillis": str(event_ms),
            "voidedPurchaseNotification": {"purchaseToken": TOKEN, "orderId": ORDER, "productType": 1,
                                           "refundType": 1}}
    body = {"message": {"data": base64.b64encode(json.dumps(data).encode()).decode()}}
    async with client(db) as c:
        r = await c.post("/subscriptions/store/google/rtdn?token=rtdn-secret", json=body)
        assert r.status_code == 200, r.text
        assert r.json() == {"status": "voided", "result": "recorded"}
        # 같은 알림을 구글이 다시 보내도 줄이 늘지 않는다
        r = await c.post("/subscriptions/store/google/rtdn?token=rtdn-secret", json=body)
        assert r.json() == {"status": "voided", "result": "already_recorded"}
    refunded, = await _rows(db, status="refunded")
    assert refunded.pg_response["voided"]["via"] == "rtdn"
    assert sub.status == "expired"


async def test_admin_sync_endpoint_reports_who_and_why(db, monkeypatch):
    admin = User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4().hex[:10]}", plan="free", role="admin")
    db.add(admin)
    await _paid(db)
    bought = datetime(2026, 12, 3, 12, 41, 31, tzinfo=timezone.utc)
    voided = datetime(2026, 12, 5, 14, 17, 34, tzinfo=timezone.utc)

    async def fake_list(days=30):
        return [{"orderId": ORDER, "purchaseToken": TOKEN, "kind": "androidpublisher#voidedPurchase",
                 "purchaseTimeMillis": str(int(bought.timestamp() * 1000)),
                 "voidedTimeMillis": str(int(voided.timestamp() * 1000)),
                 "voidedSource": 0, "voidedReason": 1},
                {"orderId": "GPA.not-ours", "purchaseToken": "tok-other", "voidedSource": 1, "voidedReason": 0}]

    monkeypatch.setattr(gr, "list_voided_purchases", fake_list)
    async with client(db, admin) as c:
        r = await c.post("/admin/billing/sync-google-refunds")
    assert r.status_code == 200, r.text
    out = r.json()
    assert out["checked"] == 2 and out["recorded"] == 1
    first = out["items"][0]
    assert first["order_id"] == ORDER and first["source"] == "user" and first["reason"] == "remorse"
    assert first["result"] == "recorded" and first["ended_subscription"] is True
    assert first["voided_at"].startswith("2026-12-05T14:17:34")
    assert out["items"][1]["result"] == "payment_not_found"


async def test_admin_sync_endpoint_shows_google_error(db, monkeypatch):
    admin = User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4().hex[:10]}", plan="free", role="admin")
    db.add(admin)
    await db.flush()

    async def denied(days=30):
        raise RuntimeError("403 The current user has insufficient permissions")

    monkeypatch.setattr(gr, "list_voided_purchases", denied)
    async with client(db, admin) as c:
        r = await c.post("/admin/billing/sync-google-refunds")
    assert r.status_code == 502 and "insufficient permissions" in r.json()["detail"]


async def test_month_revenue_subtracts_refunds_and_payments_list_marks_them(db):
    from backend.app.routers.admin import _net_revenue_since

    admin = User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4().hex[:10]}", plan="free", role="admin")
    db.add(admin)
    await _paid(db, paid_days_ago=1)
    since = datetime.now(timezone.utc) - timedelta(days=10)
    assert await _net_revenue_since(db, since) == 999
    await gr.record_google_refund(db, order_id=ORDER, purchase_token=TOKEN,
                                  voided_at=datetime.now(timezone.utc), detail={})
    assert await _net_revenue_since(db, since) == 0

    async with client(db, admin) as c:
        r = await c.get("/admin/payments")
    assert r.status_code == 200, r.text
    mine = [p for p in r.json()["items"] if p["order_id"] == ORDER]
    by_status = {p["status"]: p for p in mine}
    assert by_status["success"]["refunded_later"] is True
    assert by_status["refunded"]["refunded_later"] is False


class _TaskSession:
    """worker 작업이 여는 세션 자리에 테스트 세션을 넣는다 (begin 은 flush 만). test_pricing_scenario 와 같은 방식."""

    def __init__(self, db):
        self._db = db

    def __getattr__(self, name):
        return getattr(self._db, name)

    def begin(self):
        db = self._db

        class _Tx:
            async def __aenter__(self):
                return db

            async def __aexit__(self, *exc):
                await db.flush()
                return False

        return _Tx()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


async def test_expire_task_closes_long_expired_rows(db, monkeypatch):
    """만료일이 3일 넘게 지난 active/trial 행만 expired 로 바꾼다. 평생권·방금 끝난 행·회원 등급은 그대로."""
    now = datetime.now(timezone.utc)
    user = User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4().hex[:10]}", plan="free")
    db.add(user)
    await db.flush()

    def _sub(**kw):
        base = dict(user_id=user.id, plan="pro_plus", status="active", platform="promo:WWPRANKED1", amount=0,
                    auto_renewing=True)
        base.update(kw)
        s = Subscription(**base)
        db.add(s)
        return s

    promo_old = _sub(expires_at=now - timedelta(days=240))
    trial_old = _sub(status="trial", platform="android", expires_at=now - timedelta(days=10))
    just_ended = _sub(platform="android", expires_at=now - timedelta(days=1))  # 갱신 알림이 늦게 올 수 있다
    lifetime = _sub(platform="dodopayments", billing_interval="lifetime", expires_at=now - timedelta(days=30))
    cancelled = _sub(status="cancelled", platform="dodopayments", expires_at=now - timedelta(days=30))
    await db.flush()

    from worker import tasks
    monkeypatch.setattr(tasks, "AsyncSessionLocal", lambda: _TaskSession(db))
    monkeypatch.setattr(tasks, "run_async", lambda coro: coro)
    out = await tasks.expire_subscriptions.run()

    assert out["stale_closed"] == 2
    assert promo_old.status == "expired" and promo_old.auto_renewing is False
    assert trial_old.status == "expired"
    assert just_ended.status == "active" and lifetime.status == "active" and cancelled.status == "cancelled"
    assert user.plan == "free"
    count = (await db.execute(select(func.count()).select_from(Subscription)
                              .where(Subscription.user_id == user.id, Subscription.status == "expired"))).scalar_one()
    assert count == 2
