"""
되감기 그 순간 공유 링크와 여행 카드 (요금제 개편 PRD R-3, H-1).

GET    /history/at?ts=                그 시각에 살아 있던 이야기 (요금제 기간 7·30·90일, 넘으면 403 PLAN_REQUIRED)
POST   /share/moments                 그 순간 공유 링크 만들기 (Pro 이상, 하루 30개·업무용 100개)
GET    /share/moments/{slug}          공유 링크 열기 (로그인 없이, 요금제 기간 제한 없이 그 순간만)
POST   /me/areas/{id}/share           여행 카드 링크 만들기 (Pro 이상)
DELETE /me/areas/{id}/share           여행 카드 링크 끄기
GET    /share/trips/{slug}            여행 카드 열기 (로그인 없이)

여행 카드에는 집 주소 같은 정확한 위치를 넣지 않는다. 저장한 도시 이름, 나라, 반경, (허락하면) 날짜만.
"""

import secrets
import string
from datetime import date, datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_current_user, get_db, get_optional_user
from backend.app.core.entitlements import (
    limits_for, plan_required_detail, required_plan_for_days,
)
from backend.app.core.limiter import limiter
from backend.app.models.pricing import ShareMoment
from backend.app.models.story_archive import StoryArchive
from backend.app.models.user import User, UserArea
from backend.app.routers.history import story_out
from backend.app.services.cause_relevance import HIDE, assess_cluster
from backend.app.services.places import ATTRIBUTION, bbox, haversine_km

router = APIRouter(tags=["sharing"])

ALIVE_TAIL = timedelta(hours=12)
SLUG_ALPHABET = string.ascii_letters + string.digits
SITE = "https://www.wewantpeace.live"


def new_slug(n: int = 10) -> str:
    return "".join(secrets.choice(SLUG_ALPHABET) for _ in range(n))


def _aware(t: datetime) -> datetime:
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


async def stories_at(db: AsyncSession, ts: datetime, *, verified_only: bool = True, limit: int = 50,
                     country: Optional[str] = None) -> list:
    """ts 에 살아 있던 이야기: first_event_at ≤ ts ≤ last_event_at + 12시간 (story_archive)."""
    q = select(StoryArchive).where(
        StoryArchive.first_event_at <= ts,
        StoryArchive.last_event_at >= ts - ALIVE_TAIL,
        StoryArchive.severity > 0,
    )
    if verified_only:
        q = q.where(StoryArchive.is_verified.is_(True))
    if country:
        q = q.where(StoryArchive.country_code == country.strip().upper()[:4])
    rows = (await db.execute(q.order_by(StoryArchive.severity.desc(), StoryArchive.last_event_at.desc())
                             .limit(limit * 2 + 20))).scalars().all()
    out = []
    for a in rows:
        if assess_cluster(a).status == HIDE:
            continue
        out.append(a)
        if len(out) >= limit:
            break
    return out


def _check_window(user: Optional[User], ts: datetime, now: datetime) -> None:
    if ts > now + timedelta(minutes=5):
        raise HTTPException(422, detail={"code": "FUTURE_TIME"})
    age_days = (now - ts).total_seconds() / 86400
    plan = user.plan if user else "free"
    if age_days > limits_for(plan).history_days:
        need = required_plan_for_days(int(age_days) + 1)
        if age_days > limits_for("business").history_days:
            raise HTTPException(422, detail={"code": "TOO_OLD", "max_days": limits_for("business").history_days})
        raise HTTPException(403, detail=plan_required_detail(need, plan, f"{int(age_days) + 1}일 전 기록은 {need} 요금제가 필요합니다."))


