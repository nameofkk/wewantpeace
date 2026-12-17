"""
교전 이벤트 표(conflict_events): GDELT 자동 분류 거르기, UCDP 사건 옮겨 담기, 읽기 API.
"""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from backend.app.models.conflict_event import ConflictEvent
from backend.app.models.issue_cluster import IssueCluster
from worker.collector import conflict_event_rules as rules
from worker.collector import gdelt_events_collector as G
from worker.collector.ucdp_collector import _conflict_event, _geo_precision, _save_conflict_events


def _row(code="193", root="19", geo_type="4", geo_cc="IS", lat="31.77", lon="35.23", feat="-781",
         url="https://a.example/israeli-strike-1", name="Jerusalem, Israel (general), Israel",
         added="20261212144500", sqldate="20261212", a1type="", a2type=""):
    r = [""] * G.N_COLS
    r[G.C_ID], r[G.C_SQLDATE], r[G.C_A1NAME], r[G.C_A2NAME] = "1", sqldate, "ISRAEL", "HAMAS"
    r[G.C_CODE], r[G.C_ROOT] = code, root
    r[G.C_GEO_TYPE], r[G.C_GEO_NAME], r[G.C_GEO_CC] = geo_type, name, geo_cc
    r[G.C_GEO_LAT], r[G.C_GEO_LON], r[G.C_GEO_FEAT] = lat, lon, feat
    r[G.C_DATEADDED], r[G.C_URL] = added, url
    r[12], r[22] = a1type, a2type  # Actor1Type1Code, Actor2Type1Code
    return r


def _cluster(cc, topic="conflict", hours_ago=2):
    now = datetime.now(timezone.utc)
    last = now - timedelta(hours=hours_ago)
    return IssueCluster(
        cluster_key=f"{cc}:{topic}", geohash5="00000", topic=topic, country_code=cc, title="x", title_ko=None,
        event_count=3, severity=60, confidence=0.7, kscore=1.0, source_tiers=["B"], independent_sources=3,
        first_event_at=last - timedelta(hours=1), last_event_at=last, window_start=last - timedelta(hours=1),
        window_end=last + timedelta(hours=1), is_active=True,
    )


def _ucdp(cc, i, days_ago=10):
    return ConflictEvent(source="ucdp", external_id=f"u-{cc}-{i}", event_type="battle",
                         occurred_at=datetime.now(timezone.utc) - timedelta(days=days_ago),
                         country_code=cc, lat=0.0, lon=0.0, is_estimated=False)


def _old_gdelt(ext, cc, url, raw=None):
    """규칙을 바꾸기 전에 들어간 행처럼 raw 에 rule 이 없다."""
    return ConflictEvent(source="gdelt", external_id=ext, event_type="battle",
                         occurred_at=datetime.now(timezone.utc) - timedelta(days=1),
                         country_code=cc, lat=1.0, lon=1.0, is_estimated=True, source_count=3, url=url,
                         raw=raw if raw is not None else {"sqldate": "20261217"})


def test_event_types_and_filters():
    rows = [
        _row(code="195"),                                   # 공습 → air_strike
        _row(code="194"),                                   # 포격 → shelling
        _row(code="2041", root="20"),                       # 대량 폭력 → unconventional
        _row(code="183", root="18"),                        # 폭탄 공격 → bombing
        _row(code="040", root="04"),                        # 협의 → 제외
        _row(geo_type="1"),                                 # 나라 중심점만 → 제외
        _row(geo_type="3", geo_cc="US"),                    # 미국 국내 → 제외
        _row(geo_type="4", geo_cc="US"),                    # 미국 국내 → 제외
        _row(code="181", root="18"),                        # 납치 등 다른 18 → 제외
        _row(url="not a url"),                              # 매체를 알 수 없음 → 제외
        ["too", "short"],
    ]
    out = G.parse_rows(rows)
    assert [c.event_type for c in out] == ["air_strike", "shelling", "unconventional", "bombing"]
    c = out[0]
    assert c.country_code == "IL"  # FIPS IS = 이스라엘 (아이슬란드 아님)
    assert c.geo_precision == 1 and c.outlet == "a.example"
    assert c.occurred_at == datetime(2026, 12, 12, 14, 45, tzinfo=timezone.utc)
    assert c.evidence  # 주소에 strike


