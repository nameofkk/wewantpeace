"""
지도 레이어 데이터 (야간 조명 · 피해 지도 · 난민 통계 · 분쟁 공역 경고).

DB 에 저장하지 않고, 요청이 오면 원본 공개 API 를 불러 Redis 에 캐시한다.
- 원본이 잠깐 죽으면 마지막으로 받은 값을 stale=True 로 돌려준다(최대 STALE_TTL 동안).
- 캐시도 없고 원본도 못 받으면 LayerUnavailable 을 던진다(라우터가 503 으로 바꾼다).

모두 무료·키 없음, 상업 이용 가능(약관 원문 2026-12-13 확인, docs/layers-api.md).
- NASA GIBS / Black Marble: NASA 데이터 CC0, GIBS 표기 요청
- Copernicus EMS Rapid Mapping: 무료 배포 가능, 활성화별 출처 표기 의무
- UNHCR Refugee Population Statistics Database: CC BY 4.0, 정해진 표기 + 약관 주소
- EASA Conflict Zone Information Bulletins: 출처 표기 조건으로 복제 허용
"""
from __future__ import annotations

import html
import json
import logging
import re
from datetime import date, datetime, timedelta, timezone
from typing import Any, Awaitable, Callable

import httpx

from backend.app.core.redis import get_redis

logger = logging.getLogger(__name__)

USER_AGENT = "WeWantPeace/1.0 (+https://www.wewantpeace.live)"
HTTP_TIMEOUT = 20.0
CACHE_PREFIX = "layers:v1:"
STALE_TTL = 7 * 24 * 3600  # 원본이 죽었을 때 예전 값을 버티는 최대 시간


class LayerUnavailable(Exception):
    """원본도 캐시도 없을 때."""


# ── HTTP (테스트에서 이 두 함수를 바꿔 끼운다) ─────────────────────────────────

async def _http_get_text(url: str, params: dict | None = None) -> str:
    async with httpx.AsyncClient(timeout=HTTP_TIMEOUT, headers={"User-Agent": USER_AGENT}, follow_redirects=True) as c:
        r = await c.get(url, params=params)
        r.raise_for_status()
        return r.text


async def _http_get_json(url: str, params: dict | None = None) -> Any:
    return json.loads(await _http_get_text(url, params))


# ── 캐시 ────────────────────────────────────────────────────────────────────

def _now() -> datetime:
    return datetime.now(timezone.utc)


async def _cached(key: str, ttl: int, fetch: Callable[[], Awaitable[Any]]) -> tuple[Any, str, bool]:
    """(값, fetched_at ISO, stale) 를 돌려준다."""
    redis = None
    cached: dict | None = None
    try:
        redis = get_redis()
        raw = await redis.get(CACHE_PREFIX + key)
        if raw:
            cached = json.loads(raw)
    except Exception as e:  # Redis 가 없어도 원본에서 바로 받아 준다
        logger.debug("layers cache read failed key=%s err=%s", key, e)
        redis = None

    if cached:
        try:
            age = (_now() - datetime.fromisoformat(cached["fetched_at"])).total_seconds()
        except Exception:
            age = ttl + 1
        if age < ttl:
            return cached["value"], cached["fetched_at"], False

    try:
        value = await fetch()
    except Exception as e:
        logger.warning("layers source fetch failed key=%s err=%r", key, e)
        if cached:
            return cached["value"], cached["fetched_at"], True
        raise LayerUnavailable(str(e)) from e

    fetched_at = _now().isoformat()
    if redis is not None:
        try:
            await redis.set(
                CACHE_PREFIX + key,
                json.dumps({"value": value, "fetched_at": fetched_at}, ensure_ascii=False),
                ex=STALE_TTL,
            )
        except Exception as e:
            logger.debug("layers cache write failed key=%s err=%s", key, e)
    return value, fetched_at, False


def _envelope(layer: str, data: Any, fetched_at: str, stale: bool) -> dict:
    return {
        "layer": layer,
        "fetched_at": fetched_at,
        "stale": stale,
        "attribution": attribution(layer),
        "data": data,
    }


# ── 출처 표기 ────────────────────────────────────────────────────────────────

