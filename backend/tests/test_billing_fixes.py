"""결제·해지·구매 복원 점검(2026-12-12)에서 찾은 문제들의 회귀 테스트.

1. 웹(Dodo) 해지가 우리 DB 만 바꾸고 결제사 자동 결제는 그대로 둬서, 해지 뒤에도 돈이 나갔다.
2. 평생 이용권 '다운그레이드'를 누르면 평생권이 바로 사라졌다.
3. 앱 연간·평생 결제가 'pro_annual' 같은 값을 DB 에 넣으려다 제약 위반으로 실패했다.
4. 구매 복원이 스토어 상태를 무시하고 무조건 active 로 바꿨고, 우리 기록이 없으면 404 였다.
5. 구글 알림 RECOVERED·RESTARTED·REVOKED 를 몰라서 무시했다 (환불받아도 Pro 유지 등).
6. 애플 알림: 자동 갱신 끔/켬 무시, 유예 기간에 바로 만료, 루트 인증서를 이름만 보고 믿음, ES256 서명 형식 오류.
7. 가입자·구독자 수를 한 번에 볼 관리자 API.
"""
import base64
import json
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import func, select

from backend.app.models.subscription import PaymentHistory, Subscription
from backend.app.models.user import User
from backend.app.routers import store_subscriptions as store_router
from backend.app.routers import subscriptions as subs_router
from backend.app.routers.billing_report import billing_summary
from backend.app.services import apple_storekit
from backend.app.services.subscription_service import activate_store_subscription, handle_store_event

NOW = lambda: datetime.now(timezone.utc)  # noqa: E731


async def _user(db, plan="free", **kw):
    user = User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4().hex[:10]}", plan=plan, **kw)
    db.add(user)
    await db.flush()
    return user


async def _sub(db, user, **kw):
    fields = dict(user_id=user.id, plan="pro", status="active", platform="android", amount=699,
                  auto_renewing=True, expires_at=NOW() + timedelta(days=20))
    fields.update(kw)
    sub = Subscription(**fields)
    db.add(sub)
    await db.flush()
    return sub


async def _payments(db, sub):
    return (await db.execute(select(func.count()).select_from(PaymentHistory)
                             .where(PaymentHistory.subscription_id == sub.id))).scalar_one()


# ── 1·2. 웹 해지 ──────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_web_cancel_stops_dodo_billing(db, monkeypatch):
    calls = []

    async def fake_cancel(dodo_id):
        calls.append(dodo_id)

    monkeypatch.setattr(subs_router, "_dodo_cancel_at_period_end", fake_cancel)
    user = await _user(db, plan="pro")
    sub = await _sub(db, user, platform="dodopayments", dodo_subscription_id="sub_dodo_1")

    res = await subs_router.cancel_subscription(subs_router.CancelBody(), current_user=user, db=db)

    assert calls == ["sub_dodo_1"]
    assert res["status"] == "cancelled"
    assert sub.status == "cancelled" and sub.auto_renewing is False
    assert user.plan == "pro"  # 이미 낸 기간(20일)은 계속 쓴다


@pytest.mark.asyncio
async def test_web_cancel_dodo_error_changes_nothing(db, monkeypatch):
    async def boom(_):
        raise RuntimeError("dodo down")

    monkeypatch.setattr(subs_router, "_dodo_cancel_at_period_end", boom)
    user = await _user(db, plan="pro")
    sub = await _sub(db, user, platform="dodopayments", dodo_subscription_id="sub_dodo_2")

    with pytest.raises(HTTPException) as e:
        await subs_router.cancel_subscription(subs_router.CancelBody(), current_user=user, db=db)
    assert e.value.status_code == 502
    assert sub.status == "active" and sub.auto_renewing is True


