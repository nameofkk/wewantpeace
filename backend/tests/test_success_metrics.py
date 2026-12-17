"""성공 지표(PRD 11장) 집계·열람 픽셀·관리자 API 테스트."""
import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import fakeredis.aioredis
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from backend.app.main import app
from backend.app.models.app_event import AppEvent
from backend.app.models.cluster_change_log import ClusterChangeLog
from backend.app.models.community import Report
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.subscription import PaymentHistory, Subscription
from backend.app.models.user import User, UserArea
import backend.app.routers.success_metrics as sm_router
from backend.app.core.auth import require_admin
from backend.app.services.success_metrics import (
    compute_success_metrics, week_windows,
)

UTC = timezone.utc
KST = timezone(timedelta(hours=9))
# 기준 시각: 2026-06-17(수) 12:00 KST → 이번 주 = 6/15(월)~, 지난주 = 6/8(월)~
NOW = datetime(2026, 6, 17, 3, 0, tzinfo=UTC)
LAST_WEEK = datetime(2026, 6, 9, 3, 0, tzinfo=UTC)   # 6/9(화) 12:00 KST
THIS_WEEK = datetime(2026, 6, 16, 3, 0, tzinfo=UTC)  # 6/16(화) 12:00 KST


def _user(created, **kw):
    return User(id=uuid.uuid4(), firebase_uid=f"fb-{uuid.uuid4()}", plan="free",
                status=kw.pop("status", "active"), created_at=created, last_active=created, **kw)


def _ev(name, when, uid=None, sid=None, props=None, platform="web"):
    return AppEvent(name=name, created_at=when, user_id=uid, session_id=sid, props=props, platform=platform)


def _cluster(created, verified=False, first=None):
    return IssueCluster(
        id=uuid.uuid4(), cluster_key=f"k-{uuid.uuid4()}", geohash5="u8vxn", title="t", topic="conflict",
        first_event_at=first or created, last_event_at=created,
        window_start=created, window_end=created, created_at=created, updated_at=created,
        is_verified=verified,
    )


def _week(res, label):
    return next(w for w in res["weeks"] if w["week_start"] == label)


def test_week_windows_kst_monday():
    ws = week_windows(NOW, 3)
    assert [w.label for w in ws] == ["2026-06-01", "2026-06-08", "2026-06-15"]
    assert ws[-1].start == datetime(2026, 6, 14, 15, 0, tzinfo=UTC)  # 6/15 0시 KST
    assert ws[-1].iso_week_key == "2026-W25"
    # 일요일 밤 11시 KST 는 아직 그 주
    sun = datetime(2026, 6, 21, 23, 0, tzinfo=KST)
    assert week_windows(sun, 1)[0].label == "2026-06-15"


@pytest.mark.asyncio
async def test_north_star_counts_people_and_merges_sessions(db):
    u = _user(LAST_WEEK - timedelta(days=30))
    db.add(u)
    await db.flush()
    db.add_all([
        # 같은 사람이 같은 주에 여러 번 → 1명
        _ev("caught_up", THIS_WEEK, uid=u.id, sid="s-u"),
        _ev("caught_up", THIS_WEEK + timedelta(hours=1), uid=u.id, sid="s-u"),
        # 로그인 전 같은 브라우저(s-u)로 본 것 → 같은 사람으로 합침
        _ev("caught_up", THIS_WEEK - timedelta(hours=2), sid="s-u"),
        # 다른 익명 2명
        _ev("caught_up", THIS_WEEK, sid="anon-1"),
        _ev("caught_up", THIS_WEEK, sid="anon-2"),
        # 백필·누군지 모를 이벤트는 뺌
        _ev("caught_up", THIS_WEEK, sid="backfill"),
        _ev("caught_up", THIS_WEEK),
        # 지난주 1명
        _ev("caught_up", LAST_WEEK, sid="anon-1"),
    ])
    await db.flush()
    res = await compute_success_metrics(db, NOW, weeks=2)
    assert _week(res, "2026-06-15")["north_star"] == {"caught_up_people": 3, "logged_in": 1, "anonymous": 2}
    assert _week(res, "2026-06-08")["north_star"]["caught_up_people"] == 1
    assert _week(res, "2026-06-15")["in_progress"] is True