@router.get("/history/at")
@limiter.limit("60/minute")
async def history_at(
    request: Request,
    response: Response,
    ts: datetime = Query(..., description="ISO 시각"),
    country: Optional[str] = Query(None, max_length=4),
    verified_only: bool = Query(True),
    limit: int = Query(50, ge=1, le=200),
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    ts = _aware(ts)
    _check_window(current_user, ts, now)
    response.headers["Cache-Control"] = "private, max-age=300"
    items = await stories_at(db, ts, verified_only=verified_only, limit=limit, country=country)
    return {"ts": ts.isoformat(), "items": [story_out(a).model_dump() for a in items]}


# ── 그 순간 공유 링크 ────────────────────────────────────────────────────────

class MomentBody(BaseModel):
    ts: datetime
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lon: Optional[float] = Field(None, ge=-180, le=180)
    zoom: Optional[float] = Field(None, ge=0, le=22)
    story_id: Optional[str] = Field(None, max_length=64)
    note: Optional[str] = Field(None, max_length=200)


def _moment_url(slug: str) -> str:
    return f"{SITE}/m/{slug}"


@router.post("/share/moments", status_code=201)
@limiter.limit("60/hour")
async def create_moment(
    request: Request, response: Response,
    body: MomentBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    lim = limits_for(current_user.plan)
    if not lim.share_moments:
        raise HTTPException(403, detail=plan_required_detail("pro", current_user.plan))
    now = datetime.now(timezone.utc)
    ts = _aware(body.ts)
    _check_window(current_user, ts, now)
    made_today = (await db.execute(
        select(func.count()).select_from(ShareMoment)
        .where(ShareMoment.user_id == current_user.id, ShareMoment.created_at >= now - timedelta(days=1))
    )).scalar() or 0
    if made_today >= lim.share_moments_per_day:
        raise HTTPException(429, detail={"code": "SHARE_DAILY_LIMIT", "limit": lim.share_moments_per_day})
    for _ in range(5):
        slug = new_slug()
        if not await db.get(ShareMoment, slug):
            break
    m = ShareMoment(slug=slug, user_id=current_user.id, at=ts, lat=body.lat, lon=body.lon, zoom=body.zoom,
                    story_id=body.story_id, note=(body.note or "").strip() or None)
    db.add(m)
    await db.flush()
    return {"slug": slug, "url": _moment_url(slug), "globe_url": f"{SITE}/v2?moment={slug}"}


@router.get("/share/moments/{slug}")
@limiter.limit("120/minute")
async def get_moment(request: Request, response: Response, slug: str, db: AsyncSession = Depends(get_db)):
    if len(slug) > 12:
        raise HTTPException(404, detail="not_found")
    m = await db.get(ShareMoment, slug)
    if not m:
        raise HTTPException(404, detail="not_found")
    m.view_count = (m.view_count or 0) + 1
    await db.flush()
    at = _aware(m.at)
    items = await stories_at(db, at, verified_only=True, limit=30)
    response.headers["Cache-Control"] = "no-store"
    return {
        "slug": m.slug, "at": at.isoformat(), "lat": m.lat, "lon": m.lon, "zoom": m.zoom,
        "story_id": m.story_id, "note": m.note, "view_count": m.view_count,
        "url": _moment_url(m.slug), "globe_url": f"{SITE}/v2?moment={m.slug}",
        "items": [story_out(a).model_dump() for a in items],
    }


# ── 여행 카드 ────────────────────────────────────────────────────────────────

class TripShareBody(BaseModel):
    show_dates: bool = False


async def _my_area(db: AsyncSession, user: User, area_id: int) -> UserArea:
    a = await db.get(UserArea, area_id)
    if not a or a.user_id != user.id:
        raise HTTPException(404, detail="not_found")
    return a


@router.post("/me/areas/{area_id}/share")
async def share_trip(
    area_id: int,
    body: TripShareBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not limits_for(current_user.plan).trip_cards:
        raise HTTPException(403, detail=plan_required_detail("pro", current_user.plan))
    a = await _my_area(db, current_user, area_id)
    if not a.share_slug:
        for _ in range(5):
            slug = new_slug()
            taken = (await db.execute(select(UserArea.id).where(UserArea.share_slug == slug))).first()
            if not taken:
                break
        a.share_slug = slug
    a.share_show_dates = bool(body.show_dates)
    await db.flush()
    return {"slug": a.share_slug, "url": f"{SITE}/trip/{a.share_slug}", "show_dates": a.share_show_dates}


@router.delete("/me/areas/{area_id}/share", status_code=204)
async def unshare_trip(
    area_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    a = await _my_area(db, current_user, area_id)
    a.share_slug = None
    a.share_show_dates = False
    await db.flush()


async def _advisory(db: AsyncSession, country: Optional[str]) -> Optional[dict]:
    if not country:
        return None
    try:
        from backend.app.models.economic_data import TravelAdvisory
        rows = (await db.execute(
            select(TravelAdvisory.level, TravelAdvisory.source, TravelAdvisory.updated_at)
            .where(TravelAdvisory.country_code == country.upper()[:2])
        )).all()
    except Exception:
        return None
    if not rows:
        return None
    by_source = {src: {"level": lvl, "updated_at": _aware(up).isoformat() if up else None} for lvl, src, up in rows}
    return {"max_level": max(r[0] for r in rows), "by_source": by_source}


@router.get("/share/trips/{slug}")
@limiter.limit("120/minute")
async def get_trip(request: Request, response: Response, slug: str, db: AsyncSession = Depends(get_db)):
    if len(slug) > 12:
        raise HTTPException(404, detail="not_found")
    a = (await db.execute(select(UserArea).where(UserArea.share_slug == slug))).scalar_one_or_none()
    if not a:
        raise HTTPException(404, detail="not_found")
    now = datetime.now(timezone.utc)
    since = now - timedelta(days=7)
    q = select(StoryArchive).where(StoryArchive.last_event_at >= since, StoryArchive.is_verified.is_(True),
                                   StoryArchive.severity > 0)
    stories = []
    if a.area_type == "radius" and a.lat is not None and a.lon is not None:
        radius = float(a.radius_km or 50)
        la0, la1, lo0, lo1 = bbox(a.lat, a.lon, radius)
        rows = (await db.execute(q.where(StoryArchive.lat.between(la0, la1), StoryArchive.lon.between(lo0, lo1))
                                 .order_by(StoryArchive.last_event_at.desc()).limit(300))).scalars().all()
        stories = [s for s in rows if s.lat is not None and haversine_km(a.lat, a.lon, s.lat, s.lon) <= radius]
    elif a.country_code:
        rows = (await db.execute(q.where(StoryArchive.country_code == a.country_code)
                                 .order_by(StoryArchive.last_event_at.desc()).limit(300))).scalars().all()
        stories = list(rows)
    stories = [s for s in stories if assess_cluster(s).status != HIDE]
    top = sorted(stories, key=lambda s: (s.severity or 0, _aware(s.last_event_at)), reverse=True)[:3]
    response.headers["Cache-Control"] = "public, max-age=300"
    out = {
        "slug": a.share_slug,
        "label": a.label,
        "country_code": a.country_code,
        "area_type": a.area_type,
        "radius_km": a.radius_km if a.area_type == "radius" else None,
        "starts_on": a.starts_on.isoformat() if (a.share_show_dates and a.starts_on) else None,
        "ends_on": a.ends_on.isoformat() if (a.share_show_dates and a.ends_on) else None,
        "verified_stories_7d": len(stories),
        "top": [story_out(s).model_dump() for s in top],
        "advisory": await _advisory(db, a.country_code),
        "attribution": ATTRIBUTION if a.area_type == "radius" else None,
        "generated_at": now.isoformat(),
    }
    return out
