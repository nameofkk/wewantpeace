"""관리 콘솔 개편(2026-12-17)에 맞춘 서버 수정 검사.

docs/handoff-admin-1217.md 5장: 감사 기록 역할 이름, 설정 실제로 읽기, 예약 주소 분리, 옛 전체 발송 막기,
짧은 링크, 파트너 검색, 구독 id, 회원 정지·해제, 소셜 차트 라우트, 소스 주소 가리기.
"""
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import select

import backend.app.routers.admin as admin_mod
import backend.app.services.site_settings as site_mod
from backend.app.core.auth import _get_or_create_user
from backend.app.models.community import AdminLog, Feedback
from backend.app.models.partner import Partner
from backend.app.models.short_link import LinkClick, ShortLink
from backend.app.models.social_post import SocialPost
from backend.app.models.source_channel import SourceChannel
from backend.app.models.subscription import Subscription
from backend.tests.pricing_helpers import client, make_user
from sqlalchemy import BigInteger
from sqlalchemy.ext.compiler import compiles


# admin_logs.id 는 BigInteger 자동 증가라 SQLite 에서는 INTEGER 로 만들어야 번호가 붙는다 (Postgres 는 그대로)
@compiles(BigInteger, "sqlite")
def _bigint_sqlite(type_, compiler, **kw):
    return "INTEGER"


@contextmanager
def fake_redis(redis):
    """admin·site_settings 가 이름으로 가져온 get_redis 를 fakeredis 로 바꾼다."""
    olds = [(admin_mod, admin_mod.get_redis), (site_mod, site_mod.get_redis)]
    for mod, _ in olds:
        mod.get_redis = lambda: redis
    try:
        yield
    finally:
        for mod, fn in olds:
            mod.get_redis = fn


async def make_admin(db, email="boss@example.com"):
    u = await make_user(db, email=email)
    u.role = "admin"
    u.nickname = "실명관리자"
    await db.flush()
    return u


@pytest.mark.asyncio
async def test_logs_show_role_label_not_admin_name_or_email(db):
    admin = await make_admin(db)
    db.add(AdminLog(admin_id=admin.id, action="update_user", target_type="user", target_id="x",
                    detail={"to": "someone@example.com", "nested": ["a.b@test.org"]}))
    await db.flush()
    async with client(db, admin) as c:
        r = await c.get("/admin/logs")
    assert r.status_code == 200
    item = r.json()["items"][0]
    assert "admin_nickname" not in item
    assert item["admin_label"] == "운영팀 · 관리자"
    text = str(item)
    assert "someone@example.com" not in text and "a.b@test.org" not in text
    assert "so•••••@example.com" in text
    assert "실명관리자" not in text and "boss@example.com" not in text


@pytest.mark.asyncio
async def test_email_view_is_logged_without_address(db):
    admin = await make_admin(db)
    async with client(db, admin) as c:
        r = await c.post("/admin/audit/email-view", json={"target_type": "user", "target_id": "abc"})
    assert r.status_code == 204
    row = (await db.execute(select(AdminLog).where(AdminLog.action == "email_view"))).scalar_one()
    assert row.target_type == "user" and row.target_id == "abc" and row.detail is None


@pytest.mark.asyncio
async def test_settings_drop_prices_and_report_what_applies(db, redis_mock):
    admin = await make_admin(db)
    with fake_redis(redis_mock):
        async with client(db, admin) as c:
            r = await c.patch("/admin/settings", json={
                "maintenance_mode": False, "allow_signup": False, "notice_banner": "  점검 안내  ",
                "pro_price": 1, "pro_plus_price": 2,
            })
            assert r.status_code == 200, r.text
            body = r.json()
            assert "pro_price" not in body and "pro_plus_price" not in body
            assert body["allow_signup"] is False and body["notice_banner"] == "점검 안내"
            assert body["applied"] == ["allow_signup", "notice_banner", "maintenance_mode"] and body["pending"] == []
            assert body["effective"] is True
            too_long = await c.patch("/admin/settings", json={"notice_banner": "가" * 121})
            assert too_long.status_code == 422
            pub = await c.get("/public/site-config")
    assert pub.status_code == 200
    assert pub.json() == {"maintenance_mode": False, "allow_signup": False, "notice_banner": "점검 안내"}
    log = (await db.execute(select(AdminLog).where(AdminLog.action == "update_settings"))).scalar_one()
    assert log.detail["allow_signup"] is False and log.detail["before"]["allow_signup"] is True