@pytest.mark.asyncio
async def test_first_experience_and_retention(db):
    a = _user(LAST_WEEK)                  # 24시간 안에 팔로우 + 3일째 재방문
    b = _user(LAST_WEEK)                  # 이벤트로만 팔로우(나중에 지움), 재방문 없음
    c = _user(LAST_WEEK)                  # 이틀 뒤 팔로우 → 첫 경험 아님
    gone = _user(LAST_WEEK, status="deleted")
    db.add_all([a, b, c, gone])
    await db.flush()
    db.add_all([
        UserArea(user_id=a.id, area_type="country", country_code="UA", created_at=LAST_WEEK + timedelta(hours=1)),
        UserArea(user_id=c.id, area_type="country", country_code="IR", created_at=LAST_WEEK + timedelta(days=2)),
        _ev("watch_country_add", LAST_WEEK + timedelta(minutes=5), uid=b.id),
        _ev("daily_active", LAST_WEEK, uid=a.id),                      # 가입 당일은 재방문 아님
        _ev("daily_active", LAST_WEEK + timedelta(days=3), uid=a.id),  # 3일째
    ])
    await db.flush()
    res = await compute_success_metrics(db, NOW, weeks=2)
    w = _week(res, "2026-06-08")
    assert w["first_experience"] == {"new_users": 3, "followed_country_24h": 2, "rate": 66.7}
    # 6/9 가입 → 7일째(6/16)가 끝나야 판정. NOW=6/17 이라 판정 가능
    assert w["retention"]["d7"] == {"rate": 33.3, "cohort": 3, "returned": 1}
    # 30일은 아직 안 지남 → 분모 0 → None
    assert w["retention"]["d30"] == {"rate": None, "cohort": 0, "returned": 0}


@pytest.mark.asyncio
async def test_revenue_trial_conversion_annual_and_cancel(db):
    users = [_user(LAST_WEEK - timedelta(days=60)) for _ in range(4)]
    db.add_all(users)
    await db.flush()
    u1, u2, u3, u4 = users
    db.add_all([
        # 체험: 지난주 시작해 이번 주에 끝남, u1 은 결제함
        Subscription(user_id=u1.id, plan="pro", status="active", amount=699, platform="web",
                     started_at=THIS_WEEK, trial_start=LAST_WEEK, trial_end=THIS_WEEK,
                     billing_interval="annual", created_at=LAST_WEEK, updated_at=LAST_WEEK),
        Subscription(user_id=u2.id, plan="pro", status="expired", amount=699, platform="web",
                     started_at=LAST_WEEK, trial_start=LAST_WEEK, trial_end=THIS_WEEK,
                     created_at=LAST_WEEK, updated_at=LAST_WEEK),
        # 오래된 유료 구독: 이번 주에 해지
        Subscription(user_id=u3.id, plan="pro", status="cancelled", amount=699, platform="android",
                     started_at=LAST_WEEK - timedelta(days=40), cancelled_at=THIS_WEEK,
                     created_at=LAST_WEEK, updated_at=LAST_WEEK),
        # 프로모 무료 구독은 뺌
        Subscription(user_id=u4.id, plan="pro", status="active", amount=0, platform="promo:FREE",
                     started_at=THIS_WEEK, created_at=THIS_WEEK, updated_at=THIS_WEEK),
        PaymentHistory(user_id=u1.id, amount=6299, status="success", platform="web",
                       created_at=THIS_WEEK + timedelta(minutes=1)),
    ])
    await db.flush()
    res = await compute_success_metrics(db, NOW, weeks=2)
    last, this = _week(res, "2026-06-08")["revenue"], _week(res, "2026-06-15")["revenue"]
    assert last["trial_starts"] == 2
    assert this["trials_ended"] == 2 and this["trials_converted"] == 1 and this["trial_to_paid_rate"] == 50.0
    assert this["new_paid"] == 1 and this["annual_share"] == 100.0
    # 이번 주 시작에 살아 있던 유료: u2(지난주 시작, 체험 아님 표시), u3 → u3 만 해지
    assert this["cancelled"] == 1
    assert res["current"]["monthly_churn"]["cancelled"] == 1


