"""요금제 개편(PRD 2026-12-14) 단위 테스트: 권한표, 알림 빈도·날짜 창, 장소 검색, 원자재 약관,
웹훅 주소, CSV 주입, ICS 읽기, 라우트 등록 상태."""
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi.routing import APIRoute

from backend.app.core import entitlements as ent
from backend.app.main import app


# ── 권한표 ──────────────────────────────────────────────────────────────────

def test_limits_table_matches_prd():
    f, p, b = ent.limits_for("free"), ent.limits_for("pro"), ent.limits_for("business")
    assert (f.places, p.places, b.places) == (2, 10, 50)
    assert (f.daily_push, p.daily_push, b.daily_push) == (5, 50, 200)
    assert (f.history_days, p.history_days, b.history_days) == (7, 30, 90)
    assert (f.safety_contacts, p.safety_contacts, b.safety_contacts) == (1, 5, 20)
    assert (f.calendar_feeds, p.calendar_feeds, b.calendar_feeds) == (0, 3, 10)
    assert f.alert_frequencies == ("instant",)
    assert set(p.alert_frequencies) == {"instant", "daily", "weekly"}
    assert b.sectors == 8 and b.team_recipients == 50 and b.team_webhooks == 5
    assert p.sectors == 0 and p.team_webhooks == 0


def test_pro_plus_is_pro_and_unknown_is_free():
    assert ent.limits_for("pro_plus") == ent.limits_for("pro")
    assert ent.limits_for(None) == ent.limits_for("free")
    assert ent.limits_for("weird") == ent.limits_for("free")
    assert ent.at_least("business", "pro") and not ent.at_least("pro_plus", "business")


def test_required_plan_for_days():
    assert ent.required_plan_for_days(7) == "free"
    assert ent.required_plan_for_days(30) == "pro"
    assert ent.required_plan_for_days(90) == "business"


def test_limit_detail_points_to_next_plan():
    assert ent.limit_detail("places", 2, "free")["next_plan"] == "pro"
    assert ent.limit_detail("places", 10, "pro")["next_plan"] == "business"
    assert ent.limit_detail("places", 50, "business")["next_plan"] is None
    d = ent.plan_required_detail("business", "pro")
    assert d["code"] == "PLAN_REQUIRED" and d["upgrade_url"] == "/business"


def test_catalog_travel_pass_availability(monkeypatch):
    from backend.app.core.config import settings
    monkeypatch.setattr(settings, "dodo_product_travel_pass", "")
    tp = next(p for p in ent.catalog()["passes"] if p["id"] == "travel_pass")
    assert tp["available"] is False and tp["stacks"] is True
    monkeypatch.setattr(settings, "dodo_product_travel_pass", "prod_x")
    tp = next(p for p in ent.catalog()["passes"] if p["id"] == "travel_pass")
    assert tp["available"] is True
    # 원본 표는 바뀌지 않는다
    assert "available" not in ent.CATALOG["passes"][0]
    assert "pro_plus" in ent.catalog()["retired"]


# ── 알림 빈도·여행 날짜 창 ───────────────────────────────────────────────────

def test_effective_frequency_follows_plan():
    from worker.push.push_service import effective_frequency
    assert effective_frequency("free", "daily") == "instant"  # 무료로 돌아가면 바로 받기
    assert effective_frequency("pro", "daily") == "daily"
    assert effective_frequency("business", "weekly") == "weekly"
    assert effective_frequency("pro", None) == "instant"
    assert effective_frequency("pro", "hourly") == "instant"


def test_area_window_open():
    from worker.push.push_service import area_window_open
    today = date(2026, 12, 14)
    assert area_window_open(None, None, today)
    assert area_window_open(date(2026, 12, 17), date(2026, 12, 20), today)       # 3일 전부터
    assert not area_window_open(date(2026, 12, 18), date(2026, 12, 20), today)   # 4일 전
    assert area_window_open(date(2026, 12, 1), date(2026, 12, 13), today)        # 끝난 다음 날까지
    assert not area_window_open(date(2026, 12, 1), date(2026, 12, 12), today)