@pytest.mark.asyncio
async def test_signup_closed_blocks_only_new_accounts(db, redis_mock):
    existing = await make_user(db)
    with fake_redis(redis_mock):
        await site_mod.write_site_settings({"allow_signup": False})
        again = await _get_or_create_user(existing.firebase_uid, db)
        assert again.id == existing.id
        with pytest.raises(HTTPException) as e:
            await _get_or_create_user(f"new-{uuid.uuid4()}", db)
        assert e.value.status_code == 403 and e.value.detail["code"] == "signup_closed"
        await site_mod.write_site_settings({"allow_signup": True})
        created = await _get_or_create_user(f"new-{uuid.uuid4()}", db)
        assert created.id is not None


@pytest.mark.asyncio
async def test_suspend_then_unsuspend_clears_fields_and_logs_reason(db):
    admin = await make_admin(db)
    u = await make_user(db)
    until = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
    async with client(db, admin) as c:
        r = await c.patch(f"/admin/users/{u.id}", json={"status": "suspended", "suspend_reason": "도배", "suspended_until": until})
        assert r.status_code == 200
        await db.refresh(u)
        assert u.status == "suspended" and u.suspend_reason == "도배" and u.suspended_until is not None
        r = await c.patch(f"/admin/users/{u.id}", json={"status": "active", "reason": "소명 받음"})
        assert r.status_code == 200
        await db.refresh(u)
        assert u.status == "active" and u.suspend_reason is None and u.suspended_until is None
        # 기간 없이 정지 = 풀 때까지
        r = await c.patch(f"/admin/users/{u.id}", json={"status": "suspended", "suspend_reason": "다시"})
        await db.refresh(u)
        assert u.status == "suspended" and u.suspended_until is None
        bad = await c.patch(f"/admin/users/{u.id}", json={"status": "banned"})
        assert bad.status_code == 422
        pro_plus = await c.patch(f"/admin/users/{u.id}", json={"plan": "pro_plus"})
        assert pro_plus.status_code == 422
    logs = (await db.execute(select(AdminLog).where(AdminLog.action == "update_user"))).scalars().all()
    assert any((l.detail or {}).get("reason") == "소명 받음" for l in logs)


@pytest.mark.asyncio
async def test_admin_cannot_lock_themselves_out(db):
    admin = await make_admin(db)
    async with client(db, admin) as c:
        assert (await c.patch(f"/admin/users/{admin.id}", json={"role": "user"})).status_code == 400
        assert (await c.patch(f"/admin/users/{admin.id}", json={"status": "suspended"})).status_code == 400
        assert (await c.delete(f"/admin/users/{admin.id}")).status_code == 400


@pytest.mark.asyncio
async def test_delete_user_logs_reason(db):
    admin = await make_admin(db)
    u = await make_user(db)
    async with client(db, admin) as c:
        r = await c.delete(f"/admin/users/{u.id}", params={"reason": "본인 요청"})
    assert r.status_code == 204
    log = (await db.execute(select(AdminLog).where(AdminLog.action == "delete_user"))).scalar_one()
    assert log.detail["reason"] == "본인 요청" and log.detail["before"]["status"] == "active"


@pytest.mark.asyncio
async def test_source_urls_hide_keys(db, redis_mock):
    admin = await make_admin(db)
    db.add(SourceChannel(display_name="키 있는 피드", tier="B", source_type="rss",
                         feed_url="https://feed.example.com/rss?q=war&api_key=SECRET123&lang=en",
                         api_endpoint="https://user:pw@api.example.com/v1?token=TOK456"))
    await db.flush()
    with fake_redis(redis_mock):
        async with client(db, admin, redis=redis_mock) as c:
            r = await c.get("/admin/sources")
    assert r.status_code == 200, r.text
    text = r.text
    assert "SECRET123" not in text and "TOK456" not in text and "user:pw" not in text
    item = r.json()["items"][0]
    assert item["feed_url"] == "https://feed.example.com/rss?q=war&api_key=•••&lang=en"


