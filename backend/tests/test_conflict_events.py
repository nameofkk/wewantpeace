"""
교전 이벤트 표(conflict_events): GDELT 자동 분류 거르기, UCDP 사건 옮겨 담기, 읽기 API.
"""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from backend.app.models.conflict_event import ConflictEvent
from backend.app.models.issue_cluster import IssueCluster
from worker.collector import gdelt_events_collector as G
from worker.collector.ucdp_collector import _conflict_event, _geo_precision, _save_conflict_events


def _row(code="193", root="19", geo_type="4", geo_cc="IS", lat="31.77", lon="35.23", feat="-781", url="https://a.example/1",
         name="Jerusalem, Israel (general), Israel", added="20261212144500", sqldate="20261212"):
    r = [""] * G.N_COLS
    r[G.C_ID], r[G.C_SQLDATE], r[G.C_A1NAME], r[G.C_A2NAME] = "1", sqldate, "ISRAEL", "HAMAS"
    r[G.C_CODE], r[G.C_ROOT] = code, root
    r[G.C_GEO_TYPE], r[G.C_GEO_NAME], r[G.C_GEO_CC] = geo_type, name, geo_cc
    r[G.C_GEO_LAT], r[G.C_GEO_LON], r[G.C_GEO_FEAT] = lat, lon, feat
    r[G.C_DATEADDED], r[G.C_URL] = added, url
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
    db.add(_cluster("IL"))
    await db.flush()
    col = G.GDELTEventsCollector()
    # 파일 1: 같은 장소를 두 매체 → 아직 안 넣음. 캐나다(분쟁 이슈 없음)는 매체가 많아도 제외
    rows1 = [_row(url="https://a.example/1"), _row(url="https://b.example/2"),
             _row(geo_cc="CA", feat="-1", name="Toronto", url="https://c.example/x"),
             _row(geo_cc="CA", feat="-1", name="Toronto", url="https://d.example/x"),
             _row(geo_cc="CA", feat="-1", name="Toronto", url="https://e.example/x")]
    r1 = await col.ingest(db, redis_mock, rows1)
    assert r1.saved == 0 and r1.candidates == 2
    # 파일 2 (15분 뒤): 세 번째 매체 → 저장, '추정'
    r2 = await col.ingest(db, redis_mock, [_row(url="https://c.example/3", added="20261212150000")])
    assert r2.saved == 1
    ev = (await db.execute(select(ConflictEvent))).scalars().one()
    assert ev.source == "gdelt" and ev.is_estimated and ev.source_count == 3 and ev.country_code == "IL"
    assert ev.event_type == "battle" and abs(ev.confidence - 0.6) < 1e-9
    # 파일 3: 네 번째 매체 → 같은 점의 매체 수만 늘어난다
    r3 = await col.ingest(db, redis_mock, [_row(url="https://www.d.example/4")])
    assert r3.saved == 0 and r3.updated == 1
    ev = (await db.execute(select(ConflictEvent))).scalars().one()
    assert ev.source_count == 4


async def test_old_or_non_conflict_clusters_do_not_open_a_country(db, redis_mock):
    db.add_all([_cluster("IL", hours_ago=100), _cluster("IL", topic="diplomacy")])
    await db.flush()
    rows = [_row(url=f"https://o{i}.example/") for i in range(5)]
    r = await G.GDELTEventsCollector().ingest(db, redis_mock, rows)
    assert r.candidates == 0 and r.saved == 0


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
    n = len((await db.execute(select(ConflictEvent))).scalars().all())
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
