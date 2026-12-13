"""요금제 개편(PRD 2026-12-14) API 테스트. 메일은 보내지 않고 부른 기록만 남긴다."""
import uuid
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from sqlalchemy import func, select

from backend.app.models.paywall_event import PaywallEvent
from backend.app.models.pricing import (
    ApiKey, BusinessInquiry, CalendarFeed, SafetyCheckin, ShareMoment, UserContact,
)
from backend.app.models.story_archive import StoryArchive
from backend.app.models.subscription import PaymentHistory, Subscription
from backend.app.models.user import User, UserArea
from backend.tests.pricing_helpers import client, make_user

pytestmark = pytest.mark.asyncio
NOW = datetime.now(timezone.utc)


@pytest.fixture
def mails(monkeypatch):
    """pricing_mail 의 보내기 함수를 가짜로 바꾸고 부른 기록을 돌려준다."""
    from backend.app.services import pricing_mail
    sent: list[tuple] = []

    def fake(name):
        def _f(*a, **kw):
            sent.append((name, a))
            return True
        return _f

    for n in ("send_contact_invite", "send_checkin_mail", "send_team_alert_mail", "send_broadcast_mail",
              "send_inquiry_notice", "send_inquiry_autoreply"):
        monkeypatch.setattr(pricing_mail, n, fake(n))
    return sent


def _story(days_ago=1.0, *, cc="UA", lat=50.45, lon=30.52, verified=True, title="Missile strike on port",
           severity=70, topic="conflict"):
    t = NOW - timedelta(days=days_ago)
    return StoryArchive(
        id=uuid.uuid4(), country_code=cc, topic=topic, title=title, title_ko="항구 공격",
        lat=lat, lon=lon, severity=severity, confidence=0.9, is_verified=verified, independent_sources=3,
        event_count=4, source_tiers=["A"], outlets=[{"name": "AP", "url": "https://apnews.com/a"}],
        first_event_at=t - timedelta(hours=2), last_event_at=t,
    )


# ── 요금표·도시 검색·업무용 안내 ─────────────────────────────────────────────

async def test_plans_and_places_and_business_info(db):
    async with client(db) as c:
        plans = (await c.get("/plans")).json()
        assert {p["id"] for p in plans["plans"]} >= {"free", "pro", "business"}
        assert plans["limits"]["pro"]["places"] == 10
        r = await c.get("/places/search", params={"q": "Busan"})
        assert r.status_code == 200 and r.json()["items"][0]["country_code"] == "KR"
        assert "GeoNames" in r.json()["attribution"]
        info = (await c.get("/business/info")).json()
        assert "sms" in info["not_offered"] and info["team_sizes"]


# ── 도시 + 반경 장소, 여행 날짜 ──────────────────────────────────────────────

async def test_radius_area_and_trip_dates_gating(db):
    from backend.app.services.places import search_cities
    busan = search_cities("Busan", limit=1)[0]
    free = await make_user(db, "free")
    async with client(db, free) as c:
        r = await c.post("/me/areas", json={"area_type": "radius", "geonameid": busan.geonameid, "radius_km": 100})
        assert r.status_code == 201, r.text
        a = r.json()
        assert a["area_type"] == "radius" and a["country_code"] == "KR" and a["radius_km"] == 100
        assert a["label"] == busan.name and a["lat"] == pytest.approx(busan.lat)
        assert (await c.post("/me/areas", json={"area_type": "radius", "geonameid": busan.geonameid,
                                                "radius_km": 70})).status_code == 422  # 고를 수 있는 반경만
        r = await c.post("/me/areas", json={"area_type": "radius", "geonameid": busan.geonameid,
                                            "starts_on": "2026-12-20", "ends_on": "2026-12-22"})
        assert r.status_code == 403 and r.json()["detail"]["required"] == "pro"  # 여행 날짜는 Pro
    pro = await make_user(db, "pro")
    async with client(db, pro) as c:
        r = await c.post("/me/areas", json={"area_type": "radius", "geonameid": busan.geonameid,
                                            "starts_on": "2026-12-20", "ends_on": "2026-12-22"})
        assert r.status_code == 201 and r.json()["starts_on"] == "2026-12-20"
        assert (await c.post("/me/areas", json={"area_type": "radius", "geonameid": busan.geonameid,
                                                "starts_on": "2026-12-22", "ends_on": "2026-12-20"})).status_code == 422


