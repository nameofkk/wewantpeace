"""매일판(daily edition) — 기사 고르기 · 메일 모양 · 받는 사람 · 하루 한 번 발송 · 켜고 끄기 API · 주간판 새 칸.

메일은 절대 실제로 보내지 않는다: 발송기는 전부 가짜(FakeSender)이고 Resend 키도 없다.
"""
import re
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import fakeredis.aioredis
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from backend.app.core.auth import get_current_user
from backend.app.core.database import Base
from backend.app.main import app
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.user import User, UserArea, UserPreference
import backend.app.routers.daily_edition as daily_router
from worker.daily import edition as D
from worker.daily import extras as X
from worker.daily import render as DR
from worker.daily import send as DS
from worker.weekly import render as WR

NOW = datetime(2026, 12, 15, 22, 0, tzinfo=timezone.utc)   # 화요일 22:00 UTC (= 수 07:00 KST)
MONDAY_EN = datetime(2026, 12, 14, 11, 0, tzinfo=timezone.utc)


class FakeSender:
    """진짜 메일 대신 받은 것을 모아 둔다."""

    def __init__(self, ok=True):
        self.calls = []
        self.ok = ok

    def __call__(self, to, subject, html, text_, headers):
        self.calls.append({"to": to, "subject": subject, "html": html, "text": text_, "headers": headers})
        return self.ok


# ── DB ───────────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
async def engine():
    eng = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with eng.begin() as conn:
        await conn.execute(text("PRAGMA foreign_keys=ON"))
        await conn.run_sync(Base.metadata.create_all)
    yield eng
    await eng.dispose()


@pytest.fixture
async def db(engine):
    Session = async_sessionmaker(engine, expire_on_commit=False)
    async with Session() as session:
        yield session
        await session.rollback()
        for model in (UserArea, UserPreference, User, IssueCluster):
            await session.execute(delete(model))
        await session.commit()


def _cluster(cc, title, *, sources=4, verified=False, kscore=5.0, hours_ago=2, flagged=False, severity=50, title_ko=None):
    last = NOW - timedelta(hours=hours_ago)
    return IssueCluster(
        cluster_key=f"{cc}:{title}", geohash5="00000", topic="conflict", country_code=cc,
        title=title, title_ko=title_ko, event_count=3, severity=severity, confidence=0.7, kscore=kscore,
        source_tiers=["B"], independent_sources=sources, first_event_at=last - timedelta(hours=1), last_event_at=last,
        window_start=last - timedelta(hours=1), window_end=last, is_active=True, is_verified=verified, is_flagged=flagged,
    )


async def _user(db, *, plan="pro", opted=True, email=None, status="active", nickname=None, areas=(), language="en"):
    u = User(firebase_uid=f"t-{uuid.uuid4()}", plan=plan, email=email or f"{uuid.uuid4().hex[:8]}@example.com",
             status=status, nickname=nickname)
    db.add(u)
    await db.flush()
    db.add(UserPreference(user_id=u.id, language=language, daily_edition_at=NOW - timedelta(days=3) if opted else None))
    for cc in areas:
        db.add(UserArea(user_id=u.id, area_type="country", country_code=cc, is_active=True))
    await db.flush()
    return u


RANKS = {
    "UA": {"rank": 2, "rank_30d_ago": 5, "rank_change": 3, "direction": "worse"},
    "IL": {"rank": 1, "rank_30d_ago": 1, "rank_change": 0, "direction": "flat"},
    "SD": {"rank": 6, "rank_30d_ago": 12, "rank_change": 6, "direction": "worse"},
    "CO": {"rank": 20, "rank_30d_ago": 14, "rank_change": -6, "direction": "ease"},
}
CORR = {
    "en": [{"id": 9, "at": NOW.isoformat(), "issue_id": None, "country_code": "UA", "title": "Kyiv strike",
            "field": "title", "before": "Strike on Kyiv kills 40", "after": "Strike on Kyiv kills 4"},
           {"id": 8, "at": NOW.isoformat(), "issue_id": "abc", "country_code": "IR", "title": "Iran story",
            "field": "severity", "before": None, "after": None}],
    "ko": [{"id": 9, "at": NOW.isoformat(), "issue_id": None, "country_code": "UA", "title": "키이우 공습",
            "field": "title", "before": "키이우 공습 40명 사망", "after": "키이우 공습 4명 사망"}],
}


async def _fake_ranks(db, now):
    return RANKS


async def _fake_corr(db, since, lang):
    return CORR[lang]


# ── 기사 고르기 ──────────────────────────────────────────────────────────────

