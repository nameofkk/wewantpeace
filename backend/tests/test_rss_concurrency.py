"""
RSS 수집 속도 개선 테스트.
- 피드 동시 받아오기 (collect_all)
- 바뀐 피드만 받기 (ETag / Last-Modified, 304)
- AI 묶음 분류 대기열 (수집 태스크가 AI 페이싱을 기다리지 않게)
"""
import asyncio
import time
import uuid
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from worker.collector.rss_collector import FeedFetch, RSSCollector, RSSCollectResult

RSS_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Test</title>
<item><guid>https://example.org/a</guid><title>Missile strike reported near the border today</title>
<link>https://example.org/a</link>
<description>Officials confirmed several missile strikes on infrastructure near the border on Tuesday.</description>
</item></channel></rss>"""


def _client(handler) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=True)


class TestFetchFeed:
    async def test_200_parses_and_keeps_validators(self, redis_mock):
        def handler(request):
            return httpx.Response(200, content=RSS_XML, headers={
                "ETag": '"v1"', "Last-Modified": "Tue, 01 Dec 2026 10:00:00 GMT",
                "Content-Type": "application/rss+xml",
            })

        async with _client(handler) as client:
            fetched = await RSSCollector().fetch_feed(client, 7, "https://example.org/feed", redis=redis_mock)

        assert not fetched.error_kind and not fetched.not_modified
        assert len(fetched.parsed.entries) == 1
        assert fetched.parsed.status == 200
        assert fetched.parsed.href == "https://example.org/feed"
        assert fetched.etag == '"v1"'
        assert fetched.modified == "Tue, 01 Dec 2026 10:00:00 GMT"

    async def test_sends_validators_and_handles_304(self, redis_mock):
        await redis_mock.set("rss:etag:7", '"v1"')
        await redis_mock.set("rss:modified:7", "Tue, 01 Dec 2026 10:00:00 GMT")
        seen = {}

        def handler(request):
            seen.update(request.headers)
            return httpx.Response(304)

        async with _client(handler) as client:
            fetched = await RSSCollector().fetch_feed(client, 7, "https://example.org/feed", redis=redis_mock)

        assert seen.get("if-none-match") == '"v1"'
        assert seen.get("if-modified-since") == "Tue, 01 Dec 2026 10:00:00 GMT"
        assert fetched.not_modified is True

    async def test_timeout_is_reported_as_timeout(self, redis_mock):
        def handler(request):
            raise httpx.ReadTimeout("slow", request=request)

        async with _client(handler) as client:
            fetched = await RSSCollector().fetch_feed(client, 7, "https://example.org/feed", redis=redis_mock)

        assert fetched.error_kind == "timeout"

    async def test_http_error_does_not_store_validators(self, redis_mock):
        def handler(request):
            return httpx.Response(404, content=b"<html>gone</html>", headers={"ETag": '"x"'})

        # 예전 feedparser 방식으로 다시 받아도 404 → httpx 결과(404)를 그대로 쓴다
        still_404 = FeedFetch(parsed={"status": 404, "entries": []})
        with patch.object(RSSCollector, "_fetch_with_feedparser", AsyncMock(return_value=still_404)) as alt:
            async with _client(handler) as client:
                fetched = await RSSCollector().fetch_feed(client, 7, "https://example.org/feed", redis=redis_mock)

        alt.assert_awaited_once_with("https://example.org/feed")
        assert fetched.parsed.status == 404
        assert fetched.etag == ""

    async def test_404_from_httpx_falls_back_to_feedparser(self, redis_mock):
        """UN News 처럼 httpx 요청에만 404 를 주는 사이트: 예전 방식이 되면 그 결과를 쓴다 (2026-12-17)."""
        def handler(request):
            return httpx.Response(404, content=b"<html>not found</html>")

        import feedparser
        ok = FeedFetch(parsed=feedparser.parse(RSS_XML))
        ok.parsed["status"] = 200
        with patch.object(RSSCollector, "_fetch_with_feedparser", AsyncMock(return_value=ok)) as alt:
            async with _client(handler) as client:
                fetched = await RSSCollector().fetch_feed(client, 7, "https://example.org/feed", redis=redis_mock)

        alt.assert_awaited_once()
        assert not fetched.error_kind
        assert fetched.parsed["status"] == 200
        assert len(fetched.parsed.entries) == 1

    async def test_200_does_not_call_feedparser(self, redis_mock):
        def handler(request):
            return httpx.Response(200, content=RSS_XML, headers={"Content-Type": "application/rss+xml"})

        with patch.object(RSSCollector, "_fetch_with_feedparser", AsyncMock()) as alt:
            async with _client(handler) as client:
                await RSSCollector().fetch_feed(client, 7, "https://example.org/feed", redis=redis_mock)

        alt.assert_not_awaited()


class TestCollectFeedWithPrefetch:
    def _channel(self):
        return SimpleNamespace(id=3, feed_url="https://example.org/feed", display_name="Test")

    async def test_not_modified_collects_nothing_without_error(self, redis_mock):
        await redis_mock.set("rss:consecutive_errors:3", "4")
        result = await RSSCollector().collect_feed(
            self._channel(), MagicMock(), redis=redis_mock, fetched=FeedFetch(not_modified=True),
        )
        assert result.collected == 0 and result.errors == []
        assert await redis_mock.get("rss:consecutive_errors:3") is None  # 정상 응답으로 본다

    async def test_timeout_counts_as_error(self, redis_mock):
        collector = RSSCollector()
        collector._track_error = AsyncMock()
        result = await collector.collect_feed(
            self._channel(), MagicMock(), redis=redis_mock,
            fetched=FeedFetch(error="피드 타임아웃 (30s): x", error_kind="timeout"),
        )
        assert result.errors == ["피드 타임아웃 (30s): x"]
        collector._track_error.assert_awaited_once()
        assert collector._track_error.await_args.args[3] == "timeout"


class _FakeSession:
    def __init__(self):
        self.autoflush = True

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def flush(self):
        pass

    async def commit(self):
        pass

    async def rollback(self):
        pass


class TestCollectAllConcurrency:
    async def test_feeds_are_fetched_concurrently_and_order_kept(self, redis_mock):
        channels = [SimpleNamespace(id=i, display_name=f"F{i}", feed_url=f"https://example.org/{i}") for i in range(8)]
        outer_db = MagicMock()
        outer_db.execute = AsyncMock(return_value=MagicMock(scalars=lambda: MagicMock(all=lambda: channels)))
        outer_db.commit = AsyncMock()

        collector = RSSCollector()

        async def slow_fetch(client, channel_id, feed_url, redis=None):
            await asyncio.sleep(0.2)
            return FeedFetch(parsed=MagicMock(), etag=f'"e{channel_id}"')

        async def fake_collect(ch, feed_db, redis=None, fetched=None):
            return RSSCollectResult(feed_url=ch.feed_url, display_name=ch.display_name)

        collector.fetch_feed = slow_fetch
        collector.collect_feed = fake_collect
        with patch("backend.app.core.database.AsyncSessionLocal", _FakeSession):
            t0 = time.monotonic()
            results = await collector.collect_all(outer_db, redis=redis_mock)
            elapsed = time.monotonic() - t0

        assert [r.display_name for r in results] == [f"F{i}" for i in range(8)]
        assert elapsed < 0.2 * 8 / 2  # 한 개씩이었다면 1.6초
        # 저장까지 끝난 피드만 ETag 를 기억한다
        assert await redis_mock.get("rss:etag:5") == '"e5"'

    async def test_one_failing_feed_does_not_stop_others(self, redis_mock):
        channels = [SimpleNamespace(id=i, display_name=f"F{i}", feed_url=f"https://example.org/{i}") for i in range(3)]
        outer_db = MagicMock()
        outer_db.execute = AsyncMock(return_value=MagicMock(scalars=lambda: MagicMock(all=lambda: channels)))
        outer_db.commit = AsyncMock()
        collector = RSSCollector()

        async def fetch(client, channel_id, feed_url, redis=None):
            if channel_id == 1:
                raise RuntimeError("boom")
            return FeedFetch(parsed=MagicMock())

        async def fake_collect(ch, feed_db, redis=None, fetched=None):
            return RSSCollectResult(feed_url=ch.feed_url, display_name=ch.display_name, collected=1)

        collector.fetch_feed = fetch
        collector.collect_feed = fake_collect
        with patch("backend.app.core.database.AsyncSessionLocal", _FakeSession):
            results = await collector.collect_all(outer_db, redis=redis_mock)

        assert [r.collected for r in results] == [1, 0, 1]
        assert results[1].errors == ["boom"]


class TestAIPrefetchQueue:
    async def test_enqueue_pushes_ids_and_wakes_drain(self, redis_mock):
        from worker import tasks
        evs = [SimpleNamespace(id=uuid.uuid4()) for _ in range(3)]
        with patch("backend.app.core.redis.get_redis", return_value=redis_mock), \
             patch.object(tasks.drain_ai_prefetch, "delay") as wake, \
             patch.object(tasks.process_raw_event, "delay") as direct:
            n = await tasks._enqueue_for_ai_prefetch(evs)
        assert n == 3
        assert await redis_mock.lrange(tasks.AI_PENDING_KEY, 0, -1) == [str(e.id) for e in evs]
        wake.assert_called_once()
        direct.assert_not_called()

    async def test_enqueue_falls_back_to_direct_processing_when_full(self, redis_mock):
        from worker import tasks
        await redis_mock.rpush(tasks.AI_PENDING_KEY, *["x"] * 5)
        evs = [SimpleNamespace(id=uuid.uuid4()) for _ in range(2)]
        with patch("backend.app.core.redis.get_redis", return_value=redis_mock), \
             patch.object(tasks, "AI_PENDING_MAX", 5), \
             patch.object(tasks.drain_ai_prefetch, "delay") as wake, \
             patch.object(tasks.process_raw_event, "delay") as direct:
            await tasks._enqueue_for_ai_prefetch(evs)
        assert direct.call_count == 2
        wake.assert_not_called()

    async def test_drain_skips_when_another_drain_holds_lock(self, redis_mock):
        from worker import tasks
        await redis_mock.set(tasks.AI_DRAIN_LOCK_KEY, "someone-else", ex=60)
        res = await tasks._drain_ai_prefetch_once(redis_mock)
        assert res == {"status": "skipped", "reason": "already_running"}
        assert await redis_mock.get(tasks.AI_DRAIN_LOCK_KEY) == "someone-else"

    async def test_drain_empties_queue_in_chunks_and_releases_lock(self, redis_mock):
        from worker import tasks
        ids = [str(uuid.uuid4()) for _ in range(23)]
        # 같은 묶음 안의 중복 1건 포함 (묶음을 넘는 중복은 processed 조건과 process_raw_event 잠금이 막는다)
        await redis_mock.rpush(tasks.AI_PENDING_KEY, ids[0], *ids)
        dispatched_chunks = []

        class _Rows:
            def __init__(self, evs):
                self._evs = evs

            def scalars(self):
                return MagicMock(all=lambda: self._evs)

        class _Sess(_FakeSession):
            async def execute(self, stmt):
                # IN 절의 값만 꺼내 처리 안 된 RawEvent 처럼 돌려준다
                vals = stmt.whereclause.clauses[0].right.value
                return _Rows([SimpleNamespace(id=v) for v in vals])

        async def fake_dispatch(evs):
            dispatched_chunks.append(len(evs))
            return len(evs)

        with patch.object(tasks, "AsyncSessionLocal", _Sess), \
             patch.object(tasks, "_dispatch_with_ai_prefetch", fake_dispatch):
            res = await tasks._drain_ai_prefetch_once(redis_mock)

        assert res == {"dispatched": 23, "remaining": 0}
        assert max(dispatched_chunks) <= 10
        assert await redis_mock.get(tasks.AI_DRAIN_LOCK_KEY) is None

    async def test_release_lock_leaves_other_owner_alone(self, redis_mock):
        from worker import tasks
        await redis_mock.set("lock:x", "theirs")
        await tasks._release_lock(redis_mock, "lock:x", "mine")
        assert await redis_mock.get("lock:x") == "theirs"
        await tasks._release_lock(redis_mock, "lock:x", "theirs")
        assert await redis_mock.get("lock:x") is None
