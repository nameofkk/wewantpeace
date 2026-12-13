"""검증 커뮤니티 API: 출처 추가, 오류 신고, 사람 검토, 내 기여·배지, 공개 요약."""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from httpx import ASGITransport, AsyncClient
from sqlalchemy import BigInteger, delete
from sqlalchemy.ext.compiler import compiles

from backend.app.main import app
from backend.app.models.cluster_change_log import ClusterChangeLog
from backend.app.models.community_submission import CommunitySubmission
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.user import User
import backend.app.routers.verification as v

NOW = datetime.now(timezone.utc)


# admin_logs.id 는 BigInteger 라 SQLite 에선 자동 번호가 안 붙는다(운영 Postgres 는 BIGSERIAL 로 괜찮음).
# 테스트 DB 에서만 INTEGER 로 만들어 rowid 자동 번호를 쓰게 한다.
@compiles(BigInteger, "sqlite")
def _bigint_sqlite(type_, compiler, **kw):
    return "INTEGER"


def _cluster(title, *, active=True):
    return IssueCluster(
        cluster_key=f"UA:{title}", geohash5="00000", topic="conflict", country_code="UA",
        title=title, title_ko=f"{title}-ko", event_count=1, severity=80, confidence=0.7, kscore=9.0,
        source_tiers=["B"], independent_sources=2, first_event_at=NOW - timedelta(hours=2),
        last_event_at=NOW, window_start=NOW - timedelta(hours=2), window_end=NOW,
        is_active=active, is_verified=False,
    )


def _user(role="user", nick=None):
    return User(firebase_uid=f"uid-{uuid.uuid4()}", role=role, nickname=nick)


async def _call(db, method, path, *, user=None, json=None, params=None):
    async def override_get_db():
        yield db

    async def override_user():
        if user is None:
            raise HTTPException(401, detail="auth")
        return user

    app.dependency_overrides[v.get_db] = override_get_db
    app.dependency_overrides[v.get_current_user] = override_user
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            return await c.request(method, path, json=json, params=params)
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
async def seeded(db):
    await db.execute(delete(CommunitySubmission))
    await db.execute(delete(ClusterChangeLog))
    await db.execute(delete(IssueCluster))
    alice, bob, mod = _user(nick="alice"), _user(nick="bob"), _user("moderator", "mod")
    c = _cluster("kyiv-blast")
    gone = _cluster("old", active=False)
    db.add_all([alice, bob, mod, c, gone])
    await db.flush()
    return {"alice": alice, "bob": bob, "mod": mod, "c": c, "gone": gone}


# ── 주소 검사 ────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("raw,domain", [
    ("https://www.Reuters.com/world/a#top", "reuters.com"),
    ("http://kyivindependent.com/x?y=1", "kyivindependent.com"),
])
def test_normalize_url_ok(raw, domain):
    url, d = v.normalize_url(raw)
    assert d == domain and "#" not in url


@pytest.mark.parametrize("raw", [
    "javascript:alert(1)", "ftp://a.com/x", "https://localhost/x", "http://127.0.0.1/x",
    "http://[::1]/x", "https://intranet/x", "https://user:pw@a.com/x", "https://a.com/x y", "",
    "https://db.railway.internal/x",
])
def test_normalize_url_rejects(raw):
    with pytest.raises(HTTPException):
        v.normalize_url(raw)


def test_badges():
    assert v.badge_for(0) == {"badge": None, "next": {"badge": "contributor", "needs": 1, "remaining": 1}}
    assert v.badge_for(5)["badge"] == "fact_checker"
    assert v.badge_for(5)["next"]["remaining"] == 15
    assert v.badge_for(25) == {"badge": "verifier", "next": None}


# ── 제출 ─────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_submit_needs_login_and_live_cluster(db, seeded):
    c, gone = seeded["c"], seeded["gone"]
    r = await _call(db, "POST", f"/verification/clusters/{c.id}/sources", json={"url": "https://bbc.com/a"})
    assert r.status_code == 401
    r = await _call(db, "POST", f"/verification/clusters/{gone.id}/sources", user=seeded["alice"],
                    json={"url": "https://bbc.com/a"})
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_add_source_and_duplicates(db, seeded):
    c, alice, bob = seeded["c"], seeded["alice"], seeded["bob"]
    path = f"/verification/clusters/{c.id}/sources"
    r = await _call(db, "POST", path, user=alice, json={"url": "https://www.bbc.com/news/1", "note": " same blast "})
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "pending" and body["message"] == "Report sent. A person reviews it."
    s = await db.get(CommunitySubmission, body["id"])
    assert (s.domain, s.note, s.cluster_title, s.country_code) == ("bbc.com", "same blast", "kyiv-blast", "UA")

    # 같은 사람이 같은 매체를 검토 전에 또 보내면 막는다. 다른 사람은 보낼 수 있다
    r = await _call(db, "POST", path, user=alice, json={"url": "https://bbc.com/news/2"})
    assert r.status_code == 409
    r = await _call(db, "POST", path, user=bob, json={"url": "https://bbc.com/news/2"})
    assert r.status_code == 201

    r = await _call(db, "POST", path, user=alice, json={"url": "not a url"})
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_report_mistake(db, seeded):
    c, alice = seeded["c"], seeded["alice"]
    path = f"/verification/clusters/{c.id}/reports"
    r = await _call(db, "POST", path, user=alice, json={"mistake_type": "wrong_topic", "note": "This is a fire"})
    assert r.status_code == 201
    r = await _call(db, "POST", path, user=alice, json={"mistake_type": "wrong_topic"})
    assert r.status_code == 409
    r = await _call(db, "POST", path, user=alice, json={"mistake_type": "wrong_place", "url": "https://ap.org/x"})
    assert r.status_code == 201
    r = await _call(db, "POST", path, user=alice, json={"mistake_type": "bad"})
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_daily_limit(db, seeded, monkeypatch):
    monkeypatch.setattr(v, "DAILY_LIMIT", 2)
    c, alice = seeded["c"], seeded["alice"]
    for i, kind in enumerate(["wrong_topic", "wrong_place"]):
        r = await _call(db, "POST", f"/verification/clusters/{c.id}/reports", user=alice, json={"mistake_type": kind})
        assert r.status_code == 201
    r = await _call(db, "POST", f"/verification/clusters/{c.id}/sources", user=alice, json={"url": "https://bbc.com/a"})
    assert r.status_code == 429