def test_country_fixes_gaza_and_old_fips():
    """GDELT 는 가자를 이스라엘(IS)로, 세르비아·몬테네그로를 옛 FIPS 코드로 붙인다."""
    out = G.parse_rows([
        _row(name="Gaza, Israel (general), Israel", lat="31.42", lon="34.33", feat="-797"),
        _row(name="Khan Yunis, Israel (general), Israel", lat="31.35", lon="34.31", feat="-1"),
        _row(name="Rafah, Shamal Sina', Egypt", geo_cc="EG", lat="31.28", lon="34.24", feat="-2"),
        _row(name="Belgrade, Serbia (general), Serbia", geo_cc="RB", lat="44.82", lon="20.47", feat="-3"),
        _row(name="Podgorica, Montenegro", geo_cc="MW", lat="42.44", lon="19.26", feat="-4"),
        _row(name="Gaborone, South-East, Botswana", geo_cc="BC", lat="-24.65", lon="25.91", feat="-5"),
        _row(),
    ])
    assert [c.country_code for c in out] == ["PS", "PS", "EG", "RS", "ME", "BW", "IL"]


async def test_ingest_needs_three_outlets_and_conflict_country(db, redis_mock):
    col = G.GDELTEventsCollector()
    # 파일 1: 같은 장소를 두 매체 → 아직 안 넣음. 캐나다(무력 분쟁 나라 아님)는 전쟁 낱말 기사가 많아도 제외
    toronto = dict(geo_cc="CA", feat="-1", name="Toronto, Ontario, Canada")
    rows1 = [_row(url="https://a.example/israeli-strike-1"), _row(url="https://b.example/idf-troops-2"),
             _row(url="https://c.example/drone-attack", **toronto),
             _row(url="https://d.example/missile-attack", **toronto),
             _row(url="https://e.example/war-news", **toronto)]
    r1 = await col.ingest(db, redis_mock, rows1)
    assert r1.saved == 0 and r1.candidates == 2
    # 파일 2 (15분 뒤): 세 번째 매체 → 저장, '추정'. 세 번째는 전쟁 기사가 아니어도 된다 (전쟁 기사 2곳이면 충분)
    r2 = await col.ingest(db, redis_mock, [_row(url="https://c.example/news/3", added="20261212150000")])
    assert r2.saved == 1
    q = select(ConflictEvent).where(ConflictEvent.source == "gdelt", ConflictEvent.country_code == "IL")
    ev = (await db.execute(q)).scalars().one()
    assert ev.is_estimated and ev.source_count == 3
    assert ev.event_type == "battle" and abs(ev.confidence - 0.6) < 1e-9
    assert ev.raw["rule"] == G.RULE_VERSION and ev.raw["evidence_outlets"] == 2
    # 파일 3: 네 번째 매체 → 같은 점의 매체 수만 늘어난다
    r3 = await col.ingest(db, redis_mock, [_row(url="https://www.d.example/israel-gaza-war-4")])
    assert r3.saved == 0 and r3.updated == 1
    ev = (await db.execute(q)).scalars().one()
    assert ev.source_count == 4 and ev.raw["evidence_outlets"] == 3


async def test_conflict_issue_clusters_no_longer_open_a_country(db, redis_mock):
    """예전엔 그 나라에 분쟁 이슈가 하나라도 있으면 문이 열렸다. 영국 '생선튀김 가게 다툼' 이 conflict 로 묶이면 술집 총격까지 들어왔다."""
    db.add(_cluster("GB"))
    await db.flush()
    london = dict(geo_cc="UK", feat="-2601889", name="London, London, City of, United Kingdom", lat="51.5", lon="-0.12")
    rows = [_row(url=f"https://o{i}.example/london-pub-shooting-war-veteran", **london) for i in range(5)]
    r = await G.GDELTEventsCollector().ingest(db, redis_mock, rows)
    assert r.candidates == 0 and r.saved == 0


