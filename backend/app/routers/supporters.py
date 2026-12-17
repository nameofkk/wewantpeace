"""/supporters/* Pro+ 후원 혜택 (2026-12-12, PRD "Pro+ 후원 혜택")

요금은 그대로 둔다(PRD·시안 3차 보고서 권장안: Pro+ 월 9.99·연 89.99·평생 199.99달러).
Pro+ 에 아래 세 가지를 얹는다. 결제 코드는 건드리지 않는다.

1. 후원자 명단 — 본인이 켰을 때만(옵트인) 이름이 올라간다. 기본은 안 올림.
   - 돈을 내고 지금 유효한 Pro+ 구독이 있는 사람만 올릴 수 있다(무료 체험·프로모 코드·관리자 수동 지정은 제외).
   - 구독이 끝나면 저장된 설정은 남지만 명단에서는 자동으로 빠진다. 다시 구독하면 다시 보인다.
   - 이름을 비우면 '익명 후원자'로 보인다. 이메일·닉네임을 대신 쓰지 않는다.
   - 관리자는 부적절한 이름·한마디를 가릴 수 있다.
2. 월간 운영 노트 — 제목 목록은 누구나, 본문은 Pro+ (체험·프로모 포함).
3. 새 기능 먼저 보기 — 'preview' 상태 기능 목록을 Pro+ 에게 보여 준다.

GET    /supporters                    공개 후원자 명단
GET    /supporters/perks              Pro+ 후원 혜택 설명(요금표 문구용)
GET    /supporters/me                 내 후원자 설정과 자격
PUT    /supporters/me                 명단에 올리기/내리기, 이름·한마디
DELETE /supporters/me                 내 후원자 설정 지우기
GET    /supporters/notes              발행된 운영 노트 목록(제목만)
GET    /supporters/notes/{id}         운영 노트 본문 (Pro+)
GET    /supporters/early-access       먼저 보는 새 기능 목록 (Pro+)
/supporters/admin/*                   관리자: 노트·새 기능 관리, 명단 가리기
"""
from __future__ import annotations

import re
import unicodedata
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_current_user, get_db, get_optional_user, plan_required, require_admin
from backend.app.models.subscription import Subscription
from backend.app.models.supporter import EarlyAccessFeature, OperatorNote, SupporterProfile
from backend.app.models.user import User
from backend.app.routers.admin import _IS_PROMO_SUB, _active_not_expired

router = APIRouter(prefix="/supporters", tags=["supporters"])

NAME_MAX = 40
MESSAGE_MAX = 140
_MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
_KEY_RE = re.compile(r"^[a-z0-9_]{2,64}$")
# 명단이 광고판이 되지 않게 주소·연락처 모양은 받지 않는다
_LINK_RE = re.compile(r"(https?://|www\.|\b[\w-]+\.(com|net|org|io|xyz|kr|ru|app|live|me|co)\b|@\w)", re.I)

