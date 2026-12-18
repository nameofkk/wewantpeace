"""웹(Dodo) 구독 해지가 결제사까지 닿는지 확인하는 회귀 테스트 (2026-12-17).

예전 문제
1. 해지 API 가 우리 DB 만 바꿔서 Dodo 는 계속 결제했다 (12-12 에 고쳤고, 이번에 Dodo 확인 절차를 공용 모듈로 옮김).
2. 다음 갱신 웹훅(subscription.renewed)이 해지한 구독을 active·자동 갱신으로 되살렸다.
3. 계정 삭제가 Dodo 구독을 그대로 둬서, 지운 계정에 결제가 계속 나갈 수 있었다.
4. 관리자 Dodo 동기화가 해지 예약된 구독(Dodo 에선 기간 끝까지 active)을 active 로 되돌렸다.
5. 활성화 웹훅(subscription.active)이 방금 만든 새 구독까지 cancelled 로 정리했다(새 구독 id 가 flush 전이라 None).
   그래서 새 구독자는 첫 결제 기간 내내 DB 에서 cancelled 였고 해지 API 는 404 였다.

Dodo SDK 는 가짜 클라이언트(_FakeDodo)로 바꿔 끼운다. 실제 결제사로는 아무 요청도 가지 않는다.
"""
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import pytest
from dodopayments import NotFoundError
from fastapi import HTTPException

from backend.app.core.config import settings
from backend.app.models.subscription import Subscription
from backend.app.models.user import User
from backend.app.routers import admin as admin_router
from backend.app.routers import auth as auth_router
from backend.app.routers import dodopayments as dodo_router
from backend.app.routers import subscriptions as subs_router
from backend.app.services import dodo_cancel

NOW = lambda: datetime.now(timezone.utc)  # noqa: E731


# ── 가짜 Dodo ────────────────────────────────────────────────────────────────

class _FakeSubscriptions:
    """client.subscriptions 흉내. retrieve/update 만 쓴다. 상태는 states[id] 에 들고 있다."""

    def __init__(self, states, fail_on=None, ignore_updates=False):
        self.states = states
        self.fail_on = fail_on or set()
        self.ignore_updates = ignore_updates  # True 면 update 를 받아도 상태가 안 바뀐 응답을 준다
        self.retrieved = []
        self.updates = []

    def retrieve(self, sid):
        self.retrieved.append(sid)
        if sid in self.fail_on:
            raise RuntimeError("dodo down")
        if sid not in self.states:  # SDK 처럼 404 는 NotFoundError
            req = httpx.Request("GET", f"https://test.dodopayments.com/subscriptions/{sid}")
            raise NotFoundError("not found", response=httpx.Response(404, request=req), body=None)
        return SimpleNamespace(subscription_id=sid, **self.states[sid])

    def update(self, sid, **kw):
        self.updates.append((sid, kw))
        st = self.states[sid]
        if not self.ignore_updates:
            if kw.get("cancel_at_next_billing_date"):
                st["cancel_at_next_billing_date"] = True
            if kw.get("status") == "cancelled":
                st["status"] = "cancelled"
        return SimpleNamespace(subscription_id=sid, **st)


class _FakeDodo:
    def __init__(self, states, **kw):
        self.subscriptions = _FakeSubscriptions(states, **kw)


@pytest.fixture
def fake_dodo(monkeypatch):
    """dodo_cancel 이 쓰는 클라이언트를 가짜로. 쓰는 법: dodo = fake_dodo({'sub_1': {...}})"""
    def make(states, **kw):
        fake = _FakeDodo(states, **kw)
        monkeypatch.setattr(dodo_cancel, "_client", lambda: fake)
        return fake.subscriptions
    return make


def _live(**kw):
    """Dodo 에서 결제 중인 구독 상태."""
    return dict(status="active", cancel_at_next_billing_date=False, **kw)


async def _user(db, plan="pro", **kw):
    user = User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4().hex[:10]}", plan=plan,
                email=f"u{uuid.uuid4().hex[:6]}@example.com", **kw)
    db.add(user)
    await db.flush()
    return user


