"""결제 주기 바꾸기(월간 ↔ 연간, 2026-12-18) 회귀 테스트.

- 월간 → 연간: Dodo change_plan(prorated_immediately, 지금, 결제 실패면 안 바꿈). DB 는 웹훅이 바꾼다.
- 연간 → 월간: 결제일에 바뀌도록 예약. 오늘은 결제 없음.
- 같은 주기를 다시 고르면 예약 취소.
- 스토어 구독·해지한 구독·평생은 바꾸지 않는다.
- subscription.plan_changed / renewed 웹훅이 상품·주기·금액·다음 결제일을 맞춘다.
"""
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from backend.app.core.config import settings
from backend.app.models.subscription import Subscription
from backend.app.models.user import User
from backend.app.routers import dodopayments
from backend.app.routers import subscriptions as subs_router

NOW = lambda: datetime.now(timezone.utc)  # noqa: E731


@pytest.fixture(autouse=True)
def _products(monkeypatch):
    monkeypatch.setattr(settings, "dodo_product_pro", "pdt_month")
    monkeypatch.setattr(settings, "dodo_product_pro_annual", "pdt_year")


async def _user(db, plan="pro", **kw):
    user = User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4().hex[:10]}", plan=plan, **kw)
    db.add(user)
    await db.flush()
    return user


async def _sub(db, user, **kw):
    fields = dict(user_id=user.id, plan="pro", status="active", platform="dodopayments", amount=699,
                  billing_interval="monthly", auto_renewing=True, expires_at=NOW() + timedelta(days=20),
                  next_billing_at=NOW() + timedelta(days=20), dodo_product_id="pdt_month",
                  dodo_subscription_id=f"sub_{uuid.uuid4().hex[:8]}")
    fields.update(kw)
    sub = Subscription(**fields)
    db.add(sub)
    await db.flush()
    return sub


class FakeSubs:
    """Dodo client.subscriptions 대역: 부른 것을 적어 둔다."""

    def __init__(self, scheduled=None, fail=False):
        self.calls = []
        self.scheduled = scheduled
        self.fail = fail

    def change_plan(self, sid, **kw):
        if self.fail:
            raise RuntimeError("card declined")
        self.calls.append(("change_plan", sid, kw))
        return SimpleNamespace(payment_id=None)

    def preview_change_plan(self, sid, **kw):
        self.calls.append(("preview", sid, kw))
        return SimpleNamespace(
            immediate_charge=SimpleNamespace(summary=SimpleNamespace(total_amount=5822, currency="USD")),
            new_plan=SimpleNamespace(next_billing_date=datetime(2027, 12, 18, tzinfo=timezone.utc)),
        )

    def cancel_change_plan(self, sid):
        self.calls.append(("cancel_change_plan", sid))

    def retrieve(self, sid):
        return SimpleNamespace(scheduled_change=self.scheduled)


@pytest.fixture
def dodo(monkeypatch):
    fake = FakeSubs()
    monkeypatch.setattr(settings, "dodo_api_key", "test_key")
    monkeypatch.setattr(dodopayments, "_get_dodo_client", lambda: SimpleNamespace(subscriptions=fake))
    return fake


# ── 바꾸기 요청 ───────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_monthly_to_annual_changes_now_with_proration(db, dodo):
    user = await _user(db)
    sub = await _sub(db, user, dodo_subscription_id="sub_m1")

    res = await subs_router.change_cycle(subs_router.CycleBody(interval="annual"), current_user=user, db=db)

    assert res["code"] == "CYCLE_CHANGE_PENDING"
    name, sid, kw = dodo.calls[0]
    assert (name, sid) == ("change_plan", "sub_m1")
    assert kw["product_id"] == "pdt_year" and kw["proration_billing_mode"] == "prorated_immediately"
    assert kw["effective_at"] == "immediately" and kw["on_payment_failure"] == "prevent_change"
    assert kw["metadata"]["billing_interval"] == "annual" and kw["metadata"]["user_id"] == str(user.id)
    assert sub.billing_interval == "monthly"  # DB 는 결제가 끝난 뒤 웹훅이 바꾼다


