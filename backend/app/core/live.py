"""
실시간 반영: 워커 → Redis 채널 → 서버(SSE) → 화면.

- 워커는 중요한 변화가 생기면 publish_live() 로 짧은 신호만 보낸다 (이슈 id, 나라 등).
  화면은 신호를 받으면 해당 목록을 다시 불러온다. 내용 자체는 기존 API 가 그대로 준다.
- 서버는 프로세스마다 Redis 구독을 하나만 두고(LiveBroker), 연결된 화면 수만큼 나눠 준다.
  공용 Redis 클라이언트는 socket_timeout=2 라 구독을 오래 붙잡지 못해서, 구독용 연결은 따로 만든다.
- 신호를 못 보내도 수집·처리는 계속돼야 하므로 publish_live 는 예외를 밖으로 내지 않는다.
  화면의 기존 폴링이 예비로 남아 있다.
"""
from __future__ import annotations

import asyncio
import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

LIVE_CHANNEL = "live:events"
SUBSCRIBER_QUEUE_MAX = 50      # 느린 연결 하나가 메모리를 잡아먹지 않게
MAX_SUBSCRIBERS = 2000         # uvicorn 프로세스 하나가 감당할 연결 상한


async def publish_live(redis, kind: str, **data) -> bool:
    """변화 신호 하나를 보낸다. 실패해도 False 만 돌려주고 끝."""
    try:
        payload = {"type": kind, "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), **data}
        await redis.publish(LIVE_CHANNEL, json.dumps(payload, ensure_ascii=False, default=str))
        return True
    except Exception as e:  # noqa: BLE001 — 신호 실패가 파이프라인을 멈추면 안 된다
        logger.warning("live 신호 전송 실패 (무시): %s", e)
        return False


class LiveBroker:
    """Redis 구독 하나를 여러 SSE 연결에 나눠 주는 중계기 (프로세스당 하나)."""

    def __init__(self, redis_factory, channel: str = LIVE_CHANNEL, poll_timeout: float = 1.0):
        self._redis_factory = redis_factory
        self._channel = channel
        self._poll_timeout = poll_timeout
        self._subs: set[asyncio.Queue] = set()
        self._task: asyncio.Task | None = None

    @property
    def subscriber_count(self) -> int:
        return len(self._subs)

    def subscribe(self) -> asyncio.Queue | None:
        """새 연결용 대기열. 상한을 넘으면 None (서버가 503 으로 답한다)."""
        if len(self._subs) >= MAX_SUBSCRIBERS:
            return None
        q: asyncio.Queue = asyncio.Queue(maxsize=SUBSCRIBER_QUEUE_MAX)
        self._subs.add(q)
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._run())
        return q

    def unsubscribe(self, q: asyncio.Queue) -> None:
        self._subs.discard(q)

    def _fan_out(self, data: str) -> None:
        for q in list(self._subs):
            if q.full():
                # 못 따라오는 연결은 가장 오래된 신호를 버린다. 화면은 어차피 목록을 다시 불러온다.
                try:
                    q.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            q.put_nowait(data)

    async def _run(self) -> None:
        backoff = 1.0
        while self._subs:
            pubsub = None
            try:
                redis = self._redis_factory()
                pubsub = redis.pubsub()
                await pubsub.subscribe(self._channel)
                backoff = 1.0
                while self._subs:
                    msg = await pubsub.get_message(ignore_subscribe_messages=True, timeout=self._poll_timeout)
                    if msg and msg.get("type") == "message":
                        data = msg.get("data")
                        if isinstance(data, bytes):
                            data = data.decode("utf-8", "replace")
                        self._fan_out(str(data))
            except asyncio.CancelledError:
                raise
            except Exception as e:  # noqa: BLE001 — Redis 가 잠깐 끊겨도 다시 붙는다
                logger.warning("live 구독 끊김, %.0f초 뒤 다시 연결: %s", backoff, e)
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 30.0)
            finally:
                if pubsub is not None:
                    try:
                        await pubsub.unsubscribe(self._channel)
                        await pubsub.aclose()
                    except Exception:  # noqa: BLE001
                        pass

    async def close(self) -> None:
        self._subs.clear()
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except (asyncio.CancelledError, Exception):  # noqa: BLE001
                pass
        self._task = None


_pubsub_client = None
_broker: LiveBroker | None = None


def _pubsub_redis():
    """구독 전용 연결 — 읽기 대기 시간 제한 없음 (공용 클라이언트는 2초)."""
    global _pubsub_client
    if _pubsub_client is None:
        import redis.asyncio as aioredis
        from backend.app.core.config import settings
        _pubsub_client = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=None,
            health_check_interval=30,
        )
    return _pubsub_client


def get_broker() -> LiveBroker:
    global _broker
    if _broker is None:
        _broker = LiveBroker(_pubsub_redis)
    return _broker


async def close_broker() -> None:
    global _broker, _pubsub_client
    if _broker is not None:
        await _broker.close()
        _broker = None
    if _pubsub_client is not None:
        try:
            await _pubsub_client.aclose()
        except Exception:  # noqa: BLE001
            pass
        _pubsub_client = None