ATTRIBUTION: dict[str, dict] = {
    "night-lights": {
        "text": "Imagery: NASA GIBS / NASA Black Marble (VIIRS, NOAA-21)",
        "text_ko": "영상: NASA GIBS / NASA Black Marble (VIIRS, NOAA-21)",
        "acknowledgment": (
            "We acknowledge the use of imagery provided by services from NASA's Global Imagery Browse "
            "Services (GIBS), part of NASA's Earth Science Data and Information System (ESDIS)."
        ),
        "url": "https://www.earthdata.nasa.gov/data/projects/black-marble",
        "license": "NASA data: no restrictions (CC0)",
        "terms_url": "https://www.earthdata.nasa.gov/learn/use-data/data-use-policy",
    },
    "damage-maps": {
        "text": "Copernicus Emergency Management Service On-Demand Mapping (© European Union, 2012-{year})",
        "text_ko": "Copernicus 긴급관리서비스 긴급 지도 (© European Union, 2012-{year})",
        "url": "https://mapping.emergency.copernicus.eu/",
        "license": "Free, full and open access, source must be cited (Regulation (EU) 2021/696)",
        "terms_url": "https://mapping.emergency.copernicus.eu/terms-and-conditions/",
    },
    "displacement": {
        "text": "UNHCR Refugee Population Statistics Database",
        "text_ko": "UNHCR 난민 인구 통계 데이터베이스",
        "url": "https://www.unhcr.org/refugee-statistics/",
        "license": "CC BY 4.0",
        "terms_url": "https://www.unhcr.org/what-we-do/data-and-publications/data-and-statistics/terms-use-datasets",
    },
    "airspace-warnings": {
        "text": "Source: European Union Aviation Safety Agency (EASA), Conflict Zone Information Bulletins",
        "text_ko": "출처: 유럽 항공안전청(EASA) 분쟁 지역 정보 공지",
        "url": "https://www.easa.europa.eu/en/domains/air-operations/czibs",
        "license": "Reproduction authorised, provided the source is acknowledged",
        "terms_url": "https://www.easa.europa.eu/en/copyright-disclaimer",
    },
}


def attribution(layer: str) -> dict:
    """출처 표기 (Copernicus 문구의 {year} 는 올해로 채운다)."""
    year = str(_now().year)
    return {k: (v.replace("{year}", year) if isinstance(v, str) else v) for k, v in ATTRIBUTION[layer].items()}


def catalog() -> dict:
    """GET /layers 응답."""
    return {
        "layers": [
            {
                "id": "night-lights",
                "kind": "raster",
                "title": {"ko": "야간 조명", "en": "Night lights"},
                "summary": {
                    "ko": "밤 위성 사진. 불빛이 사라진 곳은 정전일 수 있어요.",
                    "en": "Night satellite imagery. Lights that vanish can mean a blackout.",
                },
                "update": "daily",
                "endpoint": "/layers/night-lights",
                "attribution": attribution("night-lights"),
            },
            {
                "id": "damage-maps",
                "kind": "polygon",
                "title": {"ko": "피해 지도", "en": "Damage maps"},
                "summary": {
                    "ko": "EU 위성 서비스가 그린 재난·분쟁 피해 구역이에요. 요청이 있을 때만 생겨요.",
                    "en": "Damage areas mapped from satellite by the EU Copernicus service, made on request.",
                },
                "update": "hourly",
                "endpoint": "/layers/damage-maps",
                "attribution": attribution("damage-maps"),
            },
            {
                "id": "displacement",
                "kind": "country-value",
                "title": {"ko": "난민·피란민", "en": "Displaced people"},
                "summary": {
                    "ko": "나라마다 고향을 떠난 사람 수예요(UNHCR, 1년에 두 번 갱신).",
                    "en": "People forced from their homes, by country (UNHCR, updated twice a year).",
                },
                "update": "twice-yearly",
                "endpoint": "/layers/displacement",
                "attribution": attribution("displacement"),
            },
            {
                "id": "airspace-warnings",
                "kind": "country-value",
                "title": {"ko": "분쟁 공역 경고", "en": "Conflict airspace warnings"},
                "summary": {
                    "ko": "유럽 항공안전청이 민항기 비행이 위험하다고 경고한 하늘이에요.",
                    "en": "Airspace the EU Aviation Safety Agency warns airlines about because of conflict.",
                },
                "update": "as-issued",
                "endpoint": "/layers/airspace-warnings",
                "attribution": attribution("airspace-warnings"),
            },
        ],
        "existing": [
            {"id": "firms", "endpoint": "/signals/firms", "note": "위성 열점(산불·화재), Pro 전용, 이미 있음"},
            {"id": "outage", "endpoint": "/signals/outage", "note": "인터넷 단절(IODA), Pro 전용, 이미 있음"},
        ],
    }