async def test_alert_frequency_needs_pro(db):
    free = await make_user(db, "free")
    async with client(db, free) as c:
        r = await c.patch("/me/preferences", json={"alert_frequency": "daily"})
        assert r.status_code == 403
    pro = await make_user(db, "pro")
    async with client(db, pro) as c:
        r = await c.patch("/me/preferences", json={"alert_frequency": "weekly"})
        assert r.status_code == 200 and r.json()["alert_frequency"] == "weekly"


# ── 결제 단계 기록 ───────────────────────────────────────────────────────────

async def test_paywall_events_anonymous_and_funnel(db):
    from backend.app.services.paywall import PAYWALL_FUNNEL, funnel
    async with client(db) as c:
        for action in ("shown", "click", "login_required"):
            r = await c.post("/me/paywall-event", json={"trigger": "place_limit", "action": action,
                                                        "session_id": "s-anon-1", "meta": {"cycle": "monthly"}})
            assert r.status_code == 201, r.text
        r = await c.post("/me/paywall-event", json={"trigger": "x", "action": "hack", "session_id": "s"})
        assert r.json()["status"] == "ignored"
    rows = (await db.execute(select(PaywallEvent).where(PaywallEvent.session_id == "s-anon-1"))).scalars().all()
    assert len(rows) == 3 and all(r.user_id is None for r in rows) and rows[0].meta == {"cycle": "monthly"}
    out = await funnel(db, PAYWALL_FUNNEL, days=30)
    steps = {s["action"]: s["sessions"] for s in out["steps"]}
    assert steps["shown"] >= 1 and steps["click"] >= 1


async def test_paywall_meta_is_trimmed(db):
    async with client(db) as c:
        big = {f"k{i}": "v" * 500 for i in range(30)}
        assert (await c.post("/me/paywall-event", json={"trigger": "t", "action": "shown", "session_id": "s-big",
                                                        "meta": big})).status_code == 201
    row = (await db.execute(select(PaywallEvent).where(PaywallEvent.session_id == "s-big"))).scalar_one()
    assert len(row.meta) <= 10 and all(len(str(v)) <= 64 for v in row.meta.values())


# ── 업무용 문의 ──────────────────────────────────────────────────────────────

async def test_business_inquiry_saves_and_honeypot(db, mails):
    async with client(db) as c:
        r = await c.post("/business/inquiries", json={"email": "a@acme.com", "use_case": "Monitor ports",
                                                      "team_size": "3-10", "interests": ["team_alerts", "x"],
                                                      "lang": "ko", "session_id": "s-biz"})
        assert r.status_code == 201, r.text
        bot = await c.post("/business/inquiries", json={"email": "b@bot.com", "use_case": "spam", "website": "x"})
        assert bot.status_code == 201 and "id" not in bot.json()
        assert (await c.post("/business/inquiries", json={"email": "nope", "use_case": "x"})).status_code == 422
    rows = (await db.execute(select(BusinessInquiry))).scalars().all()
    assert [r.email for r in rows] == ["a@acme.com"]
    inq = rows[0]
    assert inq.ip_hash and len(inq.ip_hash) == 64 and inq.interests == ["team_alerts"] and inq.lang == "ko"
    assert [m[0] for m in mails] == ["send_inquiry_notice", "send_inquiry_autoreply"]
    ev = (await db.execute(select(PaywallEvent).where(PaywallEvent.action == "inquiry"))).scalars().all()
    assert ev and ev[0].session_id == "s-biz"


async def test_admin_inquiries_need_admin(db):
    u = await make_user(db, "pro")
    async with client(db, u) as c:
        assert (await c.get("/admin/business/inquiries")).status_code == 403
    admin = await make_user(db, "free")
    admin.role = "admin"
    await db.flush()
    async with client(db, admin) as c:
        assert (await c.get("/admin/business/funnel")).status_code == 200
        assert (await c.get("/admin/paywall/funnel")).status_code == 200


# ── 안전 연락처·안부 ─────────────────────────────────────────────────────────

