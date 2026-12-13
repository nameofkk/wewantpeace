"""
UCDP (Uppsala Conflict Data Program) 역사적 분쟁 데이터 수집기.
매일 1회(06:00 UTC) 실행. 검증된 학술 데이터 (CC BY 4.0, 출처 표시 필요).
raw_events 파이프라인으로 투입 (signal_points 아님).

버전 (https://ucdp.uu.se/apidocs/):
- 확정판(예: 26.1)은 1년에 한 번, 전년도까지만 담긴다 → 최근 사건이 없다.
- 후보판(Candidate)은 매달 나온다(예: 26.0.10). 최근 사건은 여기에 있다 (약 한 달 늦게).
예전 코드는 25.1(2024년까지)에 2025-10-01 이후를 요청해서 매일 0건이었다 (2026-12 운영 로그).
지금은 가장 최근 월간 후보판을 스스로 찾아 쓰고(UCDP_GED_VERSION 으로 고정 가능),
최근 6개월 창을 하루 최대 MAX_PAGES 페이지씩 이어서 받는다.
"""
import asyncio
import json
import logging
import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

import aiohttp
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.raw_event import RawEvent

logger = logging.getLogger(__name__)

UCDP_ACCESS_TOKEN = os.environ.get("UCDP_ACCESS_TOKEN", "")
UCDP_API_BASE = "https://ucdpapi.pcr.uu.se/api/gedevents"
# 비워 두면 가장 최근 월간 후보판을 자동으로 찾는다. 특정 버전을 쓰려면 "26.0.10" 처럼 지정.
UCDP_GED_VERSION = os.environ.get("UCDP_GED_VERSION", "").strip()

# 최근 6개월 데이터만 수집 (DB 부하 방지 — 2026-03-30 Disk IO 사고)
WINDOW_DAYS = 180
MAX_PAGES = 5  # 하루 안전 캡 (pagesize=1000 × 5 = 최대 5k). 남은 페이지는 다음 날 이어서.
_VERSION_CACHE_KEY = "ucdp:version"
_SEEN_KEY = "ucdp:seen"
_STATE_TTL = 60 * 86400

# UCDP type_of_violence → topic 매핑
_VIOLENCE_TOPIC = {
    1: "conflict",   # state-based
    2: "conflict",   # non-state
    3: "terror",     # one-sided (against civilians)
}

