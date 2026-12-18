"""알림 숫자 (2026-12-18): 확인해도 ALERTS 숫자가 안 줄던 것.

- 캐빈 줄은 최근 30개만 받아 그 안에서 안 읽은 것을 셌다. 안 읽은 알림이 30개보다 많으면 하나 읽어도 더 오래된 것이
  채워져 30에서 안 줄었다 → GET /me/notifications?unread_first=true 로 안 읽은 것부터 받는다. 모두 읽음은 read-all.
- 같은 소식을 이미 알린 경우(push dedup·cross_dedup) 푸시는 건너뛰면서 알림함에는 또 쌓였다 → 인앱도 건너뛴다.
"""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select

from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.notification import Notification
from backend.app.models.user import UserArea
from backend.tests.pricing_helpers import client, make_user

pytestmark = pytest.mark.asyncio


async def test_unread_first_and_read_all(db):
    user = await make_user(db, "pro", lang="en")
    now = datetime.now(timezone.utc)
    db.add_all([
        Notification(user_id=user.id, type="fast", title="newest, read", body="x", is_read=True, created_at=now),
        Notification(user_id=user.id, type="fast", title="older, unread", body="x", created_at=now - timedelta(hours=1)),
        Notification(user_id=user.id, type="fast", title="oldest, unread", body="x", created_at=now - timedelta(hours=2)),
    ])
    await db.flush()
    async with client(db, user) as http:
        plain = [n["title"] for n in (await http.get("/me/notifications")).json()]
        uf = [n["title"] for n in (await http.get("/me/notifications", params={"unread_first": "true", "lang": "en"})).json()]
        assert (await http.get("/me/notifications/unread-count")).json() == {"unread": 2}
        assert (await http.patch("/me/notifications/read-all")).status_code == 200
        assert (await http.get("/me/notifications/unread-count")).json() == {"unread": 0}
    assert plain == ["newest, read", "older, unread", "oldest, unread"]  # 그대로: 새것 먼저
    assert uf == ["older, unread", "oldest, unread", "newest, read"]


class _TaskSession:
    """worker 작업이 여는 세션 자리에 테스트 세션 (begin 은 그대로 통과)."""

    def __init__(self, db):
        self._db = db

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    def __getattr__(self, name):
        return getattr(self._db, name)

    def begin(self):
        class _Tx:
            async def __aenter__(self):
                return None

            async def __aexit__(self, *exc):
                return False
        return _Tx()


async def test_story_already_alerted_adds_nothing_to_the_inbox(db, monkeypatch):
    from worker import tasks
    from worker.push import push_service
    import backend.app.core.redis as rmod

    user = await make_user(db, "pro", lang="en")
    db.add(UserArea(user_id=user.id, area_type="country", country_code="UA", notify_verified=True, notify_fast=True))
    t = datetime.now(timezone.utc)
    c = IssueCluster(id=uuid.uuid4(), cluster_key=f"k-{uuid.uuid4()}", geohash5="u8vxn", topic="conflict",
                     title="Russia strikes Dnipro rail bridge", title_ko="러시아, 드니프로 철도교 타격", country_code="UA",
                     first_event_at=t, last_event_at=t, window_start=t, window_end=t, source_tiers=["A"])
    db.add(c)
    await db.flush()

    status = {"v": "cross_dedup"}

    async def fake_send_alert(**kw):
        return {"status": status["v"], "sent": 0}

    monkeypatch.setattr(tasks, "AsyncSessionLocal", lambda: _TaskSession(db))
    monkeypatch.setattr(tasks, "run_async", lambda coro: coro)
    monkeypatch.setattr(push_service, "send_alert", fake_send_alert)
    monkeypatch.setattr(rmod, "get_redis", lambda: None)

    async def count():
        return (await db.execute(select(func.count()).select_from(Notification)
                                 .where(Notification.user_id == user.id))).scalar()

    for s in ("cross_dedup", "dedup"):
        status["v"] = s
        out = await tasks.push_alert.run(str(c.id), "fast")
        assert out["status"] == s
        assert await count() == 0  # 이미 알린 소식: 푸시도 알림함도 없음

    status["v"] = "queued"
    await tasks.push_alert.run(str(c.id), "fast")
    assert await count() == 1  # 처음 알리는 소식은 그대로 알림함에 들어간다