def test_summary_due_local_8am():
    from worker.push.push_service import summary_due
    # 2026-12-14 은 월요일. 서울 8시 = UTC 23시(전날)
    seoul_8 = datetime(2026, 12, 13, 23, 0, tzinfo=timezone.utc)
    assert summary_due("daily", "Asia/Seoul", seoul_8)
    assert summary_due("weekly", "Asia/Seoul", seoul_8)
    assert not summary_due("daily", "Asia/Seoul", seoul_8 + timedelta(hours=1))
    tue_8 = seoul_8 + timedelta(days=1)
    assert summary_due("daily", "Asia/Seoul", tue_8) and not summary_due("weekly", "Asia/Seoul", tue_8)
    assert summary_due("instant", "Asia/Seoul", seoul_8 + timedelta(hours=5))
    assert summary_due("daily", "Not/AZone", datetime(2026, 12, 14, 8, tzinfo=timezone.utc))


def test_split_summary_users_critical_bypass():
    from worker.push.push_service import _TargetResult, _TokenInfo, _split_summary_users
    toks = [
        _TokenInfo("a", "web", "u1", plan="pro", frequency="daily"),
        _TokenInfo("b", "web", "u2", plan="pro", frequency="instant"),
        _TokenInfo("c", "web", "u3", plan="business", frequency="weekly"),
    ]
    now, later = _split_summary_users(_TargetResult(list(toks), []), severity=50)
    assert [t.fcm_token for t in now.tokens] == ["b"] and [t.fcm_token for t in later] == ["a", "c"]
    now, later = _split_summary_users(_TargetResult(list(toks), []), severity=85)
    assert len(now.tokens) == 3 and later == []


# ── 장소 검색 ───────────────────────────────────────────────────────────────

def test_city_search_and_distance():
    from backend.app.services.places import city_by_id, haversine_km, match_location, search_cities
    seoul = search_cities("Seoul", limit=3)[0]
    assert seoul.country == "KR" and seoul.population > 1_000_000
    assert search_cities("서울", limit=1)[0].geonameid == seoul.geonameid
    assert city_by_id(seoul.geonameid).name == seoul.name
    busan = search_cities("Busan", limit=1)[0]
    assert 300 < haversine_km(seoul.lat, seoul.lon, busan.lat, busan.lon) < 350
    assert match_location("Hotel Lotte, Busan, South Korea").country == "KR"
    assert match_location("") is None
    assert search_cities("", limit=5) == []


# ── 원자재 약관 (P0-4) ───────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_commodity_filter_hides_yahoo_rows_and_unlicensed(db):
    from sqlalchemy import select
    from backend.app.models.economic_data import CommodityPrice
    from backend.app.routers.impact import _commodity_ok, _indices_ok
    now = datetime.now(timezone.utc)
    db.add_all([
        CommodityPrice(symbol="WTI", name="old", price_usd=70, change_pct=0, price_date="2026-12-10", fetched_at=now),
        CommodityPrice(symbol="WTI", name="eia", price_usd=71, change_pct=1, price_date="2026-12-15", fetched_at=now),
        CommodityPrice(symbol="GOLD", name="gold", price_usd=2000, change_pct=0, price_date="2026-12-15",
                       fetched_at=now),
    ])
    await db.flush()
    rows = (await db.execute(select(CommodityPrice.name).where(_commodity_ok(CommodityPrice)))).scalars().all()
    assert rows == ["eia"]
    from backend.app.models.economic_data import MarketIndex
    assert (await db.execute(select(MarketIndex).where(_indices_ok()))).scalars().all() == []


def test_eia_latest_two_parses_strings_and_skips_blanks():
    from worker.collector.economic_data_collector import _eia_latest_two
    rows = [
        {"period": "2026-12-12", "series": "RWTC", "value": "70.5"},
        {"period": "2026-12-15", "series": "RWTC", "value": "72.0"},
        {"period": "2026-12-14", "series": "RWTC", "value": None},
        {"period": "2026-12-13", "series": "RWTC", "value": "71.0"},
        {"period": "2026-12-15", "series": "RNGWHHD", "value": 3.1},
        {"period": "bad", "series": "RNGWHHD", "value": 3.0},
    ]
    out = _eia_latest_two(rows)
    assert out["RWTC"] == [("2026-12-15", 72.0), ("2026-12-13", 71.0)]
    assert out["RNGWHHD"] == [("2026-12-15", 3.1)]