# ── 나라 대표 좌표 ────────────────────────────────────────────────────────────

def _country_coords(iso2: str | None) -> tuple[float | None, float | None]:
    if not iso2:
        return None, None
    try:
        from worker.processor.normalizer import _get_country_coords
        lat, lon = _get_country_coords(iso2.upper())
        return lat, lon
    except Exception:
        return None, None


# ═════════════════════════════════════════════════════════════════════════════
# 1. 야간 조명 (NASA GIBS, Black Marble 일별)
# ═════════════════════════════════════════════════════════════════════════════

NIGHT_PRODUCT = "VIIRS_NOAA21_GapFilled_BRDF_Corrected_DayNightBand_Radiance"
NIGHT_PRODUCT_NAME = "NASA Black Marble daily (gap-filled, BRDF-corrected), VIIRS NOAA-21"
NIGHT_AVAILABLE_FROM = date(2023, 2, 10)
NIGHT_BASELINE_PRODUCT = "VIIRS_Black_Marble"
NIGHT_BASELINE_YEAR = 2016
GIBS = "https://gibs.earthdata.nasa.gov"
NIGHT_DOMAIN_TTL = 3 * 3600


def _wms_url(layer: str, day: str, bbox_lat_first: str, width: int, height: int) -> str:
    # WMS 1.3.0 + EPSG:4326 은 BBOX 순서가 남,서,북,동(위도 먼저)
    return (
        f"{GIBS}/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0"
        f"&LAYERS={layer}&STYLES=&CRS=EPSG:4326&BBOX={bbox_lat_first}"
        f"&WIDTH={width}&HEIGHT={height}&FORMAT=image/png&TIME={day}"
    )


def _parse_gibs_domain_end(xml_text: str) -> date | None:
    """DescribeDomains 응답의 <Domain>a/b/P1D,c/d/P1D</Domain> 에서 마지막 날짜."""
    m = re.search(r"<Domain>([^<]+)</Domain>", xml_text)
    if not m:
        return None
    last: date | None = None
    for period in m.group(1).split(","):
        parts = period.strip().split("/")
        candidates = parts[1:2] if len(parts) >= 2 else parts[:1]
        for p in candidates:
            try:
                d = date.fromisoformat(p.strip()[:10])
            except ValueError:
                continue
            if last is None or d > last:
                last = d
    return last


async def _night_latest_date() -> tuple[date, str, bool]:
    async def fetch() -> str:
        end = _now().date()
        start = end - timedelta(days=60)
        url = (
            f"{GIBS}/wmts/epsg4326/best/1.0.0/{NIGHT_PRODUCT}/default/500m/all/"
            f"{start.isoformat()}--{end.isoformat()}.xml"
        )
        d = _parse_gibs_domain_end(await _http_get_text(url))
        if d is None:
            raise ValueError("GIBS domain 응답에서 날짜를 못 찾음")
        return d.isoformat()

    try:
        value, fetched_at, stale = await _cached("night:latest", NIGHT_DOMAIN_TTL, fetch)
        return date.fromisoformat(value), fetched_at, stale
    except LayerUnavailable:
        # 날짜 확인만 실패한 것이라 영상 주소는 줄 수 있다. 보통 1~2일 늦게 올라온다.
        return _now().date() - timedelta(days=2), _now().isoformat(), True


class BadLayerRequest(ValueError):
    """사용자가 준 파라미터가 범위를 벗어남 (라우터가 400 으로)."""


