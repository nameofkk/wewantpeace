"""/tension/rank — 확인된 보도 순위·30일 변화 API (12/13 전수 검토 S5).

화면 약속: "Places are ranked by verified reporting. We do not give countries a score."
"ranked by how many independent outlets confirmed their changes in the last 7 days.
 The line beside each shows those 7 days against that country's own 30-day range."

확인하는 것:
1. 점수 숫자(raw_score 등)가 응답에 없다.
2. 지난 7일 확인된 이야기의 독립 매체 수 합이 큰 나라가 위. 0 이면 순위 밖.
3. 같은 합은 같은 순위 (1, 2, 2, 4).
4. 옆 선(week)은 7일 하루 값, range_30d 는 30일 최솟값·최댓값.
5. 평소보다 1.5배·3곳 이상 많으면 worse, 적으면 ease, 기록이 모자라면 flat.
6. 확인 안 된 이야기·사건이 아닌 기사는 세지 않는다. 보관함(지워진 묶음)도 센다.
7. /tension/rank/{code} 는 한 나라, 없으면 404.
"""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient, ASGITransport

from backend.app.main import app
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.story_archive import StoryArchive
import backend.app.routers.tension_rank as tr

NOW = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)


# ── 순수 계산 ────────────────────────────────────────────────────────────────

def _flat(value: int, days: int = tr.SAMPLE_DAYS) -> dict[int, int]:
    return {d: value for d in range(days)}


def test_more_verified_outlets_rank_first_and_no_scores():
    items = tr.compute_ranking({"UA": _flat(9), "FR": _flat(2), "IR": _flat(6), "NZ": {}})
    assert [i.country_code for i in items] == ["UA", "IR", "FR"]
    assert [i.rank for i in items] == [1, 2, 3]
    assert items[0].outlets_7d == 63
    dumped = items[0].model_dump()
    for banned in ("raw_score", "score", "percentile_30d", "tension_level"):
        assert banned not in dumped


def test_full_tie_shares_rank():
    items = tr.compute_ranking({"A1": _flat(8), "B1": _flat(5), "B2": _flat(5), "C1": _flat(1)})
    assert [(i.country_code, i.rank) for i in items] == [("A1", 1), ("B1", 2), ("B2", 2), ("C1", 4)]


def test_week_line_and_30_day_range():
    daily = {"UA": {0: 9, 1: 3, 6: 4, 20: 30, 35: 50}}
    it = tr.compute_ranking(daily)[0]
    assert it.week == [4, 0, 0, 0, 0, 3, 9]  # 6일 전 → 오늘
    assert it.range_30d == [0, 30]            # 35일 전 50 은 30일 범위 밖


def test_direction_against_usual():
    # IR: 앞 30일 하루 1곳 → 평소 7곳. 이번 주 하루 4곳 = 28곳 → worse
    ir = {d: (4 if d < 7 else 1) for d in range(tr.SAMPLE_DAYS)}
    # UA: 평소 하루 6곳 = 42곳, 이번 주 하루 2곳 = 14곳 → ease
    ua = {d: (2 if d < 7 else 6) for d in range(tr.SAMPLE_DAYS)}
    # FR: 평소 0, 이번 주 2곳 → 차이 3곳 미만이라 flat
    fr = {0: 2}
    items = {i.country_code: i for i in tr.compute_ranking({"IR": ir, "UA": ua, "FR": fr})}
    assert items["IR"].direction == "worse" and items["IR"].usual_7d == 7.0 and items["IR"].change_vs_usual == 21
    assert items["UA"].direction == "ease" and items["UA"].change_vs_usual == -28
    assert items["FR"].direction == "flat"


def test_no_direction_or_past_rank_without_history():
    # 보관함을 막 채우기 시작함: 기록 8일
    items = tr.compute_ranking({"IR": {0: 30, 7: 1}}, coverage_days=8)
    it = items[0]
    assert it.direction == "flat" and it.usual_7d is None and it.change_vs_usual is None
    assert it.rank_30d_ago is None and it.rank_change is None
    assert it.rank_history[-1] == 1 and it.rank_history[0] is None