# UCDP 국가명 → ISO 2-letter 코드 매핑
# UCDP는 "Myanmar (Burma)", "DR Congo (Zaire)" 같은 특수 형태 사용
_UCDP_COUNTRY_TO_ISO: dict[str, str] = {
    "Afghanistan": "AF", "Albania": "AL", "Algeria": "DZ", "Angola": "AO",
    "Argentina": "AR", "Armenia": "AM", "Australia": "AU", "Azerbaijan": "AZ",
    "Bahrain": "BH",
    "Bangladesh": "BD", "Belarus": "BY", "Benin": "BJ", "Bolivia": "BO",
    "Bosnia-Herzegovina": "BA", "Brazil": "BR", "Burkina Faso": "BF",
    "Burundi": "BI", "Cambodia (Kampuchea)": "KH", "Cameroon": "CM",
    "Central African Republic": "CF", "Chad": "TD", "Chile": "CL",
    "China": "CN", "Colombia": "CO", "Comoros": "KM", "Congo": "CG",
    "Croatia": "HR", "Cuba": "CU", "Cyprus": "CY",
    "DR Congo (Zaire)": "CD", "Djibouti": "DJ",
    "Ecuador": "EC", "Egypt": "EG", "El Salvador": "SV",
    "Eritrea": "ER", "Ethiopia": "ET",
    "France": "FR",
    "Gabon": "GA", "Gambia": "GM", "Georgia": "GE", "Ghana": "GH",
    "Guatemala": "GT", "Guinea": "GN", "Guinea-Bissau": "GW",
    "Haiti": "HT", "Honduras": "HN", "Hungary": "HU",
    "India": "IN", "Indonesia": "ID", "Iran": "IR", "Iraq": "IQ",
    "Israel": "IL", "Ivory Coast": "CI",
    "Jamaica": "JM", "Japan": "JP", "Jordan": "JO",
    "Kazakhstan": "KZ", "Kenya": "KE", "Kosovo": "XK",
    "Kuwait": "KW", "Kyrgyzstan": "KG",
    "Laos": "LA", "Lebanon": "LB", "Lesotho": "LS",
    "Liberia": "LR", "Libya": "LY",
    "Macedonia, FYR": "MK", "Madagascar": "MG", "Malawi": "MW",
    "Malaysia": "MY", "Mali": "ML", "Mauritania": "MR",
    "Mexico": "MX", "Moldova": "MD", "Morocco": "MA",
    "Mozambique": "MZ", "Myanmar (Burma)": "MM",
    "Namibia": "NA", "Nepal": "NP", "Nicaragua": "NI",
    "Niger": "NE", "Nigeria": "NG", "North Korea": "KP",
    "Oman": "OM",
    "Pakistan": "PK", "Panama": "PA", "Papua New Guinea": "PG",
    "Paraguay": "PY", "Peru": "PE", "Philippines": "PH",
    "Romania": "RO", "Russia (Soviet Union)": "RU", "Rwanda": "RW",
    "Saudi Arabia": "SA", "Senegal": "SN", "Serbia": "RS",
    "Sierra Leone": "SL", "Somalia": "SO", "South Africa": "ZA",
    "South Korea": "KR", "South Sudan": "SS", "Spain": "ES",
    "Sri Lanka": "LK", "Sudan": "SD", "Suriname": "SR",
    "Syria": "SY",
    "Tajikistan": "TJ", "Tanzania": "TZ", "Thailand": "TH",
    "Togo": "TG", "Trinidad and Tobago": "TT", "Tunisia": "TN",
    "Turkey": "TR", "Turkmenistan": "TM",
    "Uganda": "UG", "Ukraine": "UA",
    "United Arab Emirates": "AE", "United Kingdom": "GB",
    "United States of America": "US", "Uruguay": "UY", "Uzbekistan": "UZ",
    "Venezuela": "VE", "Vietnam": "VN",
    "Yemen (North Yemen)": "YE", "Zimbabwe": "ZW",
}


def _ucdp_country_to_iso(country_name: str) -> str:
    """UCDP 국가명 → ISO 2-letter 코드 변환."""
    if not country_name:
        return ""
    # 정확히 매칭
    code = _UCDP_COUNTRY_TO_ISO.get(country_name)
    if code:
        return code
    # 소문자 폴백
    lower = country_name.lower()
    for name, iso in _UCDP_COUNTRY_TO_ISO.items():
        if name.lower() == lower:
            return iso
    # 괄호 제거 후 재시도: "Cambodia (Kampuchea)" → "Cambodia"
    if "(" in country_name:
        base = country_name.split("(")[0].strip()
        for name, iso in _UCDP_COUNTRY_TO_ISO.items():
            if name.lower().startswith(base.lower()):
                return iso
    logger.warning("UCDP 국가 매핑 실패: %s", country_name)
    return ""


@dataclass
class UCDPCollectResult:
    display_name: str = "UCDP"
    collected: int = 0
    skipped: int = 0
    errors: list[str] = field(default_factory=list)
    raw_event_ids: list = field(default_factory=list)
    version: str = ""
    state: dict = field(default_factory=dict)  # 다음에 이어 받을 위치 (커밋 후 저장)
    conflict_events: int = 0  # conflict_events 표에 넣은 점 수


# UCDP 정밀도(where_prec 1~7) → conflict_events.geo_precision (1 도시, 2 주·도, 3 나라 이상)
def _geo_precision(where_prec) -> int:
    try:
        p = int(where_prec)
    except (TypeError, ValueError):
        return 3
    return 1 if p <= 2 else 2 if p <= 4 else 3


