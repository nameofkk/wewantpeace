"""
업무용 도구와 일정 가져오기 (요금제 개편 PRD H-3, H-4).

업무용(business)
  GET/PUT /me/sectors                관심 업종 (최대 8개, impact.py SECTOR_LABELS 의 키)
  GET     /impact/my-sectors         고른 업종의 영향 항목만 ("투자 조언 아님" 표시)
  GET     /business/export/stories.csv?days=30   CSV (최대 90일, 5,000줄)
  GET/POST /me/api-keys, DELETE /me/api-keys/{id}   상업용 API 키 (키 3개, 처음 한 번만 보여 줌, 해시만 저장)
  GET     /api/v1/stories, /api/v1/stories/{id}     상업용 API (X-API-Key, 하루 2,000회)
  GET/POST /me/webhooks, DELETE /me/webhooks/{id}, POST /me/webhooks/{id}/test   Slack·Teams 웹훅 (5개)
  POST    /business/broadcast        팀 전체 공지 (한 시간 3번)
Pro 이상
  GET/POST /me/calendar-feeds, POST /me/calendar-feeds/upload,
  POST /me/calendar-feeds/{id}/sync, DELETE /me/calendar-feeds/{id}   일정(ICS) 가져오기 (Pro 3개, 업무용 10개)
"""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

import structlog
from fastapi import APIRouter, Depends, File, Header, HTTPException, Query, Request, Response, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_current_user, get_db
from backend.app.core.entitlements import limit_detail, limits_for, plan_required_detail
from backend.app.core.limiter import limiter
from backend.app.core.redis import get_redis
from backend.app.models.pricing import ApiKey, CalendarFeed, TeamWebhook
from backend.app.models.user import User, UserPreference
from backend.app.services import business_export
from backend.app.services.webhooks import WebhookUrlError, build_payload, classify_webhook_url, post_webhook

router = APIRouter(tags=["business"])
logger = structlog.get_logger()

NOT_ADVICE = {
    "ko": "투자 조언이 아닙니다. 종목·매수·매도·가격 예측을 하지 않으며, 뉴스가 업종에 줄 수 있는 영향만 정리합니다.",
    "en": "Not investment advice. We do not name securities or predict prices; this only summarizes how news may affect sectors.",
}


def _need(user: User, ok: bool, need: str = "business") -> None:
    if not ok:
        raise HTTPException(403, detail=plan_required_detail(need, user.plan))


# ── 관심 업종 ────────────────────────────────────────────────────────────────

def _sector_keys() -> list[str]:
    from backend.app.routers.impact import SECTOR_LABELS
    return list(SECTOR_LABELS["en"].keys())


class SectorsBody(BaseModel):
    sectors: list[str] = Field(default_factory=list)