@pytest.mark.asyncio
async def test_trust_corrections_unverified_reports(db):
    c1 = _cluster(THIS_WEEK - timedelta(hours=10), verified=True, first=THIS_WEEK - timedelta(hours=10))
    c2 = _cluster(THIS_WEEK)
    c3 = _cluster(THIS_WEEK)
    db.add_all([c1, c2, c3])
    await db.flush()
    t = THIS_WEEK.replace(second=5)
    db.add_all([
        # 같은 분에 제목+한글 제목 → 정정 1건, 10시간 걸림
        ClusterChangeLog(cluster_id=c1.id, field="title", reason="admin_edit", updated_by="admin", created_at=t),
        ClusterChangeLog(cluster_id=c1.id, field="title_ko", reason="admin_edit", updated_by="admin", created_at=t),
        # 시스템 재처리는 정정 아님
        ClusterChangeLog(cluster_id=c2.id, field="title", reason="reprocess", updated_by="system", created_at=t),
        Report(target_type="post", target_id="1", reason="spam", status="resolved",
               created_at=THIS_WEEK - timedelta(hours=4), reviewed_at=THIS_WEEK),
        Report(target_type="post", target_id="2", reason="spam", status="pending", created_at=THIS_WEEK),
    ])
    await db.flush()
    res = await compute_success_metrics(db, NOW, weeks=1)
    tr = res["weeks"][0]["trust"]
    assert tr["corrections"] == 1 and tr["correction_median_hours"] == 10.0
    assert tr["new_clusters"] == 3 and tr["unverified"] == 2 and tr["unverified_rate"] == 66.7
    assert tr["reports"] == 2 and tr["reports_handled"] == 1 and tr["report_median_hours"] == 4.0
    assert res["current"]["pending_reports"] >= 1


@pytest.mark.asyncio
async def test_acquisition_share_visits(db):
    db.add_all([
        _ev("share_landing", THIS_WEEK, sid="a", props={"channel": "x"}),
        _ev("share_landing", THIS_WEEK, sid="a", props={"channel": "x"}),
        _ev("share_landing", THIS_WEEK, sid="b", props={"channel": "reddit"}),
        _ev("share_landing", THIS_WEEK, sid="c"),
    ])
    await db.flush()
    acq = (await compute_success_metrics(db, NOW, weeks=1))["weeks"][0]["acquisition"]
    assert acq["search_clicks"] is None
    assert acq["share_card_visits"] == 3
    assert acq["share_card_visits_by_channel"] == {"reddit": 1, "unknown": 1, "x": 1}


# ── HTTP ─────────────────────────────────────────────────────────────────────

@pytest.fixture
async def client(db):
    async def override_get_db():
        yield db

    fake = fakeredis.aioredis.FakeRedis(decode_responses=True)
    app.dependency_overrides[sm_router.get_db] = override_get_db
    sm_router.limiter.enabled = False
    try:
        with patch.object(sm_router, "get_redis", return_value=fake):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
                yield c
    finally:
        sm_router.limiter.enabled = True
        app.dependency_overrides.clear()
        await fake.aclose()


@pytest.mark.asyncio
async def test_open_pixel_records_once_and_always_returns_gif(client, db):
    for _ in range(3):
        r = await client.get("/metrics/weekly/2026-W25/open.gif", params={"t": "abcDEF123456789-xyz"})
        assert r.status_code == 200 and r.headers["content-type"] == "image/gif"
        assert "no-store" in r.headers["cache-control"]
    # 잘못된 주 키·빈 토큰은 기록 없이 이미지만
    assert (await client.get("/metrics/weekly/latest/open.gif", params={"t": "x"})).status_code == 200
    assert (await client.get("/metrics/weekly/2026-W25/open.gif")).status_code == 200

    rows = (await db.execute(select(AppEvent).where(AppEvent.name == "email_open"))).scalars().all()
    assert len(rows) == 1
    assert rows[0].props == {"week": "2026-W25", "rid": "abcDEF123456"}
    assert rows[0].platform == "email"


@pytest.mark.asyncio
async def test_admin_endpoints_need_admin(client):
    assert (await client.get("/admin/metrics/success")).status_code in (401, 403)

    app.dependency_overrides[require_admin] = lambda: User(id=uuid.uuid4(), firebase_uid="a", role="admin")
    r = await client.get("/admin/metrics/success", params={"weeks": 4})
    assert r.status_code == 200
    body = r.json()
    assert len(body["weeks"]) == 4 and body["timezone"] == "Asia/Seoul"
    assert set(body["weeks"][0]) >= {"north_star", "first_experience", "retention", "email",
                                     "revenue", "trust", "acquisition"}
    assert (await client.get("/admin/metrics/success", params={"weeks": 99})).status_code == 422
    d = (await client.get("/admin/metrics/success/definitions")).json()
    assert {e["name"] for e in d["events_to_send"]} == {"caught_up", "share_landing", "watch_country_add"}
