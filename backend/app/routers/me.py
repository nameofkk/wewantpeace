"""
/me/* 사용자 API.

GET/POST/DELETE /me/areas          관심지역 CRUD (Free: 국가 2개 제한)
GET/PATCH       /me/preferences    알림 설정
POST            /me/push-tokens    FCM 토큰 등록
DELETE          /me/push-tokens    FCM 토큰 삭제
"""

import uuid
from datetime import date, datetime, timezone, time as dt_time
from typing import Literal, Optional

import structlog
from fastapi import APIRouter, Depends, HTTPException, Body, Request, Response
from pydantic import BaseModel
from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_current_user, get_optional_user, get_db, _PLAN_ORDER
from backend.app.core.limiter import limiter
from backend.app.models.user import User, UserArea, UserPushToken, UserPreference
from backend.app.models.notification import Notification
from backend.app.models.paywall_event import PaywallEvent
from backend.app.models.app_event import AppEvent
from backend.app.models.terms import UserConsent

router = APIRouter(prefix="/me", tags=["me"])

# 장소 개수 한도는 core/entitlements.py (2026-12-14 개편: 무료 2, Pro 10, 업무용 50). 옛 이름은 테스트·화면 호환용
from backend.app.core.entitlements import limits_for as _limits_for, limit_detail as _limit_detail, plan_required_detail as _plan_required_detail  # noqa: E402
FREE_AREA_LIMIT = _limits_for("free").places
PRO_AREA_LIMIT = _limits_for("pro").places


# ── Pydantic 스키마 ───────────────────────────────────────────────────────────

class AreaCreate(BaseModel):
    # country = 나라 전체, radius = 도시 + 반경 (요금제 개편 PRD R-1). 옛 값(region 등)도 그대로 받는다
    area_type: str = "country"
    country_code: Optional[str] = None
    label: Optional[str] = None
    notify_verified: bool = True
    # 신속 알림(독립 매체 3곳 확인 전)은 틀릴 수 있어 직접 켠 사람에게만 (피벗 /v2 콘솔: 덮개를 올려야 켜짐)
    notify_fast: bool = False
    # 도시 + 반경: geonameid 를 주면 서버가 도시 자료에서 이름·나라·좌표를 채운다(화면이 보낸 좌표보다 우선)
    geonameid: Optional[int] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    radius_km: Optional[int] = None
    # 여행 날짜 (Pro 이상, 선택)
    starts_on: Optional[date] = None
    ends_on: Optional[date] = None


class AreaPatch(BaseModel):
    """관심 지역 수정: 보낸 값만 바꾼다 (예전에는 AreaCreate 를 써서 빠진 값이 기본값으로 덮였다)."""
    notify_verified: Optional[bool] = None
    notify_fast: Optional[bool] = None
    label: Optional[str] = None
    radius_km: Optional[int] = None
    # 날짜를 지우려면 clear_dates=true
    starts_on: Optional[date] = None
    ends_on: Optional[date] = None
    clear_dates: bool = False


class AreaOut(BaseModel):
    id: int
    area_type: str
    country_code: Optional[str]
    label: Optional[str]
    notify_verified: bool
    notify_fast: bool
    is_active: bool
    created_at: str
    lat: Optional[float] = None
    lon: Optional[float] = None
    radius_km: Optional[int] = None
    geonameid: Optional[int] = None
    starts_on: Optional[str] = None
    ends_on: Optional[str] = None
    source: str = "manual"
    feed_id: Optional[int] = None
    share_slug: Optional[str] = None
    share_show_dates: bool = False


class PreferencesOut(BaseModel):
    language: str
    min_severity: int
    min_kscore: float
    topics: list[str]
    quiet_hours_start: Optional[str]
    quiet_hours_end: Optional[str]
    timezone: str
    home_country: str = ""
    notify_engagement: bool = True
    language_source: Optional[str] = None
    # 알림 빈도: instant | daily | weekly (무료는 instant 만, 요금제 개편 PRD R-2). 실제로 쓰는 값
    alert_frequency: str = "instant"
    alert_frequency_saved: str = "instant"


class PreferencesPatch(BaseModel):
    language: Optional[str] = None
    min_severity: Optional[int] = None
    min_kscore: Optional[float] = None
    topics: Optional[list[str]] = None
    quiet_hours_start: Optional[str] = None
    quiet_hours_end: Optional[str] = None
    timezone: Optional[str] = None
    home_country: Optional[str] = None
    notify_engagement: Optional[bool] = None
    # "chosen" = 설정에서 직접 고른 언어, "device" = 기기·브라우저 언어 자동 저장 (chosen 을 덮지 않음)
    language_source: Optional[Literal["chosen", "device"]] = None
    alert_frequency: Optional[Literal["instant", "daily", "weekly"]] = None


class PushTokenCreate(BaseModel):
    fcm_token: str
    platform: str = "web"