@pytest.mark.asyncio
async def test_lifetime_cancel_is_refused_and_keeps_access(db):
    user = await _user(db, plan="pro_plus")
    sub = await _sub(db, user, plan="pro_plus", platform="dodopayments", billing_interval="lifetime",
                     expires_at=None, auto_renewing=False, dodo_subscription_id="sub_life")
    with pytest.raises(HTTPException) as e:
        await subs_router.cancel_subscription(subs_router.CancelBody(), current_user=user, db=db)
    assert e.value.status_code == 409
    assert sub.status == "active" and user.plan == "pro_plus"


# ── 3. 앱 연간·평생 결제 ──────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_store_annual_purchase_saves_base_plan_and_interval(db):
    user = await _user(db)
    sub = await activate_store_subscription(
        user_id=user.id, platform="android", product_id="com.wewantpeace.proplus_annual",
        transaction_id="GPA.annual-1", original_transaction_id="tok_annual_1",
        expires_at=NOW() + timedelta(days=365), auto_renewing=True, raw_response={}, db=db,
    )
    await db.flush()
    assert sub.plan == "pro_plus" and sub.billing_interval == "annual" and sub.amount == 8999
    assert user.plan == "pro_plus"
    assert await _payments(db, sub) == 1


# ── 4. 구매 복원 ──────────────────────────────────────────────────────────────

def _google_ok(monkeypatch, **over):
    result = {"valid": True, "product_id": "com.wewantpeace.pro_monthly",
              "expiry_time": (NOW() + timedelta(days=12)).isoformat().replace("+00:00", "Z"),
              "auto_renewing": True, "order_id": "GPA.restore-1", "canceled": False,
              "in_free_trial": False, "raw": {}}
    result.update(over)

    async def fake_verify(_pkg, _token):
        return result

    import backend.app.services.google_play_billing as gpb
    monkeypatch.setattr(gpb, "verify_subscription", fake_verify)


@pytest.mark.asyncio
async def test_restore_without_our_record_creates_subscription(db, monkeypatch):
    _google_ok(monkeypatch)
    user = await _user(db)
    res = await store_router.restore_purchase(
        store_router.RestoreBody(platform="android", purchase_token="tok_restore_new"), current_user=user, db=db)
    assert res["status"] == "ok" and res["plan"] == "pro"
    assert user.plan == "pro"
    sub = (await db.execute(select(Subscription).where(
        Subscription.store_original_transaction_id == "tok_restore_new"))).scalar_one()
    assert sub.user_id == user.id and sub.status == "active"


@pytest.mark.asyncio
async def test_restore_keeps_cancel_scheduled_state_and_updates_expiry(db, monkeypatch):
    _google_ok(monkeypatch, canceled=True, auto_renewing=False)
    user = await _user(db)
    old = await _sub(db, user, status="expired", store_original_transaction_id="tok_restore_c",
                     expires_at=NOW() - timedelta(days=1))
    res = await store_router.restore_purchase(
        store_router.RestoreBody(platform="android", purchase_token="tok_restore_c"), current_user=user, db=db)
    assert res["subscription_status"] == "cancelled"  # 예전엔 무조건 active
    assert old.status == "cancelled" and old.expires_at > NOW()
    assert user.plan == "pro"


@pytest.mark.asyncio
async def test_restore_refuses_someone_elses_purchase(db, monkeypatch):
    _google_ok(monkeypatch)
    owner = await _user(db, plan="pro")
    await _sub(db, owner, store_original_transaction_id="tok_restore_owned")
    other = await _user(db)
    with pytest.raises(HTTPException) as e:
        await store_router.restore_purchase(
            store_router.RestoreBody(platform="android", purchase_token="tok_restore_owned"),
            current_user=other, db=db)
    assert e.value.status_code == 403
    assert other.plan == "free"


@pytest.mark.asyncio
async def test_restore_of_ended_subscription_is_refused(db, monkeypatch):
    _google_ok(monkeypatch, valid=False)
    user = await _user(db)
    with pytest.raises(HTTPException) as e:
        await store_router.restore_purchase(
            store_router.RestoreBody(platform="android", purchase_token="tok_restore_dead"), current_user=user, db=db)
    assert e.value.status_code == 400