async def _web_sub(db, user, dodo_id, **kw):
    fields = dict(user_id=user.id, plan="pro", status="active", platform="dodopayments", amount=699,
                  billing_interval="monthly", auto_renewing=True, dodo_subscription_id=dodo_id,
                  expires_at=NOW() + timedelta(days=20), next_billing_at=NOW() + timedelta(days=20))
    fields.update(kw)
    sub = Subscription(**fields)
    db.add(sub)
    await db.flush()
    return sub


def _event(dodo_id, **kw):
    """subscription.* 웹훅 data 흉내 (Dodo Subscription 객체의 필드만)."""
    fields = dict(subscription_id=dodo_id, next_billing_date=NOW() + timedelta(days=50), expires_at=None,
                  cancel_at_next_billing_date=False, cancelled_at=None)
    fields.update(kw)
    return SimpleNamespace(**fields)


# ── 1. 공용 해지 모듈 ─────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_period_end_sends_cancel_at_next_billing_date(fake_dodo):
    dodo = fake_dodo({"sub_a": _live()})
    assert await dodo_cancel.cancel_at_period_end("sub_a") == "scheduled"
    assert dodo.updates == [("sub_a", {"cancel_at_next_billing_date": True})]


@pytest.mark.asyncio
async def test_period_end_is_idempotent(fake_dodo):
    dodo = fake_dodo({"sub_s": _live(), "sub_e": dict(status="expired", cancel_at_next_billing_date=False)})
    dodo.states["sub_s"]["cancel_at_next_billing_date"] = True
    assert await dodo_cancel.cancel_at_period_end("sub_s") == "already_scheduled"
    assert await dodo_cancel.cancel_at_period_end("sub_e") == "already_ended"
    assert dodo.updates == []  # 이미 끝났거나 예약된 구독엔 PATCH 를 보내지 않는다


@pytest.mark.asyncio
async def test_period_end_requires_dodo_confirmation(fake_dodo):
    fake_dodo({"sub_x": _live()}, ignore_updates=True)  # 200 을 줬지만 해지 예약이 안 걸린 응답
    with pytest.raises(dodo_cancel.DodoCancelError):
        await dodo_cancel.cancel_at_period_end("sub_x")


@pytest.mark.asyncio
async def test_cancel_now_sends_status_cancelled(fake_dodo):
    dodo = fake_dodo({"sub_n": _live()})
    assert await dodo_cancel.cancel_now("sub_n") == "cancelled"
    assert dodo.updates == [("sub_n", {"status": "cancelled"})]


@pytest.mark.asyncio
async def test_api_errors_and_missing_key_become_dodo_cancel_error(fake_dodo, monkeypatch):
    fake_dodo({}, fail_on={"sub_down"})
    with pytest.raises(dodo_cancel.DodoCancelError):
        await dodo_cancel.cancel_now("sub_down")

    monkeypatch.undo()  # 진짜 _client 로: 키가 없으면 SDK 를 부르기 전에 멈춘다
    monkeypatch.setattr(settings, "dodo_api_key", "", raising=False)
    with pytest.raises(dodo_cancel.DodoCancelError):
        await dodo_cancel.cancel_now("sub_any")


@pytest.mark.asyncio
async def test_unknown_subscription_id_is_not_found_not_error(fake_dodo):
    """Dodo 가 모르는 id(404)는 이 환경에서 결제될 수 없다 → 오류가 아니라 'not_found'."""
    dodo = fake_dodo({})
    assert await dodo_cancel.cancel_now("sub_unknown") == "not_found"
    assert await dodo_cancel.cancel_at_period_end("sub_unknown") == "not_found"
    assert dodo.updates == []


# ── 2. 해지 API → Dodo ───────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_cancel_endpoint_calls_dodo_then_marks_cancelled(db, fake_dodo):
    dodo = fake_dodo({"sub_c1": _live()})
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_c1")

    res = await subs_router.cancel_subscription(subs_router.CancelBody(), current_user=user, db=db)

    assert dodo.updates == [("sub_c1", {"cancel_at_next_billing_date": True})]
    assert res["status"] == "cancelled"
    assert sub.status == "cancelled" and sub.auto_renewing is False and sub.cancelled_at is not None
    assert user.plan == "pro"  # 이미 낸 기간은 계속 쓴다