PERKS = [
    {"key": "supporter_wall", "ko": "후원자 명단에 이름 올리기 (원할 때만)", "en": "Your name on the supporters wall (only if you opt in)"},
    {"key": "operator_notes", "ko": "매달 운영자가 쓰는 운영 노트", "en": "A monthly note from the operator"},
    {"key": "early_access", "ko": "새 기능 먼저 써 보기", "en": "Early access to new features"},
]


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _aware(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


_PAID_SUB_PLANS = ("pro", "pro_plus", "business")


def _paid_pro_plus_condition(now: datetime):
    """돈을 내고 지금 유효한 유료 구독 (관리자 화면 /admin/stats 와 같은 기준).

    2026-12-14 요금제 개편으로 Pro+ 를 없애고 후원 혜택을 유료(Pro·업무용) 전체로 넓혔다.
    함수 이름은 다른 곳에서 불러 쓰고 있어 그대로 둔다.
    """
    return and_(Subscription.plan.in_(_PAID_SUB_PLANS), _active_not_expired(now), ~_IS_PROMO_SUB)


async def _is_paid_supporter(db: AsyncSession, user: User) -> bool:
    if user.status != "active":
        return False
    row = (await db.execute(
        select(Subscription.id).where(Subscription.user_id == user.id, _paid_pro_plus_condition(_now())).limit(1)
    )).first()
    return row is not None


def _clean_text(value: str | None, limit: int, field: str) -> str | None:
    if value is None:
        return None
    # 제어문자·보이지 않는 글자 제거, 공백 정리
    value = "".join(ch for ch in value if unicodedata.category(ch)[0] != "C")
    value = " ".join(value.split())
    if not value:
        return None
    if len(value) > limit:
        raise HTTPException(422, detail={"code": "TOO_LONG", "field": field, "max": limit})
    if _LINK_RE.search(value):
        raise HTTPException(422, detail={"code": "NO_LINKS", "field": field})
    return value


def _profile_out(p: SupporterProfile | None) -> dict:
    if p is None:
        return {"listed": False, "display_name": None, "message": None, "hidden_by_admin": False, "opted_in_at": None}
    return {
        "listed": p.listed,
        "display_name": p.display_name,
        "message": p.message,
        "hidden_by_admin": p.hidden_by_admin,
        "opted_in_at": _aware(p.opted_in_at).isoformat() if p.opted_in_at else None,
    }


# ── 공개 ────────────────────────────────────────────────────────────────────

@router.get("")
async def supporters_wall(
    limit: int = Query(100, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """후원자 명단. 본인이 켰고, 지금 돈을 낸 Pro+ 이고, 관리자가 가리지 않은 사람만.

    전체 구독자 수는 내보내지 않는다(명단에 올린 사람 수만).
    """
    now = _now()
    paid_user_ids = select(Subscription.user_id).where(_paid_pro_plus_condition(now))
    base = (
        select(SupporterProfile)
        .join(User, User.id == SupporterProfile.user_id)
        .where(
            SupporterProfile.listed.is_(True),
            SupporterProfile.hidden_by_admin.is_(False),
            User.status == "active",
            SupporterProfile.user_id.in_(paid_user_ids),
        )
    )
    total = (await db.execute(select(func.count()).select_from(base.subquery()))).scalar() or 0
    rows = (await db.execute(
        base.order_by(SupporterProfile.opted_in_at.asc(), SupporterProfile.user_id).limit(limit).offset(offset)
    )).scalars().all()

    # 후원 시작 달: 돈 낸 Pro+ 구독 중 가장 이른 시작일 (체험·프로모 제외)
    since: dict = {}
    if rows:
        ids = [r.user_id for r in rows]
        for uid, first in (await db.execute(
            select(Subscription.user_id, func.min(Subscription.started_at))
            .where(
                Subscription.user_id.in_(ids),
                Subscription.plan.in_(_PAID_SUB_PLANS),
                Subscription.status != "trial",
                ~_IS_PROMO_SUB,
            )
            .group_by(Subscription.user_id)
        )).all():
            since[uid] = first

    return {
        "total": total,
        "supporters": [
            {
                "display_name": r.display_name,  # None 이면 화면에서 '익명 후원자'
                "anonymous": not r.display_name,
                "message": r.message,
                "since": _aware(since[r.user_id]).strftime("%Y-%m") if since.get(r.user_id) else None,
            }
            for r in rows
        ],
    }


@router.get("/perks")
async def supporter_perks():
    """요금표·업그레이드 화면에 쓸 Pro+ 후원 혜택 문구. 금액은 바꾸지 않았다."""
    return {"plan": "pro", "perks": PERKS}


# ── 내 설정 ─────────────────────────────────────────────────────────────────

class SupporterUpdate(BaseModel):
    listed: bool
    display_name: str | None = Field(None, max_length=200)
    message: str | None = Field(None, max_length=1000)


@router.get("/me")
async def my_supporter(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await db.get(SupporterProfile, user.id)
    eligible = await _is_paid_supporter(db, user)
    return {
        "eligible": eligible,
        "perks_unlocked": user.plan in _PAID_SUB_PLANS,
        "visible_on_wall": bool(eligible and profile and profile.listed and not profile.hidden_by_admin),
        "profile": _profile_out(profile),
    }


@router.put("/me")
async def update_my_supporter(
    body: SupporterUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    name = _clean_text(body.display_name, NAME_MAX, "display_name")
    message = _clean_text(body.message, MESSAGE_MAX, "message")
    eligible = await _is_paid_supporter(db, user)
    if body.listed and not eligible:
        raise HTTPException(403, detail={
            "code": "PAID_PRO_PLUS_REQUIRED",
            "message": "후원자 명단은 돈을 낸 Pro+ 구독자만 올릴 수 있어요.",
            "upgrade_url": "/upgrade",
        })

    now = _now()
    profile = await db.get(SupporterProfile, user.id)
    if profile is None:
        profile = SupporterProfile(user_id=user.id, created_at=now)
        db.add(profile)
    if body.listed and not profile.listed:
        profile.opted_in_at = now
    profile.listed = body.listed
    profile.display_name = name
    profile.message = message
    profile.updated_at = now
    await db.flush()
    return {
        "eligible": eligible,
        "visible_on_wall": bool(eligible and profile.listed and not profile.hidden_by_admin),
        "profile": _profile_out(profile),
    }


@router.delete("/me")
async def delete_my_supporter(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await db.get(SupporterProfile, user.id)
    if profile is not None:
        await db.delete(profile)
        await db.flush()
    return {"ok": True}


# ── 운영 노트 ───────────────────────────────────────────────────────────────

def _note_head(n: OperatorNote) -> dict:
    return {
        "id": n.id,
        "month": n.month_key,
        "title_ko": n.title_ko,
        "title_en": n.title_en,
        "published_at": _aware(n.published_at).isoformat() if n.published_at else None,
    }


def _note_full(n: OperatorNote) -> dict:
    return {**_note_head(n), "status": n.status, "body_ko": n.body_ko, "body_en": n.body_en}


@router.get("/notes")
async def list_notes(
    limit: int = Query(24, ge=1, le=100),
    user: User | None = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """발행된 운영 노트 목록. 제목은 누구나 볼 수 있고, 본문은 Pro+ 만."""
    rows = (await db.execute(
        select(OperatorNote).where(OperatorNote.status == "published")
        .order_by(OperatorNote.published_at.desc(), OperatorNote.id.desc()).limit(limit)
    )).scalars().all()
    return {
        "can_read": bool(user and user.plan in _PAID_SUB_PLANS),
        "notes": [_note_head(n) for n in rows],
    }


@router.get("/notes/{note_id}")
async def read_note(
    note_id: int,
    user: User = Depends(plan_required("pro")),
    db: AsyncSession = Depends(get_db),
):
    note = await db.get(OperatorNote, note_id)
    if note is None or (note.status != "published" and not user.is_admin()):
        raise HTTPException(404, detail="노트를 찾을 수 없어요.")
    return _note_full(note)


# ── 새 기능 먼저 보기 ────────────────────────────────────────────────────────

def _feature_out(f: EarlyAccessFeature) -> dict:
    return {
        "id": f.id,
        "key": f.key,
        "name_ko": f.name_ko,
        "name_en": f.name_en,
        "description_ko": f.description_ko,
        "description_en": f.description_en,
        "link": f.link,
        "status": f.status,
    }


@router.get("/early-access")
async def early_access(
    user: User = Depends(plan_required("pro")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(
        select(EarlyAccessFeature).where(EarlyAccessFeature.status == "preview").order_by(EarlyAccessFeature.id.desc())
    )).scalars().all()
    return {"features": [_feature_out(f) for f in rows]}


# ── 관리자 ──────────────────────────────────────────────────────────────────

class NoteIn(BaseModel):
    month: str
    title_ko: str = Field(..., min_length=1, max_length=200)
    title_en: str = Field(..., min_length=1, max_length=200)
    body_ko: str = Field(..., min_length=1)
    body_en: str = Field(..., min_length=1)
    publish: bool = False


class NotePatch(BaseModel):
    month: str | None = None
    title_ko: str | None = Field(None, min_length=1, max_length=200)
    title_en: str | None = Field(None, min_length=1, max_length=200)
    body_ko: str | None = Field(None, min_length=1)
    body_en: str | None = Field(None, min_length=1)
    publish: bool | None = None


def _check_month(month: str) -> str:
    if not _MONTH_RE.match(month):
        raise HTTPException(422, detail={"code": "BAD_MONTH", "message": "month 는 YYYY-MM 형식이에요."})
    return month


def _set_publish(note: OperatorNote, publish: bool, now: datetime) -> None:
    if publish:
        if note.status != "published":
            note.published_at = now
        note.status = "published"
    else:
        note.status = "draft"
        note.published_at = None


@router.get("/admin/notes")
async def admin_list_notes(admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(OperatorNote).order_by(OperatorNote.id.desc()).limit(200))).scalars().all()
    return {"notes": [_note_full(n) for n in rows]}


@router.post("/admin/notes", status_code=201)
async def admin_create_note(body: NoteIn, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    now = _now()
    note = OperatorNote(
        month_key=_check_month(body.month),
        title_ko=body.title_ko.strip(), title_en=body.title_en.strip(),
        body_ko=body.body_ko, body_en=body.body_en,
        author_id=admin.id, created_at=now, updated_at=now, status="draft",
    )
    _set_publish(note, body.publish, now)
    db.add(note)
    await db.flush()
    return _note_full(note)


@router.patch("/admin/notes/{note_id}")
async def admin_update_note(note_id: int, body: NotePatch, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    note = await db.get(OperatorNote, note_id)
    if note is None:
        raise HTTPException(404, detail="노트를 찾을 수 없어요.")
    now = _now()
    if body.month is not None:
        note.month_key = _check_month(body.month)
    for field in ("title_ko", "title_en", "body_ko", "body_en"):
        val = getattr(body, field)
        if val is not None:
            setattr(note, field, val.strip() if field.startswith("title") else val)
    if body.publish is not None:
        _set_publish(note, body.publish, now)
    note.updated_at = now
    await db.flush()
    return _note_full(note)


@router.delete("/admin/notes/{note_id}")
async def admin_delete_note(note_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    note = await db.get(OperatorNote, note_id)
    if note is None:
        raise HTTPException(404, detail="노트를 찾을 수 없어요.")
    await db.delete(note)
    await db.flush()
    return {"ok": True}


class FeatureIn(BaseModel):
    key: str
    name_ko: str = Field(..., min_length=1, max_length=120)
    name_en: str = Field(..., min_length=1, max_length=120)
    description_ko: str | None = None
    description_en: str | None = None
    link: str | None = Field(None, max_length=300)
    status: str = "hidden"


class FeaturePatch(BaseModel):
    name_ko: str | None = Field(None, min_length=1, max_length=120)
    name_en: str | None = Field(None, min_length=1, max_length=120)
    description_ko: str | None = None
    description_en: str | None = None
    link: str | None = Field(None, max_length=300)
    status: str | None = None


_FEATURE_STATUS = ("hidden", "preview", "released")


def _check_feature_status(status: str) -> str:
    if status not in _FEATURE_STATUS:
        raise HTTPException(422, detail={"code": "BAD_STATUS", "allowed": list(_FEATURE_STATUS)})
    return status


def _check_link(link: str | None) -> str | None:
    # 우리 사이트 안 경로(/...)나 https 주소만
    if link and not (link.startswith("/") and not link.startswith("//") or link.startswith("https://")):
        raise HTTPException(422, detail={"code": "BAD_LINK"})
    return link


@router.get("/admin/early-access")
async def admin_list_features(admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(EarlyAccessFeature).order_by(EarlyAccessFeature.id.desc()))).scalars().all()
    return {"features": [_feature_out(f) for f in rows]}


@router.post("/admin/early-access", status_code=201)
async def admin_create_feature(body: FeatureIn, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    if not _KEY_RE.match(body.key):
        raise HTTPException(422, detail={"code": "BAD_KEY", "message": "key 는 소문자·숫자·밑줄 2~64자예요."})
    exists = (await db.execute(select(EarlyAccessFeature.id).where(EarlyAccessFeature.key == body.key))).first()
    if exists:
        raise HTTPException(409, detail={"code": "KEY_EXISTS"})
    now = _now()
    f = EarlyAccessFeature(
        key=body.key, name_ko=body.name_ko.strip(), name_en=body.name_en.strip(),
        description_ko=body.description_ko, description_en=body.description_en,
        link=_check_link(body.link), status=_check_feature_status(body.status),
        created_at=now, updated_at=now,
    )
    db.add(f)
    await db.flush()
    return _feature_out(f)


@router.patch("/admin/early-access/{feature_id}")
async def admin_update_feature(feature_id: int, body: FeaturePatch, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    f = await db.get(EarlyAccessFeature, feature_id)
    if f is None:
        raise HTTPException(404, detail="기능을 찾을 수 없어요.")
    data = body.model_dump(exclude_unset=True)
    if "status" in data and data["status"] is not None:
        f.status = _check_feature_status(data["status"])
    if "link" in data:
        f.link = _check_link(data["link"])
    for field in ("name_ko", "name_en", "description_ko", "description_en"):
        if field in data and (data[field] is not None or field.startswith("description")):
            setattr(f, field, data[field])
    f.updated_at = _now()
    await db.flush()
    return _feature_out(f)


@router.delete("/admin/early-access/{feature_id}")
async def admin_delete_feature(feature_id: int, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    f = await db.get(EarlyAccessFeature, feature_id)
    if f is None:
        raise HTTPException(404, detail="기능을 찾을 수 없어요.")
    await db.delete(f)
    await db.flush()
    return {"ok": True}


class HideBody(BaseModel):
    hidden: bool


@router.get("/admin/wall")
async def admin_wall(admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    """명단에 올리겠다고 한 사람 전체(가려진 사람, 구독이 끝난 사람 포함). 관리 화면용."""
    now = _now()
    paid_ids = set((await db.execute(select(Subscription.user_id).where(_paid_pro_plus_condition(now)))).scalars().all())
    rows = (await db.execute(
        select(SupporterProfile).where(SupporterProfile.listed.is_(True)).order_by(SupporterProfile.opted_in_at.desc())
    )).scalars().all()
    return {"profiles": [{"user_id": str(p.user_id), "paid_pro_plus": p.user_id in paid_ids, **_profile_out(p)} for p in rows]}


@router.post("/admin/wall/{user_id}/hide")
async def admin_hide(user_id: uuid.UUID, body: HideBody, admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    p = await db.get(SupporterProfile, user_id)
    if p is None:
        raise HTTPException(404, detail="후원자 설정이 없어요.")
    p.hidden_by_admin = body.hidden
    p.updated_at = _now()
    await db.flush()
    return {"user_id": str(user_id), **_profile_out(p)}
