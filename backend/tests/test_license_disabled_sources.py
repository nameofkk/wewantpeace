"""
약관상 상업 이용이 안 되는 데이터 소스를 끈 것 확인 (2026-12-13).

- OpenSky(GPS 교란), Cloudflare Radar(트래픽 이상): 수집 예약에서 빠지고, 태스크는 아무것도 안 함
- 남은 gps_jam·cf_anomaly 행: API(요약·매칭)와 교차검증에서 안 씀, /signals/gps-jam 없음
- Radio Free Asia RSS: 활성 상태여도 RSS 수집에서 건너뜀
- IODA(인터넷 단절): 서면 허락 전(IODA_COMMERCIAL_PERMISSION 없음)에는 수집·제공 안 함, 변수를 켜면 다시 나옴
"""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from backend.app.core.auth import get_current_user, get_db, get_optional_user
from backend.app.core.database import Base
from backend.app.main import app
from backend.app.core.data_licenses import active_signal_types, ioda_commercial_permitted
from backend.app.models.signal_point import SignalPoint
from backend.app.models.source_channel import SourceChannel
from backend.app.models.user import User, UserPreference
from worker.collector.feed_license import is_non_commercial_feed

DISABLED_TYPES = ("gps_jam", "cf_anomaly")


@pytest.fixture(autouse=True)
def _no_ioda_permission(monkeypatch):
    """기본은 운영과 같게 IODA 허락 없음. 켜는 테스트만 setenv 한다."""
    monkeypatch.delenv("IODA_COMMERCIAL_PERMISSION", raising=False)


def _grant_ioda(monkeypatch):
    monkeypatch.setenv("IODA_COMMERCIAL_PERMISSION", "true")


@pytest.fixture(scope="module")
async def test_engine():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def test_db(test_engine) -> AsyncSession:
    Session = async_sessionmaker(test_engine, expire_on_commit=False)
    async with Session() as session:
        async with session.begin():
            yield session
            await session.rollback()


def _signal(signal_type: str, *, cluster_id=None, hours_ago: float = 1.0) -> SignalPoint:
    now = datetime.now(timezone.utc)
    return SignalPoint(
        signal_type=signal_type,
        external_id=f"{signal_type}-{uuid.uuid4()}",
        lat=48.5,
        lon=35.2,
        country_code="UA",
        intensity=0.8,
        confidence=0.7,
        extra_data={},
        observed_at=now - timedelta(hours=hours_ago),
        collected_at=now - timedelta(hours=hours_ago),
        expires_at=now + timedelta(hours=12),
        matched_cluster_id=cluster_id,
    )


async def _pro_user(db) -> User:
    user = User(firebase_uid=f"uid-{uuid.uuid4()}", plan="pro")
    db.add(user)
    await db.flush()
    db.add(UserPreference(user_id=user.id))
    await db.flush()
    return user


def _client(db: AsyncSession, user: User | None):
    async def override_db():
        yield db

    async def override_user():
        return user

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_user
    app.dependency_overrides[get_optional_user] = override_user

    class Ctx:
        async def __aenter__(self):
            self._c = AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
            return await self._c.__aenter__()

        async def __aexit__(self, *a):
            await self._c.__aexit__(*a)
            app.dependency_overrides.clear()

    return Ctx()


# ── 수집 예약·태스크 ──────────────────────────────────────────────────────────

def test_beat_schedule_has_no_disabled_collectors():
    from worker.celery_app import app as celery_app

    tasks = {entry["task"] for entry in celery_app.conf.beat_schedule.values()}
    assert "worker.tasks.collect_gps_jam" not in tasks
    assert "worker.tasks.collect_cloudflare_radar" not in tasks
    # 남아 있는 시그널 수집은 그대로
    assert "worker.tasks.collect_firms" in tasks
    assert "worker.tasks.collect_outage" in tasks


def test_disabled_tasks_do_nothing():
    from worker import tasks

    for task in (tasks.collect_gps_jam, tasks.collect_cloudflare_radar):
        result = task.run()
        assert result["disabled"] is True
        assert "비상업" in result["reason"] or "비영리" in result["reason"]


def test_collector_modules_removed():
    import importlib.util

    assert importlib.util.find_spec("worker.collector.gps_jam_collector") is None
    assert importlib.util.find_spec("worker.collector.cloudflare_radar_collector") is None


