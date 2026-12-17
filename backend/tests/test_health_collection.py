"""수집 상태 칸을 실제 값으로 (12/13 전수 검토 S6).

화면의 "피드 230곳 · 한 바퀴 약 20분" 은 고정 글자였다. 워커가 RSS 회차마다 실제 값을 남기고
/health 가 그 값과 지난 24시간 묶음 수, 가장 최근 이야기 시각을 돌려준다.
"""
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

import pytest

from worker.tasks import RSS_PASS_KEY, RSS_PASS_TTL, _record_rss_pass


class _FakeRedis:
    def __init__(self):
        self.store = {}
        self.ttl = {}

    async def get(self, k):
        return self.store.get(k)

    async def set(self, k, v, ex=None):
        self.store[k] = v
        self.ttl[k] = ex


@dataclass
class _R:
    errors: list = field(default_factory=list)


@pytest.mark.asyncio
async def test_record_rss_pass_writes_real_numbers():
    r = _FakeRedis()
    started = datetime.now(timezone.utc) - timedelta(seconds=754)
    await _record_rss_pass(r, [_R(), _R(), _R(errors=["timeout"])], started, 12)
    p = json.loads(r.store[RSS_PASS_KEY])
    assert p["feeds"] == 3 and p["feeds_ok"] == 2 and p["collected"] == 12
    assert 750 <= p["seconds"] <= 760
    assert "interval_seconds" not in p  # 첫 회차는 간격 없음
    assert r.ttl[RSS_PASS_KEY] == RSS_PASS_TTL


@pytest.mark.asyncio
async def test_record_rss_pass_interval_from_previous_pass():
    r = _FakeRedis()
    prev_end = datetime.now(timezone.utc) - timedelta(minutes=20)
    r.store[RSS_PASS_KEY] = json.dumps({"feeds": 2, "finished_at": prev_end.isoformat()})
    await _record_rss_pass(r, [_R()], datetime.now(timezone.utc), 0)
    p = json.loads(r.store[RSS_PASS_KEY])
    assert 1195 <= p["interval_seconds"] <= 1205


@pytest.mark.asyncio
async def test_record_rss_pass_skips_long_gap():
    r = _FakeRedis()
    prev_end = datetime.now(timezone.utc) - timedelta(hours=9)
    r.store[RSS_PASS_KEY] = json.dumps({"feeds": 2, "finished_at": prev_end.isoformat()})
    await _record_rss_pass(r, [_R()], datetime.now(timezone.utc), 0)
    assert "interval_seconds" not in json.loads(r.store[RSS_PASS_KEY])


@pytest.mark.asyncio
async def test_health_has_collection_fields():
    from httpx import ASGITransport, AsyncClient
    from backend.app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        resp = await c.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    for k in ("collection", "stories_24h", "last_story_at", "events_24h"):
        assert k in body, k
    c = body["collection"]
    assert c is None or {"feeds", "last_pass_seconds", "last_pass_at"} <= set(c)