def test_social_chart_route_is_not_eaten_by_post_id():
    # FastAPI 는 먼저 적힌 라우트부터 맞춰 본다. /social/{post_id} 가 앞이면 'chart-data' 가 글 id 로 잡혀 500 이 난다
    from backend.app.main import app
    gets = [r.path for r in app.routes if getattr(r, "methods", None) and "GET" in r.methods]
    assert gets.index("/admin/social/chart-data") < gets.index("/admin/social/{post_id}")


@pytest.mark.asyncio
async def test_social_approver_is_role_not_email(db):
    admin = await make_admin(db)
    post = SocialPost(content_type="daily", lang="ko", body_text="글", dedup_key=f"k-{uuid.uuid4()}")
    db.add(post)
    await db.flush()
    async with client(db, admin) as c:
        assert (await c.post(f"/admin/social/{post.id}/approve")).status_code == 200
        r = await c.get(f"/admin/social/{post.id}")
    await db.refresh(post)
    assert post.approved_by == str(admin.id)
    assert r.json()["approved_by"] == "운영팀"


@pytest.mark.asyncio
async def test_old_bulk_sends_are_gone_and_weekly_schedule_has_own_address(db, redis_mock):
    admin = await make_admin(db)
    with fake_redis(redis_mock):
        async with client(db, admin) as c:
            assert (await c.post("/admin/weekly-report/send")).status_code == 410
            assert (await c.post("/admin/newsletter/send", json={"vol": 1, "data": {}})).status_code == 410
            assert (await c.post("/admin/newsletter/schedule", json={"enabled": False})).status_code == 410
            assert (await c.get("/admin/weekly-report/schedule")).json()["enabled"] is True
            r = await c.post("/admin/weekly-report/schedule", json={"enabled": False})
            assert r.status_code == 200 and r.json() == {"enabled": False}
            assert (await c.get("/admin/weekly-report/schedule")).json()["enabled"] is False
    assert await redis_mock.get("newsletter:auto_send") == "0"
    log = (await db.execute(select(AdminLog).where(AdminLog.action == "weekly_auto_send_toggle"))).scalar_one()
    assert log.detail == {"enabled": False, "before": {"enabled": True}}


@pytest.mark.asyncio
async def test_links_have_server_short_url_and_clicks_hide_ip(db):
    admin = await make_admin(db)
    link = ShortLink(code="abc123", target_url="https://www.wewantpeace.live/v2")
    db.add(link)
    await db.flush()
    db.add(LinkClick(link_id=link.id, ip_hash="deadbeef", user_agent="Mozilla/5.0", referer="https://x.com/", country_code="KR"))
    await db.flush()
    async with client(db, admin) as c:
        lst = await c.get("/admin/links")
        clicks = await c.get(f"/admin/links/{link.id}/clicks")
    assert lst.json()["items"][0]["short_url"].endswith("/r/abc123")
    row = clicks.json()[0]
    assert "ip_hash" not in row and "user_agent" not in row
    assert row["country_code"] == "KR" and row["referer"] == "https://x.com/"


@pytest.mark.asyncio
async def test_partner_search_accepts_q(db):
    admin = await make_admin(db)
    db.add(Partner(name="평화방송", contact_name="담당", company_type="media", status="prospect"))
    db.add(Partner(name="다른곳", company_type="media", status="prospect"))
    await db.flush()
    async with client(db, admin) as c:
        r = await c.get("/admin/partners", params={"q": "평화"})
    names = [p["name"] for p in r.json()["items"]]
    assert names == ["평화방송"]


@pytest.mark.asyncio
async def test_subscription_list_id_is_subscription_id(db):
    admin = await make_admin(db)
    payer = await make_user(db, plan="pro")
    granted = await make_user(db, plan="pro")
    sub = Subscription(user_id=payer.id, plan="pro", status="active", platform="google_play")
    db.add(sub)
    await db.flush()
    async with client(db, admin) as c:
        r = await c.get("/admin/subscriptions")
        items = {i["user_id"]: i for i in r.json()["items"]}
        assert items[str(payer.id)]["id"] == str(sub.id)
        assert items[str(payer.id)]["subscription_id"] == str(sub.id)
        assert items[str(granted.id)]["id"] == str(granted.id)
        assert items[str(granted.id)]["subscription_id"] is None
        # 회원 id 를 보내면 404 로 알려 준다 (예전에는 화면이 user.id 를 보냈다)
        assert (await c.patch(f"/admin/subscriptions/{granted.id}", json={"plan": "free"})).status_code == 404
        assert (await c.patch(f"/admin/subscriptions/{sub.id}", json={"plan": "pro_plus"})).status_code == 422


