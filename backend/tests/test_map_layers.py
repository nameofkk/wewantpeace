"""지도 레이어 데이터 API (backend/app/services/map_layers.py, /layers/*).

원본 사이트는 부르지 않는다. HTTP 함수를 가짜로 바꾸고, 응답은 2026-12-13 실제 응답을 줄인 모양이다.
"""
import json
from datetime import date, datetime, timedelta, timezone

import fakeredis.aioredis
import pytest
from httpx import ASGITransport, AsyncClient

from backend.app.main import app
from backend.app.services import map_layers as m


# ── 가짜 원본 ───────────────────────────────────────────────────────────────

GIBS_DOMAIN_XML = (
    "<Domains xmlns:ows='http://www.opengis.net/ows/1.1'><DimensionDomain>"
    "<ows:Identifier>time</ows:Identifier>"
    "<Domain>2026-10-14/2026-11-20/P1D,2026-11-22/2026-12-11/P1D</Domain><Size>2</Size>"
    "</DimensionDomain></Domains>"
)


def _ems_list(now: datetime) -> dict:
    recent = (now - timedelta(days=5)).strftime("%Y-%m-%dT%H:%M:%S")
    old = (now - timedelta(days=200)).strftime("%Y-%m-%dT%H:%M:%S")
    return {
        "count": 4,
        "results": [
            {"code": "EMSR939", "countries": ["Ecuador"], "eventTime": recent, "name": "Flood in Manabi, Ecuador",
             "centroid": "POINT (-80.408174 -0.585691)", "activationTime": recent, "category": "Flood",
             "lastUpdate": recent + ".204815", "closed": False, "n_aois": 1, "n_products": 2},
            {"code": "EMSR937", "countries": ["Portugal"], "eventTime": recent, "name": "Mass Movement in Manteigas",
             "centroid": "POINT (-7.544756649903161 40.40721481681957)", "activationTime": recent,
             "category": "Mass movement", "lastUpdate": recent, "closed": True, "n_aois": 1, "n_products": 1},
            {"code": "EMSR700", "countries": ["Spain"], "eventTime": old, "name": "Old wildfire",
             "centroid": "POINT (-3.7 40.4)", "activationTime": old, "category": "Wildfire",
             "lastUpdate": old, "closed": True, "n_aois": 1, "n_products": 1},
            {"code": "EMSR938", "countries": ["Nowhere"], "eventTime": recent, "name": "Sensitive one",
             "centroid": "POINT (1 1)", "activationTime": recent, "category": "Humanitarian",
             "lastUpdate": recent, "closed": False, "sensitive": True, "n_aois": 1, "n_products": 1},
        ],
    }


S3 = "https://rapidmapping-viewer.s3.eu-west-1.amazonaws.com/EMSR939/AOI01"

EMS_DETAIL = {
    "count": 1,
    "results": [{
        "code": "EMSR939", "name": "Flood in Manabi, Ecuador", "reason": "Heavy rainfall ...",
        "category": "Flood", "subCategory": "Flash flood", "sensitive": False,
        "reportLink": "https://storymaps.arcgis.com/stories/x", "eventTime": "2026-12-04T22:00:00",
        "activationTime": "2026-12-07T14:15:00", "closed": False, "countries": [{"name": "Ecuador"}],
        "centroid": "POINT (-80.408174 -0.585691)",
        "extent": "POLYGON ((-80.421786 -0.618019, -80.421786 -0.558683, -80.331843 -0.558683, -80.331843 -0.618019, -80.421786 -0.618019))",
        "stats": {"Population [No.]": 6300},
        "aois": [{
            "name": "San Vicente", "number": 1,
            "extent": "POLYGON ((-80.40866 -0.617392, -80.409571 -0.614852, -80.40866 -0.617392))",
            "products": [
                {"type": "GRA", "version": {"number": 1, "deliveryTime": "2026-12-12T08:00:00", "statusCode": "W"},
                 "images": [], "layers": []},
                {"type": "GRA", "version": {"number": 1, "deliveryTime": "2026-12-12T08:00:00.5", "statusCode": "F"},
                 "images": [{"acquisitionTime": "2026-12-11T16:06:00", "sensorName": "WorldView-3"}],
                 "downloadPath": "https://rapidmapping.emergency.copernicus.eu/backend/EMSR939/AOI01/GRA_PRODUCT/x.zip",
                 "layers": [
                     {"name": "EMSR939/AOI01/GRA_PRODUCT/EMSR939_AOI01_GRA_PRODUCT_WORLDVIEW3_ORTHO_cog.tif", "format": "cog"},
                     {"name": "EMSR939/AOI01/GRA_PRODUCT/EMSR939_AOI01_GRA_PRODUCT_builtUpP_v1_VT", "format": "vt",
                      "json": f"{S3}/GRA_PRODUCT/EMSR939_AOI01_GRA_PRODUCT_builtUpP_v1.json"},
                     {"name": "EMSR939/AOI01/GRA_PRODUCT/EMSR939_AOI01_GRA_PRODUCT_transportationL_v1_VT", "format": "vt",
                      "json": f"{S3}/GRA_PRODUCT/EMSR939_AOI01_GRA_PRODUCT_transportationL_v1.json"},
                 ]},
            ],
        }],
    }],
}