def _conflict_event(ev: dict, event_id, occurred_at, cc, lat, lon, side_a, side_b, where_desc, best):
    from backend.app.models.conflict_event import ConflictEvent
    vt = ev.get("type_of_violence", 1)
    return ConflictEvent(
        source="ucdp", external_id=str(event_id),
        event_type="violence_civilians" if vt == 3 else "battle",
        occurred_at=occurred_at, country_code=cc or None, place_name=(where_desc or "")[:256] or None,
        lat=lat, lon=lon, geo_precision=_geo_precision(ev.get("where_prec")),
        actor1=(side_a or "")[:256] or None, actor2=(side_b or "")[:256] or None,
        fatalities=int(best or 0), source_count=int(ev.get("number_of_sources") or 1),
        confidence=0.9, is_estimated=False,
        raw={"type_of_violence": vt, "low": ev.get("low"), "high": ev.get("high"),
             "conflict_name": ev.get("conflict_name"), "date_end": ev.get("date_end")},
    )


async def _save_conflict_events(db, conflicts: list) -> int:
    """이미 있는 점은 빼고 넣는다. 표가 아직 없거나(배포 직후) 실패해도 원래 수집은 그대로 진행."""
    from sqlalchemy import select
    from backend.app.models.conflict_event import ConflictEvent
    try:
        async with db.begin_nested():
            ids = [c.external_id for c in conflicts]
            have = set((await db.execute(
                select(ConflictEvent.external_id).where(ConflictEvent.source == "ucdp", ConflictEvent.external_id.in_(ids))
            )).scalars())
            new = [c for c in conflicts if c.external_id not in have]
            db.add_all(new)
            await db.flush()
            return len(new)
    except Exception as e:  # noqa: BLE001
        logger.warning("UCDP conflict_events 저장 건너뜀: %s", e)
        return 0