@pytest.mark.asyncio
async def test_cancel_endpoint_dodo_unconfirmed_changes_nothing(db, fake_dodo):
    fake_dodo({"sub_c2": _live()}, ignore_updates=True)
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_c2")

    with pytest.raises(HTTPException) as e:
        await subs_router.cancel_subscription(subs_router.CancelBody(), current_user=user, db=db)
    assert e.value.status_code == 502
    assert sub.status == "active" and sub.auto_renewing is True and sub.cancelled_at is None


@pytest.mark.asyncio
async def test_travel_pass_cancel_is_409_not_502(db, fake_dodo):
    dodo = fake_dodo({})
    user = await _user(db)
    sub = await _web_sub(db, user, None, billing_interval="pass_30d", auto_renewing=False, next_billing_at=None)

    with pytest.raises(HTTPException) as e:
        await subs_router.cancel_subscription(subs_router.CancelBody(), current_user=user, db=db)
    assert e.value.status_code == 409
    assert sub.status == "active" and dodo.retrieved == []


# ── 3. 갱신 웹훅이 해지를 되돌리지 않음 ─────────────────────────────────────────

@pytest.mark.asyncio
async def test_renewal_after_cancel_does_not_reactivate(db, fake_dodo):
    """해지 API 로 해지한 구독(auto_renewing=False)에 Dodo 가 그래도 갱신 결제를 했다 (Dodo 쪽 해지 예약이 풀림)
    → 해지 유지 + Dodo 해지 다시 요청."""
    dodo = fake_dodo({"sub_r1": _live()})
    user = await _user(db)
    cancelled_at = NOW() - timedelta(days=3)
    old_expiry = NOW() + timedelta(days=1)
    sub = await _web_sub(db, user, "sub_r1", status="cancelled", cancelled_at=cancelled_at,
                         auto_renewing=False, expires_at=old_expiry)
    paid_through = NOW() + timedelta(days=31)

    await dodo_router._handle_subscription_renewed(_event("sub_r1", next_billing_date=paid_through), db)

    assert sub.status == "cancelled"
    assert sub.auto_renewing is False
    assert sub.cancelled_at == cancelled_at  # 해지한 날은 그대로
    assert sub.expires_at == paid_through  # 돈을 낸 기간만큼은 쓴다
    assert dodo.updates == [("sub_r1", {"cancel_at_next_billing_date": True})]


@pytest.mark.asyncio
async def test_renewal_after_cancel_already_known_to_dodo_sends_nothing(db, fake_dodo):
    """해지 직전에 긁힌 갱신의 웹훅이 늦게 온 경우: Dodo 는 이미 해지 예약 상태 → PATCH 없이 해지 유지."""
    dodo = fake_dodo({"sub_r2": _live()})
    dodo.states["sub_r2"]["cancel_at_next_billing_date"] = True
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_r2", status="cancelled", cancelled_at=NOW(), auto_renewing=False)

    await dodo_router._handle_subscription_renewed(_event("sub_r2"), db)

    assert sub.status == "cancelled" and sub.auto_renewing is False
    assert dodo.updates == []


@pytest.mark.asyncio
async def test_renewal_after_cancel_survives_dodo_error(db, fake_dodo):
    """Dodo 재해지가 실패해도 웹훅은 실패시키지 않고(다른 이벤트 보호) 해지 상태는 지킨다."""
    fake_dodo({}, fail_on={"sub_r3"})
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_r3", status="cancelled", cancelled_at=NOW(), auto_renewing=False)

    await dodo_router._handle_subscription_renewed(_event("sub_r3"), db)

    assert sub.status == "cancelled" and sub.auto_renewing is False


@pytest.mark.asyncio
async def test_renewal_for_deleted_account_cancels_now(db, fake_dodo):
    dodo = fake_dodo({"sub_r4": _live()})
    user = await _user(db, status="deleted")
    sub = await _web_sub(db, user, "sub_r4")  # 옛 탈퇴: 구독 행은 active 로 남아 있다

    await dodo_router._handle_subscription_renewed(_event("sub_r4"), db)

    assert sub.status == "cancelled" and sub.auto_renewing is False
    assert dodo.updates == [("sub_r4", {"status": "cancelled"})]