async def test_contacts_confirm_and_checkin(db, mails):
    u = await make_user(db, "free", email="me@x.com", display_name="Kim")
    async with client(db, u) as c:
        assert (await c.post("/me/checkins", json={"status": "safe"})).status_code == 409
        assert (await c.post("/me/contacts", json={"email": "ME@x.com"})).status_code == 422  # 나 자신
        r = await c.post("/me/contacts", json={"email": "Mom@Example.com", "name": "Mom"})
        assert r.status_code == 201 and r.json()["status"] == "pending"
        assert (await c.post("/me/contacts", json={"email": "dad@example.com"})).status_code == 403  # 무료 1명
        assert (await c.post("/me/contacts", json={"email": "t@example.com", "kind": "team"})).status_code == 403
        # 확인 전에는 안부를 보낼 곳이 없다
        assert (await c.post("/me/checkins", json={"status": "safe"})).status_code == 409
        token = (await db.execute(select(UserContact.token).where(UserContact.user_id == u.id))).scalar_one()
        page = await c.get("/contacts/confirm", params={"token": token})
        assert page.status_code == 200 and "text/html" in page.headers["content-type"]
        assert (await c.get("/contacts/confirm", params={"token": "nope"})).status_code == 404
        r = await c.post("/me/checkins", json={"status": "need_help", "note": "at hotel", "place_label": "Busan"})
        assert r.status_code == 201, r.text
        assert r.json()["sent_count"] == 1 and r.json()["recipients"] == 1
        hist = (await c.get("/me/checkins")).json()
        assert hist["confirmed_contacts"] == 1 and hist["items"][0]["status"] == "need_help"
        assert (await c.post(f"/contacts/unsubscribe?token={token}")).status_code == 200
        assert (await c.post("/me/checkins", json={"status": "safe"})).status_code == 409
    names = [m[0] for m in mails]
    assert names == ["send_contact_invite", "send_checkin_mail"]
    assert mails[0][1][0] == "mom@example.com"  # 소문자로 저장


async def test_contact_resend_cooldown(db, mails):
    u = await make_user(db, "pro")
    async with client(db, u) as c:
        cid = (await c.post("/me/contacts", json={"email": "a@example.com"})).json()["id"]
        assert (await c.post(f"/me/contacts/{cid}/resend")).status_code == 429


# ── 그 순간 공유·여행 카드 ───────────────────────────────────────────────────

async def test_share_moment_flow(db):
    db.add(_story(2))
    await db.flush()
    free = await make_user(db, "free")
    pro = await make_user(db, "pro")
    ts = (NOW - timedelta(days=2)).isoformat()
    async with client(db, free) as c:
        assert (await c.post("/share/moments", json={"ts": ts})).status_code == 403
        assert (await c.get("/history/at", params={"ts": (NOW - timedelta(days=10)).isoformat()})).status_code == 403
    async with client(db, pro) as c:
        r = await c.post("/share/moments", json={"ts": ts, "lat": 50.4, "lon": 30.5, "note": "port"})
        assert r.status_code == 201, r.text
        slug = r.json()["slug"]
        assert len(slug) == 10 and r.json()["url"].endswith(f"/m/{slug}")
        assert (await c.post("/share/moments", json={"ts": (NOW + timedelta(days=1)).isoformat()})).status_code == 422
        assert (await c.get("/history/at", params={"ts": (NOW - timedelta(days=60)).isoformat()})).status_code == 403
        assert (await c.get("/history/at", params={"ts": (NOW - timedelta(days=200)).isoformat()})).status_code == 422
    async with client(db) as c:
        m = await c.get(f"/share/moments/{slug}")
        assert m.status_code == 200 and m.json()["view_count"] == 1 and len(m.json()["items"]) == 1
        assert "kscore" not in m.text and "severity" not in m.json()["items"][0]
        assert (await c.get("/share/moments/zzzzzzzzzz")).status_code == 404