class ProfilePatchBody(BaseModel):
    nickname: Optional[str] = None
    display_name: Optional[str] = None
    bio: Optional[str] = None
    profile_image_url: Optional[str] = None
    marketing_agreed_at: Optional[str] = None  # ISO datetime, "now", or "" to revoke


class UserOut(BaseModel):
    id: str
    firebase_uid: str
    plan: str
    role: str
    email: Optional[str]
    nickname: Optional[str] = None
    display_name: Optional[str] = None
    bio: Optional[str] = None
    profile_image_url: Optional[str] = None
    marketing_agreed_at: Optional[str] = None
    agreed_terms_at: Optional[str] = None


class EventBody(BaseModel):
    name: str
    props: dict = {}
    session_id: Optional[str] = None
    platform: str = "web"


class PaywallEventBody(BaseModel):
    trigger: str
    # 단계 이름은 services/paywall.py ACTIONS (shown, click, login_required, resume, checkout_close,
    # business_click, business_view 등). 옛 이름 dismissed·clicked_upgrade 도 받는다
    action: str
    source: Optional[str] = None
    plan: Optional[str] = None
    session_id: Optional[str] = None
    meta: Optional[dict] = None


# ── 헬퍼 ─────────────────────────────────────────────────────────────────────

def _area_to_out(a: UserArea) -> AreaOut:
    return AreaOut(
        id=a.id,
        area_type=a.area_type,
        country_code=a.country_code,
        label=a.label,
        notify_verified=a.notify_verified,
        notify_fast=a.notify_fast,
        is_active=a.is_active,
        created_at=a.created_at.isoformat(),
        lat=a.lat,
        lon=a.lon,
        radius_km=a.radius_km,
        geonameid=a.geonameid,
        starts_on=a.starts_on.isoformat() if a.starts_on else None,
        ends_on=a.ends_on.isoformat() if a.ends_on else None,
        source=a.source or "manual",
        feed_id=a.feed_id,
        share_slug=a.share_slug,
        share_show_dates=bool(a.share_show_dates),
    )


def _check_dates(user: User, starts_on: Optional[date], ends_on: Optional[date]) -> None:
    """여행 날짜는 Pro 이상. 끝 날짜가 시작보다 앞이면 422, 1년 넘는 여행도 422."""
    if starts_on is None and ends_on is None:
        return
    if not _limits_for(user.plan).travel_dates:
        raise HTTPException(403, detail=_plan_required_detail("pro", user.plan, "여행 날짜는 Pro 이상 요금제에서 쓸 수 있습니다."))
    if starts_on and ends_on and ends_on < starts_on:
        raise HTTPException(422, detail={"code": "BAD_DATES"})
    if starts_on and ends_on and (ends_on - starts_on).days > 366:
        raise HTTPException(422, detail={"code": "TRIP_TOO_LONG"})


def _check_radius(radius_km: Optional[int]) -> int:
    from backend.app.services.places import DEFAULT_RADIUS_KM, RADIUS_CHOICES_KM
    if radius_km is None:
        return DEFAULT_RADIUS_KM
    if radius_km not in RADIUS_CHOICES_KM:
        raise HTTPException(422, detail={"code": "BAD_RADIUS", "choices": list(RADIUS_CHOICES_KM)})
    return radius_km


def _parse_time(value: str, field: str) -> dt_time:
    """'HH:MM' 문자열을 datetime.time 으로 파싱. 실패 시 HTTPException(422)."""
    try:
        parts = value.split(":")
        if len(parts) != 2:
            raise ValueError
        h, m = int(parts[0]), int(parts[1])
        return dt_time(h, m)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=422,
            detail=f"{field} 형식이 올바르지 않습니다. HH:MM 형식이어야 합니다.",
        )


def _pref_to_out(p: UserPreference) -> PreferencesOut:
    return PreferencesOut(
        language=p.language,
        min_severity=p.min_severity,
        min_kscore=p.min_kscore,
        topics=p.topics or [],
        quiet_hours_start=p.quiet_hours_start.isoformat() if p.quiet_hours_start else None,
        quiet_hours_end=p.quiet_hours_end.isoformat() if p.quiet_hours_end else None,
        timezone=p.timezone,
        home_country=getattr(p, "home_country", ""),
        notify_engagement=getattr(p, "notify_engagement", True),
        language_source=getattr(p, "language_source", None),
        alert_frequency=getattr(p, "alert_frequency", None) or "instant",
        alert_frequency_saved=getattr(p, "alert_frequency", None) or "instant",
    )


def _pref_to_out_for(p: UserPreference, user: User) -> PreferencesOut:
    """저장한 알림 빈도와 실제로 쓰는 빈도(요금제가 허락하는 것만)를 같이 내려 준다."""
    out = _pref_to_out(p)
    saved = getattr(p, "alert_frequency", None) or "instant"
    out.alert_frequency = saved if saved in _limits_for(user.plan).alert_frequencies else "instant"
    out.alert_frequency_saved = saved
    return out


# ── /me (내 정보) ─────────────────────────────────────────────────────────────