BUILTUP_GEOJSON = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [-80.3943219, -0.6056012]},
         "properties": {"obj_type": "12-Non-residential Buildings", "damage_gra": "Destroyed",
                        "or_src_id": 1, "dmg_src_id": 3}},
    ],
}

UNHCR_COUNTRIES = {"items": [
    {"iso": "AFG", "iso2": "AF", "name": "Afghanistan"},
    {"iso": "SDN", "iso2": "SD", "name": "Sudan"},
    {"iso": "ABW", "iso2": "AW", "name": "Aruba"},
    {"iso": "TCD", "iso2": "TD", "name": "Chad"},
    {"iso": "EGY", "iso2": "EG", "name": "Egypt"},
    {"iso": "IRN", "iso2": "IR", "name": "Iran (Islamic Rep. of)"},
    {"iso": "PAK", "iso2": "PK", "name": "Pakistan"},
    {"iso": "GBR", "iso2": "GB", "name": "United Kingdom"},
    {"iso": "UNK", "iso2": "UK", "name": "Unknown "},  # 실제 UNHCR 표 그대로: 출신 미상인데 iso2 가 UK
    {"iso": "TIB", "iso2": None, "name": "Tibetan"},
]}


def _unhcr_rows(year: int) -> dict:
    if year != 2026:
        return {"items": []}
    return {"items": [
        {"year": 2026, "coo_iso": "AFG", "coo_name": "Afghanistan", "refugees": 2671560, "asylum_seekers": 270007,
         "idps": 3199023, "oip": 1030958, "returned_refugees": 1947183, "stateless": "0"},
        {"year": 2026, "coo_iso": "SDN", "coo_name": "Sudan", "refugees": 2932135, "asylum_seekers": 958366,
         "idps": 8685273, "oip": "-", "returned_refugees": "0", "stateless": "0"},
        {"year": 2026, "coo_iso": "ABW", "coo_name": "Aruba", "refugees": "0", "asylum_seekers": "0",
         "idps": "0", "oip": "-"},
        {"year": 2026, "coo_iso": "-", "coo_name": "Unknown", "refugees": 5},
        {"year": 2026, "coo_iso": "UNK", "coo_name": "Unknown ", "refugees": 9999999},
    ]}


def _unhcr_pairs(year: int, page: int) -> dict:
    """출신국 x 비호국 짝. coo/coa 는 UNHCR 자체 코드(이집트 ARE), *_iso 가 ISO3."""
    if year != 2026:
        return {"page": page, "maxPages": 0, "items": []}
    pages = {
        1: [
            {"coo": "SUD", "coo_iso": "SDN", "coo_name": "Sudan", "coa": "CHD", "coa_iso": "TCD", "coa_name": "Chad",
             "refugees": 1000000, "asylum_seekers": 50000, "idps": "-", "oip": "-"},
            {"coo": "SUD", "coo_iso": "SDN", "coo_name": "Sudan", "coa": "ARE", "coa_iso": "EGY", "coa_name": "Egypt",
             "refugees": 800000, "asylum_seekers": "0", "idps": "-", "oip": "-"},
            {"coo": "AFG", "coo_iso": "AFG", "coo_name": "Afghanistan", "coa": "IRN", "coa_iso": "IRN", "coa_name": "Iran",
             "refugees": 700000, "asylum_seekers": "0", "idps": 99, "oip": 300000},
            {"coo": "AFG", "coo_iso": "AFG", "coo_name": "Afghanistan", "coa": "AFG", "coa_iso": "AFG",
             "coa_name": "Afghanistan", "refugees": "0", "asylum_seekers": "0", "idps": 3000000, "oip": "-"},
            {"coo": "UKN", "coo_iso": "UNK", "coo_name": "Unknown ", "coa": "GBR", "coa_iso": "GBR",
             "coa_name": "United Kingdom", "refugees": 500000, "asylum_seekers": "0", "idps": "-", "oip": "-"},
            {"coo": "TIB", "coo_iso": "TIB", "coo_name": "Tibetan", "coa": "PAK", "coa_iso": "PAK",
             "coa_name": "Pakistan", "refugees": 90000, "asylum_seekers": "0", "idps": "-", "oip": "-"},
            {"coo": "AFG", "coo_iso": "AFG", "coo_name": "Afghanistan", "coa": "PAK", "coa_iso": "PAK",
             "coa_name": "Pakistan", "refugees": 50, "asylum_seekers": "0", "idps": "-", "oip": "-"},
        ],
        2: [
            {"coo": "AFG", "coo_iso": "AFG", "coo_name": "Afghanistan", "coa": "PAK", "coa_iso": "PAK",
             "coa_name": "Pakistan", "refugees": 2000, "asylum_seekers": "0", "idps": "-", "oip": "-"},
            {"coo": "SUD", "coo_iso": "SDN", "coo_name": "Sudan", "coa": "GBR", "coa_iso": "GBR",
             "coa_name": "United Kingdom", "refugees": 900, "asylum_seekers": "0", "idps": "-", "oip": "-"},
        ],
    }
    return {"page": page, "maxPages": 2, "items": pages.get(page, [])}