def _ns(cc, title, sources=4, verified=False, kscore=5.0):
    return SimpleNamespace(id=uuid.uuid4(), country_code=cc, title=title, title_ko=None, topic="conflict",
                           independent_sources=sources, is_verified=verified, kscore=kscore,
                           last_event_at=NOW - timedelta(hours=1))


def test_pick_stories_needs_three_sources_one_per_country_verified_first():
    a = _ns("UA", "Drone strike on Odesa port", sources=9)
    b = _ns("UA", "Second Ukraine story", sources=12)
    c = _ns("SD", "RSF shells El Fasher", sources=3, verified=True)
    thin = _ns("IR", "Rumour with two sources", sources=2)
    biz = _ns("US", "Pentagon awards $2bn missile contract", sources=20)
    got = D.pick_stories([a, b, c, thin, biz])
    assert [x.title for x in got] == ["RSF shells El Fasher", "Second Ukraine story"]


def test_biggest_moves_orders_by_rank_change():
    m = X.biggest_moves(RANKS)
    assert [r["cc"] for r in m["worse"]] == ["SD", "UA"]
    assert [r["cc"] for r in m["ease"]] == ["CO"]
    assert X.biggest_moves({}) == {"worse": [], "ease": []}


# ── 한 호 만들기 ─────────────────────────────────────────────────────────────

async def test_build_daily_uses_public_clusters_of_last_24h(db):
    db.add_all([
        _cluster("UA", "Odesa port hit", sources=8, verified=True, title_ko="오데사 항구 피격"),
        _cluster("UA", "Kharkiv blackout", sources=2),
        _cluster("SD", "El Fasher shelling", sources=5),
        _cluster("IR", "Flagged story", sources=9, flagged=True),
        _cluster("IL", "Inactive story", sources=9, severity=0),
        _cluster("RU", "Old story", sources=9, hours_ago=30),
    ])
    await db.flush()
    data = await D.build_daily(db, NOW, corrections_fn=_fake_corr, ranks_fn=_fake_ranks)
    assert data["date"] == "2026-12-15" and data["status_reason"] is None
    assert [s["cc"] for s in data["stories"]] == ["UA", "SD"]
    assert data["stories"][0]["ko"]["headline"] == "오데사 항구 피격"
    assert data["countries"]["UA"]["n"] == 2 and "IR" not in data["countries"] and "RU" not in data["countries"]
    assert data["ranks"] is RANKS and data["corrections"]["ko"] == CORR["ko"]
    # 점수는 데이터에도 남기지 않는다
    assert "kscore" not in str(data) and "severity" not in str(data["stories"])


async def test_build_daily_without_stories_is_not_sendable(db):
    db.add(_cluster("UA", "Only two outlets", sources=2))
    await db.flush()
    data = await D.build_daily(db, NOW, corrections_fn=_fake_corr, ranks_fn=_fake_ranks)
    assert data["stories"] == [] and data["status_reason"] == "no_stories"


# ── 메일 모양 ────────────────────────────────────────────────────────────────

DATA = {
    "date": "2026-12-15", "since": "", "until": "", "status_reason": None,
    "stories": [
        {"cluster_id": "c1", "cc": "UA", "topic": "conflict", "n_sources": 8, "verified": True, "last": None,
         "en": {"headline": "Drone strike hits Odesa port"}, "ko": {"headline": "오데사 항구에 드론 공격"}},
        {"cluster_id": "c2", "cc": "SD", "topic": "conflict", "n_sources": 3, "verified": False, "last": None,
         "en": {"headline": "RSF shells El Fasher"}, "ko": {"headline": "RSF, 엘파셰르 포격"}},
    ],
    "countries": {"UA": {"n": 3, "top": {"cluster_id": "c1", "cc": "UA", "n_sources": 8, "verified": True,
                                         "en": {"headline": "Drone strike hits Odesa port"},
                                         "ko": {"headline": "오데사 항구에 드론 공격"}}}},
    "ranks": RANKS, "corrections": CORR,
}


def test_render_daily_en_has_sources_labels_follow_and_caught_up():
    m = DR.render_daily(DATA, "en", follow=["UA", "KP"], unsubscribe_url="https://api.x/unsub",
                        settings_url="https://x/settings")
    h = m["html"]
    assert m["subject"] == "Drone strike hits Odesa port"
    assert "TODAY&#x27;S CHANGES" in h and "8 independent sources · verified" in h and "3 independent sources · not yet verified" in h
    assert "#2 in verified reporting (#5 30 days ago) · more reporting than usual" in h
    assert "No new reports in the last 24 hours." in h          # 팔로우했지만 오늘 소식 없는 나라
    assert "Strike on Kyiv kills 40 → Strike on Kyiv kills 4" in h
    assert "Importance adjusted" in h
    assert "You&#x27;re caught up." in h and "https://api.x/unsub" in h
    assert "ref=daily" in h and "utm_campaign=daily-2026-12-15" in h
    assert "You're caught up." in m["text"] and "1. Drone strike hits Odesa port" in m["text"]


