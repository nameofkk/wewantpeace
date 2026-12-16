"""
원인 기사 관련성 검사(cause_relevance) + 군사 좌표 흐리기(geo_safety) 테스트.
PRD 에서 실제로 본 사례(이란 '수병 14명 자살', 러시아 '인지전 대비')를 그대로 넣었다.
"""
from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from backend.app.core.database import Base
from backend.app.main import app
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.tension_index import TensionIndex
from backend.app.services.cause_relevance import (
    HIDE, SHOW, UNVERIFIED, assess_cause, filter_causes,
)
from backend.app.services.geo_safety import blur_point
import backend.app.routers.issues as issues_router
import backend.app.routers.public as public_router
import backend.app.routers.tension as tension_router


def _check(title, topic="terror", country="IR", target="IR", sources=5, verified=True,
           title_ko=None, confidence=0.9):
    return assess_cause(
        title=title, title_ko=title_ko, topic=topic, cluster_country=country,
        target_country=target, independent_sources=sources, is_verified=verified,
        confidence=confidence,
    )


# ── 원인 기사 거르기 ─────────────────────────────────────────────────────────

class TestCauseRelevance:
    def test_sailor_suicide_is_hidden(self):
        c = _check("14 Iranian sailors die by suicide aboard frigate",
                   title_ko="이란 수병 14명 자살")
        assert c.status == HIDE and c.reason == "personal_tragedy"

    def test_korean_suicide_title_hidden(self):
        assert _check("Navy incident", title_ko="수병 14명 극단적 선택").status == HIDE

    def test_suicide_bombing_is_kept(self):
        c = _check("Suicide bomber kills 12 at Kabul checkpoint", country="AF", target="AF")
        assert c.status == SHOW

    def test_korean_suicide_attack_kept(self):
        c = _check("Attack in Mogadishu", title_ko="모가디슈 자살폭탄 테러로 20명 사망",
                   country="SO", target="SO")
        assert c.status == SHOW

    def test_cognitive_warfare_prep_is_hidden(self):
        c = _check("Russia boosts preparedness against cognitive warfare",
                   title_ko="러시아, 인지전 대비 강화", country="RU", target="RU")
        assert c.status == HIDE and c.reason == "topic_mismatch_not_an_attack"

    def test_policy_word_with_real_attack_is_kept(self):
        # 칼럼 표현이 있어도 실제 사망자가 적혀 있으면 사건으로 본다
        c = _check("Interview: survivors recall attack that killed 30", country="NG", target="NG")
        assert c.status == SHOW

    def test_policy_article_ok_for_diplomacy_topic(self):
        # 외교 주제라면 포럼·회의 기사도 원인이 될 수 있다
        c = _check("Security forum on Gulf de-escalation", topic="diplomacy", country="SA", target="SA")
        assert c.status == SHOW

    def test_military_drill_is_kept(self):
        c = _check("China launches large-scale military drills around Taiwan",
                   topic="conflict", country="TW", target="TW")
        assert c.status == SHOW

    def test_country_mismatch_hidden(self):
        assert _check("Airstrike kills 10 in Gaza", country="PS", target="IR").reason == "country_mismatch"

    def test_unknown_topic_hidden(self):
        assert _check("Airstrike kills 10", topic="unknown").status == HIDE

    def test_entertainment_hidden(self):
        assert _check("New war movie tops box office", topic="conflict").status == HIDE

    def test_single_source_is_unverified(self):
        c = _check("Explosion reported near Isfahan base", topic="conflict", sources=1, verified=False)
        assert c.status == UNVERIFIED

    def test_low_confidence_is_unverified(self):
        c = _check("Explosion reported near Isfahan base", topic="conflict", confidence=0.2)
        assert c.status == UNVERIFIED

    def test_filter_keeps_order_and_limit(self):
        rows = [
            {"title": "Sailors suicide", "topic": "terror", "country_code": "IR", "independent_sources": 5, "is_verified": True},
            {"title": "Missile strike on Tabriz", "topic": "conflict", "country_code": "IR", "independent_sources": 4, "is_verified": True},
            {"title": "Drone attack on Bushehr", "topic": "conflict", "country_code": "IR", "independent_sources": 1, "is_verified": False},
            {"title": "Clash at border", "topic": "conflict", "country_code": "IR", "independent_sources": 3, "is_verified": False},
        ]
        kept = filter_causes(rows, target_country="IR", limit=2)
        assert [c["title"] for c, _ in kept] == ["Missile strike on Tabriz", "Drone attack on Bushehr"]
        assert [k.status for _, k in kept] == [SHOW, UNVERIFIED]


# ── 군사 좌표 흐리기 ─────────────────────────────────────────────────────────

NOW = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)


