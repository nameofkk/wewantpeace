"""지난 이야기 보관함 (12/13 전수 검토 S4·S5): worker/archive.py.

묶음(issue_clusters)은 7일 뒤 지워진다. 보관함은 화면에 쓸 요약을 90일 남긴다.
"""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from backend.app.models.issue_cluster import ClusterEvent, IssueCluster
from backend.app.models.normalized_event import NormalizedEvent
from backend.app.models.raw_event import RawEvent
from backend.app.models.source_channel import SourceChannel
from backend.app.models.story_archive import StoryArchive
from worker.archive import archive_recent, prune_archive

NOW = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)


def _cluster(at, *, updated=None, severity=60, topic="conflict", title="Strike on port") -> IssueCluster:
    return IssueCluster(
        cluster_key=f"k:{uuid.uuid4()}", geohash5="00000", topic=topic, country_code="UA", lat=46.5, lon=30.7,
        title=title, title_ko="항구 공격", event_count=3, severity=severity, confidence=0.9, kscore=1.0,
        source_tiers=["A", "B"], independent_sources=3, first_event_at=at - timedelta(hours=5), last_event_at=at,
        window_start=at, window_end=at, is_active=True, is_verified=True, updated_at=updated or at,
    )


@pytest.mark.asyncio
async def test_archive_copies_recent_and_unarchived_and_skips_non_events(db):
    fresh = _cluster(NOW - timedelta(hours=1))
    old_unarchived = _cluster(NOW - timedelta(days=6))           # 아직 한 번도 안 옮김 → 옮긴다
    noise = _cluster(NOW - timedelta(hours=1), severity=0)       # 사건 아님
    unknown = _cluster(NOW - timedelta(hours=1), topic="unknown")
    db.add_all([fresh, old_unarchived, noise, unknown])
    await db.flush()

    ap = SourceChannel(display_name="AP", tier="A", source_type="rss", feed_url="https://apnews.com/rss")
    db.add(ap)
    await db.flush()
    for i, link in enumerate(["https://apnews.com/a", "https://apnews.com/b"]):  # 같은 매체 2건 → 1개로
        raw = RawEvent(source_channel_id=ap.id, source_type="rss", external_id=f"x{i}", raw_text="t",
                       raw_metadata={"link": link})
        db.add(raw)
        await db.flush()
        ne = NormalizedEvent(raw_event_id=raw.id, title="t", body="b", topic="conflict", source_tier="A",
                             dedup_key=f"d{i}", event_time=NOW - timedelta(hours=i + 1), severity=60, confidence=0.8)
        db.add(ne)
        await db.flush()
        db.add(ClusterEvent(cluster_id=fresh.id, event_id=ne.id))
    await db.flush()

    n = await archive_recent(db, now=NOW)
    assert n == 2
    rows = {a.id: a for a in (await db.execute(select(StoryArchive))).scalars().all()}
    assert set(rows) == {fresh.id, old_unarchived.id}
    a = rows[fresh.id]
    assert a.title_ko == "항구 공격" and a.is_verified and a.independent_sources == 3
    assert a.outlets == [{"name": "AP", "url": "https://apnews.com/a"}]

    # 다시 돌리면: 오래된 것은 이미 옮겼으니 최근 것만, 값은 덮어쓴다
    fresh.title = "Strike on port, 4 hurt"
    fresh.updated_at = NOW + timedelta(minutes=15)
    await db.flush()
    n2 = await archive_recent(db, now=NOW + timedelta(minutes=15))
    assert n2 == 1
    await db.refresh(a)
    assert a.title == "Strike on port, 4 hurt"
    assert a.outlets  # 매체 목록 유지


@pytest.mark.asyncio
async def test_prune_after_90_days(db):
    db.add_all([
        StoryArchive(id=uuid.uuid4(), topic="conflict", title="old", first_event_at=NOW - timedelta(days=95),
                     last_event_at=NOW - timedelta(days=91)),
        StoryArchive(id=uuid.uuid4(), topic="conflict", title="keep", first_event_at=NOW - timedelta(days=80),
                     last_event_at=NOW - timedelta(days=80)),
    ])
    await db.flush()
    assert await prune_archive(db, now=NOW) == 1
    left = (await db.execute(select(StoryArchive.title))).scalars().all()
    assert left == ["keep"]