async def test_crime_stories_in_conflict_country_are_not_war(db, redis_mock):
    """인도는 카슈미르·마니푸르 때문에 분쟁 나라지만, 델리 법원·화재·조직 범죄 기사는 증거가 아니다."""
    delhi = dict(geo_cc="IN", feat="-2106102", name="New Delhi, Delhi, India", lat="28.6", lon="77.2", a1type="UAF")
    urls = ["https://a.example/delhi-court-sentenced-gang-member", "https://b.example/man-jailed-for-murder",
            "https://c.example/nightclub-shooting-delhi", "https://d.example/fire-kills-five-in-delhi"]
    r = await G.GDELTEventsCollector().ingest(db, redis_mock, [_row(url=u, **delhi) for u in urls])
    assert r.candidates == 4 and r.saved == 0


async def test_armed_actor_counts_as_evidence_without_title_words(db, redis_mock):
    """주소가 숫자뿐인 매체도 GDELT 가 군(MIL)·반군(REB)으로 붙였으면 전쟁 기사로 센다. 정체불명 무장(UAF)은 안 센다."""
    kharkiv = dict(geo_cc="UP", feat="-33", name="Kharkiv, Kharkiv, Ukraine", lat="49.99", lon="36.23")
    izium = dict(geo_cc="UP", feat="-34", name="Izium, Kharkiv, Ukraine", lat="49.2", lon="37.3")
    rows = [
        _row(url="https://a.example/article/123", a1type="MIL", **kharkiv),
        _row(url="https://b.example/123", a2type="REB", **kharkiv),
        _row(url="https://c.example/99", a1type="UAF", **kharkiv),
        _row(url="https://a.example/article/124", a1type="MIL", **izium),  # 전쟁 기사 1곳뿐 → 안 넣음
        _row(url="https://b.example/124", a1type="UAF", **izium),
        _row(url="https://c.example/100", **izium),
    ]
    r = await G.GDELTEventsCollector().ingest(db, redis_mock, rows)
    assert r.saved == 1
    q = select(ConflictEvent).where(ConflictEvent.source == "gdelt", ConflictEvent.country_code == "UA")
    ev = (await db.execute(q)).scalars().one()
    assert ev.external_id == G.external_id_of("20261212:-33:battle") and ev.raw["evidence_outlets"] == 2


async def test_ucdp_countries_and_env_override_open_the_gate(db, monkeypatch):
    db.add_all([_ucdp("KE", i) for i in range(3)] + [_ucdp("TZ", 0)] + [_ucdp("ZW", i, days_ago=400) for i in range(3)])
    await db.flush()
    col = G.GDELTEventsCollector()
    allowed = await col._conflict_countries(db)
    assert {"UA", "PS", "IL", "IN", "KE"} <= allowed          # 검토한 목록 + UCDP 최근 1년 3건 이상
    assert not {"TZ", "ZW", "GB", "CA", "AU", "FR"} & allowed  # 1건뿐 / 1년보다 오래됨 / 분쟁 나라 아님
    monkeypatch.setenv("GDELT_CONFLICT_COUNTRIES", "ua, ve")
    allowed = await col._conflict_countries(db)
    assert {"UA", "VE", "KE"} <= allowed and "IL" not in allowed  # 환경 변수는 목록 전체를 대신한다 (UCDP 는 그대로 더함)