def _ioda_summary(variant: str = "a") -> dict:
    def row(code, name, overall, **sig):
        return {"scores": {**{k.replace("_", "-").replace("-median", ".median"): v for k, v in sig.items()},
                           "overall": overall},
                "event_cnt": 2, "entity": {"code": code, "name": name, "type": "country"}}
    rows = [
        row("TN", "Tunisia", 4755385446.4, ping_slash24_median=212756.2, bgp_median=22351.3),
        row("EG", "Egypt", 460198.0, ping_slash24_median=460198.0),
        row("IL", "Israel", 112880.0, merit_nt_median=112880.0),
        row("KI", "Kiribati", 52431.0, bgp_median=52431.0),
        row("NO", "Norway", 5000.0, bgp_median=5000.0),
        row("", "nowhere", 9e9, bgp_median=9e9),
    ]
    if variant == "b":
        rows = [row("BI", "Burundi", 13648438.0, bgp_median=13648438.0)]
    return {"type": "outages.summary", "data": rows,
            "copyright": "This data is Copyright (c) 2021-2025 Georgia Tech Research Corporation. All Rights Reserved."}


EASA = {"conflict_zones": [
    {"Nid": "20599", "issued_date": "2017-03-31T00:00:00+0300", "valid_until_date": "30\\/04\\/2027".replace("\\", ""),
     "name": "Airspace of Syria", "status": "Active", "country": "Syria", "coordinates": "33.5130695, 36.3095814",
     "updated": '<time datetime="2026-11-16T09:43:12+02:00">2026-11-16T09:43:12+0200</time>\n'},
    {"Nid": "143899", "issued_date": "2026-07-08T00:00:00+0300", "valid_until_date": "31/01/2027",
     "name": "Airspace of the Persian Gulf and Gulf of Oman", "status": "Active",
     "country": "Bahrain, Kuwait, Qatar, Oman, United Arab Emirates", "coordinates": "", "updated": ""},
    {"Nid": "22434", "issued_date": "2017-03-31T00:00:00+0300", "valid_until_date": "",
     "name": "Airspace of North Korea", "status": "Withdrawn",
     "country": "Democratic People&#039;s Republic of Korea ", "coordinates": "39.0392193, 125.7625241", "updated": ""},
]}


class FakeSource:
    """URL 앞부분으로 응답을 고른다. fail=True 면 원본이 죽은 것처럼."""

    def __init__(self):
        self.calls: list[str] = []
        self.timeouts: dict[str, float] = {}
        self.fail = False
        self.ioda = "a"
        self.now = datetime.now(timezone.utc)

    async def get_text(self, url, params=None, timeout=None):
        self.calls.append(url)
        if timeout is not None:
            self.timeouts[url] = timeout
        if self.fail:
            raise RuntimeError("source down")
        if "1.0.0/" in url and url.endswith(".xml"):
            return GIBS_DOMAIN_XML
        if url.startswith(S3):
            return json.dumps(BUILTUP_GEOJSON)
        return json.dumps(await self._json(url, params or {}))

    async def _json(self, url, params):
        if "public-activations-info" in url:
            return _ems_list(self.now)
        if "public-activations/" in url:
            return EMS_DETAIL if params.get("code") == "EMSR939" else {"count": 0, "results": []}
        if url.endswith("/countries/"):
            return UNHCR_COUNTRIES
        if url.endswith("/population/") and params.get("coo_all") and params.get("coa_all"):
            return _unhcr_pairs(int(params["yearFrom"]), int(params.get("page", 1)))
        if url.endswith("/population/"):
            return _unhcr_rows(int(params["yearFrom"]))
        if url.endswith("/outages/summary"):
            return _ioda_summary(self.ioda)
        if "czibs/export-json" in url:
            return EASA
        raise AssertionError(f"unexpected url {url}")


@pytest.fixture
def source(monkeypatch):
    fake = FakeSource()
    redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    monkeypatch.setattr(m, "get_redis", lambda: redis)
    monkeypatch.setattr(m, "_http_get_text", fake.get_text)

    async def get_json(url, params=None, timeout=None):
        return json.loads(await fake.get_text(url, params, timeout))

    monkeypatch.setattr(m, "_http_get_json", get_json)
    monkeypatch.setattr(m, "_country_coords", lambda iso2: (10.0, 20.0) if iso2 else (None, None))
    return fake


