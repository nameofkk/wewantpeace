"""
GDELT 2.0 이벤트(export) 15분 파일 → 교전 이벤트(conflict_events, source='gdelt').

GDELT 는 기사마다 "누가 누구에게 무엇을" 을 자동 분류(CAMEO 코드)해 15분마다 공개한다.
2026-12-12 실측 (3시간, 12개 파일, 이벤트 8,235건):
  - 교전 코드(19 Fight·20 대량 폭력) 439건 → 도시·주 단위 좌표가 있는 것 262건 → 미국 밖 210건
  - 같은 날 같은 장소를 서로 다른 매체 2곳 이상이 보도한 곳 19곳. 그중 가자·나블루스·베이루트·사나는
    실제 교전이었지만 토론토·마드리드·몬트리올·모스크바(IT 기사)처럼 잡음도 섞여 있었다.
그래서 자동 분류만으로는 지도에 교전 원을 그리지 않는다. 아래를 모두 만족할 때만 넣고 '추정'으로 표시한다.
  1. 교전 코드 19·20 또는 폭탄 공격(183)
  2. 좌표가 도시(4) 또는 주·도(5) 단위, 미국 국내 제외
  3. 같은 날 같은 장소를 서로 다른 매체 MIN_OUTLETS 곳 이상이 보도 (15분 파일을 넘어 Redis 에 모은다)
  4. 그 나라에 최근 72시간 안에 우리 쪽 분쟁·테러 이슈가 살아 있음 (분쟁 지역 밖의 오분류를 거른다)
"""
from __future__ import annotations

import csv
import hashlib
import io
import logging
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

import httpx
from sqlalchemy import delete, select

from backend.app.models.conflict_event import ConflictEvent
from backend.app.models.issue_cluster import IssueCluster

logger = logging.getLogger(__name__)

GDELT_BASE = "https://storage.googleapis.com/data.gdeltproject.org/gdeltv2/"
LASTUPDATE_URL = GDELT_BASE + "lastupdate.txt"
MIN_OUTLETS = 3
MAX_FILES_PER_RUN = 4            # 놓친 파일은 최근 1시간치까지만 따라잡는다
CONTEXT_HOURS = 72
RETENTION_DAYS = 30
_LAST_KEY = "gdelt_events:last_file"
_OUTLETS_TTL = 2 * 24 * 3600

# GDELT 2.0 export 열 번호
C_ID, C_SQLDATE, C_A1NAME, C_A2NAME = 0, 1, 6, 16
C_CODE, C_ROOT = 26, 28
C_A1GEO_LAT, C_A1GEO_LON, C_A1GEO_CC = 40, 41, 37
C_GEO_TYPE, C_GEO_NAME, C_GEO_CC, C_GEO_LAT, C_GEO_LON, C_GEO_FEAT = 51, 52, 53, 56, 57, 58
C_DATEADDED, C_URL = 59, 60
N_COLS = 61

_GEO_PRECISION = {"4": 1, "5": 2}   # 4 세계 도시, 5 세계 주·도 (3 = 미국 도시는 제외)


def event_type_of(code: str) -> str | None:
    if code.startswith("195"):
        return "air_strike"
    if code.startswith("194"):
        return "shelling"
    if code.startswith("19"):
        return "battle"
    if code.startswith("20"):
        return "unconventional"
    if code.startswith("183"):
        return "bombing"
    return None


@dataclass
class Candidate:
    key: str
    event_type: str
    sqldate: str
    occurred_at: datetime
    country_code: str
    place_name: str
    lat: float
    lon: float
    geo_precision: int
    actor1: str
    actor2: str
    url: str
    outlet: str
    codes: set[str] = field(default_factory=set)
    actor1_geo: list | None = None


@dataclass
class GDELTEventsResult:
    files: int = 0
    rows: int = 0
    candidates: int = 0
    saved: int = 0
    updated: int = 0
    errors: list[str] = field(default_factory=list)


def _fips_to_iso(fips: str) -> str:
    from worker.collector.economic_data_collector import fips_to_iso
    return fips_to_iso(fips)


