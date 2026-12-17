"""scripts/fix_dodo_cancelled_subscriptions.py (웹 구독 기록 한 번 정리) 테스트.

실제 결제사 대신 가짜 Dodo(test_dodo_cancel._FakeDodo)를 쓴다.
"""
import importlib.util
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone

import pytest

from backend.app.models.subscription import PaymentHistory, Subscription
from backend.app.models.user import User
from backend.app.services import dodo_cancel
from backend.tests.test_dodo_cancel import _FakeDodo, _live

_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "fix_dodo_cancelled_subscriptions.py")
_spec = importlib.util.spec_from_file_location("fix_dodo_cancelled_subscriptions", _PATH)
fix = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = fix  # dataclass 가 자기 모듈을 찾을 수 있게
_spec.loader.exec_module(fix)

NOW = lambda: datetime.now(timezone.utc)  # noqa: E731


@pytest.fixture
def dodo(monkeypatch, db):
    """가짜 Dodo 를 끼우고, 스크립트의 행마다 commit 을 flush 로 바꾼다(테스트 격리)."""
    monkeypatch.setattr(db, "commit", db.flush)

    def make(states, **kw):
        fake = _FakeDodo(states, **kw)
        monkeypatch.setattr(dodo_cancel, "_client", lambda: fake)
        return fake.subscriptions
    return make


async def _user(db, plan="pro", **kw):
    u = User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4().hex[:10]}", plan=plan, **kw)
    db.add(u)
    await db.flush()
    return u


async def _sub(db, user, dodo_id, **kw):
    fields = dict(user_id=user.id, plan="pro", status="cancelled", platform="dodopayments", amount=699,
                  billing_interval="monthly", auto_renewing=True, dodo_subscription_id=dodo_id,
                  expires_at=NOW() + timedelta(days=10), next_billing_at=NOW() + timedelta(days=10))
    fields.update(kw)
    s = Subscription(**fields)
    db.add(s)
    await db.flush()
    return s


async def _self_cancelled(db, user, dodo_id, **kw):
    """활성화 버그 모양: cancelled_at 과 started_at 이 같은 순간."""
    t = NOW() - timedelta(days=20)
    return await _sub(db, user, dodo_id, started_at=t, cancelled_at=t, **kw)


def _by_dodo(findings):
    return {f.dodo_id: f for f in findings}


# ── 미리보기 ─────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_preview_classifies_and_changes_nothing(db, dodo):
    nb = NOW() + timedelta(days=11)
    fake = dodo({
        "d_self": _live(next_billing_date=nb),
        "d_old": _live(next_billing_date=nb),
        "d_sched": dict(status="active", cancel_at_next_billing_date=True, next_billing_date=nb),
        "d_gone": _live(next_billing_date=nb),
        "d_hold": dict(status="on_hold", cancel_at_next_billing_date=False, next_billing_date=nb),
    })
    u = await _user(db)
    s_self = await _self_cancelled(db, u, "d_self")
    s_old = await _sub(db, u, "d_old", cancelled_at=NOW() - timedelta(days=40), started_at=NOW() - timedelta(days=70))
    await _sub(db, u, "d_sched", cancelled_at=NOW() - timedelta(days=2), started_at=NOW() - timedelta(days=9))
    await _sub(db, u, "d_hold", cancelled_at=NOW() - timedelta(days=2), started_at=NOW() - timedelta(days=9))
    await _sub(db, u, "d_unknown", cancelled_at=NOW() - timedelta(days=2), started_at=NOW() - timedelta(days=9))
    gone = await _user(db, status="deleted")
    await _sub(db, gone, "d_gone", status="active")
    # 대상이 아닌 행: Dodo 확인을 받은 해지, 정상 active
    await _sub(db, u, "d_confirmed", auto_renewing=False, cancelled_at=NOW())
    await _sub(db, u, "d_active", status="active")

    f = _by_dodo(await fix.run(db))

    assert set(f) == {"d_self", "d_old", "d_sched", "d_hold", "d_unknown", "d_gone"}
    assert (f["d_self"].kind, f["d_self"].action) == (fix.SELF_CANCELLED, fix.RESTORE)
    assert (f["d_old"].kind, f["d_old"].action) == (fix.DB_ONLY_CANCEL, fix.DODO_PERIOD_END)
    assert f["d_sched"].action == fix.CONFIRM
    assert f["d_hold"].action == fix.MANUAL and f["d_unknown"].action == fix.MANUAL
    assert (f["d_gone"].kind, f["d_gone"].action) == (fix.DELETED_ACCOUNT, fix.DODO_NOW)
    assert all(x.result in ("미리보기", "건너뜀") for x in f.values())
    assert fake.updates == []  # Dodo 는 읽기만
    assert s_self.status == "cancelled" and s_old.auto_renewing is True  # DB 그대로


# ── --apply ─────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_apply_restores_self_cancelled_sub_and_plan(db, dodo):
    nb = NOW() + timedelta(days=11)
    fake = dodo({"d_self": _live(next_billing_date=nb)})
    u = await _user(db, plan="free")  # 어떤 이유로 등급이 free 로 떨어진 경우
    s = await _self_cancelled(db, u, "d_self", expires_at=NOW() + timedelta(days=5))

    f = _by_dodo(await fix.run(db, apply=True))["d_self"]

    assert f.result == "적용함"
    assert s.status == "active" and s.cancelled_at is None and s.auto_renewing is True
    assert s.expires_at == nb and s.next_billing_at == nb
    assert u.plan == "pro"
    assert fake.updates == []