@router.get("/me/sectors")
async def get_sectors(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from backend.app.routers.impact import SECTOR_LABELS
    pref = (await db.execute(select(UserPreference).where(UserPreference.user_id == current_user.id))).scalar_one_or_none()
    return {"sectors": list((pref.sectors if pref else None) or []), "max": limits_for(current_user.plan).sectors,
            "choices": [{"key": k, "label_en": SECTOR_LABELS["en"][k], "label_ko": SECTOR_LABELS["ko"].get(k, k)}
                        for k in _sector_keys()]}


@router.put("/me/sectors")
async def put_sectors(body: SectorsBody, current_user: User = Depends(get_current_user),
                      db: AsyncSession = Depends(get_db)):
    mx = limits_for(current_user.plan).sectors
    _need(current_user, mx > 0)
    valid = set(_sector_keys())
    picked = [s for s in dict.fromkeys(body.sectors) if s in valid]
    if len(picked) > mx:
        raise HTTPException(403, detail=limit_detail("sectors", mx, current_user.plan))
    pref = (await db.execute(select(UserPreference).where(UserPreference.user_id == current_user.id))).scalar_one_or_none()
    if not pref:
        pref = UserPreference(user_id=current_user.id)
        db.add(pref)
    pref.sectors = picked
    await db.flush()
    return {"sectors": picked, "max": mx}


@router.get("/impact/my-sectors")
async def my_sectors(
    lang: Optional[str] = Query(None),
    home_country: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    _need(current_user, limits_for(current_user.plan).sector_analysis)
    from backend.app.routers.impact import get_sector_overview
    pref = (await db.execute(select(UserPreference).where(UserPreference.user_id == current_user.id))).scalar_one_or_none()
    picked = list((pref.sectors if pref else None) or [])
    overview = await get_sector_overview(user=current_user, db=db, lang=lang, home_country=home_country)
    data = overview.model_dump() if hasattr(overview, "model_dump") else dict(overview)
    if picked:
        data["sectors"] = [s for s in data.get("sectors", []) if s.get("sector_key") in picked]
    data["picked"] = picked
    out_lang = "ko" if (lang or (pref.language if pref else "en")) == "ko" else "en"
    data["disclaimer"] = NOT_ADVICE[out_lang]
    from backend.app.core.data_licenses import imf_commercial_permitted
    if not imf_commercial_permitted():
        # IMF 서면 허락 전: 교역 숫자를 업무용 결과물에서 뺀다 (PRD P0-5)
        for s in data.get("sectors", []):
            s["trade_volume_usd"] = None
            s["export_usd"] = None
            s["import_usd"] = None
        data["trade_figures"] = "withheld_pending_permission"
    return data


# ── CSV 내보내기 ─────────────────────────────────────────────────────────────

@router.get("/business/export/stories.csv")
@limiter.limit("30/hour")
async def export_csv(
    request: Request, response: Response,
    days: int = Query(30, ge=1, le=90),
    country: Optional[str] = Query(None, max_length=4),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    lim = limits_for(current_user.plan)
    _need(current_user, lim.export_days > 0)
    days = min(days, lim.export_days)
    now = datetime.now(timezone.utc)
    rows = await business_export.export_rows(db, now - timedelta(days=days), now, country=country,
                                             limit=lim.export_rows)
    body = business_export.to_csv(rows)
    fname = f"wewantpeace-stories-{now.strftime('%Y%m%d')}-{days}d.csv"
    return Response(content="﻿" + body, media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{fname}"', "Cache-Control": "no-store"})


# ── 상업용 API 키 ────────────────────────────────────────────────────────────

KEY_PREFIX = "wwp_"


def hash_key(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def _key_out(k: ApiKey) -> dict:
    return {"id": k.id, "name": k.name, "prefix": k.prefix,
            "created_at": k.created_at.isoformat() if k.created_at else None,
            "last_used_at": k.last_used_at.isoformat() if k.last_used_at else None}


@router.get("/me/api-keys")
async def list_keys(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(ApiKey).where(ApiKey.user_id == current_user.id, ApiKey.revoked_at.is_(None))
                             .order_by(ApiKey.id))).scalars().all()
    lim = limits_for(current_user.plan)
    return {"items": [_key_out(k) for k in rows], "limit": lim.api_keys, "daily_requests": lim.api_daily_requests}


class KeyBody(BaseModel):
    name: Optional[str] = Field(None, max_length=80)


@router.post("/me/api-keys", status_code=201)
@limiter.limit("10/hour")
async def create_key(request: Request, response: Response, body: KeyBody, current_user: User = Depends(get_current_user),
                     db: AsyncSession = Depends(get_db)):
    lim = limits_for(current_user.plan)
    _need(current_user, lim.api_keys > 0)
    n = (await db.execute(select(func.count()).select_from(ApiKey)
                          .where(ApiKey.user_id == current_user.id, ApiKey.revoked_at.is_(None)))).scalar() or 0
    if n >= lim.api_keys:
        raise HTTPException(403, detail=limit_detail("keys", lim.api_keys, current_user.plan))
    raw = KEY_PREFIX + secrets.token_urlsafe(32)
    k = ApiKey(user_id=current_user.id, name=(body.name or "").strip() or None, prefix=raw[:8], key_hash=hash_key(raw))
    db.add(k)
    await db.flush()
    out = _key_out(k)
    out["key"] = raw  # 처음 한 번만
    return out


@router.delete("/me/api-keys/{key_id}", status_code=204)
async def revoke_key(key_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    k = await db.get(ApiKey, key_id)
    if not k or k.user_id != current_user.id:
        raise HTTPException(404, detail="not_found")
    k.revoked_at = datetime.now(timezone.utc)
    await db.flush()


async def api_key_user(
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not x_api_key or not x_api_key.startswith(KEY_PREFIX) or len(x_api_key) > 100:
        raise HTTPException(401, detail={"code": "API_KEY_REQUIRED"})
    k = (await db.execute(select(ApiKey).where(ApiKey.key_hash == hash_key(x_api_key)))).scalar_one_or_none()
    if not k or k.revoked_at is not None:
        raise HTTPException(401, detail={"code": "API_KEY_INVALID"})
    user = await db.get(User, k.user_id)
    lim = limits_for(user.plan if user else "free")
    if not user or lim.api_keys <= 0:
        raise HTTPException(403, detail=plan_required_detail("business", user.plan if user else "free"))
    now = datetime.now(timezone.utc)
    redis = get_redis()
    if redis is not None:
        key = f"api:quota:{k.id}:{now.strftime('%Y%m%d')}"
        try:
            used = await redis.incr(key)
            if used == 1:
                await redis.expire(key, 2 * 86400)
        except Exception:
            used = 0  # Redis 가 없으면 한도 없이 (로그만)
            logger.warning("api_quota_redis_unavailable")
        if used > lim.api_daily_requests:
            raise HTTPException(429, detail={"code": "API_DAILY_LIMIT", "limit": lim.api_daily_requests})
    k.last_used_at = now
    await db.flush()
    return user


def _api_envelope(items: list[dict]) -> dict:
    return {"items": items, "attribution": business_export.ATTRIBUTION, "terms": business_export.TERMS_URL}


@router.get("/api/v1/stories")
async def api_stories(
    since: Optional[datetime] = Query(None),
    country: Optional[str] = Query(None, max_length=4),
    limit: int = Query(100, ge=1, le=500),
    user: User = Depends(api_key_user),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    floor = now - timedelta(days=limits_for(user.plan).export_days or 90)
    start = max(floor, since if (since and since.tzinfo) else (since.replace(tzinfo=timezone.utc) if since else now - timedelta(days=1)))
    rows = await business_export.export_rows(db, start, now, country=country, limit=limit)
    return _api_envelope(rows)


@router.get("/api/v1/stories/{story_id}")
async def api_story(story_id: str, user: User = Depends(api_key_user), db: AsyncSession = Depends(get_db)):
    import uuid as _uuid
    try:
        sid = _uuid.UUID(story_id)
    except ValueError:
        raise HTTPException(404, detail="not_found")
    now = datetime.now(timezone.utc)
    rows = await business_export.export_rows(db, now - timedelta(days=90), now, story_id=sid, limit=1,
                                             verified_only=False)
    if not rows:
        raise HTTPException(404, detail="not_found")
    return _api_envelope(rows)


# ── 웹훅 ─────────────────────────────────────────────────────────────────────

def _hook_out(h: TeamWebhook) -> dict:
    # 주소 전체는 비밀번호 같은 값이라 끝 6자만 보여 준다
    return {"id": h.id, "kind": h.kind, "label": h.label, "url_hint": "…" + (h.url or "")[-6:],
            "last_status": h.last_status, "created_at": h.created_at.isoformat() if h.created_at else None}


@router.get("/me/webhooks")
async def list_hooks(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(TeamWebhook).where(TeamWebhook.user_id == current_user.id)
                             .order_by(TeamWebhook.id))).scalars().all()
    return {"items": [_hook_out(h) for h in rows], "limit": limits_for(current_user.plan).team_webhooks}


class HookBody(BaseModel):
    url: str = Field(..., max_length=600)
    label: Optional[str] = Field(None, max_length=80)


@router.post("/me/webhooks", status_code=201)
@limiter.limit("20/hour")
async def add_hook(request: Request, response: Response, body: HookBody, current_user: User = Depends(get_current_user),
                   db: AsyncSession = Depends(get_db)):
    lim = limits_for(current_user.plan)
    _need(current_user, lim.team_webhooks > 0)
    try:
        kind = classify_webhook_url(body.url)
    except WebhookUrlError as e:
        raise HTTPException(422, detail={"code": "WEBHOOK_URL_NOT_ALLOWED", "reason": str(e)})
    n = (await db.execute(select(func.count()).select_from(TeamWebhook)
                          .where(TeamWebhook.user_id == current_user.id))).scalar() or 0
    if n >= lim.team_webhooks:
        raise HTTPException(403, detail=limit_detail("webhooks", lim.team_webhooks, current_user.plan))
    h = TeamWebhook(user_id=current_user.id, kind=kind, url=body.url.strip(), label=(body.label or "").strip() or None)
    db.add(h)
    await db.flush()
    return _hook_out(h)


@router.delete("/me/webhooks/{hook_id}", status_code=204)
async def delete_hook(hook_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    h = await db.get(TeamWebhook, hook_id)
    if not h or h.user_id != current_user.id:
        raise HTTPException(404, detail="not_found")
    await db.delete(h)
    await db.flush()


@router.post("/me/webhooks/{hook_id}/test")
@limiter.limit("10/hour")
async def test_hook(request: Request, response: Response, hook_id: int, current_user: User = Depends(get_current_user),
                    db: AsyncSession = Depends(get_db)):
    import asyncio
    h = await db.get(TeamWebhook, hook_id)
    if not h or h.user_id != current_user.id:
        raise HTTPException(404, detail="not_found")
    _need(current_user, limits_for(current_user.plan).team_webhooks > 0)
    payload = build_payload(h.kind, "WeWantPeace test", ["This is a test message from WeWantPeace."], None)
    h.last_status = await asyncio.to_thread(post_webhook, h.url, payload)
    await db.flush()
    return {"status": h.last_status}


# ── 팀 전체 공지 ─────────────────────────────────────────────────────────────

class BroadcastBody(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)


@router.post("/business/broadcast")
@limiter.limit("3/hour")
async def broadcast(request: Request, response: Response, body: BroadcastBody, current_user: User = Depends(get_current_user),
                    db: AsyncSession = Depends(get_db)):
    lim = limits_for(current_user.plan)
    _need(current_user, lim.team_recipients > 0 or lim.team_webhooks > 0)
    msg = body.message.strip()
    if not msg:
        raise HTTPException(422, detail={"code": "EMPTY"})
    from backend.app.services.team_alerts import send_to_team
    result = await send_to_team(db, current_user, "", [], None, broadcast_message=msg)
    return {"status": "ok", **result}


# ── 일정(ICS) 가져오기 ───────────────────────────────────────────────────────

def _feed_out(f: CalendarFeed) -> dict:
    return {"id": f.id, "label": f.label, "kind": "url" if f.url else "file",
            "url_host": (f.url or "").split("/")[2] if f.url else None,
            "last_synced_at": f.last_synced_at.isoformat() if f.last_synced_at else None,
            "last_status": f.last_status, "event_count": f.event_count}


async def _feed_slot(db: AsyncSession, user: User) -> None:
    lim = limits_for(user.plan)
    _need(user, lim.calendar_feeds > 0, "pro")
    n = (await db.execute(select(func.count()).select_from(CalendarFeed)
                          .where(CalendarFeed.user_id == user.id))).scalar() or 0
    if n >= lim.calendar_feeds:
        raise HTTPException(403, detail=limit_detail("feeds", lim.calendar_feeds, user.plan))


@router.get("/me/calendar-feeds")
async def list_feeds(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(CalendarFeed).where(CalendarFeed.user_id == current_user.id)
                             .order_by(CalendarFeed.id))).scalars().all()
    return {"items": [_feed_out(f) for f in rows], "limit": limits_for(current_user.plan).calendar_feeds}


class FeedBody(BaseModel):
    url: str = Field(..., max_length=1000)
    label: Optional[str] = Field(None, max_length=80)


@router.post("/me/calendar-feeds", status_code=201)
@limiter.limit("10/hour")
async def add_feed(request: Request, response: Response, body: FeedBody, current_user: User = Depends(get_current_user),
                   db: AsyncSession = Depends(get_db)):
    from backend.app.services.calendar_import import FeedUrlError, normalize_feed_url, sync_feed
    await _feed_slot(db, current_user)
    try:
        url = normalize_feed_url(body.url)
    except FeedUrlError as e:
        raise HTTPException(422, detail={"code": "FEED_URL_NOT_ALLOWED", "reason": str(e)})
    f = CalendarFeed(user_id=current_user.id, url=url, label=(body.label or "").strip() or None)
    db.add(f)
    await db.flush()
    result = await sync_feed(db, f)
    return {"feed": _feed_out(f), "result": result}


@router.post("/me/calendar-feeds/upload", status_code=201)
@limiter.limit("10/hour")
async def upload_feed(request: Request, response: Response, file: UploadFile = File(...), current_user: User = Depends(get_current_user),
                      db: AsyncSession = Depends(get_db)):
    from backend.app.services.calendar_import import MAX_BYTES, sync_feed
    await _feed_slot(db, current_user)
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, detail={"code": "FILE_TOO_LARGE", "max_bytes": MAX_BYTES})
    text = data.decode("utf-8", errors="replace")
    if "BEGIN:VCALENDAR" not in text.upper():
        raise HTTPException(422, detail={"code": "NOT_ICS"})
    label = (file.filename or "")[:80] or None
    f = CalendarFeed(user_id=current_user.id, url=None, label=label)
    db.add(f)
    await db.flush()
    result = await sync_feed(db, f, text=text)
    return {"feed": _feed_out(f), "result": result}


@router.post("/me/calendar-feeds/{feed_id}/sync")
@limiter.limit("20/hour")
async def resync_feed(request: Request, response: Response, feed_id: int, current_user: User = Depends(get_current_user),
                      db: AsyncSession = Depends(get_db)):
    from backend.app.services.calendar_import import sync_feed
    f = await db.get(CalendarFeed, feed_id)
    if not f or f.user_id != current_user.id:
        raise HTTPException(404, detail="not_found")
    if not f.url:
        raise HTTPException(409, detail={"code": "FILE_FEED", "message": "올린 파일은 다시 올려 주세요."})
    result = await sync_feed(db, f)
    return {"feed": _feed_out(f), "result": result}


@router.delete("/me/calendar-feeds/{feed_id}", status_code=204)
async def delete_feed(feed_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from backend.app.services.calendar_import import remove_feed
    f = await db.get(CalendarFeed, feed_id)
    if not f or f.user_id != current_user.id:
        raise HTTPException(404, detail="not_found")
    await remove_feed(db, f)