async def night_lights(day: date | None = None, compare: date | None = None, width: int = 2048) -> dict:
    latest, fetched_at, stale = await _night_latest_date()
    day = day or latest
    if day < NIGHT_AVAILABLE_FROM or day > latest:
        raise BadLayerRequest(f"date 는 {NIGHT_AVAILABLE_FROM.isoformat()} ~ {latest.isoformat()} 사이여야 해요")
    compare = compare or (day - timedelta(days=30))
    if compare < NIGHT_AVAILABLE_FROM or compare > latest:
        raise BadLayerRequest(f"compare 는 {NIGHT_AVAILABLE_FROM.isoformat()} ~ {latest.isoformat()} 사이여야 해요")
    width = max(1024, min(4096, int(width)))
    height = width // 2
    world = "-90,-180,90,180"
    data = {
        "product": NIGHT_PRODUCT,
        "product_name": NIGHT_PRODUCT_NAME,
        "latest_date": latest.isoformat(),
        "available_from": NIGHT_AVAILABLE_FROM.isoformat(),
        "date": day.isoformat(),
        "compare_date": compare.isoformat(),
        "globe_texture": {
            "projection": "equirectangular",
            "bbox": [-180, -90, 180, 90],
            "width": width,
            "height": height,
            "url": _wms_url(NIGHT_PRODUCT, day.isoformat(), world, width, height),
            "compare_url": _wms_url(NIGHT_PRODUCT, compare.isoformat(), world, width, height),
        },
        "tiles": {
            "projection": "web-mercator",
            "url_template": (
                f"{GIBS}/wmts/epsg3857/best/{NIGHT_PRODUCT}/default/{{date}}/"
                "GoogleMapsCompatible_Level8/{z}/{y}/{x}.png"
            ),
            "tile_size": 256,
            "max_zoom": 8,
        },
        "region_image": {
            "url_template": (
                f"{GIBS}/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0"
                f"&LAYERS={NIGHT_PRODUCT}&STYLES=&CRS=EPSG:4326"
                "&BBOX={south},{west},{north},{east}&WIDTH={width}&HEIGHT={height}&FORMAT=image/png&TIME={date}"
            ),
            "note": "나라·지역 확대용. BBOX 순서가 남,서,북,동(위도 먼저)",
        },
        "baseline": {
            "name": f"NASA Black Marble {NIGHT_BASELINE_YEAR} annual composite",
            "year": NIGHT_BASELINE_YEAR,
            "globe_url": _wms_url(NIGHT_BASELINE_PRODUCT, f"{NIGHT_BASELINE_YEAR}-01-01", world, width, height),
        },
        "caveats": {
            "ko": "구름, 달빛, 눈 때문에 하루 영상은 흔들려요. 같은 곳을 며칠 비교해서 보세요.",
            "en": "Clouds, moonlight and snow make single nights noisy. Compare the same place across several nights.",
        },
    }
    return _envelope("night-lights", data, fetched_at, stale)


# ═════════════════════════════════════════════════════════════════════════════
# 2. 피해 지도 (Copernicus EMS Rapid Mapping)
# ═════════════════════════════════════════════════════════════════════════════

EMS_API = "https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api"
EMS_PAGE = "https://rapidmapping.emergency.copernicus.eu/{code}"
EMS_LIST_TTL = 3600
EMS_DETAIL_TTL = 3600
EMS_CODE_RE = re.compile(r"^EMSR\d{1,5}$")

PRODUCT_TYPE_NAMES = {
    "FEP": {"ko": "첫 추정", "en": "First estimate"},
    "DEL": {"ko": "피해 범위", "en": "Delineation"},
    "GRA": {"ko": "피해 등급", "en": "Damage grading"},
}
_GEOM_SUFFIX = {"A": "polygon", "L": "line", "P": "point"}


def _iso_utc(s: str | None) -> str | None:
    """'2026-12-07T14:15:00' (UTC, 시간대 없음) → '2026-12-07T14:15:00+00:00'."""
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def _ring(text: str) -> list[list[float]]:
    pts = []
    for pair in text.split(","):
        xy = pair.split()
        if len(xy) >= 2:
            pts.append([round(float(xy[0]), 6), round(float(xy[1]), 6)])
    return pts


def wkt_to_geojson(wkt: str | None) -> dict | None:
    """Copernicus 가 주는 WKT(POINT/POLYGON/MULTIPOLYGON) → GeoJSON geometry. 모르는 모양이면 None."""
    if not wkt:
        return None
    s = wkt.strip()
    if s.upper().startswith("SRID="):
        s = s.split(";", 1)[1].strip()
    kind = s.split("(", 1)[0].strip().upper()
    body = s[len(s.split("(", 1)[0]):].strip()
    try:
        if kind == "POINT":
            x, y = body.strip("() ").split()[:2]
            return {"type": "Point", "coordinates": [round(float(x), 6), round(float(y), 6)]}
        if kind == "POLYGON":
            rings = re.findall(r"\(([^()]+)\)", body)
            return {"type": "Polygon", "coordinates": [_ring(r) for r in rings]}
        if kind == "MULTIPOLYGON":
            polys = re.findall(r"\(\s*(\([^()]+\)(?:\s*,\s*\([^()]+\))*)\s*\)", body)
            return {
                "type": "MultiPolygon",
                "coordinates": [[_ring(r) for r in re.findall(r"\(([^()]+)\)", p)] for p in polys],
            }
    except (ValueError, IndexError):
        return None
    return None


