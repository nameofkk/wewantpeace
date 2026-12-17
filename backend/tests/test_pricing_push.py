"""요금제 개편 알림 테스트: 도시+반경·여행 날짜 대상 고르기, 요약 대기열과 아침 발송, 업무용 팀 전달."""
import json
import uuid
from datetime import date, datetime, timedelta, timezone

import pytest

from backend.app.models.pricing import TeamWebhook, UserContact
from backend.app.models.user import UserArea, UserPushToken
from backend.tests.pricing_helpers import make_user

pytestmark = pytest.mark.asyncio
BUSAN = (35.1796, 129.0756)
SEOUL = (37.5665, 126.9780)


async def _with_token(db, user, tok):
    db.add(UserPushToken(user_id=user.id, fcm_token=tok, platform="web", status="active",
                         last_seen_at=datetime.now(timezone.utc)))
    await db.flush()


async def _radius(db, user, at, km=50, **kw):
    db.add(UserArea(user_id=user.id, area_type="radius", country_code="KR", lat=at[0], lon=at[1], radius_km=km,
                    notify_verified=True, **kw))
    await db.flush()


async def test_radius_and_date_targeting(db):
    from worker.push.push_service import _get_target_tokens_by_platform
    today = datetime.now(timezone.utc).date()
    near = await make_user(db, "pro", min_kscore=0)
    far = await make_user(db, "pro", min_kscore=0)
    country = await make_user(db, "free", min_kscore=0)
    later_trip = await make_user(db, "pro", min_kscore=0)
    now_trip = await make_user(db, "pro", min_kscore=0, alert_frequency="daily")
    free_daily = await make_user(db, "free", min_kscore=0, alert_frequency="daily")
    for u, tok in ((near, "t-near"), (far, "t-far"), (country, "t-country"), (later_trip, "t-later"),
                   (now_trip, "t-now"), (free_daily, "t-free")):
        await _with_token(db, u, tok)
    await _radius(db, near, BUSAN)
    await _radius(db, far, SEOUL)  # 부산에서 약 325km
    db.add(UserArea(user_id=country.id, area_type="country", country_code="KR", notify_verified=True))
    await _radius(db, later_trip, BUSAN, starts_on=today + timedelta(days=10), ends_on=today + timedelta(days=12))
    await _radius(db, now_trip, BUSAN, starts_on=today + timedelta(days=2), ends_on=today + timedelta(days=5))
    db.add(UserArea(user_id=free_daily.id, area_type="country", country_code="KR", notify_verified=True))
    await db.flush()

    res = await _get_target_tokens_by_platform("KR", False, 5.0, None, db, alert_kind="verified",
                                               lat=BUSAN[0] + 0.1, lon=BUSAN[1])
    got = {t.fcm_token: t for t in res.tokens}
    assert set(got) == {"t-near", "t-country", "t-now", "t-free"}
    assert got["t-now"].frequency == "daily" and got["t-now"].plan == "pro"
    assert got["t-free"].frequency == "instant"  # 무료는 저장값과 상관없이 바로

    # 좌표 없는 사건은 반경 장소에 보내지 않는다
    res = await _get_target_tokens_by_platform("KR", False, 5.0, None, db, alert_kind="verified")
    assert {t.fcm_token for t in res.tokens} == {"t-country", "t-free"}


async def test_summary_queue_and_morning_release(db, redis_mock):
    from worker.push.push_service import (
        DIGEST_BUFFER_KEY_PREFIX, SUMMARY_BUFFER_KEY_PREFIX, _queue_summary_for_users, _TokenInfo,
        release_due_summaries,
    )
    u = await make_user(db, "pro", alert_frequency="daily", tz="Asia/Seoul")
    ti = _TokenInfo("tok", "web", u.id, language="ko", tz_name="Asia/Seoul", plan="pro", frequency="daily")
    n = await _queue_summary_for_users([ti], {}, str(uuid.uuid4()), "Strike", "공격", "UA", 60, 5.0, "verified",
                                       redis_mock, verified=True)
    assert n == 1
    item = json.loads((await redis_mock.lrange(f"{SUMMARY_BUFFER_KEY_PREFIX}{u.id}", 0, -1))[0])
    assert item["summary"] == "daily" and item["verified"] is True

    # 서울 오후 3시: 아직
    afternoon = datetime(2026, 12, 14, 6, 0, tzinfo=timezone.utc)
    assert (await release_due_summaries(db, redis_mock, afternoon))["released_users"] == 0
    # 서울 아침 8시: 다이제스트 버퍼로 옮긴다
    morning = datetime(2026, 12, 14, 23, 0, tzinfo=timezone.utc)
    out = await release_due_summaries(db, redis_mock, morning)
    assert out == {"released_users": 1, "items": 1}
    assert await redis_mock.llen(f"{DIGEST_BUFFER_KEY_PREFIX}{u.id}") == 1
    assert await redis_mock.llen(f"{SUMMARY_BUFFER_KEY_PREFIX}{u.id}") == 0