# ── 5. 구글 알림 ──────────────────────────────────────────────────────────────

async def _event(db, token, event_type, **kw):
    args = dict(platform="android", event_type=event_type, original_transaction_id=token,
                transaction_id=kw.pop("tx", "GPA.e"), product_id="com.wewantpeace.pro_monthly",
                expires_at=kw.pop("expires_at", NOW() + timedelta(days=30)),
                auto_renewing=kw.pop("auto_renewing", True), raw_payload={}, db=db)
    return await handle_store_event(**args)


@pytest.mark.asyncio
async def test_google_revoked_removes_access(db):
    user = await _user(db, plan="pro")
    sub = await _sub(db, user, store_original_transaction_id="tok_revoke")
    res = await _event(db, "tok_revoke", "REVOKED")
    assert res["status"] == "ok"
    assert sub.status == "expired" and user.plan == "free"


@pytest.mark.asyncio
async def test_google_restarted_reactivates_without_payment(db):
    user = await _user(db, plan="pro")
    sub = await _sub(db, user, status="cancelled", auto_renewing=False, cancelled_at=NOW(),
                     store_original_transaction_id="tok_restart")
    await _event(db, "tok_restart", "RESTARTED")
    assert sub.status == "active" and sub.auto_renewing is True and sub.cancelled_at is None
    assert await _payments(db, sub) == 0


@pytest.mark.asyncio
async def test_google_hold_then_recovered(db):
    user = await _user(db, plan="pro")
    sub = await _sub(db, user, store_original_transaction_id="tok_hold")
    await _event(db, "tok_hold", "ON_HOLD", auto_renewing=False)
    assert sub.status == "billing_retry" and user.plan == "free"
    await _event(db, "tok_hold", "RECOVERED", tx="GPA.hold..1")
    assert sub.status == "active" and user.plan == "pro"
    assert await _payments(db, sub) == 1


@pytest.mark.asyncio
async def test_refund_keeps_plan_when_another_paid_sub_exists(db):
    user = await _user(db, plan="pro_plus")
    refunded = await _sub(db, user, store_original_transaction_id="tok_ref_a")
    await _sub(db, user, plan="pro_plus", platform="dodopayments", dodo_subscription_id="sub_keep")
    await _event(db, "tok_ref_a", "REFUND")
    assert refunded.status == "expired" and user.plan == "pro_plus"


# ── 6. 애플 알림 ──────────────────────────────────────────────────────────────

def test_apple_event_mapping():
    m = store_router._apple_event_type
    assert m("DID_CHANGE_RENEWAL_STATUS", "AUTO_RENEW_DISABLED") == "CANCELED"
    assert m("DID_CHANGE_RENEWAL_STATUS", "AUTO_RENEW_ENABLED") == "RESTARTED"
    assert m("DID_FAIL_TO_RENEW", "GRACE_PERIOD") == "IN_GRACE_PERIOD"
    assert m("DID_FAIL_TO_RENEW", "") == "ON_HOLD"
    assert m("GRACE_PERIOD_EXPIRED", "") == "EXPIRED"
    assert m("DID_RENEW", "") == "DID_RENEW"


