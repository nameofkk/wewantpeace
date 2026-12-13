"""확인 기준(독립 매체 3곳)과 정정 기록 공개 칸 (12/13 전수 검토 S1·S7)."""
from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete

import backend.app.routers.changes as changes_router
from backend.app.main import app
from backend.app.models.cluster_change_log import ClusterChangeLog
from backend.app.models.issue_cluster import IssueCluster
from backend.app.services.change_log import change_log, verification_change_log
from backend.app.services.verification import verification_ok

NOW = datetime.now(timezone.utc)


def test_verified_needs_three_independent_outlets():
    assert not verification_ok(0.9, ["A", "B"], 2)
    assert verification_ok(0.9, ["A", "B"], 3)
    assert not verification_ok(0.9, ["B"], 5)      # A등급 매체가 있어야
    assert not verification_ok(0.6, ["A"], 5)      # 신뢰도 0.70 이상
    assert not verification_ok(None, None, None)


def _cluster(cc, title):
    return IssueCluster(
        cluster_key=f"{cc}:{title}", geohash5="00000", topic="conflict", country_code=cc,
        title=title, title_ko=f"{title}-ko", event_count=1, severity=50, confidence=0.7, kscore=1.0,
        source_tiers=["A"], independent_sources=3, first_event_at=NOW - timedelta(hours=2), last_event_at=NOW,
        window_start=NOW - timedelta(hours=2), window_end=NOW, is_active=True, is_verified=True, is_flagged=False,
    )


async def _get(db, path, params=None):
    async def override_get_db():
        yield db

    app.dependency_overrides[changes_router.get_db] = override_get_db
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            return await c.get(path, params=params)
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_corrections_show_place_count_and_verification(db):
    await db.execute(delete(ClusterChangeLog))
    await db.execute(delete(IssueCluster))
    c = _cluster("UA", "story")
    db.add(c)
    await db.flush()
    logs = [
        change_log(c, "country_code", "RU", "UA", reason="admin_edit", updated_by="boss@example.com"),
        change_log(c, "location", "50.000,30.000", "49.000,32.000", reason="admin_edit", updated_by="boss@example.com"),
        change_log(c, "independent_sources", "4", "3", reason="admin_edit", updated_by="boss@example.com"),
        verification_change_log(c, False),                          # 자동 해제(auto_check)
        change_log(c, "title", "x", "y", reason="reprocess"),       # 재처리는 공개 안 함
    ]
    for i, log in enumerate(logs):
        log.created_at = NOW - timedelta(minutes=10 - i)
    db.add_all(logs)
    await db.flush()

    res = await _get(db, "/corrections", {"lang": "en"})
    assert res.status_code == 200
    items = {i["field"]: i for i in res.json()["items"]}
    assert set(items) == {"country_code", "location", "independent_sources", "is_verified"}
    assert (items["country_code"]["before"], items["country_code"]["after"]) == ("RU", "UA")
    assert (items["independent_sources"]["before"], items["independent_sources"]["after"]) == ("4", "3")
    assert (items["is_verified"]["before"], items["is_verified"]["after"]) == ("verified", "unverified")
    # 좌표 값은 내보내지 않는다
    assert items["location"]["before"] is None and items["location"]["after"] is None
    assert "boss@example.com" not in res.text