async def test_trip_card_radius_and_dates(db):
    from backend.app.services.places import search_cities
    kyiv = search_cities("Kyiv", limit=1)[0]
    db.add_all([_story(1, lat=kyiv.lat + 0.1, lon=kyiv.lon), _story(2, lat=46.48, lon=30.73),  # 오데사는 반경 밖
                _story(1, lat=kyiv.lat, lon=kyiv.lon, verified=False)])
    await db.flush()
    free = await make_user(db, "free")
    pro = await make_user(db, "pro")
    area = UserArea(user_id=pro.id, area_type="radius", country_code="UA", label=kyiv.name, lat=kyiv.lat,
                    lon=kyiv.lon, radius_km=50, geonameid=kyiv.geonameid,
                    starts_on=date(2026, 12, 20), ends_on=date(2026, 12, 24))
    other = UserArea(user_id=free.id, area_type="country", country_code="UA")
    db.add_all([area, other])
    await db.flush()
    async with client(db, free) as c:
        assert (await c.post(f"/me/areas/{other.id}/share", json={})).status_code == 403
    async with client(db, pro) as c:
        assert (await c.post(f"/me/areas/{other.id}/share", json={})).status_code == 404  # 남의 장소
        r = await c.post(f"/me/areas/{area.id}/share", json={"show_dates": False})
        assert r.status_code == 200
        slug = r.json()["slug"]
    async with client(db) as c:
        card = (await c.get(f"/share/trips/{slug}")).json()
        assert card["verified_stories_7d"] == 1 and card["starts_on"] is None
        assert "lat" not in card and card["attribution"]
    async with client(db, pro) as c:
        await c.post(f"/me/areas/{area.id}/share", json={"show_dates": True})
    async with client(db) as c:
        assert (await c.get(f"/share/trips/{slug}")).json()["starts_on"] == "2026-12-20"
    async with client(db, pro) as c:
        assert (await c.delete(f"/me/areas/{area.id}/share")).status_code == 204
    async with client(db) as c:
        assert (await c.get(f"/share/trips/{slug}")).status_code == 404


# ── 캘린더 가져오기 ──────────────────────────────────────────────────────────

ICS_TRIP = (
    "BEGIN:VCALENDAR\r\n"
    "BEGIN:VEVENT\r\nUID:a\r\nSUMMARY:Secret client visit\r\nLOCATION:Busan, South Korea\r\n"
    "DTSTART;VALUE=DATE:{s}\r\nDTEND;VALUE=DATE:{e}\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:b\r\nSUMMARY:Call\r\nDTSTART;VALUE=DATE:{s}\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:c\r\nSUMMARY:Somewhere\r\nLOCATION:Qwxyzzz Nowhere\r\nDTSTART;VALUE=DATE:{s}\r\nEND:VEVENT\r\n"
    "END:VCALENDAR\r\n"
)


async def test_calendar_upload_creates_trip_areas(db):
    s = (NOW + timedelta(days=10)).strftime("%Y%m%d")
    e = (NOW + timedelta(days=13)).strftime("%Y%m%d")
    ics = ICS_TRIP.format(s=s, e=e).encode()
    free = await make_user(db, "free")
    async with client(db, free) as c:
        r = await c.post("/me/calendar-feeds/upload", files={"file": ("trip.ics", ics, "text/calendar")})
        assert r.status_code == 403
    pro = await make_user(db, "pro")
    async with client(db, pro) as c:
        r = await c.post("/me/calendar-feeds/upload", files={"file": ("trip.ics", ics, "text/calendar")})
        assert r.status_code == 201, r.text
        body = r.json()["result"]
        assert body["status"] == "ok" and body["created"] == 1
        assert {u["reason"] for u in body["unmatched"]} == {"no_location", "not_found"}
        assert (await c.post("/me/calendar-feeds", json={"url": "https://evil.example.com/a.ics"})).status_code == 422
    areas = (await db.execute(select(UserArea).where(UserArea.user_id == pro.id))).scalars().all()
    assert len(areas) == 1 and areas[0].source == "ics" and areas[0].country_code == "KR"
    assert areas[0].radius_km == 50 and areas[0].starts_on.strftime("%Y%m%d") == s
    assert "Secret" not in (areas[0].label or "")  # 일정 제목은 저장하지 않는다
    feed_id = areas[0].feed_id
    async with client(db, pro) as c:
        assert (await c.delete(f"/me/calendar-feeds/{feed_id}")).status_code == 204
    assert (await db.execute(select(func.count()).select_from(UserArea).where(UserArea.user_id == pro.id))).scalar() == 0
    assert await db.get(CalendarFeed, feed_id) is None or not (await db.get(CalendarFeed, feed_id)).is_active


