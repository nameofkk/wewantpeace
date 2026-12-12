"""
/live/stream — 화면에 변화 신호를 바로 보내는 SSE(서버 보낸 이벤트) 통로.

- 신호는 짧다: {"type": "cluster" | "tension", ...}. 화면은 받으면 목록을 다시 불러온다.
- Railway 는 5분 동안 아무것도 안 오면 연결을 끊고, 한 요청은 최대 15분이다.
  그래서 20초마다 빈 신호(ping)를 보내고, 10분이 되면 서버가 먼저 닫는다.
  브라우저 EventSource 는 닫히면 retry(5초) 뒤 알아서 다시 붙는다.
- 화면의 기존 폴링(10분, 60초)은 그대로 남아 예비 역할을 한다.
"""
from __future__ import annotations

import asyncio
import json
import re
from typing import Awaitable, Callable, Optional

from fastapi import APIRouter, Request, Response
from fastapi.responses import StreamingResponse

from backend.app.core.limiter import limiter
from backend.app.core.live import LiveBroker, get_broker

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
