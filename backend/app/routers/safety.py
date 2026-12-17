"""
안부 연락처·팀 받는 사람과 안부 보내기 (요금제 개편 PRD H-2, H-4).

GET    /me/contacts?kind=safety|team    내 연락처
POST   /me/contacts                      추가 → 확인 메일 (받는 사람이 확인 링크를 눌러야 이후 메일이 감)
DELETE /me/contacts/{id}
POST   /me/contacts/{id}/resend          확인 메일 다시 보내기 (하루 1번)
GET    /contacts/confirm?token=          받기로 하기 (간단한 HTML)
GET    /contacts/unsubscribe?token=      받지 않기 (간단한 HTML). POST 는 원클릭 수신거부(RFC 8058)
GET    /me/checkins                      최근 안부 30개
POST   /me/checkins                      안부 보내기: safe | need_help (한 시간 5번)

한도: 안부 연락처 무료 1·Pro 5·업무용 20, 팀 받는 사람은 업무용 50 (core/entitlements.py).
휴대폰 GPS 위치는 받지도 보내지도 않는다. 장소는 사용자가 고르거나 적은 이름만(PRD 9장, 위치정보법).
"""

import asyncio
import html as _html
import secrets
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_current_user, get_db
from backend.app.core.entitlements import limit_detail, limits_for, plan_required_detail
from backend.app.core.limiter import limiter
from backend.app.models.pricing import SafetyCheckin, UserContact
from backend.app.models.user import User, UserPreference, UserPushToken
from backend.app.routers.pricing import EMAIL_RE
from backend.app.services import pricing_mail
from backend.app.services.team_alerts import display_name

router = APIRouter(tags=["safety"])
logger = structlog.get_logger()

RESEND_COOLDOWN = timedelta(hours=24)


def _limit_for_kind(plan: str, kind: str) -> int:
    lim = limits_for(plan)
    return lim.team_recipients if kind == "team" else lim.safety_contacts


def _contact_out(c: UserContact) -> dict:
    return {
        "id": c.id, "kind": c.kind, "email": c.email, "name": c.name, "status": c.status,
        "created_at": c.created_at.isoformat() if c.created_at else None,
        "confirmed_at": c.confirmed_at.isoformat() if c.confirmed_at else None,
    }


async def _user_lang(db: AsyncSession, user_id) -> str:
    lang = (await db.execute(select(UserPreference.language).where(UserPreference.user_id == user_id))).scalar()
    return pricing_mail.mail_lang(lang)