@pytest.mark.asyncio
async def test_feedback_without_nickname_is_anonymous_not_email(db):
    admin = await make_admin(db)
    u = await make_user(db, email="writer@example.com")
    db.add(Feedback(user_id=u.id, message="좋아요"))
    await db.flush()
    async with client(db, admin) as c:
        r = await c.get("/admin/feedbacks")
    assert r.json()["items"][0]["user_nickname"] == "익명"
    assert "writer@example.com" not in r.text


@pytest.mark.asyncio
async def test_clusters_severity_min_filter_is_accepted(db):
    admin = await make_admin(db)
    async with client(db, admin) as c:
        r = await c.get("/admin/clusters", params={"severity_min": 1})
    assert r.status_code == 200, r.text


@pytest.mark.asyncio
async def test_suspended_user_is_blocked_until_time_passes(db):
    from backend.app.core.auth import get_current_user
    import backend.app.core.auth as auth_mod

    u = await make_user(db)
    u.status = "suspended"
    u.suspended_until = datetime.now(timezone.utc) + timedelta(days=1)
    u.suspend_reason = "도배"
    await db.flush()
    old = auth_mod.DISABLE_AUTH
    auth_mod.DISABLE_AUTH = True  # X-Dev-UID 로 사람을 고르는 개발 경로
    try:
        with pytest.raises(HTTPException) as e:
            await get_current_user(authorization=None, x_dev_uid=u.firebase_uid, db=db)
        assert e.value.status_code == 403 and e.value.detail["code"] == "account_suspended"
        # 정지 끝 시각이 지나면 다음 요청에서 풀린다
        u.suspended_until = datetime.now(timezone.utc) - timedelta(minutes=1)
        await db.flush()
        again = await get_current_user(authorization=None, x_dev_uid=u.firebase_uid, db=db)
        assert again.status == "active" and again.suspended_until is None and again.suspend_reason is None
    finally:
        auth_mod.DISABLE_AUTH = old


# ── 주간 브리핑 미리보기 (2026-12-18) ──────────────────────────────────────────

from worker.weekly import preview as WP  # noqa: E402


def test_weekly_preview_rules():
    fri = datetime(2026, 12, 18, 1, 0, tzinfo=timezone.utc)
    sun_morning = datetime(2026, 12, 20, 7, 30, tzinfo=timezone.utc)
    sun_noon = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
    assert WP.blocked_reason(fri) is None and WP.blocked_reason(sun_morning) is None
    assert WP.blocked_reason(sun_noon) == "sunday"
    # 만드는 중이면 못 만들고, 20분 넘게 멈춰 있으면 실패로 보고 다시 만들 수 있다
    assert WP.can_build({"state": "building", "started_at": fri.isoformat()}, fri + timedelta(minutes=5)) == (False, "building")
    assert WP.state_view({"state": "building", "started_at": fri.isoformat()}, fri + timedelta(minutes=25))["state"] == "failed"
    assert WP.can_build({"state": "building", "started_at": fri.isoformat()}, fri + timedelta(minutes=25)) == (True, None)
    assert WP.can_build({"state": "ready", "built_at": fri.isoformat()}, fri + timedelta(minutes=10)) == (False, "cooldown")
    assert WP.can_build({"state": "ready", "built_at": fri.isoformat()}, fri + timedelta(hours=1)) == (True, None)
    assert WP.can_build(None, sun_noon) == (False, "sunday")
    # 일요일 밤에 만든 실제 호가 아직 다 안 나갔으면 그게 이번에 나갈 호
    made = datetime(2026, 12, 13, 20, 0, tzinfo=timezone.utc)
    assert WP.next_is_saved(made, None, None, made + timedelta(hours=3))
    assert WP.next_is_saved(made, made, None, made + timedelta(hours=10))
    assert not WP.next_is_saved(made, made, made, made + timedelta(hours=20))
    assert not WP.next_is_saved(made, None, None, made + timedelta(days=3))
    # 실제 호보다 먼저 만든 미리보기는 낡은 것
    assert WP.preview_is_current({"built_at": fri.isoformat()}, made)
    assert not WP.preview_is_current({"built_at": made.isoformat()}, fri)


