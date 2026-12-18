"""요금제 관리·해지 점검(2026-12-18)에서 찾은 서버 쪽 문제들의 회귀 테스트.

1. 해지 취소(Pro 계속 쓰기)할 길이 없었다: POST /subscriptions/resume.
2. 웹에서 요금제를 바꾸면(월간 → 연간) 옛 Dodo 정기 결제가 계속 청구됐다(이중 결제).
3. 옛 구독이 끝나는 웹훅(subscription.expired)이 새로 산 구독이 있는 회원도 무료로 내렸다.
4. 관리자가 직접 켠 등급인지 화면이 알 수 있게 GET /subscriptions/my 에 admin_granted.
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


async def _user(db, plan="free", **kw):
    user = User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4().hex[:10]}", plan=plan, **kw)
    db.add(user)
    await db.flush()
    return user


async def _sub(db, user, **kw):
    fields = dict(user_id=user.id, plan="pro", status="active", platform="dodopayments", amount=699,
                  billing_interval="monthly", auto_renewing=True, expires_at=NOW() + timedelta(days=20),
                  dodo_subscription_id=f"sub_{uuid.uuid4().hex[:8]}")
    fields.update(kw)
    sub = Subscription(**fields)
    db.add(sub)
    await db.flush()
    return sub


# ── 1. 해지 취소 ──────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_resume_turns_renewal_back_on(db, monkeypatch):
    calls = []

    async def fake_resume(dodo_id):
        calls.append(dodo_id)

    monkeypatch.setattr(subs_router, "_dodo_resume_renewal", fake_resume)
    user = await _user(db, plan="pro")
    sub = await _sub(db, user, status="cancelled", auto_renewing=False, cancelled_at=NOW(),
                     dodo_subscription_id="sub_resume_1")

    res = await subs_router.resume_subscription(current_user=user, db=db)

    assert calls == ["sub_resume_1"]
    assert res["code"] == "SUBSCRIPTION_RESUMED"
    assert sub.status == "active" and sub.auto_renewing is True and sub.cancelled_at is None


@pytest.mark.asyncio
async def test_resume_dodo_error_changes_nothing(db, monkeypatch):
    async def boom(_):
        raise RuntimeError("dodo down")

    monkeypatch.setattr(subs_router, "_dodo_resume_renewal", boom)
    user = await _user(db, plan="pro")
    sub = await _sub(db, user, status="cancelled", auto_renewing=False, cancelled_at=NOW())

    with pytest.raises(HTTPException) as e:
        await subs_router.resume_subscription(current_user=user, db=db)
    assert e.value.status_code == 502
    assert sub.status == "cancelled" and sub.auto_renewing is False


@pytest.mark.asyncio
async def test_resume_after_period_ended_is_404(db):
    user = await _user(db, plan="free")
    await _sub(db, user, status="cancelled", auto_renewing=False, expires_at=NOW() - timedelta(days=1))
    with pytest.raises(HTTPException) as e:
        await subs_router.resume_subscription(current_user=user, db=db)
    assert e.value.status_code == 404


@pytest.mark.asyncio
async def test_resume_store_points_to_the_store(db):
    user = await _user(db, plan="pro")
    sub = await _sub(db, user, platform="android", status="cancelled", auto_renewing=False,
                     dodo_subscription_id=None)
    res = await subs_router.resume_subscription(current_user=user, db=db)
    assert res["code"] == "STORE_RESUME_REQUIRED" and "play.google.com" in res["manage_url"]
    assert sub.status == "cancelled"  # 스토어 구독은 우리가 바꾸지 않는다


@pytest.mark.asyncio
async def test_resume_when_already_renewing_does_nothing(db, monkeypatch):
    async def must_not_call(_):
        raise AssertionError("이미 갱신 중이면 결제사를 부르지 않는다")

    monkeypatch.setattr(subs_router, "_dodo_resume_renewal", must_not_call)
    user = await _user(db, plan="pro")
    await _sub(db, user)
    res = await subs_router.resume_subscription(current_user=user, db=db)
    assert res["code"] == "ALREADY_ACTIVE"


# ── 2. 요금제 바꾸기: 옛 Dodo 구독 갱신 중단 ─────────────────────────────────

def _active_event(dodo_sub_id, product_id, user):
    return SimpleNamespace(
        subscription_id=dodo_sub_id, product_id=product_id,
        customer=SimpleNamespace(customer_id="cus_1"),
        metadata={"user_id": str(user.id)},
        next_billing_date=NOW() + timedelta(days=365), expires_at=None,
        cancel_at_next_billing_date=False, recurring_pre_tax_amount=6499, currency="USD",
    )


@pytest.mark.asyncio
async def test_switch_to_annual_stops_old_monthly_at_dodo(db, monkeypatch):
    monkeypatch.setattr(settings, "dodo_product_pro", "pdt_month")
    monkeypatch.setattr(settings, "dodo_product_pro_annual", "pdt_year")
    stopped = []

    async def fake_stop(dodo_id):
        stopped.append(dodo_id)

    monkeypatch.setattr(dodopayments, "_dodo_stop_renewal", fake_stop)
    user = await _user(db, plan="pro")
    old = await _sub(db, user, dodo_subscription_id="sub_old_month", dodo_product_id="pdt_month")

    await dodopayments._handle_subscription_active(_active_event("sub_new_year", "pdt_year", user), db)

    assert stopped == ["sub_old_month"]
    assert old.status == "cancelled" and old.auto_renewing is False
    assert user.plan == "pro"


@pytest.mark.asyncio
async def test_switch_keeps_new_plan_even_if_dodo_stop_fails(db, monkeypatch):
    monkeypatch.setattr(settings, "dodo_product_pro_annual", "pdt_year")

    async def boom(_):
        raise RuntimeError("dodo down")

    monkeypatch.setattr(dodopayments, "_dodo_stop_renewal", boom)
    user = await _user(db, plan="pro")
    old = await _sub(db, user, dodo_subscription_id="sub_old_2")

    await dodopayments._handle_subscription_active(_active_event("sub_new_2", "pdt_year", user), db)

    assert old.status == "cancelled"
    assert old.auto_renewing is True  # 결제사에서 못 멈췄다는 표시가 남는다 (로그에 크게 남김)
    assert user.plan == "pro"


@pytest.mark.asyncio
async def test_trial_to_paid_does_not_call_dodo_for_trial(db, monkeypatch):
    monkeypatch.setattr(settings, "dodo_product_pro", "pdt_month")

    async def must_not_call(_):
        raise AssertionError("체험은 결제사 구독이 아니다")

    monkeypatch.setattr(dodopayments, "_dodo_stop_renewal", must_not_call)
    user = await _user(db, plan="pro")
    trial = await _sub(db, user, status="trial", platform="trial", amount=0, billing_interval=None,
                       dodo_subscription_id=None, trial_end=NOW() + timedelta(days=5))
    await dodopayments._handle_subscription_active(_active_event("sub_paid_1", "pdt_month", user), db)
    assert trial.status == "expired"


# ── 3. 옛 구독 만료가 새 구독 회원을 무료로 내리지 않기 ─────────────────────

@pytest.mark.asyncio
async def test_old_sub_expiry_keeps_plan_when_new_sub_is_valid(db):
    user = await _user(db, plan="pro")
    old = await _sub(db, user, status="cancelled", auto_renewing=False, dodo_subscription_id="sub_old_exp",
                     expires_at=NOW() - timedelta(minutes=1))
    await _sub(db, user, billing_interval="annual", dodo_subscription_id="sub_new_exp",
               expires_at=NOW() + timedelta(days=360))

    await dodopayments._handle_subscription_expired(SimpleNamespace(subscription_id="sub_old_exp"), db)

    assert old.status == "expired"
    assert user.plan == "pro"


@pytest.mark.asyncio
async def test_last_sub_expiry_still_downgrades(db):
    user = await _user(db, plan="pro")
    await _sub(db, user, status="cancelled", auto_renewing=False, dodo_subscription_id="sub_only",
               expires_at=NOW() - timedelta(minutes=1))
    await dodopayments._handle_subscription_expired(SimpleNamespace(subscription_id="sub_only"), db)
    assert user.plan == "free"


@pytest.mark.asyncio
async def test_expiry_keeps_admin_granted_plan(db):
    user = await _user(db, plan="pro_plus", admin_plan_override=True)
    await _sub(db, user, status="cancelled", auto_renewing=False, dodo_subscription_id="sub_admin",
               expires_at=NOW() - timedelta(minutes=1))
    await dodopayments._handle_subscription_expired(SimpleNamespace(subscription_id="sub_admin"), db)
    assert user.plan == "pro_plus"


# ── 4. 관리자가 켠 등급 표시 ──────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_my_subscription_says_admin_granted(db):
    user = await _user(db, plan="pro_plus", admin_plan_override=True)
    res = await subs_router.get_my_subscription(current_user=user, db=db)
    assert res == {"plan": "free", "status": "free", "admin_granted": True}

    paid = await _user(db, plan="pro")
    await _sub(db, paid)
    res = await subs_router.get_my_subscription(current_user=paid, db=db)
    assert res["admin_granted"] is False and res["platform"] == "dodopayments"