def test_30d_rank_change():
    ir = {d: (5 if d < 7 else 0) for d in range(tr.SAMPLE_DAYS)}  # 30일 전엔 순위 밖
    ir[30] = 1
    ua = {d: (1 if d < 7 else 9) for d in range(tr.SAMPLE_DAYS)}
    items = {i.country_code: i for i in tr.compute_ranking({"IR": ir, "UA": ua})}
    assert items["IR"].rank == 1 and items["IR"].rank_30d_ago == 2 and items["IR"].rank_change == 1
    assert items["UA"].rank == 2 and items["UA"].rank_30d_ago == 1 and items["UA"].rank_change == -1
    assert len(items["UA"].rank_history) == tr.HISTORY_DAYS


# ── DB + 엔드포인트 ───────────────────────────────────────────────────────────

def _cluster(cc: str, at: datetime, sources: int, *, verified=True, title=None, topic="conflict") -> IssueCluster:
    return IssueCluster(
        cluster_key=f"{cc}:{at.isoformat()}:{uuid.uuid4()}", geohash5="00000", topic=topic, country_code=cc,
        title=title or f"Missile strike hits {cc} city", event_count=5, severity=70, confidence=0.9, kscore=1.0,
        source_tiers=["A"], independent_sources=sources, first_event_at=at, last_event_at=at,
        window_start=at, window_end=at, is_active=True, is_verified=verified,
    )


def _archived(cc: str, at: datetime, sources: int) -> StoryArchive:
    return StoryArchive(
        id=uuid.uuid4(), country_code=cc, topic="conflict", title=f"Shelling reported in {cc}", severity=70,
        confidence=0.9, is_verified=True, independent_sources=sources, event_count=5, source_tiers=["A"],
        first_event_at=at, last_event_at=at,
    )


async def _seed(db):
    db.add_all([
        _cluster("RU", NOW - timedelta(days=1), 9),
        _cluster("UA", NOW - timedelta(days=2), 4),
        _cluster("UA", NOW - timedelta(hours=3), 3),
        _cluster("FR", NOW - timedelta(days=3), 3),
        _cluster("IR", NOW - timedelta(days=1), 8, verified=False),                     # 확인 전 → 안 셈
        _cluster("IL", NOW - timedelta(days=1), 8, title="Pop star tour sells out", topic="unknown"),  # 사건 아님
        _archived("UA", NOW - timedelta(days=20), 5),                                     # 지워진 묶음
        _archived("FR", NOW - timedelta(days=60), 99),                                    # 37일 밖
    ])
    await db.flush()


@pytest.mark.asyncio
async def test_build_rank_from_db(db):
    await _seed(db)
    out = await tr.build_rank(db, now=NOW)
    order = [(i.country_code, i.outlets_7d) for i in out.items]
    assert order[:3] == [("RU", 9), ("UA", 7), ("FR", 3)]
    assert "IR" not in [i.country_code for i in out.items]
    assert out.total == len(out.items)
    ua = next(i for i in out.items if i.country_code == "UA")
    assert ua.range_30d[1] == 5  # 보관함의 20일 전 값이 30일 범위에 들어간다
    assert out.coverage_days == tr.SAMPLE_DAYS  # 60일 전 보관 기록이 있어 37일 전부 앎
    assert out.basis == "verified_independent_outlets"


@pytest.mark.asyncio
async def test_endpoints(db, monkeypatch):
    await _seed(db)

    async def no_cache(session):
        return await tr.build_rank(session, now=NOW)

    monkeypatch.setattr(tr, "_cached_rank", no_cache)

    async def override_get_db():
        yield db

    app.dependency_overrides[tr.get_db] = override_get_db
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            res = await c.get("/tension/rank?limit=2")
            one = await c.get("/tension/rank/fr")
            missing = await c.get("/tension/rank/ZZ")
    finally:
        app.dependency_overrides.clear()

    assert res.status_code == 200
    body = res.json()
    assert len(body["items"]) == 2
    assert body["window_days"] == 7 and body["compare_days"] == 30
    assert "raw_score" not in res.text and "percentile" not in res.text
    assert one.status_code == 200 and one.json()["rank"] == 3
    assert missing.status_code == 404
