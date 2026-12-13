"""
매일판(daily edition) 메일 받기 켜기·끄기

GET  /me/daily-edition                     — 내 상태 {enabled, eligible, since, follow_count, timezone, local_hour, timezone_known}
PUT  /me/daily-edition  {"enabled": bool, "timezone"?: "Europe/Paris"}
                                           — 켜기(Pro 이상만)·끄기(누구나). 켤 때 기기 시간대를 같이 보내면
                                             그 시간으로 아침 7시에 받는다 (12/13 S8, 틀린 값은 무시)
GET  /newsletter/daily/unsubscribe?u=&t=   — 메일의 "매일판 끄기" 확인 화면 (링크 검사기가 눌러도 꺼지지 않게)
POST /newsletter/daily/unsubscribe?u=&t=   — 끄기 실행. 메일 앱의 한 번 눌러 수신거부(RFC 8058)도 여기로 온다

발송은 worker/daily/send.py. 켠 시각은 user_preferences.daily_edition_at (alembic 0069).
플랜이 free 로 내려가도 켠 값은 그대로 두고 발송만 멈춘다 (다시 Pro 가 되면 저절로 이어서 받는다).
"""
from __future__ import annotations

import html
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import _PLAN_ORDER, get_current_user, get_db
from backend.app.core.limiter import limiter
from backend.app.models.user import User, UserArea, UserPreference

router = APIRouter(tags=["daily-edition"])


class DailyEditionIn(BaseModel):
    enabled: bool
    timezone: str | None = Field(None, max_length=64)   # 기기 시간대 (Intl...resolvedOptions().timeZone)


class DailyEditionOut(BaseModel):
    enabled: bool          # 켜 두었는지
    eligible: bool         # 지금 플랜으로 실제로 받는지 (Pro 이상)
    since: str | None      # 켠 시각 (UTC ISO)
    follow_count: int      # 메일의 "내가 팔로우한 나라" 칸에 들어갈 나라 수 (최대 5)
    timezone: str = "UTC"         # 보낼 때 쓰는 시간대. 시간대를 모르면 "UTC" (매일 11:00 UTC 에 보낸다)
    local_hour: int = 7           # 그 시간대로 몇 시에 받는지 (알면 7, 모르면 11)
    timezone_known: bool = False  # 기기 시간대를 알고 있는지 (False 면 화면에서 켤 때 시간대를 다시 보내면 된다)


def _eligible(user: User) -> bool:
    return _PLAN_ORDER.get((user.plan or "free").lower(), 0) >= _PLAN_ORDER["pro"]


async def _tz_confirmed(user_id) -> bool:
    from worker.daily.send import TZ_SET_KEY
    try:
        from backend.app.core.redis import get_redis
        return bool(await get_redis().sismember(TZ_SET_KEY, str(user_id)))
    except Exception:
        return False


async def _remember_tz(user_id) -> None:
    from worker.daily.send import TZ_SET_KEY
    try:
        from backend.app.core.redis import get_redis
        await get_redis().sadd(TZ_SET_KEY, str(user_id))
    except Exception:
        pass  # Redis 가 없으면 기본값 판정(한국어 사용자만 서울)으로 보낸다


def _valid_tz(name: str | None) -> str | None:
    from zoneinfo import ZoneInfo
    name = (name or "").strip()
    if not name or "/" not in name and name != "UTC":
        return None
    try:
        ZoneInfo(name)
    except Exception:
        return None
    return name


async def _state(db: AsyncSession, user: User, pref: UserPreference | None, *, tz_confirmed: bool | None = None) -> DailyEditionOut:
    from worker.daily.send import FALLBACK_UTC_HOUR, LOCAL_HOUR, MAX_FOLLOW, resolve_tz
    from worker.weekly.send import decide_user_lang

    n = (await db.execute(
        select(func.count(func.distinct(UserArea.country_code))).where(
            UserArea.user_id == user.id, UserArea.is_active.is_(True), UserArea.country_code.isnot(None))
    )).scalar() or 0
    at = pref.daily_edition_at if pref else None
    if at is not None and at.tzinfo is None:
        at = at.replace(tzinfo=timezone.utc)
    tz = None
    if pref is not None:
        lang = decide_user_lang(user.nickname, user.display_name, pref.language,
                                source=getattr(pref, "language_source", None))
        if tz_confirmed is None:
            tz_confirmed = await _tz_confirmed(user.id)
        tz = resolve_tz(pref.timezone, lang, confirmed=tz_confirmed)
    return DailyEditionOut(enabled=at is not None, eligible=_eligible(user) and at is not None and bool(user.email),
                           since=at.isoformat() if at else None, follow_count=min(n, MAX_FOLLOW),
                           timezone=tz or "UTC", local_hour=LOCAL_HOUR if tz else FALLBACK_UTC_HOUR,
                           timezone_known=bool(tz))


