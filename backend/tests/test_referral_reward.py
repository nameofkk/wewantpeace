"""친구 추천 보상: 3명 가입마다 추천인 Pro 30일 (PRD), 가입한 친구는 Pro 7일, 예전 보상은 그대로."""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import text

from backend.app.models.user import User
from backend.app.services.referral import (
    MAX_REFERRAL_PRO_DAYS, apply_referral, extend_referral_pro, progress,
)
import backend.app.services.area_activation as area_activation

NOW = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def _no_area_sync(monkeypatch):
    async def noop(*a, **k):
        return None
    monkeypatch.setattr(area_activation, "sync_area_activation", noop)


async def _ensure_table(db):
    # 운영 DB 는 0027 마이그레이션으로 만든다. 테스트 SQLite 에는 ORM 모델이 없어 직접 만든다.
    await db.execute(text("""
        CREATE TABLE IF NOT EXISTS referral_rewards (
            id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
            referrer_id TEXT NOT NULL, referee_id TEXT NOT NULL, code VARCHAR(12) NOT NULL,
            reward_type VARCHAR(32) NOT NULL DEFAULT 'pro_7d', rewarded_at TIMESTAMP,
            referee_activated_at TIMESTAMP, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """))


async def _user(db, plan="free", **kw):
    u = User(firebase_uid=f"r-{uuid.uuid4()}", plan=plan, **kw)
    db.add(u)
    await db.flush()
    return u


def _aw(dt):
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def test_extend_referral_pro():
    assert extend_referral_pro(None, 30, NOW) == NOW + timedelta(days=30)
    assert extend_referral_pro(NOW - timedelta(days=3), 30, NOW) == NOW + timedelta(days=30)
    assert extend_referral_pro(NOW + timedelta(days=10), 30, NOW) == NOW + timedelta(days=40)
    assert extend_referral_pro(NOW + timedelta(days=80), 30, NOW) == NOW + timedelta(days=MAX_REFERRAL_PRO_DAYS)


def test_progress():
    assert progress(0) == {"invites_per_reward": 3, "reward_days": 30, "toward_next": 0, "remaining_for_next": 3}
    assert progress(2)["remaining_for_next"] == 1


@pytest.mark.asyncio
async def test_three_referrals_give_one_month(db):
    await _ensure_table(db)
    referrer = await _user(db, referral_code="ABCD1234")

    friends = [await _user(db) for _ in range(3)]
    assert await apply_referral(db, referrer, friends[0], "ABCD1234", NOW) is False
    assert await apply_referral(db, referrer, friends[1], "ABCD1234", NOW + timedelta(minutes=1)) is False
    # 1~2명일 때 추천인은 아직 보상 없음
    assert referrer.plan == "free" and referrer.referral_pro_expires_at is None

    assert await apply_referral(db, referrer, friends[2], "ABCD1234", NOW + timedelta(minutes=2)) is True
    assert referrer.plan == "pro"
    assert _aw(referrer.referral_pro_expires_at) == NOW + timedelta(minutes=2, days=30)

    # 가입한 친구는 각자 Pro 7일
    assert friends[0].plan == "pro" and friends[0].referred_by_code == "ABCD1234"
    assert _aw(friends[0].referral_pro_expires_at) == NOW + timedelta(days=7)

    rows = (await db.execute(text(
        "SELECT reward_type, rewarded_at FROM referral_rewards WHERE referrer_id = :r"
    ), {"r": str(referrer.id)})).all()
    assert len(rows) == 3 and all(r.reward_type == "pro_30d_per_3" and r.rewarded_at for r in rows)

    # 4번째 친구는 다음 묶음의 1명째: 보상 없이 진행 중
    f4 = await _user(db)
    assert await apply_referral(db, referrer, f4, "ABCD1234", NOW + timedelta(minutes=3)) is False
    assert _aw(referrer.referral_pro_expires_at) == NOW + timedelta(minutes=2, days=30)


@pytest.mark.asyncio
async def test_old_pro_7d_rewards_are_left_alone(db):
    await _ensure_table(db)
    referrer = await _user(db, referral_code="OLDRULE1")
    old_friends = [await _user(db) for _ in range(2)]
    for f in old_friends:
        await db.execute(text("""
            INSERT INTO referral_rewards (referrer_id, referee_id, code, reward_type, rewarded_at, created_at)
            VALUES (:r, :e, 'OLDRULE1', 'pro_7d', :t, :t)
        """), {"r": str(referrer.id), "e": str(f.id), "t": NOW - timedelta(days=60)})

    # 예전 보상 2줄이 있어도 새 규칙은 0명부터 센다
    f = await _user(db)
    assert await apply_referral(db, referrer, f, "OLDRULE1", NOW) is False
    old = (await db.execute(text(
        "SELECT COUNT(*) FROM referral_rewards WHERE referrer_id = :r AND reward_type = 'pro_7d' AND rewarded_at IS NOT NULL"
    ), {"r": str(referrer.id)})).scalar()
    assert old == 2