# ── 업무용 내보내기·API ──────────────────────────────────────────────────────

async def test_export_csv_withholds_verbatim_titles(db):
    from backend.app.models.normalized_event import NormalizedEvent
    s1 = _story(1, title="Exact article headline here")
    s2 = _story(2, title="=1+1 written by us")
    db.add_all([s1, s2, NormalizedEvent(title="Exact article headline here", topic="conflict", severity=50,
                                        source_tier="A", confidence=0.9, dedup_key="d1", event_time=NOW)])
    await db.flush()
    pro = await make_user(db, "pro")
    biz = await make_user(db, "business")
    async with client(db, pro) as c:
        r = await c.get("/business/export/stories.csv")
        assert r.status_code == 403 and r.json()["detail"]["required"] == "business"
    async with client(db, biz) as c:
        r = await c.get("/business/export/stories.csv?days=7")
        assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
        text = r.content.decode("utf-8-sig")
    assert "Exact article headline here" not in text
    assert "'=1+1 written by us" in text
    assert "true" in text  # title_withheld


async def test_api_keys_and_quota(db, redis_mock):
    biz = await make_user(db, "business")
    db.add(_story(0.5))
    await db.flush()
    async with client(db, biz, redis=redis_mock) as c:
        keys = []
        for i in range(3):
            r = await c.post("/me/api-keys", json={"name": f"k{i}"})
            assert r.status_code == 201
            keys.append(r.json())
        assert (await c.post("/me/api-keys", json={})).status_code == 403  # 3개까지
        raw = keys[0]["key"]
        assert raw.startswith("wwp_") and "key" not in (await c.get("/me/api-keys")).json()["items"][0]
    stored = (await db.execute(select(ApiKey).where(ApiKey.id == keys[0]["id"]))).scalar_one()
    assert stored.key_hash != raw and raw not in stored.key_hash  # 원문은 저장 안 함
    async with client(db, None, redis=redis_mock) as c:
        assert (await c.get("/api/v1/stories")).status_code == 401
        r = await c.get("/api/v1/stories", headers={"X-API-Key": raw})
        assert r.status_code == 200 and len(r.json()["items"]) == 1 and r.json()["attribution"]
        await redis_mock.set(f"api:quota:{keys[0]['id']}:{datetime.now(timezone.utc).strftime('%Y%m%d')}", 2000)
        r = await c.get("/api/v1/stories", headers={"X-API-Key": raw})
        assert r.status_code == 429
    async with client(db, biz, redis=redis_mock) as c:
        assert (await c.delete(f"/me/api-keys/{keys[1]['id']}")).status_code == 204
    async with client(db, None, redis=redis_mock) as c:
        assert (await c.get("/api/v1/stories", headers={"X-API-Key": keys[1]["key"]})).status_code == 401
    # 업무용을 그만두면 키가 있어도 막힌다
    biz.plan = "pro"
    await db.flush()
    async with client(db, None, redis=redis_mock) as c:
        assert (await c.get("/api/v1/stories", headers={"X-API-Key": keys[2]["key"]})).status_code == 403


async def test_webhooks_business_only_and_url_rules(db, monkeypatch):
    import backend.app.routers.business_tools as bt
    posted = []
    monkeypatch.setattr(bt, "post_webhook", lambda url, payload: posted.append((url, payload)) or "ok")
    pro = await make_user(db, "pro")
    async with client(db, pro) as c:
        assert (await c.post("/me/webhooks", json={"url": "https://hooks.slack.com/services/a/b/c"})).status_code == 403
    biz = await make_user(db, "business")
    async with client(db, biz) as c:
        assert (await c.post("/me/webhooks", json={"url": "https://evil.com/hook"})).status_code == 422
        r = await c.post("/me/webhooks", json={"url": "https://hooks.slack.com/services/a/b/c", "label": "ops"})
        assert r.status_code == 201 and r.json()["kind"] == "slack"
        assert "services/a/b/c" not in r.text  # 주소 전체는 다시 보여 주지 않는다
        t = await c.post(f"/me/webhooks/{r.json()['id']}/test")
        assert t.status_code == 200 and posted


