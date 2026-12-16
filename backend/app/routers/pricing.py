"""
요금제 개편(2026-12-14) 공개 API와 관리자 숫자.

GET  /plans                         요금제 표 (가격, 결제 주기, 체험, 자동 갱신, 해지 방법, 한도) — R-5
GET  /places/search?q=              도시 검색 (GeoNames, 인구 순 최대 10개) — R-1
GET  /business/info                 업무용 소개에 쓸 값 (지금 되는 기능과 "월 49달러부터, 3명") — B-1
POST /business/inquiries            업무용 견적 문의 (로그인 없이, 숨은 칸·IP 한도로 봇 막기) — B-1
GET  /admin/business/inquiries      문의 목록 (관리자)
PATCH /admin/business/inquiries/{id} 상태·메모 바꾸기 (관리자)
GET  /admin/business/funnel         업무용 클릭 → /business 방문 → 문의 → 계약(won) (관리자)
GET  /admin/paywall/funnel          결제 단계별 세션 수 (관리자) — P0-2
"""

import asyncio
import hashlib
import re
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_db, get_optional_user, require_admin
from backend.app.core.config import settings
from backend.app.core.entitlements import BUSINESS, catalog, limits_for
from backend.app.core.limiter import _get_real_client_ip, limiter
from backend.app.models.pricing import BusinessInquiry
from backend.app.models.user import User
from backend.app.services import paywall
from backend.app.services.places import ATTRIBUTION, RADIUS_CHOICES_KM, DEFAULT_RADIUS_KM, search_cities

router = APIRouter(tags=["pricing"])
logger = structlog.get_logger()

EMAIL_RE = re.compile(r"^[^@\s<>\"']{1,64}@[^@\s<>\"']{1,190}\.[A-Za-z]{2,24}$")
TEAM_SIZES = ("1-2", "3-10", "11-50", "51+")
INTERESTS = ("place_alerts", "team_alerts", "csv", "api", "sector_analysis", "checkin_broadcast")
INQUIRY_STATUSES = ("new", "replied", "trial", "won", "lost")


def ip_hash(ip: str) -> str:
    """IP 원문 대신 서버 비밀값을 섞은 해시만 남긴다 (개인정보 최소화)."""
    return hashlib.sha256(f"{settings.secret_key}:{ip}".encode()).hexdigest()


# ── 요금제 표 ────────────────────────────────────────────────────────────────

@router.get("/plans")
@limiter.limit("120/minute")
async def get_plans(request: Request, response: Response):
    response.headers["Cache-Control"] = "public, max-age=600"
    return catalog()


# ── 도시 검색 ────────────────────────────────────────────────────────────────

@router.get("/places/search")
@limiter.limit("60/minute")
async def places_search(
    request: Request,
    response: Response,
    q: str = Query("", max_length=80),
    country: Optional[str] = Query(None, min_length=2, max_length=2),
    limit: int = Query(10, ge=1, le=10),
):
    response.headers["Cache-Control"] = "public, max-age=86400"
    cities = await asyncio.to_thread(search_cities, q, limit, country.upper() if country else None)
    return {
        "items": [c.to_dict() for c in cities],
        "radius_choices_km": list(RADIUS_CHOICES_KM),
        "default_radius_km": DEFAULT_RADIUS_KM,
        "attribution": ATTRIBUTION,
    }


# ── 업무용 소개·문의 ──────────────────────────────────────────────────────────

@router.get("/business/info")
@limiter.limit("60/minute")
async def business_info(request: Request, response: Response):
    response.headers["Cache-Control"] = "public, max-age=600"
    plan = next(p for p in catalog()["plans"] if p["id"] == BUSINESS)
    lim = limits_for(BUSINESS)
    return {
        "plan": plan,
        "limits": lim.to_dict(),
        # 지금 되는 기능만 (PRD 2장 업무용 줄). 화면 문구 키는 디자인 세션이 붙인다.
        "features": [
            {"id": "places", "value": lim.places},
            {"id": "team_recipients", "value": lim.team_recipients},
            {"id": "team_webhooks", "value": lim.team_webhooks, "kinds": ["slack", "teams"]},
            {"id": "sectors", "value": lim.sectors},
            {"id": "sector_analysis", "value": True},
            {"id": "export_csv", "days": lim.export_days, "rows": lim.export_rows},
            {"id": "api", "keys": lim.api_keys, "daily_requests": lim.api_daily_requests},
            {"id": "history_days", "value": lim.history_days},
            {"id": "safety_contacts", "value": lim.safety_contacts},
            {"id": "business_license", "value": True},
        ],
        "team_sizes": list(TEAM_SIZES),
        "interests": list(INTERESTS),
        "not_offered": ["sms", "sla", "dedicated_analyst", "investment_advice"],
    }