@pytest.mark.asyncio
async def test_commodity_collector_skips_without_key(db, monkeypatch):
    from worker.collector import economic_data_collector as edc
    monkeypatch.delenv("EIA_API_KEY", raising=False)
    assert await edc.collect_commodity_prices(db) == 0
    assert await edc.collect_market_indices(db) == 0


def test_yfinance_removed_from_requirements():
    import pathlib
    req = (pathlib.Path(__file__).resolve().parents[1] / "requirements.txt").read_text()
    assert "yfinance" not in req


# ── 업무용 웹훅 주소 ────────────────────────────────────────────────────────

@pytest.mark.parametrize("url,kind", [
    ("https://hooks.slack.com/services/T0/B0/xyz", "slack"),
    ("https://acme.webhook.office.com/webhookb2/abc", "teams"),
    ("https://prod-12.westus.logic.azure.com:443/workflows/abc", "teams"),
])
def test_webhook_url_allowed(url, kind):
    from backend.app.services.webhooks import classify_webhook_url
    assert classify_webhook_url(url) == kind


@pytest.mark.parametrize("url", [
    "http://hooks.slack.com/services/x",            # https 만
    "https://hooks.slack.com.evil.com/services/x",  # 비슷한 이름
    "https://user:pw@hooks.slack.com/services/x",   # 계정 정보
    "https://hooks.slack.com:8443/services/x",      # 다른 포트
    "https://webhook.office.com/x",                 # 접미사만
    "https://169.254.169.254/latest/meta-data",     # 내부 주소
    "https://hooks.slack.com/",
    "",
])
def test_webhook_url_blocked(url):
    from backend.app.services.webhooks import WebhookUrlError, classify_webhook_url
    with pytest.raises(WebhookUrlError):
        classify_webhook_url(url)


def test_webhook_payload_shapes():
    from backend.app.services.webhooks import build_payload
    s = build_payload("slack", "Title", ["a", "", "b"], "https://x/y")
    assert s["text"].startswith("*Title*") and "<https://x/y|WeWantPeace>" in s["text"]
    t = build_payload("teams", "Title", ["a"], "https://x/y")
    assert t["type"] == "message"
    assert t["attachments"][0]["contentType"] == "application/vnd.microsoft.card.adaptive"


# ── CSV 내보내기 ────────────────────────────────────────────────────────────

def test_csv_injection_guard():
    from backend.app.services.business_export import to_csv
    row = {
        "id": "1", "title": "=HYPERLINK(\"http://x\")", "title_withheld": False, "country_code": "UA",
        "topic": "conflict", "level": 3, "independent_sources": 2, "first_seen": None, "last_seen": None,
        "lat": None, "lon": None, "location_precision_km": None,
        "outlets": [{"name": "@evil", "url": "-cmd"}],
    }
    out = to_csv([row])
    assert "'=HYPERLINK" in out and "'@evil" in out and "'-cmd" in out


# ── 캘린더(ICS) ─────────────────────────────────────────────────────────────

ICS = (
    "BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"
    "BEGIN:VEVENT\r\nUID:1\r\nSUMMARY:Trip to Busan\r\nLOCATION:Busan\\, South Korea\r\n"
    "DTSTART;VALUE=DATE:20261220\r\nDTEND;VALUE=DATE:20261223\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:2\r\nSUMMARY:Meeting with a very long\r\n  title\r\nLOCATION:Tokyo\r\n"
    "DTSTART;TZID=Asia/Tokyo:20261221T090000\r\nDTEND;TZID=Asia/Tokyo:20261221T100000\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:3\r\nSUMMARY:No place\r\nDTSTART:20261222\r\nEND:VEVENT\r\n"
    "END:VCALENDAR\r\n"
)


def test_parse_ics_dates_and_unfolding():
    from backend.app.services.calendar_import import parse_ics
    evs = parse_ics(ICS)
    assert len(evs) == 3
    assert evs[0].location == "Busan, South Korea"
    assert (evs[0].start, evs[0].end) == (date(2026, 12, 20), date(2026, 12, 22))  # 종일 DTEND 는 하루 뺌
    assert evs[1].summary == "Meeting with a very long title"
    assert evs[1].start == evs[1].end == date(2026, 12, 21)
    assert evs[2].location == ""