async def test_sectors_business_only(db):
    pro = await make_user(db, "pro")
    async with client(db, pro) as c:
        assert (await c.put("/me/sectors", json={"sectors": ["energy"]})).status_code == 403
    biz = await make_user(db, "business")
    async with client(db, biz) as c:
        r = await c.put("/me/sectors", json={"sectors": ["energy", "energy", "nope", "shipping"]})
        assert r.status_code == 200
        assert r.json()["sectors"] == ["energy", "shipping"]


# ── 여행 패스 결제 ───────────────────────────────────────────────────────────

def _pay(user, pid, amount=599):
    return SimpleNamespace(payment_id=pid, subscription_id=None, product_id="prod_tp", total_amount=amount,
                           currency="USD", metadata={"user_id": str(user.id), "session_id": "s-tp"},
                           created_at=NOW)


async def test_travel_pass_webhook_creates_and_stacks(db, monkeypatch):
    from backend.app.core.config import settings
    from backend.app.routers import dodopayments as dp
    monkeypatch.setattr(settings, "dodo_product_travel_pass", "prod_tp")
    u = await make_user(db, "free")
    await dp._handle_payment_succeeded(_pay(u, "pay_1"), db)
    await db.refresh(u)
    assert u.plan == "pro"
    sub = (await db.execute(select(Subscription).where(Subscription.user_id == u.id))).scalar_one()
    assert sub.billing_interval == "pass_30d" and sub.auto_renewing is False
    first_exp = dp._aware(sub.expires_at)
    assert timedelta(days=29) < first_exp - NOW < timedelta(days=31)
    # 같은 결제가 다시 와도 기간이 늘지 않는다
    await dp._handle_payment_succeeded(_pay(u, "pay_1"), db)
    await db.refresh(sub)
    assert dp._aware(sub.expires_at) == first_exp
    # 두 번째 패스는 남은 기간 뒤에 30일
    await dp._handle_payment_succeeded(_pay(u, "pay_2"), db)
    await db.refresh(sub)
    assert dp._aware(sub.expires_at) - first_exp == timedelta(days=30)
    n = (await db.execute(select(func.count()).select_from(PaymentHistory).where(PaymentHistory.user_id == u.id))).scalar()
    assert n == 2
    ev = (await db.execute(select(PaywallEvent).where(PaywallEvent.action == "purchase",
                                                      PaywallEvent.user_id == u.id))).scalars().all()
    assert ev


async def test_checkout_sellable_rules(db):
    from fastapi import HTTPException
    from backend.app.routers import dodopayments as dp
    free = await make_user(db, "free")
    with pytest.raises(HTTPException) as e:
        await dp._check_sellable("pro_plus", "monthly", free, db)
    assert e.value.status_code == 410
    assert await dp._check_sellable("travel_pass", "monthly", free, db) == "pass_30d"
    biz = await make_user(db, "business")
    with pytest.raises(HTTPException) as e:
        await dp._check_sellable("travel_pass", "monthly", biz, db)
    assert e.value.status_code == 409
    paid = await make_user(db, "pro")
    db.add(Subscription(user_id=paid.id, plan="pro", status="active", platform="dodopayments",
                        billing_interval="monthly", expires_at=NOW + timedelta(days=20)))
    await db.flush()
    with pytest.raises(HTTPException) as e:
        await dp._check_sellable("travel_pass", "monthly", paid, db)
    assert e.value.status_code == 409
    trial = await make_user(db, "pro")
    db.add(Subscription(user_id=trial.id, plan="pro", status="trial", platform="trial", amount=0,
                        billing_interval="monthly", expires_at=NOW + timedelta(days=5)))
    await db.flush()
    assert await dp._check_sellable("travel_pass", "monthly", trial, db) == "pass_30d"


async def test_travel_pass_checkout_without_product_is_refused(db, monkeypatch):
    from backend.app.core.config import settings
    monkeypatch.setattr(settings, "dodo_product_travel_pass", "")
    u = await make_user(db, "free")
    async with client(db, u) as c:
        r = await c.post("/payments/dodo/create-checkout", json={"plan": "travel_pass"})
        assert r.status_code == 500 and "상품 ID" in r.json()["detail"]
        r = await c.post("/payments/dodo/create-checkout", json={"plan": "pro_plus"})
        assert r.status_code == 410 and r.json()["detail"]["code"] == "PLAN_RETIRED"