def _make_jws(payload: dict):
    """자체 루트 → 리프 체인으로 서명한 ES256 JWS 와 루트 인증서를 만든다 (서명은 r||s 64바이트)."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
    from cryptography.x509.oid import NameOID

    def name(cn):
        return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn),
                          x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Apple Inc.")])

    now = datetime.now(timezone.utc)
    root_key = ec.generate_private_key(ec.SECP256R1())
    root = (x509.CertificateBuilder().subject_name(name("Apple Root CA - G3")).issuer_name(name("Apple Root CA - G3"))
            .public_key(root_key.public_key()).serial_number(1).not_valid_before(now - timedelta(days=1))
            .not_valid_after(now + timedelta(days=1)).sign(root_key, hashes.SHA256()))
    leaf_key = ec.generate_private_key(ec.SECP256R1())
    leaf = (x509.CertificateBuilder().subject_name(name("leaf")).issuer_name(root.subject)
            .public_key(leaf_key.public_key()).serial_number(2).not_valid_before(now - timedelta(days=1))
            .not_valid_after(now + timedelta(days=1)).sign(root_key, hashes.SHA256()))

    def b64u(b):
        return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

    x5c = [base64.b64encode(c.public_bytes(serialization.Encoding.DER)).decode() for c in (leaf, root)]
    header = b64u(json.dumps({"alg": "ES256", "x5c": x5c}).encode())
    body = b64u(json.dumps(payload).encode())
    der = leaf_key.sign(f"{header}.{body}".encode(), ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der)
    sig = b64u(r.to_bytes(32, "big") + s.to_bytes(32, "big"))
    return f"{header}.{body}.{sig}", root


def test_apple_jws_rejects_fake_root_named_apple():
    jws, _root = _make_jws({"notificationType": "DID_RENEW"})
    assert apple_storekit._verify_apple_jws(jws) is None


def test_apple_jws_accepts_raw_es256_signature_from_trusted_root(monkeypatch):
    from cryptography.hazmat.primitives import hashes
    jws, root = _make_jws({"notificationType": "DID_RENEW"})
    monkeypatch.setattr(apple_storekit, "TRUSTED_APPLE_ROOT_SHA256", {root.fingerprint(hashes.SHA256())})
    assert apple_storekit._verify_apple_jws(jws) == {"notificationType": "DID_RENEW"}


# ── 7. 가입자·구독자 현황 ─────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_billing_summary_counts_and_checks(db):
    admin = await _user(db, role="admin") if hasattr(User, "role") else await _user(db)
    before = await billing_summary(admin=admin, db=db)

    paid = await _user(db, plan="pro")
    s1 = await _sub(db, paid, platform="android", store_original_transaction_id="tok_sum_1")
    db.add(PaymentHistory(user_id=paid.id, subscription_id=s1.id, amount=699, currency="USD",
                          status="success", platform="android", pg_transaction_id="GPA.sum-1"))
    cancel_sched = await _user(db, plan="pro_plus")
    await _sub(db, cancel_sched, plan="pro_plus", platform="dodopayments", status="cancelled",
               auto_renewing=False, billing_interval="annual", dodo_subscription_id="sub_sum")
    trial = await _user(db, plan="pro")
    await _sub(db, trial, platform="trial", status="trial", amount=0, trial_start=NOW(),
               trial_end=NOW() + timedelta(days=7), expires_at=NOW() + timedelta(days=7))
    promo = await _user(db, plan="pro_plus")
    await _sub(db, promo, plan="pro_plus", platform="promo:THREADS", amount=0, auto_renewing=False)
    ghost = await _user(db, plan="pro")  # 등급만 유료, 구독 없음
    unpaid_free = await _user(db, plan="free")
    await _sub(db, unpaid_free, platform="ios", store_original_transaction_id="tok_sum_2")
    await db.flush()

    after = await billing_summary(admin=admin, db=db)
    sn, sb = after["subscribers_now"], before["subscribers_now"]
    assert sn["paid"] - sb["paid"] == 3  # android, dodo(해지 예약), ios(등급 free)
    assert sn["trial"] - sb["trial"] == 1
    assert sn["promo"] - sb["promo"] == 1
    assert sn["paid_by_state"].get("cancel_scheduled", 0) - sb["paid_by_state"].get("cancel_scheduled", 0) == 1
    assert sn["paid_by_interval"].get("annual", 0) - sb["paid_by_interval"].get("annual", 0) == 1
    assert after["users"]["total"] - before["users"]["total"] == 6
    assert str(ghost.id) in after["checks"]["plan_without_subscription"]["sample_user_ids"]
    assert str(unpaid_free.id) in after["checks"]["paid_but_free"]["sample_user_ids"]
    assert after["last_30d"]["new_paid_users"] - before["last_30d"]["new_paid_users"] == 1