@pytest.mark.asyncio
async def test_renewal_of_unconfirmed_cancelled_row_reactivates_as_before(db, fake_dodo):
    """cancelled 인데 auto_renewing=True 인 행(활성화 버그로 스스로 cancelled 가 된 정상 구독 등)은 Dodo 가 실제로
    결제 중이므로 예전처럼 active 로 되돌린다. 여기서 Dodo 해지를 보내면 결제 중인 손님의 구독을 끊게 된다."""
    dodo = fake_dodo({"sub_r6": _live()})
    user = await _user(db)
    started = NOW() - timedelta(days=30)
    sub = await _web_sub(db, user, "sub_r6", status="cancelled", started_at=started, cancelled_at=started,
                         auto_renewing=True)

    await dodo_router._handle_subscription_renewed(_event("sub_r6"), db)

    assert sub.status == "active" and sub.auto_renewing is True and sub.cancelled_at is None
    assert dodo.retrieved == [] and dodo.updates == []


@pytest.mark.asyncio
async def test_normal_renewal_still_extends_active_sub(db, fake_dodo):
    dodo = fake_dodo({"sub_r5": _live()})
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_r5")
    paid_through = NOW() + timedelta(days=50)

    await dodo_router._handle_subscription_renewed(_event("sub_r5", next_billing_date=paid_through), db)

    assert sub.status == "active" and sub.auto_renewing is True and sub.expires_at == paid_through
    assert dodo.retrieved == [] and dodo.updates == []  # 정상 갱신엔 Dodo 를 부르지 않는다


# ── 4. subscription.active / subscription.cancelled 의 auto_renewing ─────────

@pytest.mark.asyncio
async def test_active_event_with_cancel_flag_turns_auto_renew_off(db, monkeypatch):
    monkeypatch.setattr(settings, "dodo_product_pro", "prod_pro_m", raising=False)
    user = await _user(db, plan="free")
    data = _event("sub_a1", product_id="prod_pro_m", customer=SimpleNamespace(customer_id="cus_1"),
                  metadata={"user_id": str(user.id)}, recurring_pre_tax_amount=699, currency="USD",
                  cancel_at_next_billing_date=True)

    await dodo_router._handle_subscription_active(data, db)

    sub = await dodo_router._find_sub_by_dodo_id("sub_a1", db)
    assert sub.status == "active" and sub.auto_renewing is False


@pytest.mark.asyncio
async def test_new_activation_does_not_cancel_itself(db, monkeypatch):
    """새 구독은 active 로 남고, 그 전에 쓰던 구독(체험)만 정리된다."""
    monkeypatch.setattr(settings, "dodo_product_pro", "prod_pro_m", raising=False)
    user = await _user(db, plan="pro")
    trial = await _web_sub(db, user, None, platform="trial", status="trial", amount=0, auto_renewing=False,
                           trial_end=NOW() + timedelta(days=3))
    data = _event("sub_first", product_id="prod_pro_m", customer=None, metadata={"user_id": str(user.id)},
                  recurring_pre_tax_amount=699, currency="USD")

    await dodo_router._handle_subscription_active(data, db)

    sub = await dodo_router._find_sub_by_dodo_id("sub_first", db)
    assert sub.status == "active" and sub.cancelled_at is None and sub.auto_renewing is True
    assert trial.status == "expired"


@pytest.mark.asyncio
async def test_new_subscriber_can_cancel_in_first_period(db, fake_dodo, monkeypatch):
    """활성화 직후에도 해지 API 가 구독을 찾아 Dodo 에 해지를 보낸다 (예전엔 404)."""
    monkeypatch.setattr(settings, "dodo_product_pro", "prod_pro_m", raising=False)
    dodo = fake_dodo({"sub_first2": _live()})
    user = await _user(db, plan="free")
    await dodo_router._handle_subscription_active(
        _event("sub_first2", product_id="prod_pro_m", customer=None, metadata={"user_id": str(user.id)},
               recurring_pre_tax_amount=699, currency="USD"), db)

    res = await subs_router.cancel_subscription(subs_router.CancelBody(), current_user=user, db=db)

    assert res["status"] == "cancelled"
    assert dodo.updates == [("sub_first2", {"cancel_at_next_billing_date": True})]


