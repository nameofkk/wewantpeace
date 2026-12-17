"""/widget/globe(지구본 위젯), 심각도 4단계, 다이내믹 아일랜드 토큰·발송."""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import select

from backend.app.main import app
from backend.app.core.auth import get_current_user
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.live_activity import LiveActivityToken
from backend.app.models.tension_index import TensionIndex
from backend.app.models.user import User, UserArea
from backend.app.services.severity_level import level_from, level_word
import backend.app.routers.widget as widget_router
from worker.push import live_activity as la


def _cluster(cc, title, hours_ago=1.0, verified=True, sources=3, severity=60, topic="conflict", minutes_ago=None):
    t = datetime.now(timezone.utc) - (timedelta(minutes=minutes_ago) if minutes_ago is not None else timedelta(hours=hours_ago))
    return IssueCluster(
        cluster_key=f"{cc}:{uuid.uuid4()}", geohash5="00000", topic=topic, country_code=cc,
        title=title, event_count=3, severity=severity, confidence=0.8, kscore=99.0,
        source_tiers=["A"], independent_sources=sources, first_event_at=t, last_event_at=t,
        window_start=t, window_end=t, is_active=True, is_verified=verified, is_flagged=False,
        lat=50.45, lon=30.52,
    )


async def _call(db, method, path, user=None, json=None):
    async def override_get_db():
        yield db

    app.dependency_overrides[widget_router.get_db] = override_get_db
    if user is not None:
        app.dependency_overrides[get_current_user] = lambda: user
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            return await c.request(method, path, json=json)
    finally:
        app.dependency_overrides.clear()


def test_level_boundaries_match_v2():
    assert [level_from("conflict", s) for s in (0, 34, 35, 64, 65, 84, 85, 100)] == [1, 1, 2, 2, 3, 3, 4, 4]
    assert level_from("sanctions", 99) == 1 and level_from("diplomacy", 90) == 1
    assert level_word(3, "ko") == "경계" and level_word(4, "en") == "Critical"


@pytest.mark.asyncio
async def test_globe_one_pin_per_country(db):
    db.add_all([
        _cluster("UA", "Car explosion in central Kyiv, deaths reported", hours_ago=2, severity=90, sources=17),
        _cluster("UA", "Drone strike hits Kharkiv power station overnight", hours_ago=5, severity=40),
        _cluster("IR", "Tanker seized in the Strait of Hormuz by navy", hours_ago=1, severity=70),
        _cluster("MM", "Unverified claim about airstrike in Sagaing region", hours_ago=0.5,
                 verified=False, sources=1, severity=95),
        _cluster("XX", "Unknown country code should never become a pin", hours_ago=0.2),
        _cluster("BE", "EU agrees new sanctions package on Russian oil", hours_ago=3, topic="sanctions", severity=80),
        TensionIndex(time=datetime.now(timezone.utc) - timedelta(hours=2), country_code="UA", raw_score=50,
                     tension_level=2, anomaly_z=2.1),
        TensionIndex(time=datetime.now(timezone.utc) - timedelta(hours=2), country_code="IR", raw_score=50,
                     tension_level=2, anomaly_z=-1.8),
    ])
    await db.flush()

    res = await _call(db, "GET", "/widget/globe?countries=IR&lang=en")
    assert res.status_code == 200
    body = res.json()
    pins = {p["code"]: p for p in body["pins"]}
    assert set(pins) == {"UA", "IR", "MM", "BE"}
    # 최근 변화 순
    assert [p["code"] for p in body["pins"]] == ["MM", "IR", "UA", "BE"]
    ua, ir, mm, be = pins["UA"], pins["IR"], pins["MM"], pins["BE"]
    assert ua["anchor"] == [49.0, 31.0]            # 나라 대표 지점, 사건 좌표(50.45, 30.52) 아님
    assert ua["level"] == 4 and ua["verified"] is True and ua["sources"] == 17 and ua["dir"] == "worse"
    assert ua["changes_24h"] == 2 and ua["latest"]["title"].startswith("Car explosion")
    assert ua["latest"]["level"] == 4
    assert ir["followed"] is True and ir["dir"] == "ease" and ir["level"] == 3
    assert mm["verified"] is False and mm["level"] == 4 and mm["changes_24h"] == 0 and mm["dir"] == "flat"
    assert be["level"] == 1                          # 제재는 사람이 다치지 않으니 1단계
    assert body["headline"]["country_code"] == "IR"  # 24시간 안 확인된 것 중 대표
    assert body["next_refresh_sec"] == 300
    text = res.text
    for banned in ('"kscore"', '"severity"', '"lat"', '"lon"', '"confidence"', "50.45"):
        assert banned not in text