async def test_summary_released_now_after_downgrade(db, redis_mock):
    """요금제가 무료로 내려가면 쌓인 요약은 다음 확인 때 바로 보낸다."""
    from worker.push.push_service import DIGEST_BUFFER_KEY_PREFIX, SUMMARY_BUFFER_KEY_PREFIX, release_due_summaries
    u = await make_user(db, "free", alert_frequency="weekly", tz="Asia/Seoul")
    await redis_mock.rpush(f"{SUMMARY_BUFFER_KEY_PREFIX}{u.id}", json.dumps({"cluster_id": "x"}))
    out = await release_due_summaries(db, redis_mock, datetime(2026, 12, 15, 3, tzinfo=timezone.utc))
    assert out["released_users"] == 1
    assert await redis_mock.llen(f"{DIGEST_BUFFER_KEY_PREFIX}{u.id}") == 1


async def test_in_app_notifications_cover_radius(db):
    from sqlalchemy import select
    from backend.app.models.notification import Notification
    from worker.push.push_service import save_in_app_notifications
    near = await make_user(db, "pro")
    far = await make_user(db, "pro")
    await _radius(db, near, BUSAN)
    await _radius(db, far, SEOUL)
    from backend.app.models.issue_cluster import IssueCluster
    t = datetime.now(timezone.utc)
    cl = IssueCluster(id=uuid.uuid4(), cluster_key="k", geohash5="wy7b1", topic="conflict", title="Port strike",
                      country_code="KR", lat=BUSAN[0], lon=BUSAN[1], first_event_at=t, last_event_at=t,
                      window_start=t, window_end=t, source_tiers=["A"])
    db.add(cl)
    await db.flush()
    cid = str(cl.id)
    n = await save_in_app_notifications(cid, "Port strike", "KR", "verified", db, lat=BUSAN[0], lon=BUSAN[1])
    assert n == 1
    rows = (await db.execute(select(Notification.user_id).where(Notification.cluster_id == uuid.UUID(cid)))).scalars().all()
    assert rows == [near.id]


async def test_business_team_forwarding(db, redis_mock, monkeypatch):
    from backend.app.services import pricing_mail, team_alerts
    from worker.push.push_service import _business_owners_for_event
    mails, hooks = [], []
    monkeypatch.setattr(pricing_mail, "send_team_alert_mail", lambda *a, **k: mails.append(a) or True)
    monkeypatch.setattr(team_alerts, "post_webhook", lambda url, payload: hooks.append((url, payload)) or "ok")

    biz = await make_user(db, "business", lang="ko", display_name="Acme")
    biz_no_team = await make_user(db, "business")
    pro = await make_user(db, "pro")
    for u in (biz, biz_no_team, pro):
        await _radius(db, u, BUSAN)
    db.add_all([
        UserContact(user_id=biz.id, kind="team", email="ops@acme.com", status="confirmed", token="tk1"),
        UserContact(user_id=biz.id, kind="team", email="new@acme.com", status="pending", token="tk2"),
        TeamWebhook(user_id=biz.id, kind="slack", url="https://hooks.slack.com/services/a/b/c"),
        UserContact(user_id=pro.id, kind="team", email="x@pro.com", status="confirmed", token="tk3"),
    ])
    await db.flush()

    owners = await _business_owners_for_event("KR", BUSAN[0], BUSAN[1], db)
    assert owners == [str(biz.id)]

    cluster = {"id": str(uuid.uuid4()), "title": "Port strike", "title_ko": "항구 공격", "country_code": "KR",
               "verified": True}
    out = await team_alerts.forward_team_alert(db, redis_mock, owners, cluster)
    assert out == {"owners": 1}
    assert len(mails) == 1 and mails[0][0] == "ops@acme.com" and mails[0][3] == "항구 공격"
    assert len(hooks) == 1 and "항구 공격" in hooks[0][1]["text"]
    # 같은 사건은 두 번 보내지 않는다
    await team_alerts.forward_team_alert(db, redis_mock, owners, cluster)
    assert len(mails) == 1 and len(hooks) == 1


async def test_daily_limits_follow_new_table():
    from worker.push.push_service import DAILY_PUSH_LIMITS
    assert DAILY_PUSH_LIMITS == {"free": 5, "pro": 50, "pro_plus": 50, "business": 200}