@pytest.mark.asyncio
async def test_active_event_does_not_revive_cancelled_sub(db, monkeypatch):
    """해지한 구독 A 에 subscription.active 가 다시 와도 되살리지 않고, 지금 쓰는 구독 B 도 건드리지 않는다."""
    monkeypatch.setattr(settings, "dodo_product_pro", "prod_pro_m", raising=False)
    user = await _user(db)
    old = await _web_sub(db, user, "sub_old", status="cancelled", cancelled_at=NOW(), auto_renewing=False)
    current = await _web_sub(db, user, "sub_new")
    data = _event("sub_old", product_id="prod_pro_m", customer=None, metadata={"user_id": str(user.id)},
                  recurring_pre_tax_amount=699, currency="USD")

    await dodo_router._handle_subscription_active(data, db)

    assert old.status == "cancelled" and old.auto_renewing is False
    assert current.status == "active"


@pytest.mark.asyncio
async def test_cancelled_event_sets_auto_renew_off_and_caps_bad_expiry(db):
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_x1")
    period_end = NOW() + timedelta(days=20)
    bogus = datetime(2045, 1, 1, tzinfo=timezone.utc)  # Dodo 가 월 구독에 보내던 이상한 만료일

    await dodo_router._handle_subscription_cancelled(
        _event("sub_x1", expires_at=bogus, next_billing_date=period_end, cancelled_at=NOW()), db)

    assert sub.status == "cancelled" and sub.auto_renewing is False
    assert sub.expires_at == period_end


@pytest.mark.asyncio
async def test_cancelled_event_honours_earlier_expiry(db):
    """바로 해지(계정 삭제 등)는 만료일이 낸 기간보다 이르다 → 그대로 따른다."""
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_x2")
    now = NOW()

    await dodo_router._handle_subscription_cancelled(
        _event("sub_x2", expires_at=now, next_billing_date=now + timedelta(days=20), cancelled_at=now), db)

    assert sub.expires_at == now


# ── 5. 계정 삭제 ─────────────────────────────────────────────────────────────

@pytest.fixture
def no_firebase(monkeypatch):
    import firebase_admin.auth as fb_auth
    monkeypatch.setattr(fb_auth, "delete_user", lambda uid: None)


@pytest.mark.asyncio
async def test_delete_account_cancels_active_web_sub_at_dodo(db, fake_dodo, no_firebase):
    dodo = fake_dodo({"sub_d1": _live()})
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_d1")

    await auth_router.delete_account(current_user=user, db=db)

    assert dodo.updates == [("sub_d1", {"status": "cancelled"})]  # 기간 끝이 아니라 바로 해지
    assert sub.status == "cancelled" and sub.auto_renewing is False
    assert sub.expires_at <= NOW() and sub.next_billing_at is None
    assert user.status == "deleted" and user.email.endswith("@deleted.invalid")


@pytest.mark.asyncio
async def test_delete_account_after_period_end_cancel_still_cancels_now(db, fake_dodo, no_firebase):
    """해지 API 로 '기간 끝 해지'만 걸어 둔 뒤 탈퇴해도 Dodo 에서 바로 끝낸다.
    DB 만 해지된 옛 기록(Dodo 는 결제 중)도 같이 끊긴다."""
    dodo = fake_dodo({"sub_d2": _live(), "sub_legacy": _live()})
    dodo.states["sub_d2"]["cancel_at_next_billing_date"] = True
    user = await _user(db)
    await _web_sub(db, user, "sub_d2", status="cancelled", cancelled_at=NOW(), auto_renewing=False)
    await _web_sub(db, user, "sub_legacy", status="cancelled", cancelled_at=NOW() - timedelta(days=60),
                   expires_at=NOW() - timedelta(days=30))

    await auth_router.delete_account(current_user=user, db=db)

    assert sorted(dodo.updates) == [("sub_d2", {"status": "cancelled"}), ("sub_legacy", {"status": "cancelled"})]


@pytest.mark.asyncio
async def test_delete_account_dodo_failure_deletes_nothing(db, fake_dodo, no_firebase):
    fake_dodo({}, fail_on={"sub_d3"})
    user = await _user(db)
    email = user.email
    sub = await _web_sub(db, user, "sub_d3")

    with pytest.raises(HTTPException) as e:
        await auth_router.delete_account(current_user=user, db=db)

    assert e.value.status_code == 502
    assert user.status != "deleted" and user.email == email
    assert sub.status == "active" and sub.auto_renewing is True