@pytest.mark.asyncio
async def test_globe_keeps_followed_country_past_cap(db, monkeypatch):
    monkeypatch.setattr(widget_router, "GLOBE_MAX_PINS", 2)
    db.add_all([
        _cluster("UA", "Newest Ukrainian story, plenty of outlets", hours_ago=0.1),
        _cluster("IR", "Second newest story about Iran and the navy", hours_ago=0.2),
        _cluster("JP", "Older Japanese story that the user follows here", hours_ago=10),
    ])
    await db.flush()
    body = (await _call(db, "GET", "/widget/globe?countries=JP")).json()
    assert [p["code"] for p in body["pins"]] == ["UA", "JP"]


@pytest.mark.asyncio
async def test_live_activity_token_register_replace_remove(db):
    user = User(firebase_uid=f"la-{uuid.uuid4()}", plan="free")
    db.add(user)
    await db.flush()
    t1, t2 = "ab" * 40, "cd" * 40

    assert (await _call(db, "POST", "/widget/live-activity/token", user=user,
                        json={"kind": "start", "token": t1, "lang": "ko"})).status_code == 200
    assert (await _call(db, "POST", "/widget/live-activity/token", user=user,
                        json={"kind": "start", "token": t2.upper()})).status_code == 200
    rows = {r.token: r for r in (await db.execute(select(LiveActivityToken))).scalars()}
    assert rows[t1].status == "replaced" and rows[t2].status == "active"

    assert (await _call(db, "POST", "/widget/live-activity/token", user=user,
                        json={"kind": "start", "token": "zz" * 40})).status_code == 422
    assert (await _call(db, "POST", "/widget/live-activity/token",
                        json={"kind": "start", "token": t1})).status_code in (401, 403)

    assert (await _call(db, "DELETE", "/widget/live-activity/token", user=user, json={"token": t2})).status_code == 200
    await db.refresh(rows[t2])
    assert rows[t2].status == "ended"


def test_payload_shapes():
    c = _cluster("UA", "BREAKING: Car explosion in central Kyiv, deaths reported", severity=90, sources=17)
    c.id = uuid.uuid4()
    st = la.content_state(c, "en", followed=True)
    assert st["title"] == "Car explosion in central Kyiv, deaths reported"
    assert st["level"] == 4 and st["sources"] == 17 and st["country"] == "UA" and st["followed"] is True
    assert st["url"].endswith(str(c.id)) and isinstance(st["eventAt"], float)

    start = la.build_payload("start", st, "ko", now=1000.0, with_alert=False)["aps"]
    assert start["event"] == "start" and start["attributes-type"] == "IssueAlertAttributes"
    assert start["alert"]["title"] == "심각 · 매체 17곳 확인" and start["sound"] == "default"
    assert start["stale-date"] == 1000 + 3 * 3600

    upd = la.build_payload("update", {**st, "level": 2}, "en", now=1000.0, with_alert=False)["aps"]
    assert "alert" not in upd and "attributes" not in upd and upd["content-state"]["level"] == 2


class FakeApns:
    def __init__(self, dead=()):
        self.sent = []
        self.dead = set(dead)

    async def send(self, token, payload, *, sandbox, priority):
        self.sent.append((token, payload["aps"]["event"], payload["aps"].get("alert")))
        return (410, "Unregistered") if token in self.dead else (200, "")

    async def close(self):
        pass