def test_url_and_actor_signals():
    assert rules.url_signal("https://x.example/world/2026/12/17/israeli-airstrike-kills-5") == (True, False)
    assert rules.url_signal("https://x.example/news/pub-shooting-london-man-arrested") == (False, True)
    assert rules.url_signal("https://x.example/a?id=missile") == (False, False)       # 주소 경로만 본다
    assert rules.url_signal("https://x.example/ai-battlefield-startup") == (False, False)  # 사업 기사 비유
    both = "https://x.example/army-officer-jailed-for-spying"
    assert rules.url_signal(both) == (True, True)
    row = [""] * G.N_COLS
    assert rules.row_is_evidence(row, both)                     # 전쟁 낱말이 있으면 범죄 낱말이 있어도 증거
    assert not rules.row_is_evidence(row, "https://x.example/123")
    row[12] = "MIL"
    assert rules.armed_actor(row) and rules.row_is_evidence(row, "https://x.example/123")
    assert not rules.row_is_evidence(row, "https://x.example/court-verdict")  # 범죄 기사면 행위자가 군이어도 아님
    row[12], row[22] = "", "UAF"
    assert not rules.armed_actor(row)
    assert not rules.armed_actor(["MIL"])


async def test_recheck_removes_old_rows_that_fail_new_rules(db):
    db.add_all([
        _old_gdelt("old-gb", "GB", "https://x.example/london-pub-shooting"),          # 분쟁 나라 아님 → 지움
        _old_gdelt("old-in-court", "IN", "https://x.example/delhi-court-sentenced"),  # 범죄 기사 → 지움
        _old_gdelt("old-in-plain", "IN", "https://x.example/news/12345"),             # 일부 분쟁 나라 + 낱말 없음 → 지움
        _old_gdelt("old-ps", "PS", "https://x.example/news/1"),                       # 전역 분쟁 나라 → 남김
        _old_gdelt("old-sa", "SA", "https://x.example/houthi-missile-jizan"),         # 전쟁 낱말 → 남김
        _old_gdelt("new-in", "IN", "https://x.example/court", raw={"rule": G.RULE_VERSION}),  # 새 규칙 행 → 안 봄
    ])
    await db.flush()
    col = G.GDELTEventsCollector()
    checked, removed = await col.recheck_old_rows(db, await col._conflict_countries(db))
    assert removed == 3 and checked >= 5
    left = {e.external_id: e for e in (await db.execute(select(ConflictEvent).where(ConflictEvent.source == "gdelt"))).scalars()}
    assert {"old-ps", "old-sa", "new-in"} <= set(left)
    assert not {"old-gb", "old-in-court", "old-in-plain"} & set(left)
    assert left["old-ps"].raw["rule"] == f"{G.RULE_VERSION}-recheck" and left["old-ps"].raw["sqldate"] == "20261217"
    assert left["new-in"].raw == {"rule": G.RULE_VERSION}
    assert await col.recheck_old_rows(db, await col._conflict_countries(db)) == (0, 0)


async def test_collect_rechecks_until_clean_then_stops(db, redis_mock, monkeypatch):
    col = G.GDELTEventsCollector()

    async def no_files(_redis):
        return []
    monkeypatch.setattr(col, "_export_urls", no_files)
    db.add(_old_gdelt("old-gb-2", "GB", "https://x.example/pub-shooting"))
    await db.flush()
    r = await col.collect(db, redis_mock)
    assert r.removed == 1 and not r.errors
    assert not await redis_mock.get(G._RECHECK_DONE_KEY)  # 지운 회차엔 아직 표시 안 함 (롤백될 수 있어서)
    r = await col.collect(db, redis_mock)
    assert r.removed == 0 and await redis_mock.get(G._RECHECK_DONE_KEY) == "1"
    db.add(_old_gdelt("old-gb-3", "GB", "https://x.example/pub-shooting-2"))
    await db.flush()
    r = await col.collect(db, redis_mock)
    assert r.removed == 0  # 표시가 있으면 더 훑지 않는다


def test_ucdp_precision_and_event_mapping():
    assert [_geo_precision(p) for p in (1, 2, 3, 4, 5, 7, None)] == [1, 1, 2, 2, 3, 3, 3]
    when = datetime(2026, 11, 3, tzinfo=timezone.utc)
    ev = _conflict_event({"type_of_violence": 3, "where_prec": 1, "number_of_sources": 4, "low": 2, "high": 9},
                         12345, when, "SD", 13.6, 25.35, "RSF", "Civilians", "El Fasher", 5)
    assert ev.source == "ucdp" and ev.external_id == "12345" and ev.event_type == "violence_civilians"
    assert not ev.is_estimated and ev.fatalities == 5 and ev.source_count == 4 and ev.geo_precision == 1