# ── 공통: 캐시와 실패 ────────────────────────────────────────────────────────

async def test_cache_hit_does_not_call_source_again(source):
    await m.airspace_warnings()
    n = len(source.calls)
    r = await m.airspace_warnings()
    assert len(source.calls) == n
    assert r["stale"] is False


async def test_stale_value_served_when_source_fails_after_ttl(source, monkeypatch):
    first = await m.airspace_warnings()
    monkeypatch.setattr(m, "EASA_TTL", -1)  # 캐시가 오래됐다고 치고
    source.fail = True
    r = await m.airspace_warnings()
    assert r["stale"] is True
    assert r["data"] == first["data"]
    assert r["fetched_at"] == first["fetched_at"]


async def test_unavailable_when_no_cache_and_source_down(source):
    source.fail = True
    with pytest.raises(m.LayerUnavailable):
        await m.damage_maps()


async def test_works_without_redis(source, monkeypatch):
    def broken():
        raise ConnectionError("no redis")

    monkeypatch.setattr(m, "get_redis", broken)
    r = await m.airspace_warnings()
    assert r["data"]["count"] == 2


# ── 1. 야간 조명 ─────────────────────────────────────────────────────────────

def test_gibs_domain_end_takes_last_period():
    assert m._parse_gibs_domain_end(GIBS_DOMAIN_XML) == date(2026, 12, 11)
    assert m._parse_gibs_domain_end("<Domains/>") is None


async def test_night_lights_urls(source):
    r = await m.night_lights()
    d = r["data"]
    assert r["layer"] == "night-lights"
    assert d["latest_date"] == "2026-12-11" and d["date"] == "2026-12-11"
    assert d["compare_date"] == "2026-11-11"
    g = d["globe_texture"]
    assert g["width"] == 2048 and g["height"] == 1024
    assert "BBOX=-90,-180,90,180" in g["url"] and "TIME=2026-12-11" in g["url"]
    assert "TIME=2026-11-11" in g["compare_url"]
    assert m.NIGHT_PRODUCT in g["url"]
    assert "{z}/{y}/{x}" in d["tiles"]["url_template"] and "{date}" in d["tiles"]["url_template"]
    assert "VIIRS_Black_Marble" in d["baseline"]["globe_url"]
    assert "NASA" in r["attribution"]["text"]


async def test_night_lights_rejects_out_of_range(source):
    with pytest.raises(m.BadLayerRequest):
        await m.night_lights(day=date(2026, 12, 12))  # 최신(12-11)보다 뒤
    with pytest.raises(m.BadLayerRequest):
        await m.night_lights(compare=date(2020, 1, 1))


async def test_night_lights_falls_back_when_gibs_down(source):
    source.fail = True
    r = await m.night_lights()
    assert r["stale"] is True
    expected = (datetime.now(timezone.utc).date() - timedelta(days=2)).isoformat()
    assert r["data"]["latest_date"] == expected


# ── 2. 피해 지도 ─────────────────────────────────────────────────────────────

def test_wkt_to_geojson_shapes():
    assert m.wkt_to_geojson("POINT (-80.408174 -0.585691)") == {"type": "Point", "coordinates": [-80.408174, -0.585691]}
    poly = m.wkt_to_geojson("POLYGON ((0 0, 1 0, 1 1, 0 0), (0.2 0.2, 0.3 0.2, 0.2 0.2))")
    assert poly["type"] == "Polygon" and len(poly["coordinates"]) == 2
    multi = m.wkt_to_geojson("MULTIPOLYGON (((0 0, 1 0, 1 1, 0 0)), ((5 5, 6 5, 6 6, 5 5), (5.1 5.1, 5.2 5.1, 5.1 5.1)))")
    assert multi["type"] == "MultiPolygon"
    assert len(multi["coordinates"]) == 2 and len(multi["coordinates"][1]) == 2
    assert m.wkt_to_geojson("SRID=4326;POINT (1 2)")["coordinates"] == [1.0, 2.0]
    assert m.wkt_to_geojson("LINESTRING (0 0, 1 1)") is None
    assert m.wkt_to_geojson(None) is None


