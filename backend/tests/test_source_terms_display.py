"""출처 약관 표시 (12/13 전수 검토 S9).

RFE/RL 계열·Eurasianet 은 표시 조건이 있다(services/source_terms.py). 서버가 기사마다 조건을 같이 내려 주고,
유료 매일판에는 판매 금지 출처의 제목을 그대로 싣지 않는다.
"""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient

from backend.app.main import app
from backend.app.models.issue_cluster import ClusterEvent, IssueCluster
from backend.app.models.normalized_event import NormalizedEvent
from backend.app.models.raw_event import RawEvent
from backend.app.models.source_channel import SourceChannel
from backend.app.services.source_terms import display_terms, sale_banned

FARDA = "https://www.radiofarda.com/a/strike-on-port/33000001.html"
NOW = datetime.now(timezone.utc)


def test_display_terms():
    t = display_terms(FARDA, lang="fa")
    assert t["id"] == "rferl" and t["excerpt"] is True and t["translated_from"] == "fa"
    assert t["link_required"] and t["paid_ok"] is False and t["photos_allowed"] is False
    assert display_terms(FARDA, lang="en")["translated_from"] is None
    e = display_terms("https://eurasianet.org/x", lang="ru")
    assert e["excerpt"] is False and e["translated_from"] == "ru" and e["paid_ok"] is False
    assert display_terms("https://apnews.com/a") is None
    # 기사 주소가 없으면 피드 주소로
    assert display_terms(None, "https://www.radiofarda.com/api/zrttpol-vomx-tpeoogpi")["id"] == "rferl"


def test_sale_banned():
    assert sale_banned(FARDA) and sale_banned(None, "https://eurasianet.org/rss")
    assert not sale_banned("https://apnews.com/a", None)


def _cluster(title, cc="IR", hours_ago=2):
    last = NOW - timedelta(hours=hours_ago)
    return IssueCluster(
        cluster_key=f"k:{uuid.uuid4()}", geohash5="00000", topic="conflict", country_code=cc, title=title,
        event_count=3, severity=60, confidence=0.8, kscore=5.0, source_tiers=["A"], independent_sources=4,
        first_event_at=last - timedelta(hours=1), last_event_at=last, window_start=last, window_end=last,
        is_active=True, is_verified=True,
    )


async def _link(db, cluster, channel, title, link, lang="en"):
    raw = RawEvent(source_channel_id=channel.id, source_type="rss", external_id=str(uuid.uuid4()), raw_text=title,
                   raw_metadata={"link": link}, lang=lang)
    db.add(raw)
    await db.flush()
    ne = NormalizedEvent(raw_event_id=raw.id, title=title, body="b", topic="conflict", source_tier="A",
                         dedup_key=str(uuid.uuid4()), event_time=NOW - timedelta(hours=2), severity=60, confidence=0.8)
    db.add(ne)
    await db.flush()
    db.add(ClusterEvent(cluster_id=cluster.id, event_id=ne.id))
    await db.flush()


async def _channels(db):
    farda = SourceChannel(display_name="Radio Farda (RFE/RL Persian)", tier="A", source_type="rss",
                          feed_url="https://www.radiofarda.com/api/zrttpol-vomx-tpeoogpi")
    ap = SourceChannel(display_name="AP", tier="A", source_type="rss", feed_url="https://apnews.com/rss")
    db.add_all([farda, ap])
    await db.flush()
    return farda, ap


@pytest.mark.asyncio
async def test_issue_detail_carries_terms(db):
    import backend.app.routers.issues as issues_router
    farda, ap = await _channels(db)
    c = _cluster("Strike on Bandar Abbas port")
    db.add(c)
    await db.flush()
    await _link(db, c, farda, "Strike on Bandar Abbas port", FARDA, lang="fa")
    await _link(db, c, ap, "Explosions reported at Iranian port", "https://apnews.com/a")

    async def override_get_db():
        yield db

    app.dependency_overrides[issues_router.get_db] = override_get_db
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as cl:
            r = await cl.get(f"/issues/{c.id}")
    finally:
        app.dependency_overrides.clear()
    assert r.status_code == 200
    by = {e["source_name"]: e for e in r.json()["events"]}
    assert by["Radio Farda (RFE/RL Persian)"]["terms"]["excerpt"] is True
    assert by["Radio Farda (RFE/RL Persian)"]["terms"]["translated_from"] == "fa"
    assert by["AP"]["terms"] is None


@pytest.mark.asyncio
async def test_daily_edition_leaves_out_verbatim_restricted_titles(db):
    from worker.daily.edition import build_daily, sale_banned_ids
    farda, ap = await _channels(db)
    copied = _cluster("Strike on Bandar Abbas port", cc="IR")          # 제목 = 파르다 기사 제목 그대로
    ours = _cluster("Ukraine reports drone strikes on Odesa", cc="UA")  # 우리 AI 제목
    db.add_all([copied, ours])
    await db.flush()
    await _link(db, copied, farda, "Strike on Bandar Abbas port", FARDA, lang="fa")
    await _link(db, ours, farda, "Drones hit Odesa", "https://www.radiofarda.com/a/odesa/1.html")
    await _link(db, ours, ap, "Odesa hit by drones", "https://apnews.com/b")

    assert await sale_banned_ids(db, [copied, ours]) == {copied.id}

    async def no_corr(db_, since, lang):
        return []

    async def no_ranks(db_, now):
        return {}

    data = await build_daily(db, NOW, corrections_fn=no_corr, ranks_fn=no_ranks)
    ids = [s["cluster_id"] for s in data["stories"]]
    assert str(ours.id) in ids and str(copied.id) not in ids
