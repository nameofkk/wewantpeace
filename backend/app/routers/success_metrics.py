"""성공 지표(PRD 11장) — 관리자 조회 API + 주간 메일 열람 픽셀.

- GET /admin/metrics/success              주 단위 지표 (관리자만, 읽기만)
- GET /admin/metrics/success/definitions  지표 정의와 화면이 보내야 할 이벤트 목록 (관리자만)
- GET /metrics/weekly/{week_key}/open.gif 주간 메일 열람 기록용 1x1 투명 이미지 (공개)

화면 이벤트는 새 창구 없이 이미 있는 POST /me/events 로 받는다 (services/success_metrics.py 참고).
"""
from __future__ import annotations

import base64
import re
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_db, require_admin
from backend.app.core.limiter import limiter
from backend.app.core.redis import get_redis
from backend.app.models.app_event import AppEvent
from backend.app.models.user import User
from backend.app.services.success_metrics import (
    DEFINITIONS, EV_EMAIL_OPEN, MAX_WEEKS, compute_success_metrics,
)

router = APIRouter(tags=["success-metrics"])

_WEEK_RE = re.compile(r"^\d{4}-W\d{2}$")
# 1x1 투명 GIF
_PIXEL = base64.b64decode("R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7")
_NO_CACHE = {"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0", "Pragma": "no-cache"}


@router.get("/admin/metrics/success")
async def success_metrics(
    weeks: int = Query(8, ge=1, le=MAX_WEEKS),
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await compute_success_metrics(db, datetime.now(timezone.utc), weeks)


@router.get("/admin/metrics/success/definitions")
async def success_metric_definitions(admin: User = Depends(require_admin)):
    return DEFINITIONS


@router.get("/metrics/weekly/{week_key}/open.gif")
@limiter.limit("120/minute")
async def weekly_open_pixel(
    request: Request, response: Response, week_key: str,
    t: str = Query("", max_length=80),
    db: AsyncSession = Depends(get_db),
):
    """메일이 열리면 이 이미지를 불러온다. 받는 사람 토큰 앞 12자(rid)만 남긴다(메일 주소는 남기지 않음).

    같은 사람이 여러 번 열어도 Redis 로 한 번만 적재한다. Redis 가 안 되면 그냥 적재하고,
    집계할 때 rid 로 중복을 걸러낸다. 무슨 일이 있어도 이미지는 돌려준다(메일 화면이 깨지면 안 됨).
    """
    rid = re.sub(r"[^0-9a-zA-Z]", "", t)[:12]
    if _WEEK_RE.match(week_key) and rid:
        first = True
        try:
            r = get_redis()
            key = f"metrics:open:{week_key}"
            first = bool(await r.sadd(key, rid))
            await r.expire(key, 60 * 60 * 24 * 60)
        except Exception:
            pass
        if first:
            try:
                db.add(AppEvent(name=EV_EMAIL_OPEN, props={"week": week_key, "rid": rid}, platform="email"))
                await db.flush()
            except Exception:
                pass
    return Response(content=_PIXEL, media_type="image/gif", headers=_NO_CACHE)