@router.get("/me/daily-edition", response_model=DailyEditionOut)
async def get_daily_edition(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    pref = await db.get(UserPreference, user.id)
    return await _state(db, user, pref)


@router.put("/me/daily-edition", response_model=DailyEditionOut)
async def set_daily_edition(body: DailyEditionIn, user: User = Depends(get_current_user),
                            db: AsyncSession = Depends(get_db)):
    pref = await db.get(UserPreference, user.id)
    if body.enabled:
        if not _eligible(user):
            raise HTTPException(status_code=403, detail={
                "code": "PLAN_REQUIRED", "required": "pro", "current": user.plan,
                "message": "매일판은 PRO 이상 플랜에서 받을 수 있어요.", "upgrade_url": "/upgrade",
            })
        if not user.email:
            raise HTTPException(status_code=422, detail={"code": "NO_EMAIL", "message": "메일 주소가 없는 계정이에요."})
        if pref is None:
            pref = UserPreference(user_id=user.id)
            db.add(pref)
        if pref.daily_edition_at is None:
            pref.daily_edition_at = datetime.now(timezone.utc)
        tz = _valid_tz(body.timezone)
        if tz:
            pref.timezone = tz
    elif pref is not None:
        pref.daily_edition_at = None
    await db.commit()
    confirmed = None
    if body.enabled and _valid_tz(body.timezone):
        await _remember_tz(user.id)
        confirmed = True
    return await _state(db, user, pref, tz_confirmed=confirmed)


# ── 메일의 "매일판 끄기" 링크 ─────────────────────────────────────────────────

def _page(title: str, body: str) -> HTMLResponse:
    return HTMLResponse(
        f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title></head>
<body style="margin:0;padding:48px 20px;font-family:Arial,'Apple SD Gothic Neo','Malgun Gothic',sans-serif;color:#111;background:#fff;">
<div style="max-width:440px;margin:0 auto;"><div style="font-size:12px;letter-spacing:.18em;font-weight:700;color:#B3261E;">WEWANTPEACE</div>
<h1 style="font-size:24px;margin:10px 0 14px;">{html.escape(title)}</h1>{body}</div></body></html>""")


async def _find(db: AsyncSession, u: str, t: str) -> tuple[User | None, UserPreference | None]:
    from worker.daily.send import check_token
    try:
        uid = uuid.UUID(u)
    except ValueError:
        return None, None
    if not check_token(uid, t):
        return None, None
    user = await db.get(User, uid)
    if user is None:
        return None, None
    return user, await db.get(UserPreference, uid)


@router.get("/newsletter/daily/unsubscribe", response_class=HTMLResponse)
@limiter.limit("30/minute")
async def daily_unsubscribe_page(request: Request, response: Response, u: str = Query(..., max_length=64), t: str = Query(..., max_length=64),
                                 db: AsyncSession = Depends(get_db)):
    user, pref = await _find(db, u, t)
    if user is None:
        return _page("Link not valid · 링크가 맞지 않아요", "<p>Open WeWantPeace settings to change email options.<br>설정 화면에서 바꿀 수 있어요.</p>")
    if pref is None or pref.daily_edition_at is None:
        return _page("Daily edition is off · 매일판이 꺼져 있어요", "<p>You won't get the daily edition.<br>매일판을 보내지 않아요.</p>")
    action = f"/newsletter/daily/unsubscribe?u={html.escape(u)}&amp;t={html.escape(t)}"
    return _page("Turn off the daily edition? · 매일판을 끌까요?", f"""
<p style="line-height:1.6;">You'll still get the free weekly brief if you signed up for it.<br>주간 브리핑은 신청하셨다면 계속 받아요.</p>
<form method="post" action="{action}"><button type="submit" style="font-size:16px;padding:12px 18px;border:0;border-radius:4px;background:#111;color:#fff;cursor:pointer;">
Turn off · 끄기</button></form>""")


@router.post("/newsletter/daily/unsubscribe")
@limiter.limit("30/minute")
async def daily_unsubscribe(request: Request, response: Response, u: str = Query(..., max_length=64), t: str = Query(..., max_length=64),
                            db: AsyncSession = Depends(get_db)):
    user, pref = await _find(db, u, t)
    if user is None:
        raise HTTPException(status_code=404, detail="링크가 맞지 않아요")
    if pref is not None and pref.daily_edition_at is not None:
        pref.daily_edition_at = None
        await db.commit()
    if "text/html" in (request.headers.get("accept") or ""):
        return _page("Daily edition turned off · 매일판을 껐어요",
                     "<p>You can turn it back on in settings.<br>설정에서 언제든 다시 켤 수 있어요.</p>")
    return {"ok": True, "enabled": False}