async def test_damage_maps_list_filters(source):
    r = await m.damage_maps(days=90)
    codes = [a["code"] for a in r["data"]["activations"]]
    assert set(codes) == {"EMSR939", "EMSR937"}
    assert "EMSR938" not in codes  # 공개 제한
    assert "EMSR700" not in codes  # 90일보다 오래됨
    a = next(x for x in r["data"]["activations"] if x["code"] == "EMSR939")
    assert (a["lat"], a["lon"]) == (-0.585691, -80.408174)
    assert a["page_url"].endswith("/EMSR939")
    assert a["credit"].startswith("Copernicus Emergency Management Service (©")
    assert a["credit"].endswith("European Union), EMSR939")
    assert a["activation_time"].endswith("+00:00")

    assert [x["code"] for x in (await m.damage_maps(category="flood"))["data"]["activations"]] == ["EMSR939"]
    assert [x["code"] for x in (await m.damage_maps(include_closed=False))["data"]["activations"]] == ["EMSR939"]
    assert len((await m.damage_maps(days=365))["data"]["activations"]) == 3


async def test_damage_map_detail_vectors_only(source):
    r = await m.damage_map_detail("emsr939")
    d = r["data"]
    assert d["extent"]["type"] == "Polygon"
    assert d["credit"] == "Copernicus Emergency Management Service (© 2026 European Union), EMSR939"
    products = d["aois"][0]["products"]
    assert len(products) == 1  # 납품 안 된(W) 것은 뺌
    p = products[0]
    assert p["type"] == "GRA" and p["type_name"]["ko"] == "피해 등급"
    assert p["image_time"] == "2026-12-11T16:06:00+00:00"
    names = [(f["name"], f["geometry"]) for f in p["features"]]
    assert names == [("builtUp", "point"), ("transportation", "line")]  # 위성 사진(cog)은 없음
    assert all(".tif" not in f["url"] for f in p["features"])
    assert p["features"][0]["api"] == "/layers/damage-maps/EMSR939/features?aoi=1&product=GRA&name=builtUp"


async def test_damage_map_detail_missing_and_bad_code(source):
    assert await m.damage_map_detail("EMSR1") is None
    with pytest.raises(m.BadLayerRequest):
        await m.damage_map_detail("../etc")


async def test_damage_map_features_slims_and_rejects_unknown(source):
    r = await m.damage_map_features("EMSR939", 1, "gra", "builtUp")
    fc = r["data"]["geojson"]
    assert fc["features"][0]["geometry"]["coordinates"] == [-80.39432, -0.6056]
    assert fc["features"][0]["properties"] == {"obj_type": "12-Non-residential Buildings", "damage_gra": "Destroyed"}
    assert r["data"]["credit"].endswith("EMSR939")
    assert await m.damage_map_features("EMSR939", 1, "GRA", "observedEvent") is None
    assert await m.damage_map_features("EMSR939", 2, "GRA", "builtUp") is None


# ── 3. 난민 통계 ─────────────────────────────────────────────────────────────

async def test_displacement_latest_year_and_totals(source, monkeypatch):
    class Fixed(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2027, 3, 1, tzinfo=timezone.utc)

    monkeypatch.setattr(m, "datetime", Fixed)
    r = await m.displacement()
    d = r["data"]
    assert d["year"] == 2026  # 2027 은 비어 있어서 한 해 앞으로
    assert [c["iso2"] for c in d["countries"]] == ["SD", "AF"]  # 합계 큰 순, 0 인 나라와 "-" 코드는 뺌
    sd = d["countries"][0]
    assert sd["total"] == 2932135 + 958366 + 8685273
    assert sd["other_protection"] == 0
    assert d["max_total"] == sd["total"]
    af = d["countries"][1]
    assert af["total"] == 2671560 + 270007 + 3199023 + 1030958
    assert (af["lat"], af["lon"]) == (10.0, 20.0)
    assert r["attribution"]["text"] == "UNHCR Refugee Population Statistics Database"


async def test_displacement_rejects_bad_params(source):
    with pytest.raises(m.BadLayerRequest):
        await m.displacement(view="host")
    with pytest.raises(m.BadLayerRequest):
        await m.displacement(year=1900)


# ── 3-2. 난민 경로 ───────────────────────────────────────────────────────────

async def test_displacement_flows_pairs(source):
    d = (await m.displacement_flows())["data"]
    pairs = [(f["from"]["iso3"], f["to"]["iso3"], f["total"]) for f in d["flows"]]
    # 큰 순. 같은 나라 안(AFG→AFG), 출신 미상(UNK, 영국 좌표에 찍히면 안 됨), 좌표 없는 TIB,
    # 1,000명 미만(SDN→GBR 900)은 빠진다. 2쪽에 있던 AFG→PAK 2,000 도 받아 온다.
    assert pairs == [
        ("SDN", "TCD", 1050000),
        ("AFG", "IRN", 1000000),  # 국내 피란민(idps 99)은 안 더한다
        ("SDN", "EGY", 800000),   # coa=ARE(UNHCR 코드)가 아니라 coa_iso=EGY 를 쓴다
        ("AFG", "PAK", 2000),
    ]
    assert d["total_flows"] == 4 and d["shown"] == 4 and d["max_total"] == 1050000
    assert d["direction"] == "all" and d["country"] is None and d["year"] == 2026
    first = d["flows"][0]
    assert first["rank"] == 1
    assert first["from"] == {"iso2": "SD", "iso3": "SDN", "name": "Sudan", "lat": 10.0, "lon": 20.0}
    assert first["to"]["name"] == "Chad"
    assert (first["refugees"], first["asylum_seekers"], first["other_protection"]) == (1000000, 50000, 0)
    assert d["people_in_shown"] == 1050000 + 1000000 + 800000 + 2000