@pytest.mark.asyncio
async def test_push_rules(db, redis_mock):
    """팔로우한 나라만, 푸시로 이미 받은 소식은 건너뜀, 펼쳐 알리기는 새로 띄울 때·경계 이상만 (12/13)."""
    now = datetime.now(timezone.utc)
    fan, world, fresh_user, ir_fan, pushed = (User(firebase_uid=f"u-{uuid.uuid4()}", plan="free") for _ in range(5))
    db.add_all([fan, world, fresh_user, ir_fan, pushed])
    await db.flush()
    ir = _cluster("IR", "Tanker seized in the Strait of Hormuz by navy", minutes_ago=3, severity=90)
    db.add_all([
        UserArea(user_id=fan.id, area_type="country", country_code="UA"),
        # fan: 떠 있는 아일랜드가 있다(update) + start 토큰
        LiveActivityToken(user_id=fan.id, kind="update", token="11" * 40, lang="en", last_seen_at=now),
        LiveActivityToken(user_id=fan.id, kind="start", token="12" * 40, lang="en", last_seen_at=now),
        # world: 팔로우 없음 → 심각 단계여도 띄우지 않는다
        LiveActivityToken(user_id=world.id, kind="start", token="21" * 40, lang="ko", last_seen_at=now),
        # fresh_user: update 토큰이 죽었다 → start 로 새로 띄운다
        UserArea(user_id=fresh_user.id, area_type="country", country_code="UA"),
        LiveActivityToken(user_id=fresh_user.id, kind="update", token="31" * 40, lang="en", last_seen_at=now),
        LiveActivityToken(user_id=fresh_user.id, kind="start", token="32" * 40, lang="en", last_seen_at=now),
        # ir_fan: IR 팔로우, 한국어
        UserArea(user_id=ir_fan.id, area_type="country", country_code="IR"),
        LiveActivityToken(user_id=ir_fan.id, kind="start", token="41" * 40, lang="ko", last_seen_at=now),
        # pushed: IR 팔로우, 같은 소식을 푸시로 이미 받음
        UserArea(user_id=pushed.id, area_type="country", country_code="IR"),
        LiveActivityToken(user_id=pushed.id, kind="start", token="51" * 40, lang="en", last_seen_at=now),
        _cluster("UA", "Drone strike hits Kharkiv power station overnight", minutes_ago=5, severity=40),
        ir,
        _cluster("JP", "Old verified story outside the twenty minute window", minutes_ago=90, severity=90),
        _cluster("SD", "Unverified claim that must not reach the island", minutes_ago=2, verified=False, severity=90),
    ])
    await db.flush()
    await redis_mock.setex(f"push:u:{pushed.id}:{ir.id}", 3600, "1")

    fake = FakeApns(dead={"31" * 40})
    res = await la.push_live_activities(db, redis_mock, client=fake, now=now)
    assert res["candidates"] == 2 and res["expired"] == 1

    by_tok = {}
    for tok, ev, alert in fake.sent:
        by_tok.setdefault(tok, []).append((ev, alert))
    # fan: UA(팔로우, 2단계)만 떠 있는 아일랜드 갱신. 2단계라 펼치지 않는다. IR 은 팔로우 안 해서 없음
    assert by_tok["11" * 40] == [("update", None)]
    assert "12" * 40 not in by_tok
    # world: 팔로우한 나라가 없으면 아무것도 안 띄운다
    assert "21" * 40 not in by_tok
    # fresh_user: 죽은 update 토큰 → start 로 넘어감
    assert [e for e, _ in by_tok["31" * 40]] == ["update"]
    assert [e for e, _ in by_tok["32" * 40]] == ["start"]
    dead = (await db.execute(select(LiveActivityToken).where(LiveActivityToken.token == "31" * 40))).scalar_one()
    assert dead.status == "expired"
    # ir_fan: IR(4단계)을 새로 띄움, 한국어 문구
    assert by_tok["41" * 40] == [("start", {"title": "심각 · 매체 3곳 확인", "body": "Tanker seized in the Strait of Hormuz by navy"})]
    # pushed: 푸시로 이미 받은 소식이라 건너뜀
    assert "51" * 40 not in by_tok
    # 아일랜드로 보낸 소식은 푸시에서 빼도록 표시가 남는다
    assert await redis_mock.exists(f"la:u:{ir_fan.id}:{ir.id}")

    # 다시 돌려도 같은 소식은 두 번 안 보낸다
    fake2 = FakeApns()
    res2 = await la.push_live_activities(db, redis_mock, client=fake2, now=now)
    assert res2["candidates"] == 0 and fake2.sent == []


@pytest.mark.asyncio
async def test_push_disabled_without_config(db, redis_mock):
    assert (await la.push_live_activities(db, redis_mock)) == {"status": "disabled"}