@pytest.mark.asyncio
async def test_delete_account_not_blocked_by_id_unknown_to_dodo(db, fake_dodo, no_firebase):
    """시험 모드 때 남은 구독 id 처럼 Dodo 가 모르는 기록(404)이 있어도 탈퇴는 된다. 진짜 구독은 그대로 해지."""
    dodo = fake_dodo({"sub_real": _live()})
    user = await _user(db)
    await _web_sub(db, user, "sub_testmode_leftover", status="expired", auto_renewing=False,
                   expires_at=NOW() - timedelta(days=200))
    real = await _web_sub(db, user, "sub_real")

    await auth_router.delete_account(current_user=user, db=db)

    assert dodo.updates == [("sub_real", {"status": "cancelled"})]
    assert real.status == "cancelled" and user.status == "deleted"


@pytest.mark.asyncio
async def test_delete_account_leaves_store_subs_alone(db, fake_dodo, no_firebase):
    dodo = fake_dodo({})
    user = await _user(db)
    store = await _web_sub(db, user, None, platform="android", store_original_transaction_id="tok_1")

    await auth_router.delete_account(current_user=user, db=db)

    assert dodo.retrieved == [] and dodo.updates == []
    assert store.status == "active" and store.auto_renewing is True
    assert user.status == "deleted"


@pytest.mark.asyncio
async def test_delete_account_skips_subs_already_ended_at_dodo(db, fake_dodo, no_firebase):
    dodo = fake_dodo({"sub_d5": dict(status="cancelled", cancel_at_next_billing_date=False)})
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_d5")  # 웹훅을 놓쳐 우리 DB 만 active

    await auth_router.delete_account(current_user=user, db=db)

    assert dodo.updates == []
    assert sub.status == "cancelled" and sub.auto_renewing is False


# ── 6. 관리자 Dodo 동기화 ─────────────────────────────────────────────────────

@pytest.mark.parametrize("dodo_cancel_scheduled, expected", [(True, "cancelled"), (False, "active")])
@pytest.mark.asyncio
async def test_admin_sync_keeps_scheduled_cancel(db, monkeypatch, dodo_cancel_scheduled, expected):
    """Dodo 도 해지 예약이면 cancelled 그대로. Dodo 가 해지 예약 없이 결제 중이면 예전처럼 active 로 맞춘다."""
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_sync", status="cancelled", cancelled_at=NOW(), auto_renewing=False)
    dsub = SimpleNamespace(
        subscription_id="sub_sync", status="active", cancel_at_next_billing_date=dodo_cancel_scheduled,
        metadata={"user_id": str(user.id), "plan": "pro", "billing_interval": "monthly"},
        recurring_pre_tax_amount=699, currency="USD", customer=None, product_id="prod_pro",
        created_at=None, next_billing_date=None,
    )
    fake_client = SimpleNamespace(
        subscriptions=SimpleNamespace(list=lambda page_size=100: iter([dsub])),
        payments=SimpleNamespace(list=lambda page_size=100: iter([])),
    )
    monkeypatch.setattr(settings, "dodo_api_key", "test_key", raising=False)
    monkeypatch.setattr(db, "commit", db.flush)

    with patch("dodopayments.DodoPayments", return_value=fake_client):
        await admin_router.sync_dodo_subscriptions(admin=object(), db=db)

    assert sub.status == expected


# ── 7. 요금제 바꾸기·해지 취소(PR #74)와 함께 ─────────────────────────────────