async def test_displacement_flows_filters(source):
    out = (await m.displacement_flows(country="SD", direction="out"))["data"]
    assert out["country"] == "SDN" and out["direction"] == "out"
    assert [f["to"]["iso3"] for f in out["flows"]] == ["TCD", "EGY"]

    assert (await m.displacement_flows(country="SDN", direction="in"))["data"]["flows"] == []

    gb = (await m.displacement_flows(country="GB", direction="in", min_people=100))["data"]
    assert [(f["from"]["iso3"], f["total"]) for f in gb["flows"]] == [("SDN", 900)]

    top2 = (await m.displacement_flows(limit=2))["data"]
    assert top2["shown"] == 2 and top2["total_flows"] == 4
    assert [f["rank"] for f in top2["flows"]] == [1, 2]

    with pytest.raises(m.BadLayerRequest):
        await m.displacement_flows(country="UK")  # UNHCR 표의 "UK" 는 출신 미상이라 받지 않는다
    with pytest.raises(m.BadLayerRequest):
        await m.displacement_flows(direction="sideways")
    with pytest.raises(m.BadLayerRequest):
        await m.displacement_flows(min_people=10)


async def test_displacement_flows_one_cache_for_all_filters(source):
    await m.displacement_flows()
    n = len(source.calls)
    await m.displacement_flows(country="AF", direction="both", limit=1)
    assert len(source.calls) == n


# ── 4. 분쟁 공역 경고 ────────────────────────────────────────────────────────

async def test_airspace_warnings_parse(source):
    r = await m.airspace_warnings()
    ws = r["data"]["warnings"]
    assert [w["id"] for w in ws] == ["20599", "143899"]  # 철회된 것은 기본 제외
    syria = ws[0]
    assert syria["valid_until"] == "2027-04-30" and syria["issued"] == "2017-03-31"
    assert syria["updated_at"] == "2026-11-16T07:43:12+00:00"
    assert (syria["lat"], syria["lon"]) == (33.51307, 36.309581)
    assert syria["url"] == "https://www.easa.europa.eu/en/node/20599"
    gulf = ws[1]
    assert [c["iso2"] for c in gulf["countries"]] == ["BH", "KW", "QA", "OM", "AE"]
    assert (gulf["lat"], gulf["lon"]) == (10.0, 20.0)  # 좌표가 없으면 첫 나라 대표 좌표

    allw = (await m.airspace_warnings(include_withdrawn=True))["data"]["warnings"]
    nk = next(w for w in allw if w["id"] == "22434")
    assert nk["countries"][0]["iso2"] == "KP"
    assert nk["valid_until"] is None


# ── 5. 큰 불 (FIRMS 열점 묶기) ──────────────────────────────────────────────

def _hotspot(lat, lon, frp, sensor="MODIS_NRT", hours_ago=1.0, signal_type="firms_hotspot", expires_in=20.0):
    from backend.app.models.signal_point import SignalPoint

    now = datetime.now(timezone.utc)
    observed = now - timedelta(hours=hours_ago)
    return SignalPoint(
        signal_type=signal_type, external_id=f"t:{sensor}:{lat}:{lon}:{hours_ago}:{signal_type}",
        lat=lat, lon=lon, raw_value=frp, intensity=0.5, confidence=0.8,
        extra_data={"source": sensor, "frp": frp}, observed_at=observed,
        expires_at=now + timedelta(hours=expires_in),
    )


@pytest.fixture
async def fire_db(db):
    rows = [
        # 불 A: MODIS 3점(180) + 옆 칸 VIIRS 2점(200). 두 위성이 같은 불을 봤으니 큰 쪽 200.
        _hotspot(10.05, 20.05, 100), _hotspot(10.06, 20.06, 50), _hotspot(10.07, 20.04, 30),
        _hotspot(10.15, 20.05, 120, "VIIRS_NOAA20_NRT"), _hotspot(10.16, 20.06, 80, "VIIRS_NOAA20_NRT"),
        # 불 B: 한 점이지만 가장 크다.
        _hotspot(-5.0, 30.0, 400, "VIIRS_NOAA20_NRT", hours_ago=3),
        # 넓게 이어진 작은 불들(경도 1.6도): 1도 칸으로 나뉜다.
        *[_hotspot(0.05, 40.05 + 0.1 * i, 10) for i in range(16)],
        # 빠져야 하는 것: 30시간 전, 이미 만료, 다른 신호
        _hotspot(50.0, 50.0, 999, hours_ago=30),
        _hotspot(51.0, 51.0, 999, expires_in=-1),
        _hotspot(52.0, 52.0, 999, signal_type="ioda_outage"),
    ]
    db.add_all(rows)
    await db.flush()
    return db