def _point_latlon(wkt: str | None) -> tuple[float | None, float | None]:
    g = wkt_to_geojson(wkt)
    if g and g["type"] == "Point":
        return g["coordinates"][1], g["coordinates"][0]
    return None, None


def _ems_credit(code: str, activation_time: str | None) -> str:
    year = (activation_time or "")[:4] or str(_now().year)
    return f"Copernicus Emergency Management Service (© {year} European Union), {code}"


def _ems_countries(raw: Any) -> list[str]:
    out = []
    for c in raw or []:
        if isinstance(c, str):
            out.append(c)
        elif isinstance(c, dict):
            name = c.get("name") or c.get("short_name")
            if name:
                out.append(name)
    return out


def _ems_summary(r: dict) -> dict:
    lat, lon = _point_latlon(r.get("centroid"))
    code = r.get("code", "")
    return {
        "code": code,
        "name": r.get("name"),
        "category": r.get("category"),
        "countries": _ems_countries(r.get("countries")),
        "event_time": _iso_utc(r.get("eventTime")),
        "activation_time": _iso_utc(r.get("activationTime")),
        "last_update": _iso_utc(r.get("lastUpdate")),
        "closed": bool(r.get("closed")),
        "lat": lat,
        "lon": lon,
        "n_aois": r.get("n_aois"),
        "n_products": r.get("n_products"),
        "page_url": EMS_PAGE.format(code=code),
        "credit": _ems_credit(code, r.get("activationTime")),
    }


async def damage_maps(days: int = 90, limit: int = 100, category: str | None = None,
                      include_closed: bool = True) -> dict:
    async def fetch() -> list[dict]:
        payload = await _http_get_json(f"{EMS_API}/public-activations-info/", {"limit": 200, "offset": 0})
        return [_ems_summary(r) for r in payload.get("results", []) if not r.get("sensitive")]

    items, fetched_at, stale = await _cached("ems:list", EMS_LIST_TTL, fetch)
    cutoff = _now() - timedelta(days=days)
    out = []
    for it in items:
        started = it.get("event_time") or it.get("activation_time")
        try:
            if started and datetime.fromisoformat(started) < cutoff:
                continue
        except ValueError:
            pass
        if category and (it.get("category") or "").lower() != category.lower():
            continue
        if not include_closed and it.get("closed"):
            continue
        out.append(it)
    out.sort(key=lambda x: x.get("activation_time") or "", reverse=True)
    out = out[:limit]
    return _envelope("damage-maps", {"count": len(out), "activations": out}, fetched_at, stale)


def _feature_name(layer_name: str) -> tuple[str, str] | None:
    """'.../EMSR939_AOI01_GRA_PRODUCT_builtUpP_v1_VT' → ('builtUp', 'point')."""
    base = layer_name.rsplit("/", 1)[-1]
    m = re.search(r"_PRODUCT_([A-Za-z]+?)([ALP])_v\d+", base)
    if not m:
        return None
    return m.group(1), _GEOM_SUFFIX[m.group(2)]


def _ems_product(p: dict, code: str = "", aoi_number: Any = None) -> dict:
    features = []
    for layer in p.get("layers") or []:
        # 벡터(json)만. 위성 사진(cog)은 상용 위성 벤더 영상이라 넣지 않는다.
        if layer.get("format") != "vt" or not layer.get("json"):
            continue
        fn = _feature_name(layer.get("name", ""))
        if not fn:
            continue
        features.append({
            "name": fn[0],
            "geometry": fn[1],
            "url": layer["json"],
            # 같은 도메인 경로. 화면 CSP(connect-src)에 Copernicus 가 없어서 이쪽을 쓰는 게 편하다.
            "api": f"/layers/damage-maps/{code}/features?aoi={aoi_number}&product={p.get('type')}&name={fn[0]}",
        })
    images = p.get("images") or []
    version = p.get("version") or {}
    return {
        "type": p.get("type"),
        "type_name": PRODUCT_TYPE_NAMES.get(p.get("type") or "", {"ko": p.get("type"), "en": p.get("type")}),
        "version": version.get("number"),
        "delivered_at": _iso_utc(version.get("deliveryTime")),
        "image_time": _iso_utc(images[0].get("acquisitionTime")) if images else None,
        "features": features,
        "download_url": p.get("downloadPath"),
    }