@pytest.mark.asyncio
async def test_old_sub_after_plan_switch_is_not_revived_by_renewal(db, fake_dodo, monkeypatch):
    """월간 → 연간으로 바꾸면 옛 월간은 Dodo 에서 갱신을 멈추고 auto_renewing=False 가 된다.
    그 뒤 옛 월간에 갱신 웹훅이 와도(이미 긁힌 결제가 늦게 오는 등) 되살아나 새 연간과 겹치지 않는다."""
    monkeypatch.setattr(settings, "dodo_product_pro", "prod_pro_m", raising=False)
    monkeypatch.setattr(settings, "dodo_product_pro_annual", "prod_pro_y", raising=False)
    dodo = fake_dodo({"sub_old_m": _live(), "sub_new_y": _live()})

    async def fake_stop(dodo_id):  # 요금제 변경 쪽 Dodo 호출: 가짜 Dodo 에 해지 예약을 건다
        dodo.states[dodo_id]["cancel_at_next_billing_date"] = True

    monkeypatch.setattr(dodo_router, "_dodo_stop_renewal", fake_stop)
    user = await _user(db)
    old = await _web_sub(db, user, "sub_old_m", dodo_product_id="prod_pro_m")
    await dodo_router._handle_subscription_active(
        _event("sub_new_y", product_id="prod_pro_y", customer=None, metadata={"user_id": str(user.id)},
               recurring_pre_tax_amount=6499, currency="USD", next_billing_date=NOW() + timedelta(days=365)), db)
    new = await dodo_router._find_sub_by_dodo_id("sub_new_y", db)
    assert old.status == "cancelled" and old.auto_renewing is False
    assert new.status == "active" and new.auto_renewing is True

    await dodo_router._handle_subscription_renewed(_event("sub_old_m", next_billing_date=NOW() + timedelta(days=31)), db)

    assert old.status == "cancelled" and old.auto_renewing is False
    assert new.status == "active" and user.plan == "pro"
    assert dodo.retrieved == ["sub_old_m"] and dodo.updates == []  # Dodo 는 이미 해지 예약 → 다시 보내지 않음


@pytest.mark.asyncio
async def test_renewal_after_cancel_then_resume_renews_normally(db, fake_dodo, monkeypatch):
    """해지 → 해지 취소(Pro 계속 쓰기) 뒤의 갱신은 평소처럼 기간을 늘린다. 다시 해지하지 않는다."""
    dodo = fake_dodo({"sub_cr": _live()})

    async def fake_resume(dodo_id):
        dodo.states[dodo_id]["cancel_at_next_billing_date"] = False

    monkeypatch.setattr(subs_router, "_dodo_resume_renewal", fake_resume)
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_cr")

    await subs_router.cancel_subscription(subs_router.CancelBody(), current_user=user, db=db)
    assert sub.status == "cancelled" and sub.auto_renewing is False
    await subs_router.resume_subscription(current_user=user, db=db)
    assert sub.status == "active" and sub.auto_renewing is True

    paid_through = NOW() + timedelta(days=50)
    await dodo_router._handle_subscription_renewed(_event("sub_cr", next_billing_date=paid_through), db)

    assert sub.status == "active" and sub.auto_renewing is True and sub.expires_at == paid_through
    assert dodo.updates == [("sub_cr", {"cancel_at_next_billing_date": True})]  # 처음 해지 한 번뿐


@pytest.mark.parametrize("dodo_cancel_scheduled, expected_status, expected_renew",
                         [(True, "cancelled", False), (False, "active", True)])
@pytest.mark.asyncio
async def test_plan_changed_keeps_scheduled_cancel(db, monkeypatch, dodo_cancel_scheduled, expected_status, expected_renew):
    """해지한 구독에 주기 변경 웹훅(subscription.plan_changed)이 늦게 와도, Dodo 도 해지 예약이면 cancelled 그대로.
    Dodo 가 해지 예약 없이 active 라고 하면(Dodo 에서 해지를 되돌림) 실제로 결제가 이어지니 active."""
    monkeypatch.setattr(settings, "dodo_product_pro_annual", "prod_pro_y", raising=False)
    user = await _user(db)
    sub = await _web_sub(db, user, "sub_pc", status="cancelled", cancelled_at=NOW(), auto_renewing=False,
                         dodo_product_id="prod_pro_m")

    await dodo_router._handle_subscription_plan_changed(
        _event("sub_pc", product_id="prod_pro_y", status="active", recurring_pre_tax_amount=6499,
               cancel_at_next_billing_date=dodo_cancel_scheduled, next_billing_date=NOW() + timedelta(days=365)), db)

    assert sub.billing_interval == "annual"  # 상품·주기는 Dodo 를 따른다
    assert sub.status == expected_status and sub.auto_renewing is expected_renew