async def test_fires_groups_and_ranks(source, fire_db):
    d = (await m.fires(fire_db))["data"]
    assert d["total_hotspots"] == 1 + 5 + 16
    assert d["total_clusters"] == 4
    sizes = [f["total_frp_mw"] for f in d["fires"]]
    assert sizes == [400.0, 200.0, 100.0, 60.0]
    b, a, w1, w2 = d["fires"]
    assert b["rank"] == 1 and b["share_of_max"] == 1.0 and (b["lat"], b["lon"]) == (-5.0, 30.0)
    assert a["hotspots"] == 5 and a["max_frp_mw"] == 120.0 and a["share_of_max"] == 0.5
    assert a["by_sensor"]["MODIS_NRT"] == {"name": "MODIS (Aqua/Terra)", "hotspots": 3, "frp_mw": 180.0}
    assert a["by_sensor"]["VIIRS_NOAA20_NRT"]["frp_mw"] == 200.0
    assert a["bbox"] == [20.04, 10.05, 20.06, 10.16]
    assert 10.05 < a["lat"] < 10.16 and a["part_of_wider_area"] is False
    assert w1["part_of_wider_area"] and w2["part_of_wider_area"]
    assert (w1["hotspots"], w2["hotspots"]) == (10, 6)
    assert b["first_seen"] <= b["last_seen"]
    assert a["grid_area_km2"] > 0
    assert d["max_total_frp_mw"] == 400.0
    assert "FIRMS" in (await m.fires(fire_db))["attribution"]["acknowledgment"]


async def test_fires_limit_and_min_frp_share_cache(source, fire_db):
    top = (await m.fires(fire_db, limit=2))["data"]
    assert [f["total_frp_mw"] for f in top["fires"]] == [400.0, 200.0] and top["total_clusters"] == 4
    big = (await m.fires(fire_db, min_frp=150))["data"]
    assert big["shown"] == 2
    with pytest.raises(m.BadLayerRequest):
        await m.fires(fire_db, hours=48)


def test_fire_clusters_empty():
    assert m._fire_clusters([]) == []


# ── 6. 인터넷 끊김 (IODA) ───────────────────────────────────────────────────

@pytest.fixture
def ioda_dev(monkeypatch):
    monkeypatch.delenv("RAILWAY_ENVIRONMENT", raising=False)
    monkeypatch.delenv("IODA_COMMERCIAL_PERMISSION", raising=False)


async def test_outages_levels(source, ioda_dev):
    r = await m.outages()
    d = r["data"]
    assert [c["iso2"] for c in d["countries"]] == ["TN", "EG", "IL", "KI"]  # 잡음 점수(NO)와 코드 없는 줄은 빠짐
    tn, eg, il, ki = d["countries"]
    assert (tn["level"], tn["severity"]) == (3, 1.0)
    assert [s["source"] for s in tn["signals"]] == ["ping-slash24", "bgp"]
    assert tn["signals"][1]["name"]["ko"] == "인터넷 경로(BGP)"
    assert (eg["level"], eg["severity"]) == (2, 0.333)
    assert il["level"] == 1  # 망원경 신호 하나만이면 "약함" 까지만
    assert ki["level"] == 1 and ki["level_name"]["en"] == "Minor"
    assert "country/EG" in eg["details_url"] and (eg["lat"], eg["lon"]) == (10.0, 20.0)
    assert d["count"] == 4 and d["hours"] == 24
    assert d["until"] > d["from"]
    assert source.timeouts[m.IODA_API + "/outages/summary"] == m.IODA_TIMEOUT
    assert r["attribution"]["permission"] == "pending"

    assert [c["iso2"] for c in (await m.outages(min_level=2))["data"]["countries"]] == ["TN", "EG"]
    with pytest.raises(m.BadLayerRequest):
        await m.outages(hours=5)


async def test_outages_off_in_production_until_permission(source, monkeypatch):
    monkeypatch.setenv("RAILWAY_ENVIRONMENT", "production")
    monkeypatch.delenv("IODA_COMMERCIAL_PERMISSION", raising=False)
    with pytest.raises(m.LayerNotPermitted):
        await m.outages()
    item = next(x for x in m.catalog()["layers"] if x["id"] == "outages")
    assert item["available"] is False and item["unavailable_reason"] == "source_permission_pending"

    monkeypatch.setenv("IODA_COMMERCIAL_PERMISSION", "true")
    r = await m.outages()
    assert r["data"]["count"] == 4 and r["attribution"]["permission"] == "granted"
    assert next(x for x in m.catalog()["layers"] if x["id"] == "outages")["available"] is True


