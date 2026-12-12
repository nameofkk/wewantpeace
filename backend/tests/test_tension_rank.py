"""/tension/rank — 긴장도 순위·30일 변화 API.

확인하는 것:
1. 점수 숫자(raw_score 등)가 응답에 없다 (점수 숨기기로 결정).
2. 7일 평균이 높은 나라가 위다.
3. 여러 나라가 100 에 붙어 동점이면 이슈 묶음 무게(상한 없음)로 순서가 갈린다.
4. 30일 전 순위·rank_change·direction 이 맞게 나온다.
5. 하루짜리 출렁임은 direction 을 바꾸지 않는다 (7일 평균 기준).
6. 완전 동점은 같은 순위 (1, 2, 2, 4).
7. /tension/rank/{code} 는 한 나라, 없으면 404.
"""
from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient, ASGITransport

from backend.app.main import app
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.tension_index import TensionIndex
import backend.app.routers.tension_rank as tr

NOW = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)


# ── 순수 계산 ────────────────────────────────────────────────────────────────

def _flat(value: float, days: int = tr.SAMPLE_DAYS) -> dict[int, float]:
    return {d: value for d in range(days)}


def test_higher_mean_ranks_first_and_no_scores_in_output():
    items = tr.compute_ranking({"UA": _flat(90), "FR": _flat(20), "IR": _flat(60)}, {})
    assert [i.country_code for i in items] == ["UA", "IR", "FR"]
    assert [i.rank for i in items] == [1, 2, 3]
    dumped = items[0].model_dump()
    for banned in ("raw_score", "score", "percentile_30d", "tension_level"):
        assert banned not in dumped


def test_ties_at_100_are_broken_by_cluster_weight():
    samples = {"UA": _flat(100), "RU": _flat(100), "IL": _flat(100)}
    weights = {"UA": {0: 50.0}, "RU": {0: 300.0}, "IL": {2: 120.0}}
    items = tr.compute_ranking(samples, weights)
    assert [i.country_code for i in items] == ["RU", "IL", "UA"]
    assert [i.rank for i in items] == [1, 2, 3]


def test_full_tie_shares_rank():
    items = tr.compute_ranking({"A1": _flat(80), "B1": _flat(50), "B2": _flat(50), "C1": _flat(10)}, {})
    assert [(i.country_code, i.rank) for i in items] == [("A1", 1), ("B1", 2), ("B2", 2), ("C1", 4)]


def test_30d_change_and_direction():
    # IR: 30일 전엔 낮았다가 지금 높음 → worse, 순위 상승
    ir = {d: (80.0 if d < 15 else 20.0) for d in range(tr.SAMPLE_DAYS)}
    # UA: 30일 전엔 높았다가 지금 낮음 → ease, 순위 하락
    ua = {d: (40.0 if d < 15 else 95.0) for d in range(tr.SAMPLE_DAYS)}
    fr = _flat(50)
    items = {i.country_code: i for i in tr.compute_ranking({"IR": ir, "UA": ua, "FR": fr}, {})}

    assert items["IR"].rank == 1 and items["IR"].rank_30d_ago == 3
    assert items["IR"].rank_change == 2 and items["IR"].direction == "worse"
    assert items["UA"].rank == 3 and items["UA"].rank_30d_ago == 1
    assert items["UA"].rank_change == -2 and items["UA"].direction == "ease"
    assert items["FR"].direction == "flat" and items["FR"].rank_change == 0

    hist = items["IR"].rank_history
    assert len(hist) == tr.HISTORY_DAYS
    assert hist[0] == 3 and hist[-1] == 1  # 30일 전 → 오늘


def test_one_day_spike_does_not_flip_direction():
    # 조용한 나라가 오늘 하루만 +50 (그레나다·노르웨이 같은 소음) → 7일 평균은 +7.1 뿐 → flat
    spike = _flat(10)
    spike[0] = 60.0
    assert tr.compute_ranking({"GD": spike}, {})[0].direction == "flat"
    # 일주일 내내 +15 로 올라가 있으면 → worse
    shifted = {d: (25.0 if d < 7 else 10.0) for d in range(tr.SAMPLE_DAYS)}
    assert tr.compute_ranking({"GD": shifted}, {})[0].direction == "worse"


def test_too_few_samples_is_not_ranked():
    sparse = {0: 99.0, 1: 99.0}  # 7일 중 2일만 값 → 순위 밖
    items = tr.compute_ranking({"XX": sparse, "FR": _flat(10)}, {})
    assert [i.country_code for i in items] == ["FR"]


def test_new_country_has_no_past_rank():
    items = tr.compute_ranking({"KP": _flat(70, days=7), "FR": _flat(10)}, {})
    kp = next(i for i in items if i.country_code == "KP")
    assert kp.rank_30d_ago is None and kp.rank_change is None and kp.direction == "flat"
    assert kp.rank_history[0] is None and kp.rank_history[-1] == 1


# ── DB + 엔드포인트 ───────────────────────────────────────────────────────────

def _cluster(cc: str, at: datetime, severity: int, events: int) -> IssueCluster:
    return IssueCluster(
        cluster_key=f"{cc}:{at.isoformat()}", geohash5="00000", topic="conflict", country_code=cc,
        title=f"t {cc}", event_count=events, severity=severity, confidence=1.0, kscore=1.0,
        source_tiers=["B"], independent_sources=1, first_event_at=at, last_event_at=at,
        window_start=at, window_end=at, is_active=True,
    )


async def _seed(db):
    rows = []
    for d in range(tr.SAMPLE_DAYS):
        for h in (2, 10):  # 하루 두 번 계산됐다고 치고, 더 최근 값이 대표값이 돼야 함
            t = NOW - timedelta(days=d, hours=h)
            rows.append(TensionIndex(time=t, country_code="UA", raw_score=100.0 if h == 2 else 1.0, tension_level=4))
            rows.append(TensionIndex(time=t, country_code="RU", raw_score=100.0 if h == 2 else 1.0, tension_level=4))
            rows.append(TensionIndex(time=t, country_code="FR", raw_score=15.0, tension_level=0))
    db.add_all(rows)
    db.add_all([
        _cluster("RU", NOW - timedelta(days=1), severity=80, events=15),
        _cluster("UA", NOW - timedelta(days=2), severity=40, events=3),
        _cluster("UA", NOW - timedelta(days=60), severity=99, events=999),  # 창 밖 → 무시
    ])
    await db.flush()


@pytest.mark.asyncio
async def test_build_rank_from_db(db):
    await _seed(db)
    out = await tr.build_rank(db, now=NOW)
    order = [i.country_code for i in out.items]
    assert order[:3] == ["RU", "UA", "FR"]
    assert out.total == 3
    assert out.items[0].rank_history[-1] == 1


@pytest.mark.asyncio
async def test_endpoints(db, monkeypatch):
    await _seed(db)

    async def fixed_build(session, now=None):
        return await tr.build_rank(session, now=NOW)

    async def no_cache(session):
        return await fixed_build(session)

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
    assert body["total"] == 3 and len(body["items"]) == 2
    assert body["window_days"] == 7 and body["compare_days"] == 30
    assert "raw_score" not in res.text and "percentile" not in res.text
    assert one.status_code == 200 and one.json()["rank"] == 3
    assert missing.status_code == 404