def _me_to_out(u: User) -> UserOut:
    return UserOut(
        id=str(u.id),
        firebase_uid=u.firebase_uid,
        plan=u.plan,
        role=u.role or "user",
        email=u.email,
        nickname=u.nickname,
        display_name=u.display_name,
        bio=u.bio,
        profile_image_url=u.profile_image_url,
        marketing_agreed_at=u.marketing_agreed_at.isoformat() if u.marketing_agreed_at else None,
        agreed_terms_at=u.agreed_terms_at.isoformat() if u.agreed_terms_at else None,
    )


@router.get("", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    return _me_to_out(current_user)


@router.patch("", response_model=UserOut)
async def patch_me(
    body: ProfilePatchBody,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """프로필 수정 (마케팅 동의 등)."""
    if body.nickname is not None:
        nick = body.nickname.strip()
        if nick != current_user.nickname:
            existing = await db.execute(select(User).where(User.nickname == nick))
            if existing.scalar_one_or_none():
                raise HTTPException(409, detail="이미 사용 중인 닉네임입니다.")
        current_user.nickname = nick
    if body.display_name is not None:
        current_user.display_name = body.display_name
    if body.bio is not None:
        if len(body.bio) > 200:
            raise HTTPException(422, detail="자기소개는 200자 이내로 입력해주세요.")
        current_user.bio = body.bio
    if body.profile_image_url is not None:
        current_user.profile_image_url = body.profile_image_url
    if body.marketing_agreed_at is not None:
        turning_on = body.marketing_agreed_at != ""
        if body.marketing_agreed_at == "":
            current_user.marketing_agreed_at = None
        else:
            if body.marketing_agreed_at.lower() == "now":
                current_user.marketing_agreed_at = datetime.now(timezone.utc)
            else:
                try:
                    current_user.marketing_agreed_at = datetime.fromisoformat(
                        body.marketing_agreed_at.replace("Z", "+00:00")
                    )
                except (ValueError, AttributeError):
                    raise HTTPException(422, detail="marketing_agreed_at: 올바른 ISO datetime 형식이 아닙니다.")
        # UserConsent 기록 (마케팅 동의/해제 이력)
        db.add(UserConsent(
            user_id=current_user.id,
            term_type="marketing" if turning_on else "marketing_revoke",
            term_version="1.0",
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent", "")[:500] if request else None,
        ))
    await db.flush()
    return _me_to_out(current_user)


# ── /me/areas ─────────────────────────────────────────────────────────────────

@router.get("/areas", response_model=list[AreaOut])
async def list_areas(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserArea).where(UserArea.user_id == current_user.id)
        .order_by(UserArea.created_at.asc())
    )
    return [_area_to_out(a) for a in result.scalars().all()]


@router.post("/areas", response_model=AreaOut, status_code=201)
async def create_area(
    body: AreaCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # 요금제별 관심 장소 개수 제한 (비활성 장소 제외). 한도는 core/entitlements.py
    count_result = await db.execute(
        select(func.count()).select_from(UserArea)
        .where(UserArea.user_id == current_user.id, UserArea.is_active == True)
    )
    count = count_result.scalar() or 0
    limit = _limits_for(current_user.plan).places
    if count >= limit:
        detail = _limit_detail("places", limit, current_user.plan)
        # 옛 화면이 보는 code 이름도 같이 (FREE_AREA_LIMIT / PRO_AREA_LIMIT)
        detail["legacy_code"] = "FREE_AREA_LIMIT" if (current_user.plan or "free").lower() == "free" else "PRO_AREA_LIMIT"
        raise HTTPException(status_code=403, detail=detail)

    _check_dates(current_user, body.starts_on, body.ends_on)

    if body.area_type == "radius":
        from backend.app.services.places import city_by_id
        city = city_by_id(body.geonameid) if body.geonameid else None
        if city is None and (body.lat is None or body.lon is None):
            raise HTTPException(422, detail={"code": "RADIUS_NEEDS_PLACE"})
        if body.lat is not None and not (-90 <= body.lat <= 90) or body.lon is not None and not (-180 <= body.lon <= 180):
            raise HTTPException(422, detail={"code": "BAD_COORDS"})
        radius = _check_radius(body.radius_km)
        area = UserArea(
            user_id=current_user.id,
            area_type="radius",
            country_code=(city.country if city else (body.country_code or "").upper()[:4] or None),
            label=(body.label or (city.name if city else None)),
            lat=city.lat if city else body.lat,
            lon=city.lon if city else body.lon,
            radius_km=radius,
            geonameid=city.geonameid if city else body.geonameid,
            starts_on=body.starts_on,
            ends_on=body.ends_on,
            notify_verified=body.notify_verified,
            notify_fast=body.notify_fast,
        )
    else:
        # 중복 방지: 같은 나라 장소가 이미 있으면 기존 레코드 반환 (도시+반경 장소는 같은 나라여도 따로)
        cc = body.country_code.upper() if body.country_code else None
        if cc:
            existing = await db.execute(
                select(UserArea).where(
                    UserArea.user_id == current_user.id,
                    UserArea.country_code == cc,
                    UserArea.area_type != "radius",
                )
            )
            found = existing.scalars().first()
            if found:
                return _area_to_out(found)
        area = UserArea(
            user_id=current_user.id,
            area_type=body.area_type,
            country_code=cc,
            label=body.label,
            starts_on=body.starts_on,
            ends_on=body.ends_on,
            notify_verified=body.notify_verified,
            notify_fast=body.notify_fast,
        )
    db.add(area)
    await db.flush()

    # 플랜에 맞게 is_active 동기화 (플랜 변경 후 미동기화 상태 복구 포함)
    from backend.app.services.area_activation import sync_area_activation
    await sync_area_activation(current_user.id, current_user.plan, db)

    # flush 후 area 다시 읽기 (is_active가 sync에 의해 변경되었을 수 있음)
    await db.refresh(area)
    return _area_to_out(area)


@router.patch("/areas/{area_id}", response_model=AreaOut)
async def update_area(
    area_id: int,
    body: AreaPatch,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserArea).where(
            UserArea.id == area_id,
            UserArea.user_id == current_user.id,
        )
    )
    area = result.scalar_one_or_none()
    if not area:
        raise HTTPException(status_code=404, detail="관심 지역을 찾을 수 없습니다.")

    if not area.is_active:
        raise HTTPException(
            status_code=403,
            detail="이 관심 지역은 비활성화되었습니다. 업그레이드하면 사용할 수 있습니다.",
        )

    if body.notify_verified is not None:
        area.notify_verified = body.notify_verified
    if body.notify_fast is not None:
        area.notify_fast = body.notify_fast
    if body.label is not None:
        area.label = body.label
    if body.radius_km is not None:
        if area.area_type != "radius":
            raise HTTPException(422, detail={"code": "NOT_RADIUS_AREA"})
        area.radius_km = _check_radius(body.radius_km)
    if body.clear_dates:
        area.starts_on = None
        area.ends_on = None
    elif body.starts_on is not None or body.ends_on is not None:
        new_start = body.starts_on if body.starts_on is not None else area.starts_on
        new_end = body.ends_on if body.ends_on is not None else area.ends_on
        _check_dates(current_user, new_start, new_end)
        area.starts_on, area.ends_on = new_start, new_end

    await db.flush()
    return _area_to_out(area)


@router.delete("/areas/{area_id}", status_code=204)
async def delete_area(
    area_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserArea).where(
            UserArea.id == area_id,
            UserArea.user_id == current_user.id,
        )
    )
    area = result.scalar_one_or_none()
    if not area:
        raise HTTPException(status_code=404, detail="관심 지역을 찾을 수 없습니다.")

    await db.delete(area)
    await db.flush()