class InquiryBody(BaseModel):
    name: Optional[str] = Field(None, max_length=120)
    email: str = Field(..., max_length=256)
    company: Optional[str] = Field(None, max_length=160)
    role: Optional[str] = Field(None, max_length=120)
    team_size: Optional[Literal["1-2", "3-10", "11-50", "51+"]] = None
    use_case: str = Field(..., min_length=1, max_length=2000)
    interests: list[str] = Field(default_factory=list, max_length=len(INTERESTS))
    country: Optional[str] = Field(None, max_length=2)
    lang: Optional[str] = Field(None, max_length=8)
    source: Optional[str] = Field(None, max_length=120)
    session_id: Optional[str] = Field(None, max_length=64)
    website: Optional[str] = Field(None, max_length=200)  # 숨은 칸: 사람은 비워 둔다

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        v = v.strip()
        if not EMAIL_RE.match(v):
            raise ValueError("invalid_email")
        return v

    @field_validator("use_case")
    @classmethod
    def _use_case(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("required")
        return v

    @field_validator("interests")
    @classmethod
    def _interests(cls, v: list[str]) -> list[str]:
        return [x for x in dict.fromkeys(v) if x in INTERESTS]


@router.post("/business/inquiries", status_code=201)
@limiter.limit("3/hour;10/day")
async def create_inquiry(
    request: Request, response: Response,
    body: InquiryBody,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    if body.website:
        # 봇: 성공처럼 답하고 저장하지 않는다
        logger.info("business_inquiry_honeypot")
        return {"status": "ok"}
    from backend.app.core.languages import normalize_lang
    inq = BusinessInquiry(
        name=(body.name or "").strip() or None,
        email=body.email,
        company=(body.company or "").strip() or None,
        role=(body.role or "").strip() or None,
        team_size=body.team_size,
        use_case=body.use_case,
        interests=body.interests or None,
        country=(body.country or "").upper() or None,
        lang=normalize_lang(body.lang) or "en",
        source=(body.source or "").strip() or None,
        ip_hash=ip_hash(_get_real_client_ip(request)),
        user_id=current_user.id if current_user else None,
    )
    db.add(inq)
    await db.flush()
    try:
        await paywall.log_paywall(db, "inquiry", user_id=inq.user_id, plan=BUSINESS,
                                  trigger="business_page", source="server", session_id=body.session_id)
    except Exception:
        logger.warning("inquiry_paywall_log_failed")
    # 메일 실패해도 문의 저장은 성공 (PRD B-1)
    from backend.app.services import pricing_mail
    try:
        await asyncio.to_thread(pricing_mail.send_inquiry_notice, inq)
        await asyncio.to_thread(pricing_mail.send_inquiry_autoreply, inq)
    except Exception:
        logger.warning("inquiry_mail_failed", inquiry_id=inq.id)
    return {"status": "ok", "id": inq.id}


# ── 관리자 ──────────────────────────────────────────────────────────────────

def _inq_out(i: BusinessInquiry) -> dict:
    return {
        "id": i.id, "created_at": i.created_at.isoformat() if i.created_at else None,
        "name": i.name, "email": i.email, "company": i.company, "role": i.role, "team_size": i.team_size,
        "use_case": i.use_case, "interests": i.interests or [], "country": i.country, "lang": i.lang,
        "source": i.source, "status": i.status, "admin_note": i.admin_note,
        "user_id": str(i.user_id) if i.user_id else None,
        "updated_at": i.updated_at.isoformat() if i.updated_at else None,
    }


@router.get("/admin/business/inquiries")
async def admin_list_inquiries(
    status: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    q = select(BusinessInquiry).order_by(BusinessInquiry.created_at.desc()).limit(limit)
    if status:
        q = q.where(BusinessInquiry.status == status)
    rows = (await db.execute(q)).scalars().all()
    counts = dict((await db.execute(
        select(BusinessInquiry.status, func.count()).group_by(BusinessInquiry.status)
    )).all())
    return {"items": [_inq_out(i) for i in rows],
            "counts": {s: int(counts.get(s, 0)) for s in INQUIRY_STATUSES}}


class InquiryPatch(BaseModel):
    status: Optional[Literal["new", "replied", "trial", "won", "lost"]] = None
    admin_note: Optional[str] = Field(None, max_length=4000)


@router.patch("/admin/business/inquiries/{inquiry_id}")
async def admin_patch_inquiry(
    inquiry_id: int,
    body: InquiryPatch,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    inq = await db.get(BusinessInquiry, inquiry_id)
    if not inq:
        raise HTTPException(404, detail="not_found")
    if body.status is not None:
        inq.status = body.status
    if body.admin_note is not None:
        inq.admin_note = body.admin_note
    inq.updated_at = datetime.now(timezone.utc)
    await db.flush()
    return _inq_out(inq)


@router.get("/admin/business/funnel")
async def admin_business_funnel(
    days: int = Query(56, ge=1, le=365),
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    data = await paywall.funnel(db, paywall.BUSINESS_FUNNEL, days)
    since = datetime.now(timezone.utc) - timedelta(days=days)
    won = (await db.execute(
        select(func.count()).select_from(BusinessInquiry)
        .where(BusinessInquiry.created_at >= since, BusinessInquiry.status == "won")
    )).scalar() or 0
    inquiries = (await db.execute(
        select(func.count()).select_from(BusinessInquiry).where(BusinessInquiry.created_at >= since)
    )).scalar() or 0
    business_users = (await db.execute(
        select(func.count()).select_from(User).where(User.plan == BUSINESS)
    )).scalar() or 0
    data["inquiries"] = int(inquiries)
    data["won"] = int(won)
    data["business_users"] = int(business_users)
    # PRD 8장: 8주 안에 문의 5건이나 계약 1건이면 팀 좌석 기능을 만든다(임의 기준)
    data["team_seats_trigger_met"] = bool(inquiries >= 5 or won >= 1)
    return data


@router.get("/admin/paywall/funnel")
async def admin_paywall_funnel(
    days: int = Query(30, ge=1, le=365),
    plan: Optional[str] = Query(None),
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await paywall.funnel(db, paywall.PAYWALL_FUNNEL, days, plan=plan)
