"""
GET /history/stories — 지난 이야기 다시 보기 (화면의 Time machine, 12/13 전수 검토 S4)

화면과 요금제 카드가 약속하는 것: "7 days back is free; 30 days is Pro and 90 days is Pro+."
예전에는 지난 소식을 날짜로 불러오는 API 가 없었고(/issues 는 48시간 안 살아 있는 묶음만 준다),
묶음은 7일 뒤 지워졌다. 이제 지난 이야기 보관함(story_archive, DB 0077)에서 꺼내 준다.

- days: 7(무료) / 30(Pro) / 90(Pro+). 요금제가 모자라면 403 PLAN_REQUIRED (tension 이력과 같은 모양).
- 지난 24시간은 넣지 않는다(오늘 화면이 이미 보여 줌). include_today=true 면 넣는다.
- 기본은 '확인됨' 이야기만. 화면의 브리프와 같은 기준(독립 매체 3곳 이상).
- 좌표는 오늘 화면과 같은 규칙으로 흐린다(services/geo_safety). 점수(0~100)는 내보내지 않고 단계(1~4)만.
- 최신 순, before(마지막 기사 시각) 로 다음 쪽을 받는다.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import _PLAN_ORDER, get_db, get_optional_user
from backend.app.core.limiter import limiter
from backend.app.models.story_archive import StoryArchive
from backend.app.models.user import User
from backend.app.services.cause_relevance import HIDE, assess_cluster
from backend.app.services.geo_safety import blur_point
from backend.app.services.severity_level import level_of
from backend.app.services.source_terms import display_terms

router = APIRouter(prefix="/history", tags=["history"])

# 요금제별 볼 수 있는 날 수 (routers/tension.py _HISTORY_PLAN_DAYS 와 같은 약속)
PLAN_DAYS = {7: "free", 30: "pro", 90: "business"}  # core/entitlements.py history_days 와 같음 (2026-12-14 개편)


class OutletOut(BaseModel):
    name: str
    url: Optional[str] = None
    terms: Optional[dict] = None   # 출처 약관 표시 조건 (services/source_terms.display_terms)


class HistoryStory(BaseModel):
    id: str
    title: str
    title_ko: Optional[str] = None
    topic: str
    country_code: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    location_precision_km: Optional[float] = None
    level: int                     # 1 Watch · 2 Serious · 3 Severe · 4 Critical
    is_verified: bool
    independent_sources: int
    outlets: list[OutletOut] = []
    first_event_at: str
    last_event_at: str


class HistoryOut(BaseModel):
    days: int
    since: str
    until: str
    items: list[HistoryStory]
    next_before: Optional[str] = None   # 다음 쪽: 이 값을 before 로 다시 부른다


def _aware(t: datetime) -> datetime:
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _plan_level(user: Optional[User]) -> int:
    return _PLAN_ORDER.get((user.plan or "free").lower(), 0) if user else 0


def story_out(a: StoryArchive) -> HistoryStory:
    last = _aware(a.last_event_at)
    point = blur_point(a.lat, a.lon, a.topic, last)
    return HistoryStory(
        id=str(a.id),
        title=a.title,
        title_ko=a.title_ko,
        topic=a.topic,
        country_code=a.country_code,
        lat=point.lat,
        lon=point.lon,
        location_precision_km=point.precision_km,
        level=level_of(a),
        is_verified=bool(a.is_verified),
        independent_sources=a.independent_sources or 0,
        outlets=[OutletOut(name=o["name"], url=o.get("url"), terms=display_terms(o.get("url")))
                 for o in (a.outlets or []) if isinstance(o, dict) and o.get("name")],
        first_event_at=_aware(a.first_event_at).isoformat(),
        last_event_at=last.isoformat(),
    )


@router.get("/stories", response_model=HistoryOut)
@limiter.limit("60/minute")
async def history_stories(
    request: Request,
    response: Response,
    days: int = Query(7, description="7 / 30 / 90"),
    country: Optional[str] = Query(None, description="나라 코드 (예: UA)"),
    verified_only: bool = Query(True),
    include_today: bool = Query(False),
    before: Optional[datetime] = Query(None, description="이 시각보다 이전 (다음 쪽)"),
    limit: int = Query(50, ge=1, le=200),
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    if days not in PLAN_DAYS:
        raise HTTPException(status_code=422, detail="days 는 7, 30, 90 중 하나")
    need = PLAN_DAYS[days]
    if _plan_level(current_user) < _PLAN_ORDER[need]:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "PLAN_REQUIRED",
                "required": need,
                "current": current_user.plan if current_user else "free",
                "message": f"{days}일 기록은 {need} 이상 플랜에서 볼 수 있습니다.",
            },
        )
    response.headers["Cache-Control"] = "private, max-age=300"
    now = datetime.now(timezone.utc)
    since = now - timedelta(days=days)
    until = now if include_today else now - timedelta(hours=24)
    if before is not None:
        until = min(until, _aware(before))

    q = select(StoryArchive).where(
        StoryArchive.last_event_at > since,
        StoryArchive.last_event_at < until,
        StoryArchive.severity > 0,
    )
    if verified_only:
        q = q.where(StoryArchive.is_verified.is_(True))
    if country:
        q = q.where(StoryArchive.country_code == country.strip().upper()[:4])
    # 사건이 아닌 기사(hide)를 걸러 낸 뒤 limit 개를 채우려고 넉넉히 읽는다
    rows = (await db.execute(q.order_by(StoryArchive.last_event_at.desc()).limit(limit * 2 + 20))).scalars().all()
    kept: list[StoryArchive] = []
    for a in rows:
        if assess_cluster(a).status == HIDE:
            continue
        kept.append(a)
        if len(kept) >= limit:
            break
    items = [story_out(a) for a in kept]
    more = len(rows) > len(kept) or len(rows) == limit * 2 + 20
    return HistoryOut(
        days=days,
        since=since.isoformat(),
        until=until.isoformat(),
        items=items,
        next_before=items[-1].last_event_at if items and more else None,
    )
