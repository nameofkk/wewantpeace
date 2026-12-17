"""
도시 검색과 거리 계산 (요금제 개편 R-1·H-4).

도시 자료: GeoNames cities15000 (인구 1만 5천 명 이상, 약 3만 4천 곳).
라이선스 CC BY 4.0 — 화면·API 에 "GeoNames" 출처 표기 필요 (ATTRIBUTION).
원본 https://download.geonames.org/export/dump/cities15000.zip 을 줄여 backend/app/data/cities15000.tsv.gz 로 넣었다
(이름, 영문 이름, 나라, 1단계 행정구역 코드, 좌표, 인구, 큰 도시의 다른 언어 이름 일부).
"""
from __future__ import annotations

import csv
import gzip
import io
import math
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "cities15000.tsv.gz"
ATTRIBUTION = "City data: GeoNames (CC BY 4.0), geonames.org"
RADIUS_CHOICES_KM = (25, 50, 100, 200)
DEFAULT_RADIUS_KM = 50
EARTH_KM = 6371.0088


@dataclass(frozen=True)
class City:
    geonameid: int
    name: str
    asciiname: str
    country: str
    admin1: str
    lat: float
    lon: float
    population: int
    alt: tuple[str, ...]

    def to_dict(self) -> dict:
        return {
            "geonameid": self.geonameid,
            "name": self.name,
            "asciiname": self.asciiname,
            "country_code": self.country,
            "admin1": self.admin1,
            "lat": self.lat,
            "lon": self.lon,
            "population": self.population,
        }


def _fold(s: str) -> str:
    """대소문자·악센트·공백 차이를 없앤 비교용 글자."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[\s\-'.’]+", "", s.casefold())


@lru_cache(maxsize=1)
def _load() -> tuple[list[City], dict[str, list[int]]]:
    """도시 목록과 '접은 이름 → 도시 위치' 색인. 처음 부를 때 한 번만 읽는다(약 3만 4천 줄)."""
    cities: list[City] = []
    index: dict[str, list[int]] = {}
    with gzip.open(DATA_FILE, "rb") as fh:
        reader = csv.reader(io.TextIOWrapper(fh, encoding="utf-8"), delimiter="\t",
                            quoting=csv.QUOTE_NONE, escapechar="\\")
        next(reader, None)
        for row in reader:
            if len(row) < 9:
                continue
            gid, name, ascii_, cc, a1, lat, lon, pop, alt = row[:9]
            c = City(int(gid), name, ascii_, cc, a1, float(lat), float(lon), int(pop or 0),
                     tuple(a for a in alt.split("|") if a))
            pos = len(cities)
            cities.append(c)
            for key in {_fold(name), _fold(ascii_), *(_fold(a) for a in c.alt)}:
                if key:
                    index.setdefault(key, []).append(pos)
    return cities, index


def search_cities(q: str, limit: int = 10, country: str | None = None) -> list[City]:
    """이름으로 도시 찾기. 정확히 같은 이름 → 앞부분이 같은 이름 순, 같은 순위면 인구 순.

    q 가 2글자 미만이면 빈 목록 (한·중·일 글자는 1글자도 받는다).
    """
    q = (q or "").strip()
    key = _fold(q)
    if not key:
        return []
    cjk = re.search(r"[가-힣぀-ヿ一-鿿]", q) is not None
    if len(key) < (1 if cjk else 2):
        return []
    cities, index = _load()
    cc = (country or "").upper() or None
    exact = [cities[i] for i in index.get(key, [])]
    seen = {c.geonameid for c in exact}
    prefix: list[City] = []
    if len(prefix) < limit:
        # 앞부분 일치: 색인 키를 훑는다(3만여 개라 충분히 빠름). 인구 순으로 이미 정렬돼 있어 앞에서 끊는다.
        for k, positions in index.items():
            if k != key and k.startswith(key):
                for i in positions:
                    c = cities[i]
                    if c.geonameid not in seen:
                        seen.add(c.geonameid)
                        prefix.append(c)
    exact.sort(key=lambda c: -c.population)
    prefix.sort(key=lambda c: -c.population)
    out = [c for c in exact + prefix if cc is None or c.country == cc]
    return out[:limit]


def city_by_id(geonameid: int) -> City | None:
    cities, _ = _load()
    for c in cities:
        if c.geonameid == geonameid:
            return c
    return None


def match_location(text: str) -> City | None:
    """일정(ICS)의 장소 글자에서 도시 하나를 고른다.

    "Istanbul, Turkey", "Hilton Kyiv, Kyiv, Ukraine", "서울" 같은 글자를 쉼표·줄바꿈으로 나눠
    뒤쪽 조각부터(보통 도시·나라 순) 정확히 같은 이름의 도시를 찾는다. 같은 이름이 여러 곳이면 인구가 큰 곳.
    공항 코드나 주소만 있으면 못 찾는다(None) — 화면이 못 찾은 일정으로 보여 준다.
    """
    if not text:
        return None
    parts = [p.strip() for p in re.split(r"[,\n;/|]+", text) if p.strip()]
    if not parts:
        return None
    cities, index = _load()
    country_hint = None
    if len(parts) >= 2 and re.fullmatch(r"[A-Za-z]{2}", parts[-1]):
        country_hint = parts[-1].upper()
    for part in reversed(parts):
        key = _fold(part)
        if not key or len(key) < 2:
            continue
        hits = [cities[i] for i in index.get(key, [])]
        if country_hint:
            hinted = [c for c in hits if c.country == country_hint]
            hits = hinted or hits
        if hits:
            return max(hits, key=lambda c: c.population)
    return None


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_KM * math.asin(min(1.0, math.sqrt(a)))


def bbox(lat: float, lon: float, radius_km: float) -> tuple[float, float, float, float]:
    """반경을 감싸는 위경도 상자 (SQL 1차 거르기용). 경도는 -180~180 를 넘으면 전체로 둔다."""
    dlat = radius_km / 111.0
    coslat = max(0.01, math.cos(math.radians(lat)))
    dlon = radius_km / (111.0 * coslat)
    lo, hi = lon - dlon, lon + dlon
    if lo < -180 or hi > 180:
        lo, hi = -180.0, 180.0
    return lat - dlat, lat + dlat, lo, hi
