"""
/live/ticker — 화면 위 띠에 흐를 항목.

- 확인된 이슈만, 최근 24시간, 최신순
- 관리자 정정은 한 이슈당 한 번, 누가 고쳤는지는 내보내지 않음
- 공지는 세 번째 자리, 영어 화면은 영어 제목이 있는 공지만
- 비활성·신고 보류된 이슈는 빠짐
"""
import uuid
from datetime import datetime, timedelta, timezone

import fakeredis.aioredis
import pytest
from httpx import ASGITransport, AsyncClient

from backend.app.main import app
from backend.app.models.cluster_change_log import ClusterChangeLog
from backend.app.models.community import Post
from backend.app.models.issue_cluster import IssueCluster
import backend.app.routers.live as live_router
from backend.app.routers.live import build_ticker

NOW = datetime(2026, 12, 11, 21, 20, tzinfo=timezone.utc)


def _cluster(cc, title, hours_ago, *, verified=True, sources=3, title_ko=None, active=True, severity=50, flagged=False, base=NOW):
    t = base - timedelta(hours=hours_ago)
    return IssueCluster(
        id=uuid.uuid4(), cluster_key=f"{cc}:{title}", geohash5="00000", topic="conflict", country_code=cc,
        title=title, title_ko=title_ko, event_count=3, severity=severity, confidence=0.8, kscore=1.0,
        source_tiers=["A"], independent_sources=sources, first_event_at=t, last_event_at=t,
        window_start=t, window_end=t, is_verified=verified, is_active=active, is_flagged=flagged,
    )


async def test_verified_only_recent_newest_first(db):
    a = _cluster("UA", "Car explosion in central Kyiv", 2, sources=17, title_ko="키이우 도심 차량 폭발")
    b = _cluster("IR", "US blockade halts oil exports", 1, sources=13)
    old = _cluster("SA", "Missile aimed at Riyadh", 30)
    unverified = _cluster("BF", "Show of force", 1, verified=False)
    off = _cluster("JP", "Deactivated", 1, severity=0)
    held = _cluster("CO", "Held for review", 1, flagged=True)
    db.add_all([a, b, old, unverified, off, held])
    await db.flush()

    items = await build_ticker(db, "en", now=NOW)
    assert [i["title"] for i in items] == ["US blockade halts oil exports", "Car explosion in central Kyiv"]
    assert items[1] == {
        "kind": "verified", "id": str(a.id), "country_code": "UA", "title": "Car explosion in central Kyiv",
        "sources": 17, "at": (NOW - timedelta(hours=2)).isoformat(),
    }
    ko = await build_ticker(db, "ko", now=NOW)
    assert ko[1]["title"] == "키이우 도심 차량 폭발"


async def test_corrections_once_per_issue_without_editor(db):
    c = _cluster("UA", "Missile strike damages Kyiv's Southern Bridge", 12)
    db.add(c)
    await db.flush()
    db.add_all([
        ClusterChangeLog(cluster_id=c.id, field="topic", old_value="politics", new_value="conflict",
                         reason="admin_edit", updated_by="someone@example.com", created_at=NOW - timedelta(minutes=5)),
        ClusterChangeLog(cluster_id=c.id, field="title", old_value="x", new_value="y",
                         reason="admin_edit", updated_by="someone@example.com", created_at=NOW - timedelta(minutes=9)),
        ClusterChangeLog(cluster_id=c.id, field="severity", old_value="40", new_value="60",
                         reason="reprocess", updated_by="system", created_at=NOW - timedelta(minutes=1)),
        ClusterChangeLog(cluster_id=c.id, field="title_ko", old_value="a", new_value="b",
                         reason="admin_edit", updated_by="someone@example.com", created_at=NOW - timedelta(days=3)),
    ])
    await db.flush()

    items = await build_ticker(db, "en", now=NOW)
    fixes = [i for i in items if i["kind"] == "correction"]
    assert len(fixes) == 1 and fixes[0]["field"] == "topic" and fixes[0]["id"] == str(c.id)
    assert "someone@example.com" not in str(items)
    assert "old_value" not in fixes[0] and "updated_by" not in fixes[0]
    # 정정 시각(5분 전)이 이슈의 마지막 보도(12시간 전)보다 새로우니 맨 앞
    assert items[0]["kind"] == "correction"


async def test_notice_goes_third_and_needs_english_title(db):
    db.add_all([_cluster(cc, f"story {cc}", h) for cc, h in (("UA", 1), ("IR", 2), ("RU", 3), ("MV", 4))])
    db.add_all([
        Post(title="서비스 점검 안내", title_en="Maintenance tonight", content="-", post_type="notice",
             is_pinned=True, created_at=NOW - timedelta(days=1)),
        Post(title="한국어 전용 공지", content="-", post_type="notice", is_pinned=True, created_at=NOW - timedelta(days=2)),
        Post(title="오래된 공지", title_en="Old notice", content="-", post_type="notice", is_pinned=True,
             created_at=NOW - timedelta(days=30)),
        Post(title="고정 안 된 공지", title_en="Not pinned", content="-", post_type="notice", created_at=NOW),
    ])
    await db.flush()

    en = await build_ticker(db, "en", now=NOW)
    assert [i["kind"] for i in en] == ["verified", "verified", "notice", "verified", "verified"]
    assert en[2]["title"] == "Maintenance tonight"
    ko = await build_ticker(db, "ko", now=NOW)
    assert [i["title"] for i in ko if i["kind"] == "notice"] == ["서비스 점검 안내", "한국어 전용 공지"]


async def test_endpoint_caches_and_validates_lang(db, monkeypatch):
    db.add(_cluster("UA", "Fresh story", 0.5, base=datetime.now(timezone.utc)))
    await db.flush()
    fake = fakeredis.aioredis.FakeRedis(decode_responses=True)
    monkeypatch.setattr(live_router, "get_redis", lambda: fake)

    async def override_get_db():
        yield db

    app.dependency_overrides[live_router.get_db] = override_get_db
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            res = await c.get("/live/ticker", params={"lang": "en"})
            bad = await c.get("/live/ticker", params={"lang": "fr"})
    finally:
        app.dependency_overrides.clear()
        await fake.aclose()

    assert res.status_code == 200
    body = res.json()
    assert [i["title"] for i in body["items"]] == ["Fresh story"] and "generated_at" in body
    assert bad.status_code == 422