def test_render_daily_never_shows_scores():
    for lang in ("en", "ko"):
        m = DR.render_daily(DATA, lang, follow=["UA"])
        body = re.sub(r"<[^>]+>", " ", m["html"]) + m["text"]
        assert not re.search(r"\b\d{1,3}\s*/\s*100\b", body)
        assert "kscore" not in body.lower() and "score" not in body.lower().replace("give countries a score", "")


def test_render_daily_ko():
    m = DR.render_daily(DATA, "ko", follow=["UA"])
    assert "오늘 바뀐 것" in m["html"] and "독립 출처 8곳 · 확인됨" in m["html"] and "미확인" in m["html"]
    assert "확인 보도 2위 (30일 전 5위) · 평소보다 보도 많음" in m["html"]
    assert "키이우 공습 40명 사망 → 키이우 공습 4명 사망" in m["html"]
    assert "오늘 소식은 여기까지예요." in m["html"]


def test_render_daily_without_follow_or_extras_still_renders():
    data = {**DATA, "ranks": {}, "corrections": {"en": [], "ko": []}}
    m = DR.render_daily(data, "en")
    assert "COUNTRIES YOU FOLLOW" not in m["html"] and "CORRECTIONS" not in m["html"]
    assert "You&#x27;re caught up." in m["html"]


# ── 주간판 새 칸 ─────────────────────────────────────────────────────────────

def _weekly_data(**extra):
    d = {"week_key": "2026-W51", "start": "2026-12-07", "end": "2026-12-14", "stories": [], "also": [], "easing": [],
         "countries": {}, "advisories": {}, "numbers": {}, "intro": {}, "images": {}}
    d.update(extra)
    return d


def test_weekly_shows_moves_corrections_and_follow_rank():
    data = _weekly_data(ranks=RANKS, moves=X.biggest_moves(RANKS), corrections=CORR)
    h = WR.render_email(data, "en", follow=["UA"])["html"]
    assert "BIGGEST MOVES IN 30 DAYS" in h and "Rising · Sudan:</b> #6 in verified reporting (#12 30 days ago)<" in h and "Easing · " in h
    assert "CORRECTIONS THIS WEEK" in h and "Strike on Kyiv kills 4" in h
    assert "#2 in verified reporting" in h
    k = WR.render_email(data, "ko", follow=["UA"])["html"]
    assert "30일 동안 크게 움직인 나라" in k and "이번 주 정정" in k and "확인 보도 2위" in k


def test_weekly_without_new_data_has_no_new_sections():
    h = WR.render_email(_weekly_data(), "en", follow=["UA"])["html"]
    assert "BIGGEST MOVES" not in h and "CORRECTIONS THIS WEEK" not in h and "in verified reporting" not in h


# ── 받는 사람 ────────────────────────────────────────────────────────────────

async def test_collect_only_opted_in_paid_users(db):
    keep = await _user(db, plan="pro", email="Keep@Example.com", areas=["UA", "SD", "UA"])
    plus = await _user(db, plan="pro_plus", nickname="김신혁", areas=["IL", "IR", "LB", "SY", "YE", "IQ"])
    await _user(db, plan="free", email="free@example.com")                    # 켰지만 free 로 내려감
    await _user(db, plan="pro", opted=False, email="off@example.com")         # 안 켬
    await _user(db, plan="pro", status="deleted", email="gone@example.com")   # 탈퇴
    got = {r.email: r for r in await DS.collect_daily_recipients(db, explicit_lang=set())}
    assert set(got) == {"keep@example.com", plus.email}
    assert got["keep@example.com"].follow == ["UA", "SD"]
    assert got["keep@example.com"].lang == "en" and got[plus.email].lang == "ko"
    assert len(got[plus.email].follow) == DS.MAX_FOLLOW
    assert DS.check_token(keep.id, got["keep@example.com"].token)
    assert not DS.check_token(plus.id, got["keep@example.com"].token)


# ── 발송 (가짜 발송기) ────────────────────────────────────────────────────────

async def _build_ok(db, now):
    return {**DATA, "date": now.date().isoformat()}


async def _build_empty(db, now):
    return {**DATA, "stories": [], "status_reason": "no_stories", "date": now.date().isoformat()}


