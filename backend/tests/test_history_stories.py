"""GET /history/stories — 지난 이야기 다시 보기 (12/13 전수 검토 S4).

화면 약속: 7일은 무료, 30일은 Pro, 90일은 업무용(business). (요금제 개편 2026-12-14, 이전엔 90일이 Pro+)
"""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient

import backend.app.core.auth as auth_mod
import backend.app.routers.history as hist
from backend.app.main import app
from backend.app.models.story_archive import StoryArchive
from backend.app.models.user import User


def _a(days_ago: float, *, cc="UA", verified=True, title="Missile strike on port", topic="conflict", sources=4):
    t = datetime.now(timezone.utc) - timedelta(days=days_ago)
    return StoryArchive(
        id=uuid.uuid4(), country_code=cc, topic=topic, title=title, title_ko="항구 미사일 공격",
        lat=46.48, lon=30.73, severity=70, confidence=0.9, is_verified=verified, independent_sources=sources,
        event_count=6, source_tiers=["A"], outlets=[{"name": "AP", "url": "https://apnews.com/a"}],
        first_event_at=t - timedelta(hours=3), last_event_at=t,
    )


@pytest.fixture(autouse=True)
def _dev_auth(monkeypatch):
    # X-Dev-UID 로 로그인하려면 개발용 인증 우회가 켜져 있어야 한다(.env 가 없는 환경에서도 돌게).
    monkeypatch.setattr(auth_mod, "DISABLE_AUTH", True)


async def _client(db, plan=None):
    async def override_get_db():
        yield db

    app.dependency_overrides[hist.get_db] = override_get_db
    app.dependency_overrides[auth_mod.get_db] = override_get_db
    headers = {}
    if plan:
        uid = f"hist-{uuid.uuid4()}"
        db.add(User(firebase_uid=uid, plan=plan))
        await db.flush()
        headers["X-Dev-UID"] = uid
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test", headers=headers)


@pytest.mark.asyncio
async def test_free_gets_7_days_without_today_and_unverified(db):
    db.add_all([
        _a(0.2),                    # 오늘 → 빠짐
        _a(2),                      # 들어감
        _a(3, verified=False),      # 확인 전 → 빠짐
        _a(4, title="Pop star tour sells out", topic="unknown"),  # 사건 아님 → 빠짐
        _a(10),                     # 7일 밖
    ])
    await db.flush()
    try:
        async with await _client(db) as c:
            r = await c.get("/history/stories?days=7")
            r30 = await c.get("/history/stories?days=30")
    finally:
        app.dependency_overrides.clear()
    assert r.status_code == 200
    body = r.json()
    assert len(body["items"]) == 1
    it = body["items"][0]
    assert it["level"] == 3 and it["independent_sources"] == 4 and it["outlets"][0]["name"] == "AP"
    assert "severity" not in it and "kscore" not in r.text
    # 군사 사건 좌표는 흐린다 (오늘 화면과 같은 규칙)
    assert it["location_precision_km"] and (it["lat"], it["lon"]) != (46.48, 30.73)
    assert r30.status_code == 403 and r30.json()["detail"]["required"] == "pro"


@pytest.mark.asyncio
async def test_pro_30_business_90_and_country_filter(db):
    db.add_all([_a(20), _a(25, cc="SD"), _a(60)])
    await db.flush()
    try:
        async with await _client(db, plan="pro") as c:
            ok30 = await c.get("/history/stories?days=30")
            no90 = await c.get("/history/stories?days=90")
        async with await _client(db, plan="pro_plus") as c:
            plus90 = await c.get("/history/stories?days=90")
        async with await _client(db, plan="business") as c:
            ok90 = await c.get("/history/stories?days=90&country=sd")
            bad = await c.get("/history/stories?days=14")
    finally:
        app.dependency_overrides.clear()
    assert ok30.status_code == 200 and len(ok30.json()["items"]) == 2
    assert no90.status_code == 403 and no90.json()["detail"]["required"] == "business"
    # 판매 중단된 Pro+ 는 Pro 와 같은 권한이다
    assert plus90.status_code == 403
    assert ok90.status_code == 200 and [i["country_code"] for i in ok90.json()["items"]] == ["SD"]
    assert bad.status_code == 422


@pytest.mark.asyncio
async def test_paging_with_before(db):
    db.add_all([_a(1 + i * 0.5) for i in range(5)])
    await db.flush()
    try:
        async with await _client(db) as c:
            p1 = (await c.get("/history/stories?days=7&limit=2")).json()
            p2 = (await c.get("/history/stories", params={"days": 7, "limit": 2, "before": p1["next_before"]})).json()
    finally:
        app.dependency_overrides.clear()
    assert len(p1["items"]) == 2 and p1["next_before"]
    assert len(p2["items"]) == 2
    assert {i["id"] for i in p1["items"]}.isdisjoint({i["id"] for i in p2["items"]})