@pytest.mark.asyncio
async def test_apply_marks_confirmed_when_dodo_already_ended_or_scheduled(db, dodo):
    dodo({
        "d_ended": dict(status="cancelled", cancel_at_next_billing_date=False, next_billing_date=None),
        "d_sched": dict(status="active", cancel_at_next_billing_date=True, next_billing_date=None),
    })
    u = await _user(db)
    a = await _sub(db, u, "d_ended", cancelled_at=NOW() - timedelta(days=3))
    b = await _self_cancelled(db, u, "d_sched")

    await fix.run(db, apply=True)

    assert a.status == "cancelled" and a.auto_renewing is False
    assert b.status == "cancelled" and b.auto_renewing is False  # 이제 갱신 웹훅이 되살리지 않는 '확인된 해지'


@pytest.mark.asyncio
async def test_db_only_cancel_needs_flag_then_cancels_at_dodo_and_reports_refund(db, dodo):
    fake = dodo({"d_old": _live(next_billing_date=NOW() + timedelta(days=11))})
    u = await _user(db)
    cancelled_at = NOW() - timedelta(days=40)
    s = await _sub(db, u, "d_old", cancelled_at=cancelled_at, started_at=NOW() - timedelta(days=70))
    db.add(PaymentHistory(user_id=u.id, subscription_id=s.id, amount=699, currency="USD", status="success",
                          platform="dodopayments", pg_transaction_id="pay_before",
                          created_at=cancelled_at - timedelta(days=5)))
    db.add(PaymentHistory(user_id=u.id, subscription_id=s.id, amount=699, currency="USD", status="success",
                          platform="dodopayments", pg_transaction_id="pay_after",
                          created_at=cancelled_at + timedelta(days=10)))
    await db.flush()

    f = _by_dodo(await fix.run(db, apply=True))["d_old"]
    assert f.result.startswith("대기") and fake.updates == [] and s.auto_renewing is True
    assert (f.charges_after_cancel, f.charged_amount_after_cancel) == (1, 699)  # 해지 뒤 결제 1건 → 환불 검토

    f = _by_dodo(await fix.run(db, apply=True, cancel_at_dodo=True))["d_old"]
    assert f.result == "적용함"
    assert fake.updates == [("d_old", {"cancel_at_next_billing_date": True})]
    assert s.status == "cancelled" and s.auto_renewing is False


@pytest.mark.asyncio
async def test_deleted_account_is_cancelled_now_at_dodo(db, dodo):
    fake = dodo({"d_gone": _live(next_billing_date=NOW() + timedelta(days=11))})
    gone = await _user(db, status="deleted")
    s = await _sub(db, gone, "d_gone", status="active")

    f = _by_dodo(await fix.run(db, apply=True, cancel_at_dodo=True))["d_gone"]

    assert f.result == "적용함"
    assert fake.updates == [("d_gone", {"status": "cancelled"})]
    assert s.status == "cancelled" and s.auto_renewing is False and s.expires_at <= NOW()


@pytest.mark.asyncio
async def test_deleted_account_with_id_unknown_to_dodo_only_ends_our_row(db, dodo):
    fake = dodo({})
    gone = await _user(db, status="deleted")
    s = await _sub(db, gone, "d_gone404", status="active")

    f = _by_dodo(await fix.run(db, apply=True))["d_gone404"]

    assert f.action == fix.END_DELETED and f.result == "적용함"
    assert fake.updates == [] and s.status == "cancelled" and s.auto_renewing is False


@pytest.mark.asyncio
async def test_dodo_write_failure_changes_that_row_only(db, dodo):
    fake = dodo({"d_old": _live(next_billing_date=None), "d_self": _live(next_billing_date=None)},
                ignore_updates=True)  # Dodo 가 해지를 확인해 주지 않음
    u = await _user(db)
    old = await _sub(db, u, "d_old", cancelled_at=NOW() - timedelta(days=40), started_at=NOW() - timedelta(days=70))
    selfc = await _self_cancelled(db, u, "d_self")

    f = _by_dodo(await fix.run(db, apply=True, cancel_at_dodo=True))

    assert f["d_old"].result.startswith("실패") and old.auto_renewing is True
    assert f["d_self"].result == "적용함" and selfc.status == "active"  # 다른 행은 계속 처리


@pytest.mark.asyncio
async def test_second_run_has_nothing_left(db, dodo):
    dodo({"d_self": _live(next_billing_date=None), "d_old": _live(next_billing_date=None)})
    u = await _user(db)
    await _self_cancelled(db, u, "d_self")
    await _sub(db, u, "d_old", cancelled_at=NOW() - timedelta(days=40), started_at=NOW() - timedelta(days=70))

    await fix.run(db, apply=True, cancel_at_dodo=True)
    again = await fix.run(db, apply=True, cancel_at_dodo=True)

    assert again == []


@pytest.mark.asyncio
async def test_only_filter_and_flag_rules(db, dodo):
    fake = dodo({"d_a": _live(next_billing_date=None), "d_b": _live(next_billing_date=None)})
    u = await _user(db)
    await _self_cancelled(db, u, "d_a")
    b = await _self_cancelled(db, u, "d_b")

    f = await fix.run(db, apply=True, only=["d_a"])
    assert [x.dodo_id for x in f] == ["d_a"] and b.status == "cancelled"
    assert fake.retrieved == ["d_a"]

    with pytest.raises(ValueError):
        await fix.run(db, cancel_at_dodo=True)
    with pytest.raises(SystemExit):
        fix._parse(["--cancel-at-dodo"])