@pytest.fixture(autouse=True)
def no_email_log(monkeypatch):
    """발송 기록 표(marketing_email_logs)는 BigInteger id 라 SQLite 에서 자동 번호가 안 붙는다 — 기록만 따로 모은다."""
    logged = []

    async def fake_log(db, data, result):
        logged.append(result)

    monkeypatch.setattr(DS, "log_send", fake_log)
    return logged


@pytest.fixture
async def redis():
    r = fakeredis.aioredis.FakeRedis(decode_responses=True)
    yield r
    await r.aclose()


async def test_run_daily_sends_once_per_day(db, redis):
    await _user(db, plan="pro", email="a@example.com", areas=["UA"])
    await _user(db, plan="pro", email="b@example.com", nickname="한글이름")  # 한국어판 대상
    fake = FakeSender()
    r1 = await DS.run_daily(db, "en", now=NOW, sender=fake, redis=redis, build=_build_ok, gap=0)
    assert r1["status"] == "sent" and r1["sent"] == 1 and r1["targets"] == 1
    mail = fake.calls[0]
    assert mail["to"] == "a@example.com" and "#2 in verified reporting" in mail["html"]
    assert mail["headers"]["List-Unsubscribe-Post"] == "List-Unsubscribe=One-Click"
    assert "/newsletter/daily/unsubscribe?u=" in mail["headers"]["List-Unsubscribe"]
    r2 = await DS.run_daily(db, "en", now=NOW, sender=fake, redis=redis, build=_build_ok, gap=0)
    assert r2["status"] == "already_sent" and len(fake.calls) == 1
    # 한국어판은 따로 하루 한 번
    r3 = await DS.run_daily(db, "ko", now=NOW, sender=fake, redis=redis, build=_build_ok, gap=0)
    assert r3["sent"] == 1 and fake.calls[-1]["to"] == "b@example.com"


async def test_run_daily_stop_switch_empty_day_and_dry_run(db, redis):
    await _user(db, plan="pro", email="a@example.com")
    fake = FakeSender()
    await redis.set("daily:auto_send", "0")
    assert (await DS.run_daily(db, "en", now=NOW, sender=fake, redis=redis, build=_build_ok, gap=0))["status"] == "auto_send_disabled"
    await redis.delete("daily:auto_send")
    assert (await DS.run_daily(db, "en", now=NOW, sender=fake, redis=redis, build=_build_empty, gap=0))["status"] == "no_stories"
    dry = await DS.run_daily(db, "en", now=NOW, sender=fake, redis=redis, build=_build_ok, dry_run=True, gap=0)
    assert dry["status"] == "dry_run" and dry["sent"] == 1
    assert fake.calls == []                                   # 아무것도 안 나갔다
    assert await redis.get("daily:sent:2026-12-15:en") is None  # 드라이런은 하루 한 번 표시를 남기지 않는다


async def test_run_daily_skips_weekly_readers_on_weekly_morning(db, redis):
    weekly_reader = await _user(db, plan="pro", email="w@example.com")
    weekly_reader.marketing_agreed_at = NOW - timedelta(days=30)   # 주간판도 받는 사람
    await _user(db, plan="pro", email="d@example.com")
    await db.flush()
    fake = FakeSender()
    res = await DS.run_daily(db, "en", now=MONDAY_EN, sender=fake, redis=redis, build=_build_ok, gap=0)
    assert res["skipped_weekly"] == 1 and [c["to"] for c in fake.calls] == ["d@example.com"]


async def test_run_daily_failure_releases_lock(db, redis):
    await _user(db, plan="pro", email="a@example.com")

    def boom(*a, **k):
        raise RuntimeError("mail api down")

    with pytest.raises(RuntimeError):
        await DS.run_daily(db, "en", now=NOW, sender=boom, redis=redis, build=_build_ok, gap=0)
    assert await redis.get("daily:sent:2026-12-15:en") is None


# ── 켜고 끄기 API ────────────────────────────────────────────────────────────

