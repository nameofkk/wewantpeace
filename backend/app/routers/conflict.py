"""
/conflict/events — 지도·지구본 전쟁 연출(교전 원, 미사일 아크, 타임라인)이 읽는 교전 이벤트 점.

- ucdp : 사람이 검토한 사건 (is_estimated=false)
- gdelt: 기사 자동 분류, 여러 매체가 같은 곳을 보도한 경우만 (is_estimated=true → 화면에 '추정')
기본은 최근 7일, 시간 순서. 로그인 없이 읽을 수 있다 (좌표·유형·출처 수만, 기사 본문 없음).

좌표는 내보내기 직전에 흐린다 (services/geo_safety): 약 55km 격자 칸 가운데, 일어난 지 6시간이 안 된
사건은 약 110km. 부대·진지·타격 지점을 짚는 데 쓰이지 않게 하려는 것이다. DB 의 원본 좌표는 그대로 둔다.

발사 지역(origin_*)은 우크라이나 공군·이스라엘군 발표를 옮긴 기사에서 뽑은 추정값이다
(worker/collector/launch_origin_collector.py). 같은 규칙으로 흐리고, 이름·출처·기사 링크를 같이 준다.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.core.limiter import limiter
from backend.app.models.conflict_event import ConflictEvent
from backend.app.services.geo_safety import blur_point

router = APIRouter(prefix="/conflict", tags=["conflict"])


class ConflictEventOut(BaseModel):
    id: str
    source: str
    event_type: str
    occurred_at: str
    country_code: Optional[str]
    place_name: Optional[str]
    lat: float
    lon: float
    geo_precision: int
    precision_km: Optional[float]   # 흐린 범위(km). 화면은 "약 55km 범위"처럼 쓴다
    origin_lat: Optional[float]
    origin_lon: Optional[float]
    origin_estimated: bool
    origin_name: Optional[str] = None   # 발사 지역 이름(영어 지명, 나라 단위면 빈 글). 나라 이름은 화면이 붙인다
    origin_cc: Optional[str] = None     # 발사 지역 나라. 바다면 없음
    origin_km: Optional[int] = None     # 발사 지역 원 반지름 (나라·바다는 크다)
    origin_basis: Optional[str] = None  # ua_af(우크라이나 공군 발표) | idf(이스라엘군 발표) | news(보도)
    origin_url: Optional[str] = None    # 발사 지역을 밝힌 기사
    fatalities: Optional[int]
    source_count: int
    confidence: float
    is_estimated: bool
    url: Optional[str]


def _out(e: ConflictEvent, now: Optional[datetime] = None) -> ConflictEventOut:
    p = blur_point(e.lat, e.lon, "conflict", e.occurred_at, now)
    o = blur_point(e.origin_lat, e.origin_lon, "conflict", e.occurred_at, now)
    og = (e.raw or {}).get("origin") if o.lat is not None else None
    og = og if isinstance(og, dict) else {}
    og_url = og.get("url") if isinstance(og.get("url"), str) and og["url"].startswith(("http://", "https://")) else None
    return ConflictEventOut(
        id=str(e.id), source=e.source, event_type=e.event_type,
        occurred_at=e.occurred_at.isoformat() if e.occurred_at else "",
        country_code=e.country_code, place_name=e.place_name, lat=p.lat, lon=p.lon,
        geo_precision=e.geo_precision, precision_km=p.precision_km, origin_lat=o.lat, origin_lon=o.lon,
        origin_estimated=bool(e.origin_estimated),
        origin_name=og.get("name") if og else None, origin_cc=og.get("cc") if og else None,
        origin_km=int(og["km"]) if isinstance(og.get("km"), (int, float)) else None,
        origin_basis=og.get("basis") if og else None, origin_url=og_url,
        fatalities=e.fatalities,
        source_count=e.source_count, confidence=e.confidence, is_estimated=bool(e.is_estimated),
        url=e.url,
    )


@router.get("/events", response_model=list[ConflictEventOut])
@limiter.limit("60/minute")
async def list_conflict_events(
    request: Request,
    response: Response,
    days: int = Query(7, ge=1, le=90),
    country_code: Optional[str] = Query(None, min_length=2, max_length=4),
    include_estimated: bool = Query(True, description="false 면 사람이 검토한 사건(UCDP)만"),
    limit: int = Query(1000, ge=1, le=3000),
    db: AsyncSession = Depends(get_db),
):
    response.headers["Cache-Control"] = "public, max-age=120"
    since = datetime.now(timezone.utc) - timedelta(days=days)
    stmt = select(ConflictEvent).where(ConflictEvent.occurred_at >= since)
    if country_code:
        stmt = stmt.where(ConflictEvent.country_code == country_code.upper())
    if not include_estimated:
        stmt = stmt.where(ConflictEvent.is_estimated == False)  # noqa: E712
    stmt = stmt.order_by(ConflictEvent.occurred_at.desc()).limit(limit)
    rows = (await db.execute(stmt)).scalars().all()
    return [_out(e) for e in reversed(rows)]  # 타임라인은 오래된 것부터