def test_correlator_weights_match_active_types(monkeypatch):
    from worker.processor.signal_correlator import SIGNAL_WEIGHTS

    _grant_ioda(monkeypatch)
    assert set(SIGNAL_WEIGHTS) == set(active_signal_types())
    for t in DISABLED_TYPES:
        assert t not in SIGNAL_WEIGHTS


# ── IODA 허락 스위치 ─────────────────────────────────────────────────────────

@pytest.mark.parametrize("value, expected", [
    (None, False), ("", False), ("false", False), ("0", False), ("no", False),
    ("true", True), ("TRUE", True), (" 1 ", True), ("yes", True),
])
def test_ioda_permission_switch(monkeypatch, value, expected):
    if value is not None:
        monkeypatch.setenv("IODA_COMMERCIAL_PERMISSION", value)
    assert ioda_commercial_permitted() is expected
    assert ("ioda_outage" in active_signal_types()) is expected
    assert active_signal_types()[0] == "firms_hotspot"


def test_ioda_collect_task_skips_without_permission(monkeypatch):
    from worker import tasks

    def boom(*a, **kw):
        raise AssertionError("허락 전에는 수집기를 부르면 안 됨")

    monkeypatch.setattr(tasks, "run_async", boom)
    result = tasks.collect_outage.run()
    assert result["disabled"] is True


async def test_outage_endpoint_closed_without_permission(test_db):
    user = await _pro_user(test_db)
    async with _client(test_db, user) as c:
        resp = await c.get("/signals/outage")
    assert resp.status_code == 503
    assert resp.json()["detail"]["code"] == "SOURCE_PERMISSION_PENDING"


async def test_outage_endpoint_open_with_permission(test_db, monkeypatch):
    _grant_ioda(monkeypatch)
    test_db.add(_signal("ioda_outage"))
    await test_db.flush()
    user = await _pro_user(test_db)
    async with _client(test_db, user) as c:
        resp = await c.get("/signals/outage?hours=96")
    assert resp.status_code == 200
    assert resp.json()["type"] == "FeatureCollection"


# ── API ──────────────────────────────────────────────────────────────────────

async def test_gps_jam_endpoint_removed(test_db):
    user = await _pro_user(test_db)
    async with _client(test_db, user) as c:
        resp = await c.get("/signals/gps-jam")
    assert resp.status_code == 404