class UCDPCollector:
    TIMEOUT = 120  # 페이지당 최대 대기
    PAGE_SIZE = 1000  # API 최대 pagesize

    def _severity_from_fatalities(self, best: int, low: int, high: int) -> int:
        """사망자 수 기반 severity 계산."""
        ref = best if best > 0 else (low + high) // 2
        if ref == 0:
            return 30
        if ref <= 5:
            return 40
        if ref <= 25:
            return 55
        if ref <= 100:
            return 70
        if ref <= 500:
            return 85
        return 95

    async def _load_existing_ids(self, db: AsyncSession) -> set[str]:
        """기존 UCDP external_id를 한 번에 로드 (건별 SELECT 방지)."""
        result = await db.execute(
            select(RawEvent.external_id).where(
                RawEvent.source_type == "api",
                RawEvent.external_id.like("ucdp:%"),
            )
        )
        return {row[0] for row in result.fetchall()}

    async def collect(self, db: AsyncSession, redis=None) -> UCDPCollectResult:
        result = UCDPCollectResult()
        if not UCDP_ACCESS_TOKEN:
            result.errors.append("UCDP_ACCESS_TOKEN not set")
            return result

        # 기존 ID를 미리 로드 → 건별 SELECT 방지
        existing_ids = await self._load_existing_ids(db)
        logger.info("UCDP 기존 이벤트: %d건", len(existing_ids))

        headers = {"x-ucdp-access-token": UCDP_ACCESS_TOKEN}
        version = ""
        state: dict = {}

        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.TIMEOUT)
            ) as session:
                version = await self._resolve_version(session, headers, redis)
                if not version:
                    result.errors.append("UCDP 후보판 버전을 찾지 못함")
                    return result
                result.version = version
                api_url = f"{UCDP_API_BASE}/{version}"
                state = await self._load_state(redis, version)
                page = state["page"]
                total_pages = state.get("total") or page
                if state.get("total") and page > state["total"]:
                    logger.info("UCDP %s: 이미 끝까지 받음 (총 %d페이지)", version, state["total"])
                    return result
                last_page = page + MAX_PAGES - 1
                seen_ext = await self._seen_external_ids(redis)

                while page <= total_pages and page <= last_page:
                    params = {
                        "pagesize": self.PAGE_SIZE,
                        "page": page,
                        "StartDate": state["start"],
                    }
                    status, data = await self._get_json(session, api_url, headers, params)
                    if status != 200 or not isinstance(data, dict):
                        result.errors.append(f"HTTP {status}: {str(data)[:200]}")
                        break

                    total_pages = data.get("TotalPages", 1)
                    state["total"] = total_pages
                    events = data.get("Result", [])
                    if not events:
                        page = total_pages + 1  # 빈 페이지 = 끝
                        break

                    batch = []
                    conflicts = []  # 교전 이벤트 표(conflict_events)에도 한 점씩 — 지도·지구본 연출용
                    for ev in events:
                        try:
                            event_id = ev.get("id", ev.get("event_id_cnty", ""))
                            if not event_id:
                                result.skipped += 1
                                continue

                            external_id = f"ucdp:{event_id}"
                            if external_id in existing_ids or external_id in seen_ext:
                                result.skipped += 1
                                continue

                            # 데이터 추출
                            lat = float(ev.get("latitude", 0) or 0)
                            lon = float(ev.get("longitude", 0) or 0)
                            cc = _ucdp_country_to_iso(ev.get("country", ""))
                            violence_type = ev.get("type_of_violence", 1)
                            topic = _VIOLENCE_TOPIC.get(violence_type, "conflict")

                            best_fatalities = ev.get("best", 0) or 0
                            low_fatalities = ev.get("low", 0) or 0
                            high_fatalities = ev.get("high", 0) or 0
                            severity = self._severity_from_fatalities(
                                best_fatalities, low_fatalities, high_fatalities
                            )

                            date_str = ev.get("date_start", ev.get("date", ""))
                            try:
                                published_at = datetime.strptime(
                                    date_str[:10], "%Y-%m-%d"
                                ).replace(tzinfo=timezone.utc)
                            except ValueError:
                                published_at = datetime.now(timezone.utc)

                            side_a = ev.get("side_a", "") or ""
                            side_b = ev.get("side_b", "") or ""
                            where_desc = ev.get("where_description", "") or ev.get("adm_1", "") or ""
                            raw_text = f"UCDP: {side_a} vs {side_b} — {where_desc}"

                            raw_metadata = {
                                "title": raw_text[:512],
                                "published": published_at.isoformat(),
                                "structured_topic": topic,
                                "structured_severity": severity,
                                "structured_country": cc,
                                "structured_lat": lat,
                                "structured_lon": lon,
                                "source_tier": "A",
                                "ucdp_event_id": event_id,
                                "fatalities_best": best_fatalities,
                                "fatalities_low": low_fatalities,
                                "fatalities_high": high_fatalities,
                                "side_a": side_a,
                                "side_b": side_b,
                            }

                            raw_event = RawEvent(
                                source_channel_id=None,
                                source_type="api",
                                external_id=external_id,
                                raw_text=raw_text[:10000],
                                raw_metadata=raw_metadata,
                                lang="en",
                                collected_at=datetime.now(timezone.utc),
                            )
                            batch.append(raw_event)
                            if lat or lon:
                                conflicts.append(_conflict_event(ev, event_id, published_at, cc, lat, lon,
                                                                 side_a, side_b, where_desc, best_fatalities))
                            existing_ids.add(external_id)
                            result.collected += 1
                        except Exception:
                            result.skipped += 1
                            continue

                    # 배치 insert + 페이지 단위 커밋 (대량 수집 시 메모리/트랜잭션 안전)
                    if batch:
                        db.add_all(batch)
                        await db.flush()
                        result.raw_event_ids.extend(batch)
                    if conflicts:
                        result.conflict_events += await _save_conflict_events(db, conflicts)
                        # 10 페이지(10,000건)마다 중간 커밋
                        if page % 10 == 0:
                            await db.commit()
                            logger.info("UCDP 중간 커밋 완료 (누적 %d건)", result.collected)

                    logger.info(
                        "UCDP %s 페이지 %d/%d 처리: +%d건 (누적 %d)",
                        version, page, total_pages, len(batch), result.collected,
                    )
                    page += 1
                    if page <= total_pages and page <= last_page:
                        await asyncio.sleep(0.5)
                state["page"] = page

        except asyncio.TimeoutError:
            result.errors.append("API 타임아웃")
        except Exception as e:
            result.errors.append(f"API 오류: {e}")

        # 어디까지 받았는지는 태스크가 DB 커밋에 성공한 뒤 save_progress 로 기억한다
        # (커밋 전에 진행 페이지를 올리면 커밋 실패 시 그 페이지들을 영영 건너뛴다)
        if version and state:
            result.state = dict(state)
        return result

    @classmethod
    async def save_progress(cls, redis, results: list) -> None:
        """커밋이 끝난 뒤 호출. 오류가 난 페이지는 다음 날 그 페이지부터 다시 받는다."""
        for r in results:
            if getattr(r, "version", "") and getattr(r, "state", None):
                await cls._save_state(redis, r.version, r.state)

    async def _get_json(self, session, url: str, headers: dict, params: dict):
        """(status, json 또는 본문 텍스트). 테스트에서 이 메서드만 바꿔 끼운다."""
        async with session.get(url, headers=headers, params=params) as resp:
            if resp.status != 200:
                return resp.status, await resp.text()
            return 200, await resp.json(content_type=None)

    async def _resolve_version(self, session, headers: dict, redis=None, today=None) -> str:
        """쓸 GED 버전. UCDP_GED_VERSION 이 있으면 그것, 없으면 가장 최근 월간 후보판(yy.0.m)을 찾는다."""
        if UCDP_GED_VERSION:
            return UCDP_GED_VERSION
        if redis is not None:
            try:
                cached = await redis.get(_VERSION_CACHE_KEY)
                if cached:
                    return cached
            except Exception:
                pass
        today = today or datetime.now(timezone.utc).date()
        yy = today.year % 100
        for y in (yy, yy - 1):
            for m in range(12, 0, -1):
                v = f"{y}.0.{m}"
                try:
                    status, data = await self._get_json(
                        session, f"{UCDP_API_BASE}/{v}", headers, {"pagesize": 1, "page": 1},
                    )
                except Exception as e:
                    logger.debug("UCDP 버전 %s 확인 실패: %s", v, e)
                    continue
                if status == 200 and isinstance(data, dict) and data.get("Result"):
                    logger.info("UCDP 최신 월간 후보판: %s", v)
                    if redis is not None:
                        try:
                            await redis.set(_VERSION_CACHE_KEY, v, ex=86400)
                        except Exception:
                            pass
                    return v
        return ""

    @staticmethod
    async def _load_state(redis, version: str, today=None) -> dict:
        """버전별 진행 상태: 시작일(처음 본 날 기준 최근 WINDOW_DAYS일), 다음 페이지, 총 페이지."""
        today = today or datetime.now(timezone.utc).date()
        default = {"start": (today - timedelta(days=WINDOW_DAYS)).isoformat(), "page": 1, "total": 0}
        if redis is None:
            return default
        try:
            raw = await redis.get(f"ucdp:state:{version}")
            if raw:
                st = json.loads(raw)
                return {**default, **st}
        except Exception:
            pass
        return default

    @staticmethod
    async def _save_state(redis, version: str, state: dict) -> None:
        if redis is None:
            return
        try:
            await redis.set(f"ucdp:state:{version}", json.dumps(state), ex=_STATE_TTL)
        except Exception as e:
            logger.warning("UCDP 진행 상태 저장 실패: %s", e)

    @staticmethod
    async def _seen_external_ids(redis) -> set[str]:
        """예전 버전에서 이미 넣은 UCDP 사건 (raw_events 는 7일 뒤 지워져 DB 로는 못 거른다)."""
        if redis is None:
            return set()
        try:
            return set(await redis.smembers(_SEEN_KEY))
        except Exception:
            return set()

    @staticmethod
    async def remember_external_ids(redis, external_ids: list[str]) -> None:
        if redis is None or not external_ids:
            return
        try:
            await redis.sadd(_SEEN_KEY, *external_ids)
            await redis.expire(_SEEN_KEY, 400 * 86400)
        except Exception as e:
            logger.warning("UCDP 수집 기록 저장 실패: %s", e)

    async def collect_all(self, db: AsyncSession, redis=None) -> list[UCDPCollectResult]:
        results = []
        try:
            result = await self.collect(db, redis=redis)
            logger.info(
                "UCDP 수집 완료: collected=%d, skipped=%d, errors=%s",
                result.collected, result.skipped, result.errors,
            )
            results.append(result)
        except Exception as e:
            logger.error("UCDP 수집 오류: %s", e)
            results.append(UCDPCollectResult(errors=[str(e)]))
        return results