# ── /me/preferences ───────────────────────────────────────────────────────────

@router.get("/preferences", response_model=PreferencesOut)
async def get_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserPreference).where(UserPreference.user_id == current_user.id)
    )
    pref = result.scalar_one_or_none()
    if not pref:
        pref = UserPreference(user_id=current_user.id)
        db.add(pref)
        await db.flush()
    return _pref_to_out_for(pref, current_user)


@router.patch("/preferences", response_model=PreferencesOut)
async def update_preferences(
    body: PreferencesPatch,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserPreference).where(UserPreference.user_id == current_user.id)
    )
    pref = result.scalar_one_or_none()
    if not pref:
        pref = UserPreference(user_id=current_user.id)
        db.add(pref)
        await db.flush()

    # 언어 출처: 기기 언어 자동 저장("device")은 사용자가 직접 고른 언어("chosen")를 덮지 않는다.
    # 아래 language 처리(검증 실패 시 422 → 롤백)와 같이 묶여 저장된다.
    if body.language_source is not None:
        if body.language_source == "device" and getattr(pref, "language_source", None) == "chosen":
            body.language = None
        elif body.language is not None:
            pref.language_source = body.language_source

    # v7: notify_fast는 모든 플랜에서 가능 (제한 제거)
    # notify_verified_global은 Pro 이상만 가능
    if getattr(body, "notify_verified_global", None) is True:
        if _PLAN_ORDER.get(current_user.plan.lower(), 0) < _PLAN_ORDER.get("pro", 1):
            raise HTTPException(
                status_code=403,
                detail="신뢰 알림 기능은 Pro 이상 플랜에서 사용할 수 있습니다.",
            )

    if body.language is not None:
        # 아무 값이나 저장되던 것을 막는다 — 서버가 아는 언어만 받는다 (backend/app/core/languages.py)
        from backend.app.core.languages import normalize_lang
        lang = normalize_lang(body.language)
        if lang is None:
            raise HTTPException(status_code=422, detail="지원하지 않는 언어입니다.")
        pref.language = lang
    if body.min_severity is not None:
        pref.min_severity = body.min_severity
    if body.min_kscore is not None:
        # Free 플랜은 4.0 고정, Pro는 3.0~10.0, Pro+는 1.5~10.0 (0-10 스케일)
        from backend.app.core.entitlements import limits_for
        min_allowed = limits_for(current_user.plan).min_kscore
        pref.min_kscore = max(min_allowed, min(body.min_kscore, 10.0))
    if body.topics is not None:
        # 주제 숨기기는 모든 플랜 (피벗 PRD "특정 주제 한 번에 숨기기", /v2 콘솔 Hide topics 는 Free 포함).
        # 지역·주제·출처 수를 함께 거는 "내 알림 규칙"이 Pro 기능이다.
        pref.topics = body.topics
    if body.timezone is not None:
        from zoneinfo import available_timezones
        if body.timezone and body.timezone not in available_timezones():
            raise HTTPException(400, detail=f"유효하지 않은 타임존입니다: {body.timezone}")
        pref.timezone = body.timezone
    # quiet_hours: "" = 해제, "HH:MM" = 설정 (Pro 이상만 허용)
    if body.quiet_hours_start is not None:
        if body.quiet_hours_start == "":
            pref.quiet_hours_start = None
        elif _PLAN_ORDER.get(current_user.plan.lower(), 0) < _PLAN_ORDER.get("pro", 1):
            raise HTTPException(
                status_code=403,
                detail="방해금지 시간 기능은 Pro 이상 플랜에서 사용할 수 있습니다.",
            )
        else:
            pref.quiet_hours_start = _parse_time(body.quiet_hours_start, "quiet_hours_start")
    if body.quiet_hours_end is not None:
        if body.quiet_hours_end == "":
            pref.quiet_hours_end = None
        elif _PLAN_ORDER.get(current_user.plan.lower(), 0) < _PLAN_ORDER.get("pro", 1):
            raise HTTPException(
                status_code=403,
                detail="방해금지 시간 기능은 Pro 이상 플랜에서 사용할 수 있습니다.",
            )
        else:
            pref.quiet_hours_end = _parse_time(body.quiet_hours_end, "quiet_hours_end")

    if body.notify_engagement is not None:
        pref.notify_engagement = body.notify_engagement

    if body.alert_frequency is not None:
        if body.alert_frequency not in _limits_for(current_user.plan).alert_frequencies:
            raise HTTPException(
                status_code=403,
                detail=_plan_required_detail("pro", current_user.plan, "하루·주간 요약 알림은 Pro 이상 요금제에서 쓸 수 있습니다."),
            )
        pref.alert_frequency = body.alert_frequency

    if body.home_country is not None:
        new_hc = body.home_country.strip()
        if new_hc == "":
            # BASIC 모드: 빈 문자열 허용 (raw KScore, 모든 플랜)
            pref.home_country = ""
            current_user.home_country = ""
        else:
            if len(new_hc) != 2 or not new_hc.isalpha():
                raise HTTPException(400, detail="유효하지 않은 국가 코드입니다.")
            new_hc = new_hc.upper()
            # Free 플랜은 BASIC 모드(빈 문자열)만 허용, 기준국가 변경 불가
            if current_user.plan.lower() == "free":
                raise HTTPException(
                    status_code=403,
                    detail="기준 국가 변경은 Pro 이상 플랜에서 사용할 수 있습니다.",
                )
            pref.home_country = new_hc
            current_user.home_country = new_hc

    await db.flush()
    return _pref_to_out_for(pref, current_user)


