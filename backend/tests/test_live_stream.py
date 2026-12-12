"""
실시간 반영(SSE): 워커 신호 → Redis 채널 → 서버 중계기(프로세스당 구독 1개) → 연결된 화면들.
"""
import asyncio
import json
from unittest.mock import AsyncMock, MagicMock

import fakeredis
import pytest

from backend.app.core import live
from backend.app.core.live import LIVE_CHANNEL, LiveBroker, publish_live
from backend.app.routers.live import _kind_of, event_stream, sse_event


async def test_publish_live_sends_json_to_channel(redis_mock):
    ps = redis_mock.pubsub()
    await ps.subscribe(LIVE_CHANNEL)
    await ps.get_message(timeout=1)  # 구독 확인 메시지
    assert await publish_live(redis_mock, "cluster", id="abc", country_code="LB", verified=True) is True
    msg = None
    for _ in range(20):
        msg = await ps.get_message(ignore_subscribe_messages=True, timeout=0.1)
        if msg:
            break
    data = json.loads(msg["data"])
    assert data["type"] == "cluster" and data["id"] == "abc" and data["verified"] is True and "ts" in data
    await ps.aclose()


async def test_publish_live_never_raises():
    broken = MagicMock()
    broken.publish = AsyncMock(side_effect=ConnectionError("redis down"))
    assert await publish_live(broken, "tension", country_code="RS") is False


async def _wait_for(cond, timeout=2.0):
    loop = asyncio.get_running_loop()
    end = loop.time() + timeout
    while not cond():
        if loop.time() > end:
            raise AssertionError("timeout")
        await asyncio.sleep(0.02)


async def test_broker_fans_out_one_subscription_to_many_connections():
    r = fakeredis.aioredis.FakeRedis(decode_responses=True)
    broker = LiveBroker(lambda: r, poll_timeout=0.05)
    q1, q2 = broker.subscribe(), broker.subscribe()
    try:
        await _wait_for(lambda: broker._task is not None)
        # 중계기가 구독을 마칠 때까지 신호를 보낸다
        got = None
        for _ in range(40):
            await r.publish(LIVE_CHANNEL, '{"type":"cluster","id":"x"}')
            try:
                got = await asyncio.wait_for(q1.get(), timeout=0.05)
                break
            except asyncio.TimeoutError:
                continue
        assert got == '{"type":"cluster","id":"x"}'
        assert (await asyncio.wait_for(q2.get(), timeout=1)) == got
        broker.unsubscribe(q1)
        assert broker.subscriber_count == 1
    finally:
        await broker.close()
        await r.aclose()


def test_slow_connection_drops_oldest_signal(monkeypatch):
    monkeypatch.setattr(live, "SUBSCRIBER_QUEUE_MAX", 2)
    broker = LiveBroker(lambda: None)
    q = asyncio.Queue(maxsize=2)
    broker._subs.add(q)
    for i in range(3):
        broker._fan_out(str(i))
    assert [q.get_nowait(), q.get_nowait()] == ["1", "2"]


async def test_connection_cap(monkeypatch):
    monkeypatch.setattr(live, "MAX_SUBSCRIBERS", 1)
    r = fakeredis.aioredis.FakeRedis(decode_responses=True)
    broker = LiveBroker(lambda: r, poll_timeout=0.05)
    try:
        assert broker.subscribe() is not None
        assert broker.subscribe() is None
    finally:
        await broker.close()
        await r.aclose()


class _FakeBroker:
    def __init__(self, full=False):
        self.q = asyncio.Queue()
        self.full = full
        self.unsubscribed = False

    def subscribe(self):
        return None if self.full else self.q

    def unsubscribe(self, q):
        self.unsubscribed = True


async def test_stream_sends_retry_events_heartbeat_and_closes():
    b = _FakeBroker()
    gen = event_stream(b, heartbeat=0.05, max_seconds=0.4)
    first = await gen.__anext__()
    assert first.startswith("retry: 5000\n")
    await b.q.put('{"type":"tension","country_code":"LB"}')
    assert await gen.__anext__() == 'event: tension\ndata: {"type":"tension","country_code":"LB"}\n\n'
    assert await gen.__anext__() == ": ping\n\n"  # 20초(여기선 0.05초)마다 빈 신호로 연결 유지
    rest = [chunk async for chunk in gen]
    assert rest[-1] == "event: bye\ndata: {}\n\n"  # 최대 시간이 되면 서버가 먼저 닫는다
    assert b.unsubscribed


async def test_stream_stops_on_disconnect_and_unsubscribes():
    b = _FakeBroker()
    gen = event_stream(b, heartbeat=0.02, max_seconds=5, is_disconnected=AsyncMock(return_value=True))
    chunks = [c async for c in gen]
    assert len(chunks) == 1 and b.unsubscribed


async def test_stream_busy_when_full():
    chunks = [c async for c in event_stream(_FakeBroker(full=True))]
    assert "event: busy" in chunks[0]


def test_unknown_kind_and_newlines_are_neutralised():
    assert _kind_of('{"type":"<script>"}') == "message"
    assert _kind_of("not json") == "message"
    assert _kind_of('{"type":"cluster"}') == "cluster"
    assert sse_event("message", "a\nb\rc") == "event: message\ndata: a b c\n\n"


def test_route_registered():
    from backend.app.main import app
    assert any(getattr(r, "path", "") == "/live/stream" for r in app.routes)
