"""
/live/stream — 화면에 변화 신호를 바로 보내는 SSE(서버 보낸 이벤트) 통로.

- 신호는 짧다: {"type": "cluster" | "tension", ...}. 화면은 받으면 목록을 다시 불러온다.
- Railway 는 5분 동안 아무것도 안 오면 연결을 끊고, 한 요청은 최대 15분이다.
  그래서 20초마다 빈 신호(ping)를 보내고, 10분이 되면 서버가 먼저 닫는다.
  브라우저 EventSource 는 닫히면 retry(5초) 뒤 알아서 다시 붙는다.
- 화면의 기존 폴링(10분, 60초)은 그대로 남아 예비 역할을 한다.

/live/ticker — 화면 위 띠(티커)에 흐를 항목. 확인된 변화와 공지만 담는다.
- verified: 확인된 이슈(is_verified) 중 최근 24시간에 보도가 이어진 것
- correction: 관리자가 고친 기록(cluster_change_logs, reason=admin_edit) 최근 48시간
- notice: 상단 고정 공지 최근 14일 (영어 화면은 영어 제목이 있는 공지만)
누가 고쳤는지(updated_by)와 고치기 전·후 값은 내보내지 않는다.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Awaitable, Callable, Literal, Optional

from fastapi import APIRouter, Depends, Query, Request, Response
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.core.limiter import limiter
from backend.app.core.live import LiveBroker, get_broker
from backend.app.core.redis import get_redis
from backend.app.models.cluster_change_log import ClusterChangeLog
from backend.app.services.change_log import PUBLIC_CORRECTION_FIELDS
from backend.app.models.community import Post
from backend.app.models.issue_cluster import IssueCluster

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/live", tags=["live"])

HEARTBEAT_SEC = 20.0
MAX_STREAM_SEC = 600.0
RETRY_MS = 5000
KNOWN_KINDS = {"cluster", "tension", "notice"}
_KIND_RE = re.compile(r"^[a-z_]{1,20}$")


def _kind_of(data: str) -> str:
    try:
        kind = json.loads(data).get("type", "")
    except Exception:  # noqa: BLE001
        return "message"
    return kind if isinstance(kind, str) and _KIND_RE.match(kind) and kind in KNOWN_KINDS else "message"


def sse_event(kind: str, data: str) -> str:
    # data 안의 줄바꿈은 SSE 한 덩어리를 깨뜨리므로 공백으로 바꾼다
    safe = data.replace("\r", " ").replace("\n", " ")
    return f"event: {kind}\ndata: {safe}\n\n"


async def event_stream(
    broker: LiveBroker,
    *,
    heartbeat: float = HEARTBEAT_SEC,
    max_seconds: float = MAX_STREAM_SEC,
    is_disconnected: Optional[Callable[[], Awaitable[bool]]] = None,
):
    # 구독은 실제로 보내기 시작할 때 한다 — 시작도 못 하고 끊긴 연결이 대기열을 남기지 않게
    q = broker.subscribe()
    if q is None:
        yield f"retry: {RETRY_MS * 6}\nevent: busy\ndata: {{}}\n\n"
        return
    try:
        yield f"retry: {RETRY_MS}\n: connected\n\n"
        loop = asyncio.get_running_loop()
        end = loop.time() + max_seconds
        while True:
            remaining = end - loop.time()
            if remaining <= 0:
                yield "event: bye\ndata: {}\n\n"
                return
            try:
                data = await asyncio.wait_for(q.get(), timeout=min(heartbeat, remaining))
            except asyncio.TimeoutError:
                if is_disconnected is not None and await is_disconnected():
                    return
                yield ": ping\n\n"
                continue
            yield sse_event(_kind_of(data), data)
    finally:
        broker.unsubscribe(q)


@router.get("/stream")
@limiter.limit("30/minute")
async def live_stream(request: Request, response: Response):
    """변화 신호 스트림 (로그인 불필요, 내용 없는 신호만)."""
    return StreamingResponse(
        event_stream(get_broker(), is_disconnected=request.is_disconnected),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


# ── 티커 ─────────────────────────────────────────────────────────────────────

TICKER_CACHE_SEC = 30
VERIFIED_WINDOW = timedelta(hours=24)
CORRECTION_WINDOW = timedelta(hours=48)
NOTICE_WINDOW = timedelta(days=14)
MAX_VERIFIED, MAX_CORRECTIONS, MAX_NOTICES = 8, 3, 2
NOTICE_SLOT = 2  # 공지는 세 번째 자리에 끼운다 — 맨 앞은 늘 가장 새로운 확인 소식
_CORRECTION_FIELDS = PUBLIC_CORRECTION_FIELDS  # 장소·숫자·확인 상태 정정도 띠에 (12/13)


def _iso(dt: datetime) -> str:
    if dt.tzinfo is None:  # SQLite(테스트)는 시간대를 떼고 돌려준다
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()


def _public_cluster():
    # 피드와 같은 기준: 살아 있고, 비활성(severity 0) 처리되지 않았고, 신고로 보류되지 않은 것
    return (
        IssueCluster.is_active == True,  # noqa: E712
        IssueCluster.severity > 0,
        IssueCluster.is_flagged == False,  # noqa: E712
    )


def _title(c: IssueCluster, lang: str) -> str:
    return (c.title_ko or c.title) if lang == "ko" else c.title


async def build_ticker(db: AsyncSession, lang: str, now: Optional[datetime] = None) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    news: list[tuple[datetime, dict]] = []

    rows = await db.execute(
        select(IssueCluster)
        .where(IssueCluster.is_verified == True, IssueCluster.last_event_at >= now - VERIFIED_WINDOW, *_public_cluster())  # noqa: E712
        .order_by(IssueCluster.last_event_at.desc())
        .limit(MAX_VERIFIED)
    )
    for c in rows.scalars():
        news.append((c.last_event_at, {
            "kind": "verified", "id": str(c.id), "country_code": c.country_code,
            "title": _title(c, lang), "sources": max(c.independent_sources or 0, 1), "at": _iso(c.last_event_at),
        }))

    rows = await db.execute(
        select(ClusterChangeLog, IssueCluster)
        .join(IssueCluster, IssueCluster.id == ClusterChangeLog.cluster_id)
        .where(
            ClusterChangeLog.reason == "admin_edit",
            ClusterChangeLog.field.in_(_CORRECTION_FIELDS[lang]),
            ClusterChangeLog.created_at >= now - CORRECTION_WINDOW,
            *_public_cluster(),
        )
        .order_by(ClusterChangeLog.created_at.desc())
        .limit(MAX_CORRECTIONS * 4)
    )
    seen: set[str] = set()
    for log, c in rows.all():
        cid = str(c.id)
        if cid in seen or len(seen) >= MAX_CORRECTIONS:
            continue  # 한 이슈를 여러 칸 고쳐도 띠에는 한 번만
        seen.add(cid)
        field = "title" if log.field == "title_ko" else log.field
        news.append((log.created_at, {
            "kind": "correction", "id": cid, "country_code": c.country_code,
            "title": _title(c, lang), "field": field, "at": _iso(log.created_at),
        }))

    def _aware(dt: datetime) -> datetime:
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

    news.sort(key=lambda x: _aware(x[0]), reverse=True)
    items = [it for _, it in news]

    rows = await db.execute(
        select(Post)
        .where(Post.status == "active", Post.post_type == "notice", Post.is_pinned == True,  # noqa: E712
               Post.created_at >= now - NOTICE_WINDOW)
        .order_by(Post.created_at.desc())
        .limit(5)
    )
    notices = []
    for p in rows.scalars():
        title = p.title if lang == "ko" else p.title_en
        if title:
            notices.append({"kind": "notice", "id": str(p.id), "title": title, "at": _iso(p.created_at)})
    for k, n in enumerate(notices[:MAX_NOTICES]):
        items.insert(min(NOTICE_SLOT + k * 4, len(items)), n)
    return items


@router.get("/ticker")
@limiter.limit("60/minute")
async def live_ticker(
    request: Request,
    response: Response,
    lang: Literal["ko", "en"] = Query("en"),
    db: AsyncSession = Depends(get_db),
):
    """화면 위 띠에 흐를 항목 (로그인 불필요). 30초 캐시."""
    key = f"live:ticker:{lang}"
    redis = get_redis()
    try:
        cached = await redis.get(key)
        if cached:
            return json.loads(cached)
    except Exception as e:  # noqa: BLE001 — 캐시가 없어도 띠는 나와야 한다
        logger.debug("ticker cache read: %s", e)
    out = {"generated_at": _iso(datetime.now(timezone.utc)), "items": await build_ticker(db, lang)}
    try:
        await redis.set(key, json.dumps(out), ex=TICKER_CACHE_SEC)
    except Exception as e:  # noqa: BLE001
        logger.debug("ticker cache write: %s", e)
    return out