@pytest.mark.parametrize("url,ok", [
    ("webcal://p01-caldav.icloud.com/published/2/abc", True),
    ("https://calendar.google.com/calendar/ical/x/basic.ics", True),
    ("https://outlook.office365.com/owa/calendar/x/reachcalendar.ics", True),
    ("https://evil.example.com/cal.ics", False),
    ("http://calendar.google.com/calendar/ical/x/basic.ics", False),
    ("https://127.0.0.1/cal.ics", False),
])
def test_feed_url_allowlist(url, ok):
    from backend.app.services.calendar_import import FeedUrlError, normalize_feed_url
    if ok:
        assert normalize_feed_url(url).startswith("https://")
    else:
        with pytest.raises(FeedUrlError):
            normalize_feed_url(url)


# ── 라우트 등록 ─────────────────────────────────────────────────────────────

def test_no_route_has_unresolved_forward_ref():
    """slowapi 장식자 + `from __future__ import annotations` 를 같이 쓰면 요청 본문 모델이 풀리지 않아
    본문을 못 읽는다(2026-12-14 실제로 5곳). 모든 라우트의 매개변수 타입이 풀렸는지 본다."""
    bad = []
    for r in app.routes:
        if isinstance(r, APIRoute):
            for p in r.dependant.body_params + r.dependant.query_params:
                if "ForwardRef" in repr(getattr(p.field_info, "annotation", None)):
                    bad.append(f"{r.path}:{p.name}")
    assert bad == []
    app.openapi_schema = None
    assert app.openapi()["paths"]


def test_new_routes_registered():
    paths = {r.path for r in app.routes if isinstance(r, APIRoute)}
    for p in ("/plans", "/places/search", "/business/info", "/business/inquiries", "/me/contacts",
              "/contacts/confirm", "/me/checkins", "/history/at", "/share/moments", "/share/trips/{slug}",
              "/me/sectors", "/impact/my-sectors", "/business/export/stories.csv", "/me/api-keys",
              "/api/v1/stories", "/me/webhooks", "/business/broadcast", "/me/calendar-feeds",
              "/sources/freshness", "/admin/business/funnel", "/admin/paywall/funnel"):
        assert p in paths, p


def test_rate_limited_routes_take_response_param():
    """limiter 는 headers_enabled=True 라서, 장식한 함수가 dict·모델을 돌려주면 `response: Response` 매개변수에
    제한 헤더를 붙인다. 매개변수가 없으면 운영에서 500 이 난다(테스트는 limiter 를 꺼서 못 잡았음, 2026-12-14
    로컬 Postgres 점검에서 12곳 발견, 토스 로그인 포함). 늘 Response 를 돌려주는 /health 만 예외."""
    import inspect

    from starlette.responses import Response

    from backend.app.core.limiter import limiter

    always_response = {"backend.app.main.health_check"}
    limited = set(limiter._route_limits)
    bad = []
    for r in app.routes:
        ep = getattr(r, "endpoint", None)
        if ep is None:
            continue
        key = f"{ep.__module__}.{ep.__name__}"
        if key not in limited or key in always_response:
            continue
        params = inspect.signature(ep).parameters.values()
        if not any(p.name == "response" or p.annotation is Response for p in params):
            bad.append(f"{r.path} ({key})")
    assert bad == []


async def test_limited_endpoint_works_with_limiter_on(db):
    """limiter 를 켠 채로 실제로 불러 본다 (결제 단계 기록, 로그인 없이)."""
    from httpx import ASGITransport, AsyncClient

    import backend.app.core.auth as auth_mod
    from backend.app.core.limiter import limiter

    async def _db():
        yield db

    async def _anon():
        return None

    app.dependency_overrides[auth_mod.get_db] = _db
    app.dependency_overrides[auth_mod.get_optional_user] = _anon
    was = limiter.enabled
    limiter.enabled = True
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            r = await c.post("/me/paywall-event", json={"action": "shown", "trigger": "plans", "session_id": "s-lim"},
                             headers={"X-Forwarded-For": "203.0.113.77"})
        assert r.status_code == 201, r.text
        assert "x-ratelimit-limit" in {k.lower() for k in r.headers}
    finally:
        limiter.enabled = was
        limiter.reset()
        app.dependency_overrides.clear()