@pytest.mark.asyncio
async def test_weekly_preview_lists_and_renders_saved_editions(db, redis_mock):
    from backend.app.models.weekly_edition import WeeklyEdition
    from backend.tests.test_weekly_edition import _edition

    admin = await make_admin(db)
    sent = datetime.now(timezone.utc) - timedelta(days=4)
    db.add(WeeklyEdition(week_key="2026-W50", status="ready", data=_edition(),
                         created_at=sent - timedelta(hours=11), sent_ko_at=sent, sent_en_at=sent + timedelta(hours=13)))
    await db.flush()
    with fake_redis(redis_mock):
        r = await admin_mod.weekly_report_editions(admin=admin, db=db)
        assert [e["week"] for e in r["editions"]] == ["2026-W50"]
        assert r["editions"][0]["sent_ko_at"] and r["editions"][0]["stories"] >= 1
        # 지난 호는 다 나갔고 미리보기도 없다: 다음 호는 미리보기, 아직 없음
        assert r["next"]["kind"] == "preview" and r["next"]["state"] == "none"
        for lang in ("ko", "en"):
            p = await admin_mod.weekly_report_preview(week="2026-W50", lang=lang, admin=admin, db=db)
            assert p["kind"] == "saved" and p["sent_at"] and p["subject"]
            # 새 편지 디자인이 들어가기 전에 만든 호: 예전 모양이라고 알린다
            assert p["design"] == "old" and p["letter_error"] is None
            assert "<html" in p["html"].lower() and "{{" not in p["html"]
        with pytest.raises(HTTPException) as e:
            await admin_mod.weekly_report_preview(week="2026-W49", lang="ko", admin=admin, db=db)
        assert e.value.status_code == 404
        with pytest.raises(HTTPException) as e:
            await admin_mod.weekly_report_preview(week="../x", lang="ko", admin=admin, db=db)
        assert e.value.status_code == 400
        with pytest.raises(HTTPException) as e:
            await admin_mod.weekly_report_preview(week="next", lang="ko", admin=admin, db=db)
        assert e.value.status_code == 404


@pytest.mark.asyncio
async def test_weekly_preview_build_queues_worker_and_shows_next(db, redis_mock, monkeypatch):
    from backend.tests.test_weekly_edition import _edition
    import worker.celery_app as celery_mod

    admin = await make_admin(db)
    sent = []
    monkeypatch.setattr(celery_mod.app, "send_task", lambda name, **kw: sent.append((name, kw)))
    monkeypatch.setattr(WP, "blocked_reason", lambda now: None)   # 요일과 상관없이 검사
    with fake_redis(redis_mock):
        r = await admin_mod.weekly_report_preview_build(admin=admin, db=db)
        assert r["state"] == "building" and sent == [("worker.tasks.build_weekly_preview", {"queue": "process"})]
        # 만드는 중엔 또 맡기지 않는다
        with pytest.raises(HTTPException) as e:
            await admin_mod.weekly_report_preview_build(admin=admin, db=db)
        assert e.value.status_code == 409 and e.value.detail["code"] == "building"
        n = (await admin_mod.weekly_report_editions(admin=admin, db=db))["next"]
        assert n["state"] == "building" and n["can_build"] is False
        # worker 가 다 만들었다
        data = {**_edition(), "week_key": "2026-W51", "preview": True, "letter_error": "RuntimeError: 굽기 실패"}
        now = datetime.now(timezone.utc).isoformat()
        await redis_mock.set(WP.DATA_KEY, WP.dumps(data))
        await redis_mock.set(WP.STATE_KEY, WP.dumps({"state": "ready", "built_at": now, "week": "2026-W51",
                                                     "stories": 1, "status": "ready", "ai": {"calls": 3}}))
        n = (await admin_mod.weekly_report_editions(admin=admin, db=db))["next"]
        assert n["state"] == "ready" and n["week"] == "2026-W51" and "ai" not in n and n["blocked"] == "cooldown"
        p = await admin_mod.weekly_report_preview(week="next", lang="ko", admin=admin, db=db)
        assert p["kind"] == "preview" and p["week"] == "2026-W51" and p["built_at"] == now and p["html"]
        assert p["design"] == "old" and p["letter_error"] == "RuntimeError: 굽기 실패"
    logs = (await db.execute(select(AdminLog).where(AdminLog.action == "weekly_preview_build"))).scalars().all()
    assert len(logs) == 1