@pytest.mark.asyncio
async def test_annual_to_monthly_is_scheduled_for_renewal(db, dodo):
    user = await _user(db)
    nb = NOW() + timedelta(days=200)
    await _sub(db, user, billing_interval="annual", dodo_product_id="pdt_year", amount=6299,
               next_billing_at=nb, expires_at=nb, dodo_subscription_id="sub_y1")

    res = await subs_router.change_cycle(subs_router.CycleBody(interval="monthly"), current_user=user, db=db)

    assert res["code"] == "CYCLE_CHANGE_SCHEDULED" and res["at"]
    _, _, kw = dodo.calls[0]
    assert kw["product_id"] == "pdt_month" and kw["effective_at"] == "next_billing_date"
    assert kw["proration_billing_mode"] == "full_immediately"


@pytest.mark.asyncio
async def test_same_interval_cancels_a_scheduled_change(db, dodo):
    dodo.scheduled = SimpleNamespace(product_id="pdt_month", effective_at=NOW() + timedelta(days=30))
    user = await _user(db)
    await _sub(db, user, billing_interval="annual", dodo_product_id="pdt_year", dodo_subscription_id="sub_y2")

    res = await subs_router.change_cycle(subs_router.CycleBody(interval="annual"), current_user=user, db=db)

    assert res["code"] == "CYCLE_CHANGE_CANCELLED"
    assert ("cancel_change_plan", "sub_y2") in dodo.calls


@pytest.mark.asyncio
async def test_same_interval_without_schedule_does_nothing(db, dodo):
    user = await _user(db)
    await _sub(db, user)
    res = await subs_router.change_cycle(subs_router.CycleBody(interval="monthly"), current_user=user, db=db)
    assert res["code"] == "ALREADY_ON_INTERVAL" and dodo.calls == []


@pytest.mark.asyncio
async def test_dodo_error_is_502_and_db_unchanged(db, dodo):
    dodo.fail = True
    user = await _user(db)
    sub = await _sub(db, user)
    with pytest.raises(HTTPException) as e:
        await subs_router.change_cycle(subs_router.CycleBody(interval="annual"), current_user=user, db=db)
    assert e.value.status_code == 502
    assert sub.billing_interval == "monthly" and sub.dodo_product_id == "pdt_month"


@pytest.mark.asyncio
async def test_store_subscription_points_to_the_store(db, dodo):
    user = await _user(db)
    await _sub(db, user, platform="android", dodo_subscription_id=None)
    res = await subs_router.change_cycle(subs_router.CycleBody(interval="annual"), current_user=user, db=db)
    assert res["code"] == "STORE_CHANGE_REQUIRED" and "play.google.com" in res["manage_url"]
    assert dodo.calls == []


@pytest.mark.asyncio
@pytest.mark.parametrize("kw,code", [
    (dict(status="cancelled", auto_renewing=False), 409),
    (dict(billing_interval="lifetime", expires_at=None, next_billing_at=None), 409),
    (dict(status="grace_period"), 409),
])
async def test_cannot_switch(db, dodo, kw, code):
    user = await _user(db)
    await _sub(db, user, **kw)
    with pytest.raises(HTTPException) as e:
        await subs_router.change_cycle(subs_router.CycleBody(interval="annual"), current_user=user, db=db)
    assert e.value.status_code == code and dodo.calls == []


@pytest.mark.asyncio
async def test_bad_interval_is_422(db, dodo):
    user = await _user(db)
    await _sub(db, user)
    with pytest.raises(HTTPException) as e:
        await subs_router.change_cycle(subs_router.CycleBody(interval="lifetime"), current_user=user, db=db)
    assert e.value.status_code == 422