async def _client(db, user=None):
    async def override_db():
        yield db
    app.dependency_overrides[daily_router.get_db] = override_db
    if user is not None:
        app.dependency_overrides[get_current_user] = lambda: user
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def test_api_turn_on_needs_pro_and_turn_off_always_works(db):
    free = await _user(db, plan="free", opted=False)
    pro = await _user(db, plan="pro", opted=False, areas=["UA", "SD"])
    await db.commit()
    try:
        async with await _client(db, free) as c:
            r = await c.put("/me/daily-edition", json={"enabled": True})
            assert r.status_code == 403 and r.json()["detail"]["code"] == "PLAN_REQUIRED"
            assert (await c.put("/me/daily-edition", json={"enabled": False})).status_code == 200
        async with await _client(db, pro) as c:
            r = await c.put("/me/daily-edition", json={"enabled": True})
            assert r.status_code == 200
            body = r.json()
            assert body["enabled"] and body["eligible"] and body["since"] and body["follow_count"] == 2
            assert (await c.get("/me/daily-edition")).json()["enabled"]
            r = await c.put("/me/daily-edition", json={"enabled": False})
            assert r.json() == {"enabled": False, "eligible": False, "since": None, "follow_count": 2}
    finally:
        app.dependency_overrides.clear()


async def test_unsubscribe_link_get_is_safe_post_turns_off(db):
    u = await _user(db, plan="pro", opted=True)
    await db.commit()
    tok = DS.daily_token(u.id)
    try:
        async with await _client(db) as c:
            page = await c.get("/newsletter/daily/unsubscribe", params={"u": str(u.id), "t": tok})
            assert page.status_code == 200 and "<form method=\"post\"" in page.text
            assert (await db.get(UserPreference, u.id)).daily_edition_at is not None   # 열기만 해서는 안 꺼진다
            bad = await c.post("/newsletter/daily/unsubscribe", params={"u": str(u.id), "t": "x" * 32})
            assert bad.status_code == 404
            ok = await c.post("/newsletter/daily/unsubscribe", params={"u": str(u.id), "t": tok},
                              content="List-Unsubscribe=One-Click",
                              headers={"content-type": "application/x-www-form-urlencoded"})
            assert ok.status_code == 200 and ok.json() == {"ok": True, "enabled": False}
        await db.refresh(await db.get(UserPreference, u.id))
        assert (await db.get(UserPreference, u.id)).daily_edition_at is None
    finally:
        app.dependency_overrides.clear()


# ── PR #21·#22 코드와 실제로 맞물리는지 (두 PR 이 합쳐진 뒤에만 돈다) ────────────

async def test_extras_with_real_corrections_api(db):
    pytest.importorskip("backend.app.routers.changes")
    from backend.app.models.cluster_change_log import ClusterChangeLog

    c = _cluster("UA", "Strike on Kyiv kills 4", sources=5)
    db.add(c)
    await db.flush()
    db.add_all([
        ClusterChangeLog(cluster_id=c.id, field="title", old_value="Strike on Kyiv kills 40",
                         new_value="Strike on Kyiv kills 4", reason="admin_edit", updated_by="boss@example.com",
                         created_at=NOW - timedelta(hours=3), cluster_title=c.title, country_code="UA"),
        ClusterChangeLog(cluster_id=c.id, field="title", old_value="a", new_value="b", reason="reprocess",
                         updated_by=None, created_at=NOW - timedelta(hours=2), cluster_title=c.title, country_code="UA"),
    ])
    await db.flush()
    got = await X.corrections_since(db, NOW - timedelta(hours=24), "en")
    assert len(got) == 1 and got[0]["after"] == "Strike on Kyiv kills 4" and "boss" not in str(got)
    await db.execute(delete(ClusterChangeLog))


async def test_extras_with_real_rank_api(db, monkeypatch):
    tr = pytest.importorskip("backend.app.routers.tension_rank")

    async def fake_build(db_, now=None):
        return tr.TensionRankOut(updated_at=NOW.isoformat(), total=1, items=[
            tr.TensionRankItem(country_code="UA", rank=2, outlets_7d=40, week=[5] * 7, rank_30d_ago=5,
                               rank_change=3, direction="worse", rank_history=[5] * 31)])

    monkeypatch.setattr(tr, "build_rank", fake_build)
    got = await X.rank_table(db, NOW)
    assert got == {"UA": {"rank": 2, "rank_30d_ago": 5, "rank_change": 3, "direction": "worse"}}


# ── 예약 등록 ────────────────────────────────────────────────────────────────

def test_daily_edition_is_scheduled_every_day():
    from celery.schedules import crontab
    from worker.celery_app import app as celery_app
    import worker.tasks  # noqa: F401 — 작업 등록

    s = celery_app.conf.beat_schedule
    assert s["daily-edition-send-ko"]["schedule"] == crontab(minute=0, hour=22) and s["daily-edition-send-ko"]["args"] == ["ko"]
    assert s["daily-edition-send-en"]["schedule"] == crontab(minute=0, hour=11) and s["daily-edition-send-en"]["args"] == ["en"]
    assert s["daily-edition-send-ko"]["task"] in celery_app.tasks