class TestGeoSafety:
    def test_old_military_event_snaps_to_half_degree(self):
        p = blur_point(50.4501, 30.5234, "conflict", NOW - timedelta(hours=10), now=NOW)
        assert (p.lat, p.lon, p.precision_km, p.blurred) == (50.25, 30.75, 56, True)

    def test_fresh_military_event_uses_one_degree(self):
        p = blur_point(50.4501, 30.5234, "conflict", NOW - timedelta(hours=1), now=NOW)
        assert (p.lat, p.lon, p.precision_km) == (50.5, 30.5, 111)

    def test_unknown_time_treated_as_fresh(self):
        assert blur_point(50.45, 30.52, "maritime", None, now=NOW).precision_km == 111

    def test_disaster_untouched(self):
        p = blur_point(37.1234, 141.5678, "disaster", NOW, now=NOW)
        assert (p.lat, p.lon, p.precision_km, p.blurred) == (37.1234, 141.5678, None, False)

    def test_negative_and_edge_coordinates(self):
        p = blur_point(-33.9, -179.99, "terror", NOW - timedelta(days=1), now=NOW)
        assert (p.lat, p.lon) == (-33.75, -179.75)
        top = blur_point(89.99, 179.99, "conflict", NOW - timedelta(days=1), now=NOW)
        assert top.lat == 89.75 and -180 <= top.lon < 180

    def test_missing_coordinates(self):
        assert blur_point(None, None, "conflict").lat is None

    def test_blur_hides_original_within_cell(self):
        a = blur_point(50.30, 30.60, "conflict", NOW - timedelta(days=1), now=NOW)
        b = blur_point(50.49, 30.99, "conflict", NOW - timedelta(days=1), now=NOW)
        assert (a.lat, a.lon) == (b.lat, b.lon)


# ── API 연결 확인 ─────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
async def engine():
    eng = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield eng
    await eng.dispose()


@pytest.fixture
async def session(engine) -> AsyncSession:
    Session = async_sessionmaker(engine, expire_on_commit=False)
    async with Session() as s:
        async with s.begin():
            yield s
            await s.rollback()


@pytest.fixture
async def client(session):
    async def override():
        yield session

    for r in (issues_router, tension_router, public_router):
        app.dependency_overrides[r.get_db] = override
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


def _cluster(title, topic, country="IR", sources=5, verified=True, kscore=5.0,
             lat=35.6892, lon=51.3890, hours_ago=10):
    t = datetime.now(timezone.utc) - timedelta(hours=hours_ago)
    return IssueCluster(
        cluster_key=f"{country}:{topic}:{title[:20]}", geohash5="tnmb2", topic=topic,
        country_code=country, lat=lat, lon=lon, title=title, event_count=3, severity=60,
        confidence=0.8, kscore=kscore, independent_sources=sources, is_verified=verified,
        first_event_at=t, last_event_at=t, window_start=t, window_end=t,
    )


async def test_tension_country_drops_offtopic_causes(client, session):
    session.add(TensionIndex(time=datetime.now(timezone.utc), country_code="IR",
                             raw_score=80, tension_level=3))
    session.add_all([
        _cluster("14 sailors die by suicide aboard frigate", "terror", kscore=9.0),
        _cluster("Missile strike hits Tabriz depot", "conflict", kscore=8.0),
        _cluster("Unconfirmed blast near Isfahan", "conflict", sources=1, verified=False, kscore=7.0),
    ])
    await session.flush()

    for path in ("/tension/country/IR", "/tension/mine?countries=IR"):
        resp = await client.get(path)
        assert resp.status_code == 200
        body = resp.json()
        body = body[0] if isinstance(body, list) else body
        top = body["top5_clusters"]
        assert [c["title"] for c in top] == ["Missile strike hits Tabriz depot", "Unconfirmed blast near Isfahan"]
        assert [c["cause_status"] for c in top] == ["show", "unverified"]


async def test_issue_coordinates_blurred_for_military_only(client, session):
    mil = _cluster("Missile strike hits Tabriz depot", "conflict", lat=38.0812, lon=46.2919)
    quake = _cluster("Earthquake near Bam", "disaster", lat=29.1061, lon=58.3570)
    session.add_all([mil, quake])
    await session.flush()

    resp = await client.get(f"/issues/{mil.id}")
    assert resp.status_code == 200
    d = resp.json()
    assert (d["lat"], d["lon"], d["location_precision_km"]) == (38.25, 46.25, 56)
    assert d["cause_status"] == "show"

    resp = await client.get(f"/issues/{quake.id}")
    d = resp.json()
    assert (d["lat"], d["lon"], d["location_precision_km"]) == (29.1061, 58.357, None)


async def test_issue_list_and_detail_carry_cause_status(client, session):
    bad = _cluster("14 sailors die by suicide aboard frigate", "terror", country="IR")
    weak = _cluster("Unconfirmed blast near Isfahan", "conflict", sources=1, verified=False)
    session.add_all([bad, weak])
    await session.flush()

    assert (await client.get(f"/issues/{bad.id}")).json()["cause_status"] == "hide"
    assert (await client.get(f"/issues/{weak.id}")).json()["cause_status"] == "unverified"
    listed = {i["id"]: i["cause_status"] for i in (await client.get("/issues?limit=400")).json()}
    assert listed[str(bad.id)] == "hide" and listed[str(weak.id)] == "unverified"