# ── 미리보기 ──────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_preview_monthly_to_annual_shows_todays_charge(db, dodo):
    user = await _user(db)
    await _sub(db, user, dodo_subscription_id="sub_m3")
    res = await subs_router.preview_change_cycle(subs_router.CycleBody(interval="annual"), current_user=user, db=db)
    assert res["when"] == "now" and res["charge"] == 5822 and res["next_billing_at"].startswith("2027-12-18")
    assert dodo.calls[0][0] == "preview"


@pytest.mark.asyncio
async def test_preview_annual_to_monthly_charges_nothing_today(db, dodo):
    user = await _user(db)
    await _sub(db, user, billing_interval="annual", dodo_product_id="pdt_year")
    res = await subs_router.preview_change_cycle(subs_router.CycleBody(interval="monthly"), current_user=user, db=db)
    assert res["when"] == "next_billing_date" and res["charge"] == 0 and dodo.calls == []


# ── /my 가 예약된 변경을 알려 준다 ────────────────────────────────────────────

@pytest.mark.asyncio
async def test_my_shows_scheduled_switch(db, dodo):
    at = NOW() + timedelta(days=40)
    dodo.scheduled = SimpleNamespace(product_id="pdt_month", effective_at=at)
    user = await _user(db)
    await _sub(db, user, billing_interval="annual", dodo_product_id="pdt_year")
    res = await subs_router.get_my_subscription(current_user=user, db=db)
    assert res["scheduled_interval"] == "monthly" and res["scheduled_at"] == at.isoformat()


@pytest.mark.asyncio
async def test_my_monthly_does_not_ask_dodo(db, monkeypatch):
    def boom():
        raise AssertionError("월간 구독은 결제사에 묻지 않는다")

    monkeypatch.setattr(dodopayments, "_get_dodo_client", boom)
    user = await _user(db)
    await _sub(db, user)
    res = await subs_router.get_my_subscription(current_user=user, db=db)
    assert res["scheduled_interval"] is None


# ── 웹훅 ──────────────────────────────────────────────────────────────────────

def _sub_event(sid, product_id, amount, nb, status="active"):
    return SimpleNamespace(subscription_id=sid, product_id=product_id, recurring_pre_tax_amount=amount,
                           next_billing_date=nb, status=status, cancel_at_next_billing_date=False)


@pytest.mark.asyncio
async def test_plan_changed_webhook_moves_db_to_annual(db):
    user = await _user(db)
    sub = await _sub(db, user, dodo_subscription_id="sub_w1")
    nb = NOW() + timedelta(days=365)

    await dodopayments._handle_subscription_plan_changed(_sub_event("sub_w1", "pdt_year", 6299, nb), db)

    assert sub.billing_interval == "annual" and sub.dodo_product_id == "pdt_year" and sub.amount == 6299
    assert sub.next_billing_at == nb and sub.expires_at == nb and sub.status == "active"
    assert user.plan == "pro"


@pytest.mark.asyncio
async def test_renewal_after_scheduled_switch_moves_db_to_monthly(db):
    user = await _user(db)
    sub = await _sub(db, user, billing_interval="annual", dodo_product_id="pdt_year", amount=6299,
                     dodo_subscription_id="sub_w2")
    nb = NOW() + timedelta(days=31)

    await dodopayments._handle_subscription_renewed(
        SimpleNamespace(subscription_id="sub_w2", product_id="pdt_month", recurring_pre_tax_amount=699,
                        next_billing_date=nb, expires_at=None), db)

    assert sub.billing_interval == "monthly" and sub.dodo_product_id == "pdt_month" and sub.amount == 699
    assert sub.expires_at == nb


@pytest.mark.asyncio
async def test_plan_changed_for_unknown_product_changes_nothing(db):
    user = await _user(db)
    sub = await _sub(db, user, dodo_subscription_id="sub_w3")
    await dodopayments._handle_subscription_plan_changed(
        _sub_event("sub_w3", "pdt_unknown", 100, NOW() + timedelta(days=30)), db)
    assert sub.billing_interval == "monthly" and sub.dodo_product_id == "pdt_month"