async def test_ucdp_save_skips_existing(db):
    when = datetime.now(timezone.utc) - timedelta(days=3)
    mk = lambda i: _conflict_event({"type_of_violence": 1, "where_prec": 3}, i, when, "UA", 48.0, 37.8, "Russia", "Ukraine", "Donetsk", 2)
    assert await _save_conflict_events(db, [mk(1), mk(2)]) == 2
    assert await _save_conflict_events(db, [mk(2), mk(3)]) == 1
    n = len((await db.execute(select(ConflictEvent).where(ConflictEvent.source == "ucdp", ConflictEvent.country_code == "UA"))).scalars().all())
    assert n == 3


async def test_api_lists_in_time_order_and_filters(db):
    # SQLite 테스트 DB 는 savepoint 를 쓰면 앞 테스트의 행이 남을 수 있어 이 테스트만 쓰는 나라(SY)로 본다
    from backend.app.routers.conflict import list_conflict_events
    from starlette.requests import Request
    from starlette.responses import Response
    now = datetime.now(timezone.utc)
    db.add_all([
        ConflictEvent(source="ucdp", external_id="sy-a", event_type="battle", occurred_at=now - timedelta(days=2),
                      country_code="SY", lat=36.2, lon=37.1, is_estimated=False),
        ConflictEvent(source="gdelt", external_id="sy-b", event_type="air_strike", occurred_at=now - timedelta(days=1),
                      country_code="SY", lat=35.9, lon=36.6, is_estimated=True, source_count=3),
        ConflictEvent(source="ucdp", external_id="sy-c", event_type="battle", occurred_at=now - timedelta(days=20),
                      country_code="SY", lat=36.2, lon=37.1, is_estimated=False),
    ])
    await db.flush()
    req = Request({"type": "http", "method": "GET", "path": "/conflict/events", "headers": [], "query_string": b"",
                   "client": ("127.0.0.1", 1), "server": ("t", 80), "scheme": "http"})
    fn = getattr(list_conflict_events, "__wrapped__", list_conflict_events)
    call = lambda **kw: fn(request=req, response=Response(), db=db, limit=100, **kw)
    out = await call(days=7, country_code="SY", include_estimated=True)
    assert [e.event_type for e in out] == ["battle", "air_strike"]  # 오래된 것부터 (타임라인 순서)
    out = await call(days=7, country_code="sy", include_estimated=False)
    assert [e.source for e in out] == ["ucdp"]
    out = await call(days=30, country_code="SY", include_estimated=True)
    assert len(out) == 3


def test_api_blurs_coordinates_coarser_when_fresh():
    """정밀 좌표는 밖으로 나가지 않는다: 6시간 지난 사건은 약 55km 칸 가운데, 6시간 안이면 약 110km 칸 가운데."""
    from backend.app.routers.conflict import _out
    now = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)
    old = ConflictEvent(source="gdelt", external_id="b-1", event_type="air_strike", occurred_at=now - timedelta(hours=30),
                        country_code="UA", lat=50.4512, lon=30.5234, origin_lat=55.7512, origin_lon=37.6184,
                        origin_estimated=True, is_estimated=True, source_count=3, confidence=0.6, geo_precision=4)
    o = _out(old, now)
    assert (o.lat, o.lon, o.precision_km) == (50.25, 30.75, 56)
    assert (o.origin_lat, o.origin_lon) == (55.75, 37.75)
    fresh = ConflictEvent(source="gdelt", external_id="b-2", event_type="air_strike", occurred_at=now - timedelta(hours=2),
                          country_code="UA", lat=50.4512, lon=30.5234, is_estimated=True, source_count=3, confidence=0.6,
                          geo_precision=4)
    f = _out(fresh, now)
    assert (f.lat, f.lon, f.precision_km) == (50.5, 30.5, 111)
    assert f.origin_lat is None and f.origin_lon is None