@router.get("/me/contacts")
async def list_contacts(
    kind: Literal["safety", "team"] = Query("safety"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(
        select(UserContact).where(UserContact.user_id == current_user.id, UserContact.kind == kind)
        .order_by(UserContact.id)
    )).scalars().all()
    return {"items": [_contact_out(c) for c in rows], "limit": _limit_for_kind(current_user.plan, kind)}


class ContactBody(BaseModel):
    email: str = Field(..., max_length=256)
    name: Optional[str] = Field(None, max_length=80)
    kind: Literal["safety", "team"] = "safety"

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        v = v.strip().lower()
        if not EMAIL_RE.match(v):
            raise ValueError("invalid_email")
        return v


@router.post("/me/contacts", status_code=201)
@limiter.limit("20/hour")
async def add_contact(
    request: Request, response: Response,
    body: ContactBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    limit = _limit_for_kind(current_user.plan, body.kind)
    if limit <= 0:
        raise HTTPException(403, detail=plan_required_detail("business", current_user.plan))
    if current_user.email and body.email == current_user.email.strip().lower():
        raise HTTPException(422, detail={"code": "SELF_CONTACT"})
    existing = (await db.execute(
        select(UserContact).where(UserContact.user_id == current_user.id, UserContact.kind == body.kind,
                                  UserContact.email == body.email)
    )).scalar_one_or_none()
    if existing:
        return _contact_out(existing)
    count = (await db.execute(
        select(func.count()).select_from(UserContact)
        .where(UserContact.user_id == current_user.id, UserContact.kind == body.kind,
               UserContact.status != "unsubscribed")
    )).scalar() or 0
    if count >= limit:
        raise HTTPException(403, detail=limit_detail("team_recipients" if body.kind == "team" else "contacts",
                                                     limit, current_user.plan))
    now = datetime.now(timezone.utc)
    c = UserContact(user_id=current_user.id, kind=body.kind, email=body.email,
                    name=(body.name or "").strip() or None, status="pending",
                    token=secrets.token_urlsafe(24), last_invited_at=now)
    db.add(c)
    await db.flush()
    lang = await _user_lang(db, current_user.id)
    try:
        await asyncio.to_thread(pricing_mail.send_contact_invite, c.email, c.token, c.kind,
                                display_name(current_user), lang)
    except Exception:
        logger.warning("contact_invite_mail_failed", contact_id=c.id)
    return _contact_out(c)


@router.delete("/me/contacts/{contact_id}", status_code=204)
async def delete_contact(
    contact_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    c = await db.get(UserContact, contact_id)
    if not c or c.user_id != current_user.id:
        raise HTTPException(404, detail="not_found")
    await db.delete(c)
    await db.flush()


@router.post("/me/contacts/{contact_id}/resend")
async def resend_contact(
    contact_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    c = await db.get(UserContact, contact_id)
    if not c or c.user_id != current_user.id:
        raise HTTPException(404, detail="not_found")
    if c.status != "pending":
        raise HTTPException(409, detail={"code": "NOT_PENDING", "status": c.status})
    now = datetime.now(timezone.utc)
    last = c.last_invited_at
    if last is not None and last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)
    if last and now - last < RESEND_COOLDOWN:
        raise HTTPException(429, detail={"code": "RESEND_TOO_SOON",
                                         "retry_after": (last + RESEND_COOLDOWN).isoformat()})
    c.last_invited_at = now
    await db.flush()
    lang = await _user_lang(db, current_user.id)
    ok = await asyncio.to_thread(pricing_mail.send_contact_invite, c.email, c.token, c.kind,
                                 display_name(current_user), lang)
    return {"status": "sent" if ok else "mail_failed"}


# ── 받는 사람이 누르는 링크 (로그인 없이) ─────────────────────────────────────

_PAGE_TEXT = {
    "confirmed": ("받기로 했습니다", "이제 안부와 알림을 이 메일로 받습니다. 그만 받으려면 메일 끝의 받지 않기를 누르세요.",
                  "Confirmed", "You will now receive messages at this address. To stop, use the unsubscribe link in any email."),
    "unsubscribed": ("받지 않기로 했습니다", "이 사람이 보내는 안부와 알림을 더 받지 않습니다.",
                     "Unsubscribed", "You will no longer receive messages from this person."),
    "invalid": ("링크가 맞지 않습니다", "링크가 오래되었거나 잘못되었습니다.",
                "This link is not valid", "The link is old or incorrect."),
}


def _page(state: str, status_code: int = 200) -> HTMLResponse:
    ko_t, ko_b, en_t, en_b = _PAGE_TEXT[state]
    body = (
        '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="robots" content="noindex"><title>{_html.escape(en_t)}</title></head>'
        '<body style="font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;max-width:520px;margin:48px auto;padding:0 20px;color:#1d2125;line-height:1.6">'
        f'<h1 style="font-size:20px">{_html.escape(en_t)}</h1><p>{_html.escape(en_b)}</p>'
        f'<h2 style="font-size:18px;margin-top:28px" lang="ko">{_html.escape(ko_t)}</h2><p lang="ko">{_html.escape(ko_b)}</p>'
        '<p style="margin-top:32px;font-size:13px;color:#5b6168">WeWantPeace</p></body></html>'
    )
    return HTMLResponse(body, status_code=status_code)


async def _by_token(db: AsyncSession, token: str) -> Optional[UserContact]:
    if not token or len(token) > 48:
        return None
    return (await db.execute(select(UserContact).where(UserContact.token == token))).scalar_one_or_none()


@router.get("/contacts/confirm", response_class=HTMLResponse)
@limiter.limit("30/minute")
async def confirm_contact(request: Request, response: Response, token: str = Query(""), db: AsyncSession = Depends(get_db)):
    c = await _by_token(db, token)
    if not c:
        return _page("invalid", 404)
    if c.status != "confirmed":
        c.status = "confirmed"
        c.confirmed_at = datetime.now(timezone.utc)
        await db.flush()
    return _page("confirmed")


@router.get("/contacts/unsubscribe", response_class=HTMLResponse)
@router.post("/contacts/unsubscribe", response_class=HTMLResponse)
@limiter.limit("30/minute")
async def unsubscribe_contact(request: Request, response: Response, token: str = Query(""), db: AsyncSession = Depends(get_db)):
    c = await _by_token(db, token)
    if not c:
        return _page("invalid", 404)
    c.status = "unsubscribed"
    await db.flush()
    return _page("unsubscribed")


# ── 안부 보내기 ──────────────────────────────────────────────────────────────

class CheckinBody(BaseModel):
    status: Literal["safe", "need_help"]
    note: Optional[str] = Field(None, max_length=280)
    place_label: Optional[str] = Field(None, max_length=80)


def _checkin_out(c: SafetyCheckin) -> dict:
    return {"id": c.id, "status": c.status, "note": c.note, "place_label": c.place_label,
            "sent_count": c.sent_count, "created_at": c.created_at.isoformat() if c.created_at else None}


@router.get("/me/checkins")
async def list_checkins(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(
        select(SafetyCheckin).where(SafetyCheckin.user_id == current_user.id)
        .order_by(SafetyCheckin.created_at.desc()).limit(30)
    )).scalars().all()
    confirmed = (await db.execute(
        select(func.count()).select_from(UserContact)
        .where(UserContact.user_id == current_user.id, UserContact.kind == "safety",
               UserContact.status == "confirmed")
    )).scalar() or 0
    return {"items": [_checkin_out(c) for c in rows], "confirmed_contacts": int(confirmed),
            "emergency_notice": True}


@router.post("/me/checkins", status_code=201)
@limiter.limit("5/hour")
async def send_checkin(
    request: Request, response: Response,
    body: CheckinBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    lim = limits_for(current_user.plan).safety_contacts
    contacts = (await db.execute(
        select(UserContact).where(UserContact.user_id == current_user.id, UserContact.kind == "safety",
                                  UserContact.status == "confirmed").order_by(UserContact.id)
    )).scalars().all()[:lim]
    if not contacts:
        raise HTTPException(409, detail={"code": "NO_CONFIRMED_CONTACTS"})
    now = datetime.now(timezone.utc)
    note = (body.note or "").strip() or None
    place = (body.place_label or "").strip() or None
    ci = SafetyCheckin(user_id=current_user.id, status=body.status, note=note, place_label=place, created_at=now)
    db.add(ci)
    await db.flush()
    name = display_name(current_user)
    sent = 0
    for c in contacts:
        # 받는 사람 언어를 모르므로 보낸 사람 언어로 (받는 사람이 우리 회원이면 그 사람 언어)
        lang = await _recipient_lang(db, c.email) or await _user_lang(db, current_user.id)
        ok = await asyncio.to_thread(pricing_mail.send_checkin_mail, c.email, c.token, name, body.status,
                                     note, place, now, lang)
        sent += 1 if ok else 0
    ci.sent_count = sent
    pushed = await _push_to_member_contacts(db, [c.email for c in contacts], name, body.status, place)
    await db.flush()
    out = _checkin_out(ci)
    out["pushed"] = pushed
    out["recipients"] = len(contacts)
    return out


async def _recipient_lang(db: AsyncSession, email: str) -> Optional[str]:
    lang = (await db.execute(
        select(UserPreference.language).join(User, User.id == UserPreference.user_id)
        .where(func.lower(User.email) == email.lower())
    )).scalars().first()
    return pricing_mail.mail_lang(lang) if lang else None


async def _push_to_member_contacts(db: AsyncSession, emails: list[str], sender: str, status: str,
                                   place: Optional[str]) -> int:
    """연락처 메일이 우리 회원이고 알림을 켠 기기가 있으면 푸시도 같이 (PRD H-2)."""
    if not emails:
        return 0
    rows = (await db.execute(
        select(UserPushToken.fcm_token, UserPushToken.platform, User.id, UserPreference.language)
        .join(User, User.id == UserPushToken.user_id)
        .outerjoin(UserPreference, UserPreference.user_id == User.id)
        .where(func.lower(User.email).in_([e.lower() for e in emails]), UserPushToken.status == "active")
        .order_by(UserPushToken.last_seen_at.desc())
    )).all()
    if not rows:
        return 0
    best: dict = {}
    for tok, platform, uid, lang in rows:
        best.setdefault(uid, (tok, platform, lang))
    try:
        from worker.push.push_service import _TokenInfo, _split_and_send
    except Exception:
        return 0
    n = 0
    for uid, (tok, platform, lang) in best.items():
        lang = pricing_mail.mail_lang(lang)
        title = pricing_mail.t(lang, "ci_subj_help" if status == "need_help" else "ci_subj_safe", name=sender)
        body = pricing_mail.t(lang, "ci_place", place=place) if place else pricing_mail.t(lang, "ci_safe" if status == "safe" else "ci_help")
        try:
            sent, _invalid, _fail = await asyncio.to_thread(
                _split_and_send,
                token_infos=[_TokenInfo(tok, platform or "web", uid, language=lang)],
                title=title, body=body, data={"type": "checkin", "status": status}, severity=0,
            )
            n += 1 if sent else 0
        except Exception:
            logger.warning("checkin_push_failed")
    return n
