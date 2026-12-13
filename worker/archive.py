"""지난 이야기 보관함 채우기 (12/13 전수 검토 S4·S5).

issue_clusters 는 7일 뒤 지워지므로, 화면에 쓸 요약을 story_archive 에 옮겨 둔다.
- 15분마다 최근 바뀐 묶음(updated_at 또는 last_event_at 이 최근)을 덮어쓴다.
- 아직 한 번도 옮기지 않은 묶음(배포 직후 첫 회차, 워커가 멈췄던 뒤)은 지워지기 전 8일치를 전부 옮긴다.
- 사건이 아닌 묶음(severity 0, topic unknown)은 옮기지 않는다.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import and_, delete, exists, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.issue_cluster import ClusterEvent, IssueCluster
from backend.app.models.normalized_event import NormalizedEvent
from backend.app.models.raw_event import RawEvent
from backend.app.models.source_channel import SourceChannel
from backend.app.models.story_archive import ARCHIVE_DAYS, StoryArchive

logger = logging.getLogger(__name__)

RECENT_HOURS = 3      # 15분마다 돌지만 한두 번 빠져도 놓치지 않게 넉넉히
BACKFILL_DAYS = 8     # 아직 안 옮긴 묶음을 찾는 범위: 지워지기 전 묶음 전부(7일 + 여유)
MAX_OUTLETS = 12


def _outlet_name(raw: Optional[RawEvent], sc: Optional[SourceChannel]) -> Optional[str]:
    meta = (raw.raw_metadata or {}) if raw is not None else {}
    if meta.get("aggregator") and meta.get("domain"):
        return str(meta["domain"])
    return sc.display_name if sc is not None else None


def _outlet_url(raw: Optional[RawEvent]) -> Optional[str]:
    if raw is None:
        return None
    link = (raw.raw_metadata or {}).get("link") or ""
    return link if isinstance(link, str) and link.startswith("http") else None


async def _outlets(db: AsyncSession, cluster_ids: list) -> dict:
    """묶음마다 보도한 매체 이름·기사 주소(매체당 1개, 최근 순 최대 12개)."""
    out: dict = {cid: [] for cid in cluster_ids}
    if not cluster_ids:
        return out
    rows = (await db.execute(
        select(ClusterEvent.cluster_id, RawEvent, SourceChannel)
        .join(NormalizedEvent, NormalizedEvent.id == ClusterEvent.event_id)
        .outerjoin(RawEvent, RawEvent.id == NormalizedEvent.raw_event_id)
        .outerjoin(SourceChannel, SourceChannel.id == RawEvent.source_channel_id)
        .where(ClusterEvent.cluster_id.in_(cluster_ids))
        .order_by(NormalizedEvent.event_time.desc())
    )).all()
    seen: dict = {cid: set() for cid in cluster_ids}
    for cid, raw, sc in rows:
        name = _outlet_name(raw, sc)
        if not name or name in seen[cid] or len(out[cid]) >= MAX_OUTLETS:
            continue
        seen[cid].add(name)
        out[cid].append({"name": name, "url": _outlet_url(raw)})
    return out


async def archive_recent(db: AsyncSession, now: Optional[datetime] = None) -> int:
    """최근 바뀐 묶음을 보관함에 덮어쓴다. 옮긴 수를 돌려준다. commit 은 부르는 쪽이."""
    now = now or datetime.now(timezone.utc)
    since = now - timedelta(hours=RECENT_HOURS)
    not_yet = ~exists().where(StoryArchive.id == IssueCluster.id)
    clusters = (await db.execute(
        select(IssueCluster).where(
            IssueCluster.severity > 0,
            IssueCluster.topic != "unknown",
            or_(
                IssueCluster.updated_at >= since,
                IssueCluster.last_event_at >= since,
                # 아직 한 번도 안 옮긴 묶음(배포 직후, 워커가 몇 시간 멈췄던 뒤)
                and_(IssueCluster.last_event_at >= now - timedelta(days=BACKFILL_DAYS), not_yet),
            ),
        )
    )).scalars().all()
    if not clusters:
        return 0
    ids = [c.id for c in clusters]
    outlets = await _outlets(db, ids)
    existing = {
        a.id: a for a in (await db.execute(select(StoryArchive).where(StoryArchive.id.in_(ids)))).scalars().all()
    }
    for c in clusters:
        a = existing.get(c.id) or StoryArchive(id=c.id)
        a.country_code = c.country_code
        a.topic = c.topic
        a.title = c.title
        a.title_ko = c.title_ko
        a.lat, a.lon = c.lat, c.lon
        a.severity = c.severity
        a.harm_level = getattr(c, "harm_level", None)
        a.confidence = c.confidence or 0.0
        a.is_verified = bool(c.is_verified)
        a.independent_sources = c.independent_sources or 0
        a.event_count = c.event_count or 0
        a.source_tiers = list(c.source_tiers or [])
        # 기사 연결이 이미 지워졌으면(묶음 정리 직전) 예전에 모은 매체 목록을 지키고 덮어쓰지 않는다
        if outlets.get(c.id):
            a.outlets = outlets[c.id]
        a.first_event_at = c.first_event_at
        a.last_event_at = c.last_event_at
        a.archived_at = now
        if c.id not in existing:
            db.add(a)
    await db.flush()
    return len(clusters)


async def prune_archive(db: AsyncSession, now: Optional[datetime] = None) -> int:
    """마지막 기사 뒤 90일 지난 줄을 지운다 (Pro+ 90일 약속까지만 보관)."""
    now = now or datetime.now(timezone.utc)
    r = await db.execute(delete(StoryArchive).where(StoryArchive.last_event_at < now - timedelta(days=ARCHIVE_DAYS)))
    return r.rowcount or 0