def _ems_detail(r: dict) -> dict:
    out = _ems_summary(r)
    out.update({
        "sub_category": r.get("subCategory"),
        "reason": r.get("reason"),
        "extent": wkt_to_geojson(r.get("extent")),
        "stats": r.get("stats") or {},
        "report_url": r.get("reportLink"),
        "aois": [],
    })
    for aoi in r.get("aois") or []:
        products = [
            _ems_product(p, out["code"], aoi.get("number")) for p in aoi.get("products") or []
            # 아직 납품 안 된 것(statusCode != 'F')과 벡터가 하나도 없는 것은 뺀다
            if (p.get("version") or {}).get("statusCode") == "F"
        ]
        out["aois"].append({
            "number": aoi.get("number"),
            "name": aoi.get("name"),
            "extent": wkt_to_geojson(aoi.get("extent")),
            "products": [p for p in products if p["features"]],
        })
    return out


async def damage_map_detail(code: str) -> dict | None:
    code = code.upper()
    if not EMS_CODE_RE.match(code):
        raise BadLayerRequest("code 는 EMSR 로 시작하는 활성화 번호여야 해요 (예: EMSR939)")

    async def fetch() -> dict | None:
        payload = await _http_get_json(f"{EMS_API}/public-activations/", {"code": code})
        results = payload.get("results") or []
        if not results or results[0].get("sensitive"):
            return None
        return _ems_detail(results[0])

    data, fetched_at, stale = await _cached(f"ems:detail:{code}", EMS_DETAIL_TTL, fetch)
    if data is None:
        return None
    return _envelope("damage-maps", data, fetched_at, stale)


EMS_FEATURES_TTL = 6 * 3600
EMS_FEATURES_MAX_BYTES = 8 * 1024 * 1024
EMS_FEATURE_HOST = "https://rapidmapping-viewer.s3.eu-west-1.amazonaws.com/"
# 화면에 쓸 만한 속성만 남긴다(나머지는 원본 zip 에 있음)
EMS_KEEP_PROPS = ("damage_gra", "obj_type", "info", "event_type", "obj_desc", "notation", "area")


def _round_coords(c: Any, nd: int = 5) -> Any:
    if isinstance(c, (int, float)):
        return round(float(c), nd)
    return [_round_coords(x, nd) for x in c]


def _slim_feature_collection(fc: dict) -> dict:
    features = []
    for f in fc.get("features") or []:
        geom = f.get("geometry")
        if not geom or "coordinates" not in geom:
            continue
        props = f.get("properties") or {}
        features.append({
            "type": "Feature",
            "geometry": {"type": geom.get("type"), "coordinates": _round_coords(geom["coordinates"])},
            "properties": {k: props[k] for k in EMS_KEEP_PROPS if k in props},
        })
    return {"type": "FeatureCollection", "features": features}


async def damage_map_features(code: str, aoi: int, product: str, name: str) -> dict | None:
    """활성화 상세에 있는 피해 데이터 GeoJSON 하나를 받아 가볍게 줄여 준다. 상세에 없는 조합이면 None."""
    detail = await damage_map_detail(code)
    if detail is None:
        return None
    target = None
    for a in detail["data"].get("aois") or []:
        if a.get("number") != aoi:
            continue
        for p in a.get("products") or []:
            if (p.get("type") or "").upper() != product.upper():
                continue
            for f in p.get("features") or []:
                if f.get("name") == name:
                    target = f
    if target is None or not str(target.get("url", "")).startswith(EMS_FEATURE_HOST):
        return None
    url = target["url"]

    async def fetch() -> dict:
        text = await _http_get_text(url)
        if len(text) > EMS_FEATURES_MAX_BYTES:
            raise ValueError(f"GeoJSON 이 너무 큼 ({len(text)} bytes)")
        return _slim_feature_collection(json.loads(text))

    key = f"ems:features:{code.upper()}:{aoi}:{product.upper()}:{name}"
    fc, fetched_at, stale = await _cached(key, EMS_FEATURES_TTL, fetch)
    data = {
        "code": code.upper(),
        "aoi": aoi,
        "product": product.upper(),
        "name": name,
        "geometry": target.get("geometry"),
        "source_url": url,
        "credit": detail["data"].get("credit"),
        "geojson": fc,
    }
    return _envelope("damage-maps", data, fetched_at, stale)


