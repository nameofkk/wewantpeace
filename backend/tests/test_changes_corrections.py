"""/changes/since(마지막 방문 이후 바뀐 것)와 /corrections(정정 기록 공개 목록)."""
from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete

from backend.app.main import app
from backend.app.models.cluster_change_log import ClusterChangeLog
from backend.app.models.issue_cluster import IssueCluster
import backend.app.routers.changes as changes_router

NOW = datetime.now(timezone.utc)


def _cluster(cc, title, first, last, *, verified=False, sources=1, severity=50, flagged=False, kscore=1.0):
    return IssueCluster(
        cluster_key=f"{cc}:{title}", geohash5="00000", topic="conflict", country_code=cc,
        title=title, title_ko=f"{title}-ko", event_count=1, severity=severity, confidence=0.7, kscore=kscore,
        source_tiers=["B"], independent_sources=sources, first_event_at=first, last_event_at=last,
        window_start=first, window_end=last, is_active=True, is_verified=verified, is_flagged=flagged,
    )


def _log(c, field, old, new, at, reason="admin_edit"):
    return ClusterChangeLog(
        cluster_id=c.id, field=field, old_value=old, new_value=new, reason=reason,
        updated_by="boss@example.com", created_at=at,
        cluster_title=c.title, cluster_title_ko=c.title_ko, country_code=c.country_code,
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


@pytest.fixture
async def seeded(db):
    await db.execute(delete(ClusterChangeLog))
    await db.execute(delete(IssueCluster))
    since = NOW - timedelta(hours=6)
    new_ua = _cluster("UA", "new-ua", NOW - timedelta(hours=1), NOW - timedelta(minutes=30), verified=True, sources=4)
    upd_ua = _cluster("UA", "upd-ua", NOW - timedelta(days=2), NOW - timedelta(hours=2))
    old_ru = _cluster("RU", "old-ru", NOW - timedelta(days=2), NOW - timedelta(days=1))  # 방문 전에 끝남
    hidden = _cluster("IR", "flagged-ir", NOW - timedelta(hours=1), NOW, flagged=True)
    dead = _cluster("IL", "inactive-il", NOW - timedelta(hours=1), NOW, severity=0)
    db.add_all([new_ua, upd_ua, old_ru, hidden, dead])
    await db.flush()
    db.add_all([
        # id 는 기록 순서(=시각 순서)대로 커진다
        _log(old_ru, "topic", "terror", "conflict", NOW - timedelta(days=1)),
        _log(old_ru, "title", "x", "y", NOW - timedelta(days=1), reason="reprocess"),  # 시스템 수정은 공개 안 함
        _log(upd_ua, "severity", "90", "40", NOW - timedelta(hours=3, minutes=1)),
        _log(upd_ua, "title", "wrong", "upd-ua", NOW - timedelta(hours=3)),
        _log(hidden, "title", "a", "b", NOW - timedelta(hours=1)),  # 신고 보류 묶음은 공개 안 함
    ])
    await db.flush()
    return since


@pytest.mark.asyncio
async def test_changes_since_counts_items_and_hides_scores(db, seeded):
    res = await _get(db, "/changes/since", {"since": seeded.isoformat(), "lang": "en"})
    assert res.status_code == 200
    body = res.json()
    assert body["counts"]["new_issues"] == 1
    assert body["counts"]["updated_issues"] == 1
    assert body["caught_up"] is False
    assert [i["title"] for i in body["items"]] == ["new-ua", "upd-ua"]  # 확인된 것 먼저
    assert body["items"][0]["kind"] == "new" and body["items"][1]["kind"] == "update"
    assert body["by_country"] == [{"country_code": "UA", "new_issues": 1, "updated_issues": 1, "verified_issues": 1}]
    # 점수는 내보내지 않는다
    for it in body["items"]:
        assert "severity" not in it and "kscore" not in it
    # 그사이 정정: upd-ua 한 번만(가장 최근 칸), 신고 보류 묶음은 빠짐
    assert [(c["title"], c["field"]) for c in body["corrections"]] == [("upd-ua", "title")]
    assert "updated_by" not in body["corrections"][0]


@pytest.mark.asyncio
async def test_changes_since_country_filter_and_caught_up(db, seeded):
    res = await _get(db, "/changes/since", {"since": seeded.isoformat(), "countries": "ru"})
    body = res.json()
    assert body["countries"] == ["RU"] and body["scope"] == "countries"
    assert body["counts"]["new_issues"] == 0 and body["items"] == []
    assert body["caught_up"] is True


@pytest.mark.asyncio
async def test_changes_since_defaults_and_caps(db, seeded):
    body = (await _get(db, "/changes/since")).json()
    assert body["since_defaulted"] is True
    body = (await _get(db, "/changes/since", {"since": (NOW - timedelta(days=30)).isoformat()})).json()
    assert body["since_capped"] is True
    assert (await _get(db, "/changes/since", {"since": "yesterday"})).status_code == 422
    assert (await _get(db, "/changes/since", {"countries": "U$"})).status_code == 422


@pytest.mark.asyncio
async def test_corrections_list_public_fields_and_paging(db, seeded):
    body = (await _get(db, "/corrections", {"lang": "en", "limit": 2})).json()
    items = body["items"]
    assert [(i["title"], i["field"]) for i in items] == [("upd-ua", "title"), ("upd-ua", "severity")]
    assert items[0]["before"] == "wrong" and items[0]["after"] == "upd-ua"
    # severity 는 0~100 점수라 값을 숨긴다
    assert items[1]["before"] is None and items[1]["after"] is None
    assert all("updated_by" not in i for i in items)
    assert body["next_before_id"] == items[-1]["id"]

    body2 = (await _get(db, "/corrections", {"lang": "en", "before_id": body["next_before_id"]})).json()
    assert [(i["title"], i["field"]) for i in body2["items"]] == [("old-ru", "topic")]  # reprocess·신고 보류는 없음
    assert body2["next_before_id"] is None

    ru = (await _get(db, "/corrections", {"country": "RU"})).json()
    assert [i["country_code"] for i in ru["items"]] == ["RU"]


@pytest.mark.asyncio
async def test_correction_survives_cluster_delete(db, seeded):
    """0065: 묶음이 정리돼도 정정 기록은 스냅샷 제목으로 남는다."""
    from sqlalchemy import select, update
    ru = (await db.execute(select(IssueCluster).where(IssueCluster.title == "old-ru"))).scalar_one()
    # 운영 DB 는 ON DELETE SET NULL 이 처리한다. 테스트 DB 에서는 같은 결과를 직접 만든다.
    await db.execute(update(ClusterChangeLog).where(ClusterChangeLog.cluster_id == ru.id).values(cluster_id=None))
    await db.execute(delete(IssueCluster).where(IssueCluster.id == ru.id))
    await db.flush()

    ko = (await _get(db, "/corrections", {"lang": "ko", "country": "RU"})).json()["items"]
    assert len(ko) == 1
    assert ko[0]["issue_id"] is None
    assert ko[0]["title"] == "old-ru-ko"
    assert ko[0]["country_code"] == "RU"