async def test_outages_serves_cache_and_refreshes_in_background(source, ioda_dev, monkeypatch):
    import asyncio

    await m.outages()
    monkeypatch.setattr(m, "IODA_TTL", 0)  # 캐시가 오래됐다고 치고
    source.ioda = "b"
    second = await m.outages()
    assert [c["iso2"] for c in second["data"]["countries"]][0] == "TN"  # 기다리지 않고 예전 값
    await asyncio.gather(*list(m._BACKGROUND))
    third = await m.outages()
    assert [c["iso2"] for c in third["data"]["countries"]] == ["BI"]


# ── 라우터 ──────────────────────────────────────────────────────────────────

async def test_routes(source):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        res = await c.get("/layers")
        assert res.status_code == 200
        assert {x["id"] for x in res.json()["layers"]} == {
            "night-lights", "damage-maps", "displacement", "displacement-flows", "airspace-warnings", "fires", "outages",
        }
        assert {x["id"]: x["plan"] for x in res.json()["layers"]}["fires"] == "pro"
        assert "2012-" in res.json()["layers"][1]["attribution"]["text"]  # {year} 가 채워짐
        assert "{year}" not in res.json()["layers"][1]["attribution"]["text"]

        res = await c.get("/layers/night-lights", params={"date": "2026-12-12"})
        assert res.status_code == 400

        res = await c.get("/layers/night-lights", params={"width": 4096})
        assert res.status_code == 200 and res.json()["data"]["globe_texture"]["height"] == 2048

        assert (await c.get("/layers/damage-maps")).status_code == 200
        assert (await c.get("/layers/damage-maps/EMSR939")).status_code == 200
        assert (await c.get("/layers/damage-maps/EMSR1")).status_code == 404
        assert (await c.get("/layers/damage-maps/XYZ")).status_code == 400
        res = await c.get("/layers/damage-maps/EMSR939/features", params={"aoi": 1, "product": "GRA", "name": "builtUp"})
        assert res.status_code == 200 and res.json()["data"]["geojson"]["type"] == "FeatureCollection"
        res = await c.get("/layers/damage-maps/EMSR939/features", params={"aoi": 1, "product": "GRA", "name": "x/../y"})
        assert res.status_code == 422

        assert (await c.get("/layers/displacement", params={"view": "asylum"})).status_code == 200
        assert (await c.get("/layers/displacement", params={"view": "bad"})).status_code == 422
        assert (await c.get("/layers/airspace-warnings")).status_code == 200

        res = await c.get("/layers/displacement/flows", params={"country": "SD", "direction": "out", "limit": 1})
        assert res.status_code == 200 and res.json()["data"]["flows"][0]["to"]["iso3"] == "TCD"
        assert res.json()["layer"] == "displacement-flows"
        assert (await c.get("/layers/displacement/flows", params={"direction": "x"})).status_code == 422
        assert (await c.get("/layers/displacement/flows", params={"country": "ZZ"})).status_code == 400

        # Pro 전용: 로그인 없으면 막힌다
        assert (await c.get("/layers/fires")).status_code in (401, 403)
        assert (await c.get("/layers/outages")).status_code in (401, 403)


@pytest.fixture
def pro_user(fire_db):
    from backend.app.core.auth import get_current_user, get_db
    from backend.app.models.user import User

    async def override_db():
        yield fire_db

    async def override_user():
        return User(firebase_uid="t-pro", plan="pro")

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_user
    yield
    app.dependency_overrides.pop(get_db, None)
    app.dependency_overrides.pop(get_current_user, None)


async def test_pro_routes(source, pro_user, monkeypatch):
    monkeypatch.delenv("IODA_COMMERCIAL_PERMISSION", raising=False)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        res = await c.get("/layers/fires", params={"limit": 1})
        assert res.status_code == 200 and res.json()["data"]["fires"][0]["total_frp_mw"] == 400.0
        assert (await c.get("/layers/fires", params={"hours": 48})).status_code == 422

        monkeypatch.delenv("RAILWAY_ENVIRONMENT", raising=False)
        res = await c.get("/layers/outages", params={"min_level": 3})
        assert res.status_code == 200 and [x["iso2"] for x in res.json()["data"]["countries"]] == ["TN"]
        assert (await c.get("/layers/outages", params={"hours": 5})).status_code == 400

        monkeypatch.setenv("RAILWAY_ENVIRONMENT", "production")
        res = await c.get("/layers/outages")
        assert res.status_code == 503 and res.json()["detail"]["code"] == "SOURCE_PERMISSION_PENDING"


async def test_route_503_when_source_down(source):
    source.fail = True
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        res = await c.get("/layers/airspace-warnings")
    assert res.status_code == 503