# ═════════════════════════════════════════════════════════════════════════════
# 3. 난민·피란민 통계 (UNHCR)
# ═════════════════════════════════════════════════════════════════════════════

UNHCR_API = "https://api.unhcr.org/population/v1"
UNHCR_TTL = 24 * 3600
UNHCR_COUNTRIES_TTL = 7 * 24 * 3600

DISPLACEMENT_FIELDS = {
    "refugees": {"ko": "난민", "en": "Refugees"},
    "asylum_seekers": {"ko": "망명 신청자", "en": "Asylum-seekers"},
    "idps": {"ko": "국내 피란민", "en": "Internally displaced"},
    "other_protection": {"ko": "기타 국제 보호 필요", "en": "Other people in need of international protection"},
    "total": {"ko": "합계", "en": "Total"},
}


def _int(v: Any) -> int:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0  # UNHCR 는 빈 값을 "-" 나 "0" 문자열로 준다


async def _unhcr_countries() -> dict[str, dict]:
    async def fetch() -> dict[str, dict]:
        payload = await _http_get_json(f"{UNHCR_API}/countries/", {"limit": 500})
        out = {}
        for c in payload.get("items", []):
            iso3 = c.get("iso")
            if iso3:
                out[iso3] = {"iso2": c.get("iso2") or None, "name": c.get("name")}
        return out

    value, _, _ = await _cached("unhcr:countries", UNHCR_COUNTRIES_TTL, fetch)
    return value


async def _unhcr_rows(year: int, view: str) -> list[dict]:
    params = {"limit": 500, "yearFrom": year, "yearTo": year}
    params["coo_all" if view == "origin" else "coa_all"] = "true"
    payload = await _http_get_json(f"{UNHCR_API}/population/", params)
    return payload.get("items", [])


async def displacement(year: int | None = None, view: str = "origin") -> dict:
    if view not in ("origin", "asylum"):
        raise BadLayerRequest("view 는 origin 또는 asylum 이에요")
    this_year = _now().year
    if year is not None and not (1951 <= year <= this_year):
        raise BadLayerRequest(f"year 는 1951 ~ {this_year} 사이여야 해요")

    async def fetch() -> dict:
        try:
            names = await _unhcr_countries()
        except LayerUnavailable:
            names = {}
        years = [year] if year else [this_year, this_year - 1, this_year - 2]
        rows: list[dict] = []
        used_year = years[0]
        for y in years:
            rows = await _unhcr_rows(y, view)
            used_year = y
            if rows:
                break
        iso_key = "coo_iso" if view == "origin" else "coa_iso"
        name_key = "coo_name" if view == "origin" else "coa_name"
        countries = []
        for r in rows:
            iso3 = r.get(iso_key)
            if not iso3 or iso3 == "-":
                continue
            meta = names.get(iso3, {})
            iso2 = meta.get("iso2")
            lat, lon = _country_coords(iso2)
            refugees = _int(r.get("refugees"))
            asylum = _int(r.get("asylum_seekers"))
            idps = _int(r.get("idps"))
            oip = _int(r.get("oip"))
            total = refugees + asylum + idps + oip
            if total == 0:
                continue
            countries.append({
                "iso2": iso2,
                "iso3": iso3,
                "name": meta.get("name") or r.get(name_key),
                "lat": lat,
                "lon": lon,
                "refugees": refugees,
                "asylum_seekers": asylum,
                "idps": idps,
                "other_protection": oip,
                "returned_refugees": _int(r.get("returned_refugees")),
                "stateless": _int(r.get("stateless")),
                "total": total,
            })
        countries.sort(key=lambda c: c["total"], reverse=True)
        return {
            "year": used_year,
            "view": view,
            "max_total": countries[0]["total"] if countries else 0,
            "fields": DISPLACEMENT_FIELDS,
            "countries": countries,
        }

    data, fetched_at, stale = await _cached(f"unhcr:{view}:{year or 'latest'}", UNHCR_TTL, fetch)
    return _envelope("displacement", data, fetched_at, stale)