def test_weekly_preview_task_stores_in_redis_not_db(monkeypatch):
    """worker 작업: 실제 호와 같은 순서로 만들되 Redis 에만 두고, 8개 언어 번역은 부르지 않는다."""
    import asyncio
    import json
    from contextlib import asynccontextmanager

    import fakeredis.aioredis
    import backend.app.core.redis as redis_mod
    import worker.tasks as T
    from worker.weekly import edition, render
    from worker.weekly.letter import bake, compose, translate
    from backend.tests.test_weekly_edition import _edition

    fake = fakeredis.aioredis.FakeRedis(decode_responses=True)
    calls = []

    @asynccontextmanager
    async def fake_session():
        yield object()

    async def fake_build(db, now=None, use_ai=True):
        calls.append("build")
        return {**_edition(), "week_key": "2026-W51", "status_reason": None}

    async def fake_compose(db, data):
        return {"postcard": {}}

    async def fake_save(*a, **k):
        raise AssertionError("미리보기는 DB 에 저장하지 않는다")

    monkeypatch.setattr(redis_mod, "get_redis", lambda: fake)
    monkeypatch.setattr(T, "AsyncSessionLocal", fake_session)
    monkeypatch.setattr(edition, "build_edition", fake_build)
    monkeypatch.setattr(edition, "save_edition", fake_save)
    monkeypatch.setattr(render, "build_images", lambda data: {"map": "https://cdn.example/m.png"})
    monkeypatch.setattr(compose, "compose", fake_compose)
    monkeypatch.setattr(translate, "translate_ko_bits", lambda data: calls.append("ko_bits") or {})
    monkeypatch.setattr(translate, "translate_issue", lambda *a, **k: (_ for _ in ()).throw(AssertionError("8개 언어 번역 안 함")))
    monkeypatch.setattr(bake, "issue_images", lambda data: {"static": {}, "en": {}, "ko": {}})

    # 다른 검사가 쓰는 이벤트 루프를 건드리지 않게 따로 만든 루프에서 돌리고 원래 루프로 되돌린다
    try:
        prev = asyncio.get_event_loop()
    except RuntimeError:
        prev = None
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        r = T.build_weekly_preview()
        state = json.loads(loop.run_until_complete(fake.get(WP.STATE_KEY)))
        data = json.loads(loop.run_until_complete(fake.get(WP.DATA_KEY)))
        # 편지 만들기가 실패하면 예전 메일 모양으로 두되, 실패 이유를 남긴다
        async def broken_compose(db, data):
            raise RuntimeError("굽기 실패")
        monkeypatch.setattr(compose, "compose", broken_compose)
        r2 = T.build_weekly_preview()
        state2 = json.loads(loop.run_until_complete(fake.get(WP.STATE_KEY)))
        data2 = json.loads(loop.run_until_complete(fake.get(WP.DATA_KEY)))
    finally:
        loop.close()
        asyncio.set_event_loop(prev)
    assert r == {"week": "2026-W51", "status": "ready"}
    assert calls == ["build", "ko_bits", "build"]   # 두 번째는 편지 만들기가 실패해 번역까지 가지 않는다
    assert state["state"] == "ready" and state["week"] == "2026-W51" and state["built_at"]
    assert data["preview"] is True and data["letter"]["i18n"] == {} and data["images"]["map"]
    assert state["letter"] is True and state["letter_error"] is None
    assert r2["status"] == "ready" and state2["state"] == "ready" and state2["letter"] is False
    assert "letter" not in data2 and data2["letter_error"] == "RuntimeError: 굽기 실패" == state2["letter_error"]