# GDELT 지명 사전은 가자 지구 도시를 "Gaza, Israel (general), Israel" 처럼 이스라엘(IS)로 붙인다.
# 뉴스 묶음은 가자를 팔레스타인(PS)으로 두므로 (normalizer), 같은 나라로 맞춘다.
_GAZA_PLACES = {
    "gaza", "gaza city", "gaza strip", "rafah", "khan yunis", "khan younis", "jabalia", "jabaliya",
    "deir al-balah", "dayr al balah", "beit hanoun", "bayt hanun", "beit lahia", "bayt lahiya",
    "nuseirat", "bureij", "maghazi",
}


def _country_of(fips: str, place_name: str) -> str:
    iso = _fips_to_iso(fips)
    if iso == "IL" and place_name.split(",", 1)[0].strip().lower() in _GAZA_PLACES:
        return "PS"
    return iso


def parse_rows(rows) -> list[Candidate]:
    """15분 파일 한 개의 행 → 장소·날짜·유형별 후보 (아직 매체 수는 안 셈)."""
    out: list[Candidate] = []
    for r in rows:
        if len(r) < N_COLS:
            continue
        etype = event_type_of(r[C_CODE])
        if not etype or r[C_ROOT] not in ("18", "19", "20"):
            continue
        prec = _GEO_PRECISION.get(r[C_GEO_TYPE])
        if prec is None or r[C_GEO_CC] == "US":
            continue
        try:
            lat, lon = float(r[C_GEO_LAT]), float(r[C_GEO_LON])
            added = datetime.strptime(r[C_DATEADDED], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        except (ValueError, TypeError):
            continue
        outlet = (urlparse(r[C_URL]).hostname or "").lower().removeprefix("www.")
        if not outlet:
            continue
        place = r[C_GEO_FEAT] or f"{lat:.2f},{lon:.2f}"
        key = f"{r[C_SQLDATE]}:{place}:{etype}"
        a1geo = None
        try:
            if r[C_A1GEO_LAT] and r[C_A1GEO_LON]:
                a1geo = [float(r[C_A1GEO_LAT]), float(r[C_A1GEO_LON]), _fips_to_iso(r[C_A1GEO_CC])]
        except ValueError:
            pass
        out.append(Candidate(
            key=key, event_type=etype, sqldate=r[C_SQLDATE], occurred_at=added,
            country_code=_country_of(r[C_GEO_CC], r[C_GEO_NAME]), place_name=r[C_GEO_NAME][:256],
            lat=lat, lon=lon, geo_precision=prec, actor1=r[C_A1NAME][:256], actor2=r[C_A2NAME][:256],
            url=r[C_URL][:1024], outlet=outlet, codes={r[C_CODE]}, actor1_geo=a1geo,
        ))
    return out


def external_id_of(key: str) -> str:
    return "gdelt:" + hashlib.sha1(key.encode()).hexdigest()[:24]


class GDELTEventsCollector:

    async def _get(self, url: str) -> bytes:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            return resp.content

    async def _export_urls(self, redis) -> list[str]:
        """lastupdate.txt 의 최신 export 파일과, 지난번 이후 놓친 파일 (최대 MAX_FILES_PER_RUN 개)."""
        text = (await self._get(LASTUPDATE_URL)).decode("utf-8", "replace")
        latest = next((ln.split()[-1] for ln in text.splitlines() if ln.strip().endswith(".export.CSV.zip")), None)
        if not latest:
            return []
        name = latest.rsplit("/", 1)[-1]
        stamp = datetime.strptime(name[:14], "%Y%m%d%H%M%S")
        last = await redis.get(_LAST_KEY)
        names = []
        for i in range(MAX_FILES_PER_RUN):
            n = (stamp - timedelta(minutes=15 * i)).strftime("%Y%m%d%H%M%S") + ".export.CSV.zip"
            if last and n <= last:
                break
            names.append(n)
        return [GDELT_BASE + n for n in reversed(names)]

    @staticmethod
    def read_zip(content: bytes) -> list[list[str]]:
        z = zipfile.ZipFile(io.BytesIO(content))
        with z.open(z.namelist()[0]) as fh:
            return list(csv.reader(io.TextIOWrapper(fh, encoding="utf-8", errors="replace"), delimiter="\t"))

    async def _conflict_countries(self, db) -> set[str]:
        since = datetime.now(timezone.utc) - timedelta(hours=CONTEXT_HOURS)
        rows = await db.execute(
            select(IssueCluster.country_code).where(
                IssueCluster.is_active == True,  # noqa: E712
                IssueCluster.topic.in_(("conflict", "terror")),
                IssueCluster.last_event_at >= since,
                IssueCluster.country_code.isnot(None),
            ).distinct()
        )
        return {r[0] for r in rows}

    async def _count_outlets(self, redis, cands: list[Candidate]) -> dict[str, int]:
        """후보별 서로 다른 매체 수 (15분 파일을 넘어 이틀 동안 모은다)."""
        counts: dict[str, int] = {}
        for c in cands:
            k = f"gdelt_ev:outlets:{c.key}"
            await redis.sadd(k, c.outlet)
            await redis.expire(k, _OUTLETS_TTL)
            counts[c.key] = int(await redis.scard(k))
        return counts

    async def ingest(self, db, redis, rows) -> GDELTEventsResult:
        """행 묶음 하나를 걸러 conflict_events 에 넣는다 (파일 받기와 분리해 테스트하기 쉽게)."""
        result = GDELTEventsResult(rows=len(rows))
        cands = parse_rows(rows)
        if not cands:
            return result
        allowed = await self._conflict_countries(db)
        cands = [c for c in cands if c.country_code in allowed]
        result.candidates = len(cands)
        if not cands:
            return result
        counts = await self._count_outlets(redis, cands)

        merged: dict[str, Candidate] = {}
        for c in cands:
            m = merged.get(c.key)
            if m is None:
                merged[c.key] = c
            else:
                m.codes |= c.codes
        ready = {k: c for k, c in merged.items() if counts.get(k, 0) >= MIN_OUTLETS}
        if not ready:
            return result

        ext_ids = {external_id_of(k): k for k in ready}
        existing = {
            ev.external_id: ev for ev in (await db.execute(
                select(ConflictEvent).where(ConflictEvent.source == "gdelt", ConflictEvent.external_id.in_(list(ext_ids)))
            )).scalars()
        }
        now = datetime.now(timezone.utc)
        for ext, key in ext_ids.items():
            c, n = ready[key], counts[key]
            conf = min(0.3 + 0.1 * n, 0.8)
            ev = existing.get(ext)
            if ev is not None:
                if n > ev.source_count:
                    ev.source_count, ev.confidence, ev.updated_at = n, conf, now
                    result.updated += 1
                continue
            db.add(ConflictEvent(
                source="gdelt", external_id=ext, event_type=c.event_type, occurred_at=c.occurred_at,
                country_code=c.country_code, place_name=c.place_name, lat=c.lat, lon=c.lon,
                geo_precision=c.geo_precision, actor1=c.actor1 or None, actor2=c.actor2 or None,
                source_count=n, confidence=conf, is_estimated=True, url=c.url,
                raw={"sqldate": c.sqldate, "codes": sorted(c.codes), "actor1_geo": c.actor1_geo},
            ))
            result.saved += 1
        await db.flush()
        return result

    async def collect(self, db, redis) -> GDELTEventsResult:
        total = GDELTEventsResult()
        try:
            urls = await self._export_urls(redis)
        except Exception as e:  # noqa: BLE001
            total.errors.append(f"lastupdate: {e}")
            return total
        for url in urls:
            try:
                rows = self.read_zip(await self._get(url))
            except Exception as e:  # noqa: BLE001 — 아직 안 올라온 파일(404) 등은 다음 회차에
                total.errors.append(f"{url.rsplit('/', 1)[-1]}: {e}")
                continue
            r = await self.ingest(db, redis, rows)
            total.files += 1
            total.rows += r.rows
            total.candidates += r.candidates
            total.saved += r.saved
            total.updated += r.updated
            await redis.set(_LAST_KEY, url.rsplit("/", 1)[-1], ex=7 * 24 * 3600)
        # 자동 분류 이벤트는 30일만 둔다 (UCDP 는 남긴다)
        cutoff = datetime.now(timezone.utc) - timedelta(days=RETENTION_DAYS)
        await db.execute(delete(ConflictEvent).where(ConflictEvent.source == "gdelt", ConflictEvent.occurred_at < cutoff))
        return total