async def test_summary_ignores_disabled_types(test_db):
    test_db.add_all([
        _signal("firms_hotspot"),
        _signal("firms_hotspot"),
        _signal("ioda_outage"),
        _signal("gps_jam"),
        _signal("gps_jam"),
        _signal("cf_anomaly"),
    ])
    await test_db.flush()

    async with _client(test_db, None) as c:
        resp = await c.get("/signals/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["firms_hotspot"] == 2
    assert data["ioda_outage"] == 0          # IODA 허락 전
    assert data["total"] == 2
    assert data["available"] == ["firms_hotspot"]
    assert "gps_jam" not in data
    assert "cf_anomaly" not in data


async def test_summary_includes_ioda_with_permission(test_db, monkeypatch):
    _grant_ioda(monkeypatch)
    test_db.add_all([_signal("firms_hotspot"), _signal("ioda_outage"), _signal("gps_jam")])
    await test_db.flush()

    async with _client(test_db, None) as c:
        data = (await c.get("/signals/summary")).json()
    assert data["ioda_outage"] == 1
    assert data["total"] == 2
    assert data["available"] == ["firms_hotspot", "ioda_outage"]


async def test_matched_signals_ignore_disabled_types(test_db, monkeypatch):
    user = await _pro_user(test_db)
    cluster_id = uuid.uuid4()
    test_db.add_all([
        _signal("firms_hotspot", cluster_id=cluster_id, hours_ago=1),
        _signal("ioda_outage", cluster_id=cluster_id, hours_ago=2),
        _signal("gps_jam", cluster_id=cluster_id),
        _signal("cf_anomaly", cluster_id=cluster_id),
    ])
    await test_db.flush()

    async with _client(test_db, user) as c:
        resp = await c.get(f"/signals/matched/{cluster_id}")
    assert resp.status_code == 200
    assert [f["properties"]["signal_type"] for f in resp.json()["features"]] == ["firms_hotspot"]

    _grant_ioda(monkeypatch)
    async with _client(test_db, user) as c:
        resp = await c.get(f"/signals/matched/{cluster_id}")
    assert [f["properties"]["signal_type"] for f in resp.json()["features"]] == ["firms_hotspot", "ioda_outage"]


async def test_issue_signals_ignore_disabled_types(test_db):
    """이슈 상세 '교차검증 증거'(/issues/{id}/signals)도 남은 행을 안 보여 준다."""
    user = await _pro_user(test_db)
    cluster_id = uuid.uuid4()
    test_db.add_all([
        _signal("firms_hotspot", cluster_id=cluster_id),
        _signal("ioda_outage", cluster_id=cluster_id),
        _signal("gps_jam", cluster_id=cluster_id),
        _signal("cf_anomaly", cluster_id=cluster_id),
    ])
    await test_db.flush()

    async with _client(test_db, user) as c:
        resp = await c.get(f"/issues/{cluster_id}/signals")
    assert resp.status_code == 200
    assert [s["signal_type"] for s in resp.json()] == ["firms_hotspot"]


# ── 교차검증 ─────────────────────────────────────────────────────────────────

async def test_correlator_skips_disabled_types(test_db):
    from worker.processor.signal_correlator import correlate_signals

    # 활성 클러스터가 없으면 매칭 없이 "미매칭 n건"만 센다
    test_db.add_all([_signal("gps_jam"), _signal("cf_anomaly"), _signal("ioda_outage")])
    await test_db.flush()
    assert await correlate_signals(test_db) == {"matched": 0, "unmatched": 0}

    # 대조군: 지금 쓰는 유형은 그대로 후보에 들어간다
    test_db.add(_signal("firms_hotspot"))
    await test_db.flush()
    assert await correlate_signals(test_db) == {"matched": 0, "unmatched": 1}


async def test_correlator_uses_ioda_with_permission(test_db, monkeypatch):
    from worker.processor.signal_correlator import correlate_signals

    _grant_ioda(monkeypatch)
    test_db.add_all([_signal("gps_jam"), _signal("ioda_outage")])
    await test_db.flush()
    assert await correlate_signals(test_db) == {"matched": 0, "unmatched": 1}


# ── Radio Free Asia RSS ──────────────────────────────────────────────────────

@pytest.mark.parametrize("url", [
    "https://www.rfa.org/english/RSS",
    "http://rfa.org/korean/rss2.xml",
    "https://WWW.RFA.ORG/english/news/rss",
])
def test_rfa_feed_is_non_commercial(url):
    assert is_non_commercial_feed(url) is True


@pytest.mark.parametrize("url", [
    None,
    "",
    "https://www.rferl.org/api/zrqiteuuir",   # RFE/RL 은 조건부 허용, 막지 않음
    "https://notrfa.org/rss",
    "https://www.rfa.org.example.com/rss",
    "https://kyivindependent.com/feed",
])
def test_other_feeds_are_allowed(url):
    assert is_non_commercial_feed(url) is False


async def test_rss_collect_all_skips_rfa(test_engine, monkeypatch):
    from worker.collector import rss_collector as rc

    Session = async_sessionmaker(test_engine, expire_on_commit=False)
    async with Session() as db:
        db.add_all([
            SourceChannel(display_name="Radio Free Asia", tier="B", source_type="rss",
                          feed_url="https://www.rfa.org/english/RSS", is_active=True,
                          topics=[], geo_focus=[]),
            SourceChannel(display_name="Kyiv Independent", tier="B", source_type="rss",
                          feed_url="https://kyivindependent.com/feed", is_active=True,
                          topics=[], geo_focus=[]),
        ])
        await db.commit()

    fetched: list[str] = []

    # **kwargs: PR #16 이 collect_feed 에 fetched= 등 인자를 더해도 이 가짜가 깨지지 않게
    async def fake_collect_feed(self, source, db, redis=None, **kwargs):
        fetched.append(source.display_name)
        return rc.RSSCollectResult(feed_url=source.feed_url or "", display_name=source.display_name)

    monkeypatch.setattr(rc.RSSCollector, "collect_feed", fake_collect_feed)
    monkeypatch.setattr("backend.app.core.database.AsyncSessionLocal", Session)

    async with Session() as db:
        results = await rc.RSSCollector().collect_all(db)

    assert "Kyiv Independent" in fetched
    assert "Radio Free Asia" not in fetched
    assert all(r.display_name != "Radio Free Asia" for r in results)