# ── 검토와 공개 요약 ─────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_review_flow_public_summary_and_badge(db, seeded):
    c, alice, bob, mod = seeded["c"], seeded["alice"], seeded["bob"], seeded["mod"]
    src = f"/verification/clusters/{c.id}/sources"
    a1 = (await _call(db, "POST", src, user=alice, json={"url": "https://bbc.com/1"})).json()["id"]
    b1 = (await _call(db, "POST", src, user=bob, json={"url": "https://www.bbc.com/2"})).json()["id"]
    a2 = (await _call(db, "POST", src, user=alice, json={"url": "https://apnews.com/3"})).json()["id"]
    m1 = (await _call(db, "POST", f"/verification/clusters/{c.id}/reports", user=bob,
                      json={"mistake_type": "wrong_country"})).json()["id"]

    # 검토 전: 공개 요약엔 출처가 없고, 검토 중 신고 수만 보인다
    r = await _call(db, "GET", f"/verification/clusters/{c.id}")
    assert r.status_code == 200
    pub = r.json()
    assert pub["community_outlets"] == 0 and pub["reports_under_review"] == 1
    assert "severity" not in pub and "kscore" not in pub

    # 일반 이용자는 검토 대기열을 못 본다
    assert (await _call(db, "GET", "/verification/review", user=alice)).status_code == 403

    q = (await _call(db, "GET", "/verification/review", user=mod)).json()["items"]
    assert [i["id"] for i in q] == [a1, b1, a2, m1]
    assert q[0]["submitter_nickname"] == "alice" and q[0]["pending_on_cluster"] == 4

    ok = {"status": "accepted"}
    assert (await _call(db, "PATCH", f"/verification/review/{a1}", user=mod, json=ok)).status_code == 200
    # 같은 매체는 하나만 받아들인다
    r = await _call(db, "PATCH", f"/verification/review/{b1}", user=mod, json=ok)
    assert r.status_code == 409 and r.json()["detail"] == "outlet_already_accepted"
    r = await _call(db, "PATCH", f"/verification/review/{b1}", user=mod,
                    json={"status": "rejected", "review_note": "Same outlet already added"})
    assert r.status_code == 200
    assert (await _call(db, "PATCH", f"/verification/review/{a2}", user=mod, json=ok)).status_code == 200
    assert (await _call(db, "PATCH", f"/verification/review/{a2}", user=mod, json=ok)).status_code == 409

    pub = (await _call(db, "GET", f"/verification/clusters/{c.id}")).json()
    assert pub["community_outlets"] == 2
    assert [s["outlet"] for s in pub["community_sources"]] == ["bbc.com", "apnews.com"]
    assert all("user" not in k for s in pub["community_sources"] for k in s)

    # 이미 받아들인 매체는 다시 제안할 수 없다
    r = await _call(db, "POST", src, user=bob, json={"url": "https://bbc.com/9"})
    assert r.status_code == 409

    me = (await _call(db, "GET", "/verification/me", user=alice)).json()
    assert me["accepted"] == 2 and me["pending"] == 0 and me["badge"] == "contributor"
    assert me["next"] == {"badge": "fact_checker", "needs": 5, "remaining": 3}
    bme = (await _call(db, "GET", "/verification/me", user=bob)).json()
    rejected = [i for i in bme["items"] if i["id"] == b1][0]
    assert rejected["status"] == "rejected" and rejected["review_note"] == "Same outlet already added"
    assert bme["badge"] is None


@pytest.mark.asyncio
async def test_accepted_mistake_links_correction(db, seeded):
    c, bob, mod = seeded["c"], seeded["bob"], seeded["mod"]
    other = _cluster("other")
    db.add(other)
    await db.flush()
    log = ClusterChangeLog(cluster_id=c.id, field="topic", old_value="conflict", new_value="disaster",
                           reason="admin_edit", updated_by="admin")
    wrong_log = ClusterChangeLog(cluster_id=other.id, field="topic", old_value="a", new_value="b",
                                 reason="admin_edit", updated_by="admin")
    db.add_all([log, wrong_log])
    await db.flush()
    m = (await _call(db, "POST", f"/verification/clusters/{c.id}/reports", user=bob,
                     json={"mistake_type": "wrong_topic"})).json()["id"]

    r = await _call(db, "PATCH", f"/verification/review/{m}", user=mod,
                    json={"status": "accepted", "change_log_id": wrong_log.id})
    assert r.status_code == 422
    r = await _call(db, "PATCH", f"/verification/review/{m}", user=mod,
                    json={"status": "rejected", "change_log_id": log.id})
    assert r.status_code == 422
    r = await _call(db, "PATCH", f"/verification/review/{m}", user=mod,
                    json={"status": "accepted", "change_log_id": log.id, "review_note": "Fixed: it was a fire"})
    assert r.status_code == 200 and r.json()["change_log_id"] == log.id

    item = (await _call(db, "GET", "/verification/me", user=bob)).json()["items"][0]
    assert item["corrected"] is True and item["status"] == "accepted"