# ── /me/push-tokens ───────────────────────────────────────────────────────────

@router.post("/push-tokens", status_code=201)
async def register_push_token(
    body: PushTokenCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # 이미 존재하면 last_used 갱신
    result = await db.execute(
        select(UserPushToken).where(
            UserPushToken.user_id == current_user.id,
            UserPushToken.fcm_token == body.fcm_token,
        )
    )
    token = result.scalar_one_or_none()

    if token:
        from datetime import datetime, timezone
        token.last_used = datetime.now(timezone.utc)
        token.last_seen_at = datetime.now(timezone.utc)
        token.status = "active"
    else:
        from datetime import datetime, timezone
        token = UserPushToken(
            user_id=current_user.id,
            fcm_token=body.fcm_token,
            platform=body.platform,
            status="active",
            last_seen_at=datetime.now(timezone.utc),
        )
        db.add(token)

    await db.flush()
    return {"status": "ok", "platform": body.platform}


@router.delete("/push-tokens")
async def delete_push_token(
    fcm_token: str = Body(..., embed=True),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy import update as sa_update
    await db.execute(
        sa_update(UserPushToken)
        .where(
            UserPushToken.user_id == current_user.id,
            UserPushToken.fcm_token == fcm_token,
        )
        .values(status="revoked")
    )
    await db.flush()
    return {"status": "ok"}


# ── /me/notifications ────────────────────────────────────────────────────────

class NotificationOut(BaseModel):
    id: int
    type: str
    cluster_id: Optional[str]
    title: str
    body: str
    is_read: bool
    feedback: Optional[str] = None
    created_at: str
    # 제목이 저장된 기계 번역(content_translations)일 때 true. 화면이 "기계 번역" 표시를 붙일 수 있게 (EU AI법 50조)
    machine_translated: bool = False


def _notif_to_out(n: Notification, title: Optional[str] = None, body: Optional[str] = None, mt: bool = False) -> NotificationOut:
    return NotificationOut(
        id=n.id,
        type=n.type,
        cluster_id=str(n.cluster_id) if n.cluster_id else None,
        title=n.title if title is None else title,
        body=n.body if body is None else body,
        is_read=n.is_read,
        feedback=n.feedback,
        created_at=n.created_at.isoformat(),
        machine_translated=mt,
    )


@router.get("/notifications", response_model=list[NotificationOut])
async def list_notifications(
    limit: int = 30,
    offset: int = 0,
    lang: Optional[str] = None,
    unread_first: bool = False,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """받은 알림 (새것 먼저).

    lang(화면 언어)을 주면 이슈 알림의 제목·본문을 그 언어로 다시 고른다. 저장된 글은 받는 사람 계정 언어라서
    화면 언어를 바꾸면 달라질 수 있다 (예전 알림은 제목이 늘 한국어였다, 2026-12-18). lang 이 없으면 저장된 그대로.
    unread_first: 안 읽은 알림을 먼저(그 안에서 새것 먼저), 그 뒤에 읽은 알림. 캐빈의 ALERTS 줄이 쓴다:
      안 읽은 알림이 30개보다 많으면 새것 30개만 받아서는 줄이 숫자와 안 맞았다 (2026-12-18).
    """
    from backend.app.core.languages import normalize_lang
    from backend.app.models.issue_cluster import IssueCluster
    from backend.app.services import alert_i18n as ai

    rows = (await db.execute(
        select(Notification, IssueCluster.title, IssueCluster.title_ko, IssueCluster.country_code, IssueCluster.topic)
        .outerjoin(IssueCluster, IssueCluster.id == Notification.cluster_id)
        .where(Notification.user_id == current_user.id)
        .order_by(*((Notification.is_read.asc(),) if unread_first else ()), Notification.created_at.desc())
        .offset(offset)
        .limit(min(limit, 100))
    )).all()

    code = normalize_lang(lang)
    if not code:
        return [_notif_to_out(r[0]) for r in rows]

    alerts = [r for r in rows if r[0].type in ai.ALERT_TYPES]
    mt_titles = await ai.cluster_title_translations(db, (r[0].cluster_id for r in alerts if r[1] is not None), code)
    home = None
    if any(r[1] is not None and r[3] for r in alerts):
        home = (await db.execute(
            select(UserPreference.home_country).where(UserPreference.user_id == current_user.id)
        )).scalar_one_or_none()

    out: list[NotificationOut] = []
    for n, c_title, c_title_ko, c_country, c_topic in rows:
        if n.type not in ai.ALERT_TYPES:
            out.append(_notif_to_out(n))
            continue
        label = ai.alert_label(n.type, code)
        if c_title is not None:
            # 이슈가 아직 있음 → 화면 언어로 제목을 다시 고르고, 본문의 "내 나라 기준" 한 줄도 다시 만든다
            text, mt = ai.pick_title(code, c_title, c_title_ko, mt_titles.get(str(n.cluster_id)))
            ctx = ""
            if c_country:
                from worker.push.push_service import generate_alert_context
                ctx = generate_alert_context(
                    home_country=home or "KR", event_country=c_country, topic=c_topic or "unknown", lang=code,
                )
            out.append(_notif_to_out(n, ai.alert_prefix(n.type) + text, f"{label}\n{ctx}" if ctx else label, mt))
            continue
        # 이슈가 지워짐(오래돼 정리됐거나, 고치기 전에 다른 이슈에 합쳐짐) → 저장된 제목뿐.
        # 그 제목이 화면 언어가 아니면(한국어가 아닌 화면에 한국어 제목) 원래 제목 대신 볼 수 없다는 안내를 보인다
        title = n.title
        if code != "ko" and ai.has_hangul(title):
            title = ai.alert_prefix(n.type) + ai.gone_title(code)
        out.append(_notif_to_out(n, title, label))
    return out


@router.get("/notifications/unread-count")
async def unread_count(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(func.count())
        .select_from(Notification)
        .where(
            Notification.user_id == current_user.id,
            Notification.is_read == False,
        )
    )
    count = result.scalar() or 0
    return {"unread": count}


@router.patch("/notifications/{notif_id}/read")
async def mark_read(
    notif_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Notification).where(
            Notification.id == notif_id,
            Notification.user_id == current_user.id,
        )
    )
    notif = result.scalar_one_or_none()
    if not notif:
        raise HTTPException(status_code=404, detail="알림을 찾을 수 없습니다.")
    notif.is_read = True
    await db.flush()
    return {"status": "ok"}


@router.patch("/notifications/read-all")
async def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy import update
    await db.execute(
        update(Notification)
        .where(
            Notification.user_id == current_user.id,
            Notification.is_read == False,
        )
        .values(is_read=True)
    )
    await db.flush()
    return {"status": "ok"}


class FeedbackBody(BaseModel):
    feedback: str  # "thumbs_up" | "thumbs_down"


@router.patch("/notifications/{notif_id}/feedback")
async def submit_feedback(
    notif_id: int,
    body: FeedbackBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if body.feedback not in ("thumbs_up", "thumbs_down"):
        raise HTTPException(status_code=400, detail="feedback must be 'thumbs_up' or 'thumbs_down'")

    result = await db.execute(
        select(Notification).where(
            Notification.id == notif_id,
            Notification.user_id == current_user.id,
        )
    )
    notif = result.scalar_one_or_none()
    if not notif:
        raise HTTPException(status_code=404, detail="알림을 찾을 수 없습니다.")
    notif.feedback = body.feedback
    await db.flush()
    return {"status": "ok"}


# ── /me/paywall-cap ──────────────────────────────────────────────────────────

DAILY_PAYWALL_CAP = 2


class PaywallCapOut(BaseModel):
    shown_today: int
    daily_cap: int
    remaining: int


@router.get("/paywall-cap", response_model=PaywallCapOut)
async def get_paywall_cap(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """오늘(UTC) paywall shown 횟수와 잔여 노출 가능 횟수 반환."""
    today_start = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0,
    )
    result = await db.execute(
        select(func.count())
        .select_from(PaywallEvent)
        .where(
            PaywallEvent.user_id == current_user.id,
            PaywallEvent.action == "shown",
            PaywallEvent.created_at >= today_start,
        )
    )
    shown_today = result.scalar() or 0
    remaining = max(0, DAILY_PAYWALL_CAP - shown_today)
    return PaywallCapOut(
        shown_today=shown_today,
        daily_cap=DAILY_PAYWALL_CAP,
        remaining=remaining,
    )


# ── /me/events & /me/paywall-event ───────────────────────────────────────────

logger = structlog.get_logger()


@router.post("/events", status_code=201)
async def track_event(
    body: EventBody,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Generic event tracking endpoint. Works for both authenticated and anonymous users."""
    user_id = current_user.id if current_user else None
    logger.info("track_event", user_id=str(user_id) if user_id else "anon", event_name=body.name, props=body.props)

    # Save to app_events (all events)
    ae = AppEvent(
        user_id=user_id,
        session_id=body.session_id,
        name=body.name,
        props=body.props or None,
        platform=body.platform,
    )
    db.add(ae)

    # 결제 단계 기록: 로그인 전에도 적는다 (요금제 개편 PRD P0-2). 세션 id 로 묶는다
    if body.name.startswith("paywall_"):
        from backend.app.services.paywall import log_paywall
        props = body.props or {}
        await log_paywall(
            db,
            str(props.get("action") or body.name.removeprefix("paywall_")),
            user_id=current_user.id if current_user else None,
            trigger=props.get("trigger") or body.name,
            source=props.get("source") or body.platform,
            plan=props.get("plan"),
            session_id=props.get("session_id") or body.session_id,
            meta=props.get("meta") if isinstance(props.get("meta"), dict) else None,
        )

    # ── 퍼널 계측 (로그인 유저만) ──────────────────────────────────────────────
    if current_user:
        from backend.app.services.funnel import (
            log_funnel_event, CORE_ACTION_EVENTS, EV_ACTIVATION, EV_RETURN,
        )
        # 활성화: 첫 핵심행동(이슈/클러스터 열람·관심지역 설정) 최초 1회만 기록
        if body.name in CORE_ACTION_EVENTS:
            await log_funnel_event(
                db, EV_ACTIVATION, current_user.id,
                props={"via": body.name}, session_id=body.session_id,
                platform=body.platform, once=True,
            )
        # 재방문: 가입일 이후의 날에 다시 들어온 경우 하루 1회만 기록
        if current_user.created_at and \
                current_user.created_at.date() < datetime.now(timezone.utc).date():
            await log_funnel_event(
                db, EV_RETURN, current_user.id,
                session_id=body.session_id, platform=body.platform,
                once_per_day=True,
            )

    await db.flush()
    return {"status": "ok"}


@router.post("/paywall-event", status_code=201)
@limiter.limit("120/minute")
async def track_paywall_event(
    request: Request, response: Response,
    body: PaywallEventBody,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """결제 단계 기록. 로그인 전에도 받는다(user_id 비우고 session_id 로 묶음). 모르는 단계 이름은 버린다."""
    from backend.app.services.paywall import log_paywall
    pe = await log_paywall(
        db, body.action,
        user_id=current_user.id if current_user else None,
        trigger=body.trigger, source=body.source, plan=body.plan,
        session_id=body.session_id, meta=body.meta,
    )
    await db.flush()
    logger.info("paywall_event", user_id=str(current_user.id) if current_user else "anon",
                trigger=body.trigger, action=body.action, stored=bool(pe))
    return {"status": "ok" if pe else "ignored"}


# ── /me/missed-alerts (v7: missed-spikes → missed-alerts) ─────────────────

class MissedAlertOut(BaseModel):
    id: str
    cluster_id: str
    reason: str
    created_at: str


# 하위호환: /me/missed-spikes 경로도 유지
MissedSpikeOut = MissedAlertOut


@router.get("/missed-alerts", response_model=list[MissedAlertOut])
@router.get("/missed-spikes", response_model=list[MissedAlertOut], include_in_schema=False)
async def list_missed_alerts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """놓친 알림 목록 (is_shown=False, 최근 30개)."""
    from backend.app.models.user_missed_spike import UserMissedAlertSummary

    result = await db.execute(
        select(UserMissedAlertSummary)
        .where(
            UserMissedAlertSummary.user_id == current_user.id,
            UserMissedAlertSummary.is_shown == False,
        )
        .order_by(UserMissedAlertSummary.created_at.desc())
        .limit(30)
    )
    return [
        MissedAlertOut(
            id=str(s.id),
            cluster_id=str(s.cluster_id),
            reason=s.reason,
            created_at=s.created_at.isoformat(),
        )
        for s in result.scalars().all()
    ]


@router.patch("/missed-alerts/{alert_id}/shown")
@router.patch("/missed-spikes/{alert_id}/shown", include_in_schema=False)
async def mark_missed_alert_shown(
    alert_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """놓친 알림을 '확인 완료'로 표시."""
    import uuid as _uuid
    from backend.app.models.user_missed_spike import UserMissedAlertSummary

    result = await db.execute(
        select(UserMissedAlertSummary).where(
            UserMissedAlertSummary.id == _uuid.UUID(alert_id),
            UserMissedAlertSummary.user_id == current_user.id,
        )
    )
    summary = result.scalar_one_or_none()
    if not summary:
        raise HTTPException(status_code=404, detail="놓친 알림을 찾을 수 없습니다.")
    summary.is_shown = True
    await db.flush()
    return {"status": "ok"}


# ── /me/upgrade-prompt ────────────────────────────────────────────────────────

@router.get("/upgrade-prompt")
async def check_upgrade_prompt(
    current_user: User = Depends(get_current_user),
):
    """
    Spike 알림 3회 이상 받은 FREE 유저에게 Pro 업그레이드 프롬프트 표시 여부 반환.
    Redis key: spike_push_count:{user_id} (30일 TTL, worker push_service에서 증가)
    """
    if current_user.plan != "free":
        return {"show": False, "spike_count": 0}

    try:
        from backend.app.core.redis import get_redis
        redis = get_redis()
        count = await redis.get(f"spike_push_count:{current_user.id}")
        spike_count = int(count or 0)
        return {"show": spike_count >= 3, "spike_count": spike_count}
    except Exception:
        return {"show": False, "spike_count": 0}


# ── /me/referral ─────────────────────────────────────────────────────────────

import secrets
import string


from backend.app.services.referral import REWARD_TYPE as REFERRAL_REWARD_TYPE, progress as referral_progress


def _generate_referral_code() -> str:
    """8자리 대문자+숫자 레퍼럴 코드 생성."""
    chars = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(chars) for _ in range(8))


@router.get("/referral")
async def get_referral(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """내 레퍼럴 코드 + 초대 현황 조회. 코드 없으면 자동 생성."""
    from sqlalchemy import text

    # 코드 없으면 생성
    if not current_user.referral_code:
        for _ in range(5):  # collision retry
            code = _generate_referral_code()
            existing = await db.execute(select(User).where(User.referral_code == code))
            if not existing.scalar_one_or_none():
                current_user.referral_code = code
                await db.flush()
                break

    # 초대 현황
    rewards_q = await db.execute(
        text("""
            SELECT rr.referee_id, rr.reward_type, rr.rewarded_at, rr.referee_activated_at, rr.created_at,
                   u.nickname, u.display_name
            FROM referral_rewards rr
            JOIN users u ON u.id = rr.referee_id
            WHERE rr.referrer_id = :uid
            ORDER BY rr.created_at DESC
        """),
        {"uid": str(current_user.id)},
    )
    rewards = [
        {
            "referee_name": row.display_name or row.nickname or "User",
            "reward_type": row.reward_type,
            "rewarded": row.rewarded_at is not None,
            "activated": row.referee_activated_at is not None,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }
        for row in rewards_q.all()
    ]

    return {
        "referral_code": current_user.referral_code,
        "referral_url": f"https://www.wewantpeace.live/?ref={current_user.referral_code}",
        "total_invited": len(rewards),
        "total_activated": sum(1 for r in rewards if r["activated"]),
        "rewards": rewards,
        # 3명마다 Pro 30일 — 다음 보상까지 남은 인원 (예전 규칙 'pro_7d' 줄은 세지 않는다)
        "progress": referral_progress(sum(
            1 for r in rewards if r["reward_type"] == REFERRAL_REWARD_TYPE and not r["rewarded"]
        )),
    }