# ═════════════════════════════════════════════════════════════════════════════
# 4. 분쟁 공역 경고 (EASA CZIB)
# ═════════════════════════════════════════════════════════════════════════════

EASA_JSON = "https://www.easa.europa.eu/en/domains/air-operations/czibs/export-json"
EASA_NODE = "https://www.easa.europa.eu/en/node/{nid}"
EASA_TTL = 6 * 3600

# EASA 가 쓰는 나라 이름 → ISO2 (CZIB 에 나온 적 있는 나라 위주, 모르면 iso2=None)
EASA_COUNTRY_ISO2 = {
    "afghanistan": "AF", "armenia": "AM", "azerbaijan": "AZ", "bahrain": "BH", "belarus": "BY",
    "burkina faso": "BF", "chad": "TD", "cyprus": "CY", "democratic people's republic of korea": "KP",
    "north korea": "KP", "egypt": "EG", "eritrea": "ER", "ethiopia": "ET", "georgia": "GE",
    "iran": "IR", "iraq": "IQ", "israel": "IL", "jordan": "JO", "kenya": "KE", "kuwait": "KW",
    "lebanon": "LB", "libya": "LY", "mali": "ML", "moldova": "MD", "niger": "NE", "oman": "OM",
    "pakistan": "PK", "qatar": "QA", "russia": "RU", "russian federation": "RU",
    "saudi arabia": "SA", "somalia": "SO", "south sudan": "SS", "sudan": "SD", "syria": "SY",
    "turkey": "TR", "türkiye": "TR", "ukraine": "UA", "united arab emirates": "AE",
    "venezuela": "VE", "yemen": "YE",
}


def _easa_date(s: str | None) -> str | None:
    """'30/04/2027' 또는 '2017-03-31T00:00:00+0300' → 'YYYY-MM-DD'."""
    if not s:
        return None
    s = html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})", s)
    if m:
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s)
    return m.group(1) if m else None


def _easa_updated(s: str | None) -> str | None:
    """'<time datetime="2026-11-16T09:43:12+02:00">...' → UTC ISO."""
    if not s:
        return None
    m = re.search(r'datetime="([^"]+)"', s) or re.search(r"(\d{4}-\d{2}-\d{2}T[\d:]+[+-]\d{2}:?\d{2})", s)
    if not m:
        return None
    raw = m.group(1)
    raw = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", raw)
    try:
        return datetime.fromisoformat(raw).astimezone(timezone.utc).isoformat()
    except ValueError:
        return None


def _easa_warning(z: dict) -> dict:
    countries = []
    for name in html.unescape(z.get("country") or "").split(","):
        name = name.strip()
        if not name:
            continue
        iso2 = EASA_COUNTRY_ISO2.get(name.lower())
        lat, lon = _country_coords(iso2)
        countries.append({"name": name, "iso2": iso2, "lat": lat, "lon": lon})
    lat = lon = None
    coords = (z.get("coordinates") or "").split(",")
    if len(coords) == 2:
        try:
            lat, lon = round(float(coords[0]), 6), round(float(coords[1]), 6)
        except ValueError:
            lat = lon = None
    if lat is None and countries:
        lat, lon = countries[0]["lat"], countries[0]["lon"]
    nid = str(z.get("Nid") or "")
    return {
        "id": nid,
        "name": html.unescape(z.get("name") or ""),
        "status": z.get("status"),
        "countries": countries,
        "lat": lat,
        "lon": lon,
        "issued": _easa_date(z.get("issued_date")),
        "valid_until": _easa_date(z.get("valid_until_date")),
        "updated_at": _easa_updated(z.get("updated")),
        "url": EASA_NODE.format(nid=nid) if nid else None,
    }


async def airspace_warnings(include_withdrawn: bool = False) -> dict:
    async def fetch() -> list[dict]:
        payload = await _http_get_json(EASA_JSON, {"page": "", "_format": "json"})
        return [_easa_warning(z) for z in payload.get("conflict_zones", [])]

    items, fetched_at, stale = await _cached("easa:czib", EASA_TTL, fetch)
    if not include_withdrawn:
        items = [w for w in items if (w.get("status") or "").lower() == "active"]
    return _envelope("airspace-warnings", {"count": len(items), "warnings": items}, fetched_at, stale)
