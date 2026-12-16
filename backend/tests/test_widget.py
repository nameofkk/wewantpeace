"""/widget/snapshot, /widget/me — 위젯용 요약 API."""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient, ASGITransport

from backend.app.main import app
from backend.app.core.auth import get_current_user
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.user import User, UserArea
import backend.app.routers.widget as widget_router
from backend.app.routers.widget import clean_title, parse_countries


def _cluster(cc, title, hours_ago=1.0, verified=True, sources=3, flagged=False, active=True, title_ko=None):
    t = datetime.now(timezone.utc) - timedelta(hours=hours_ago)
    return IssueCluster(
        cluster_key=f"{cc}:{uuid.uuid4()}", geohash5="00000", topic="conflict", country_code=cc,
        title=title, title_ko=title_ko, event_count=3, severity=60, confidence=0.8, kscore=99.0,
        source_tiers=["A"], independent_sources=sources, first_event_at=t, last_event_at=t,
        window_start=t, window_end=t, is_active=active, is_verified=verified, is_flagged=flagged,
        lat=50.45, lon=30.52,
    )


async def _get(db, path, user=None):
    async def override_get_db():
        yield db

    app.dependency_overrides[widget_router.get_db] = override_get_db
    if user is not None:
        app.dependency_overrides[get_current_user] = lambda: user
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            return await c.get(path)
    finally:
        app.dependency_overrides.clear()


def test_parse_countries():
    assert parse_countries("ua, IR,,xx1,UA,usa") == ["UA", "IR"]
    assert parse_countries("A1,BB,CC,DD,EE,FF,GG") == ["BB", "CC", "DD", "EE", "FF"]
    assert parse_countries(None) == []


def test_clean_title():
    assert clean_title("BREAKING: Car explosion in central Kyiv.") == "Car explosion in central Kyiv"
    long = "word " * 40
    out = clean_title(long)
    assert len(out) <= 93 and out.endswith("...")


@pytest.mark.asyncio
async def test_snapshot_per_country(db):
    db.add_all([
        _cluster("UA", "Car explosion in central Kyiv, deaths reported", hours_ago=2),
        _cluster("UA", "Drone strike hits Kharkiv power station overnight", hours_ago=30),
        _cluster("UA", "Ukraine Conflict", hours_ago=0.5),                       # 자동 제목: 뒤로
        _cluster("UA", "Unconfirmed report of shelling near Odesa port", hours_ago=0.2,
                 verified=False, sources=1),                                      # 미확인: 뒤로
        _cluster("UA", "Old story that should not appear at all here", hours_ago=60),  # 48시간 밖
        _cluster("UA", "Flagged story that should never be shown here", flagged=True),
        _cluster("IR", "Tanker seized in the Strait of Hormuz by navy", hours_ago=5),
    ])
    await db.flush()

    res = await _get(db, "/widget/snapshot?countries=ua,IR,JP")
    assert res.status_code == 200
    body = res.json()
    assert [c["code"] for c in body["countries"]] == ["UA", "IR", "JP"]
    ua, ir, jp = body["countries"]
    assert ua["latest"]["title"] == "Car explosion in central Kyiv, deaths reported"
    assert ua["latest"]["verified"] is True and ua["latest"]["sources"] == 3
    assert ua["latest"]["url"].startswith("https://www.wewantpeace.live/issues/")
    assert ua["verified_24h"] == 2  # 2시간 전 + 자동 제목(0.5시간 전). 30시간 전·미확인은 제외
    assert ir["latest"]["title"].startswith("Tanker seized")
    assert jp == {"code": "JP", "verified_24h": 0, "last_change_at": None, "latest": None}
    assert body["top"] == []
    assert body["updated_at"] is not None and body["next_refresh_sec"] == 900
    # 점수·좌표는 내보내지 않는다
    text = res.text
    for banned in ("kscore", "severity", "lat", "lon", "confidence"):
        assert f'"{banned}"' not in text


@pytest.mark.asyncio
async def test_snapshot_global_top_one_per_country(db):
    db.add_all([
        _cluster("UA", "Car explosion in central Kyiv, deaths reported", sources=9),
        _cluster("UA", "Second Ukrainian story with many outlets reporting", sources=8),
        _cluster("IR", "Tanker seized in the Strait of Hormuz by navy", sources=5),
        _cluster("SD", "Aid convoy blocked outside El Fasher for third day", sources=4),
        _cluster("MM", "Unverified claim about airstrike in Sagaing region", verified=False, sources=12),
    ])
    await db.flush()

    res = await _get(db, "/widget/snapshot")
    body = res.json()
    assert res.status_code == 200
    assert [t["country_code"] for t in body["top"]] == ["UA", "IR", "SD"]
    assert body["countries"] == []


@pytest.mark.asyncio
async def test_snapshot_korean_title(db):
    db.add(_cluster("KR", "Missile launch reported off the east coast today", title_ko="동해상 미사일 발사 보고"))
    await db.flush()
    res = await _get(db, "/widget/snapshot?countries=KR&lang=ko")
    assert res.json()["countries"][0]["latest"]["title"] == "동해상 미사일 발사 보고"


@pytest.mark.asyncio
async def test_widget_me_uses_followed_countries(db):
    user = User(firebase_uid=f"w-{uuid.uuid4()}", plan="free")
    db.add(user)
    await db.flush()
    db.add_all([
        UserArea(user_id=user.id, area_type="country", country_code="IR"),
        UserArea(user_id=user.id, area_type="country", country_code="UA", is_active=False),
        _cluster("IR", "Tanker seized in the Strait of Hormuz by navy"),
    ])
    await db.flush()

    res = await _get(db, "/widget/me", user=user)
    assert res.status_code == 200
    assert [c["code"] for c in res.json()["countries"]] == ["IR"]


@pytest.mark.asyncio
async def test_widget_me_requires_login(db):
    res = await _get(db, "/widget/me")
    assert res.status_code in (401, 403)
