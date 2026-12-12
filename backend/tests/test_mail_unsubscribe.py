"""유저 메일 수신거부 — 원클릭 헤더(RFC 8058)·원클릭 주소·체험 메일 발송 경로."""
import uuid
from datetime import datetime, timezone
from unittest.mock import patch

import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import select

from backend.app.core import mailer
from backend.app.main import app
from backend.app.models.brief_subscriber import BriefSubscriber
from backend.app.models.user import User
import backend.app.routers.briefs as briefs_router
import backend.app.routers.newsletter as newsletter_router


@pytest.fixture
async def client(db):
    async def override_get_db():
        yield db

    app.dependency_overrides[briefs_router.get_db] = override_get_db
    app.dependency_overrides[newsletter_router.get_db] = override_get_db
    briefs_router.limiter.enabled = False
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            yield c
    finally:
        briefs_router.limiter.enabled = True
        app.dependency_overrides.clear()


def test_one_click_headers_and_urls():
    uid = uuid.uuid4()
    urls = mailer.member_unsubscribe_urls(uid)
    t = mailer.member_unsubscribe_token(uid)
    assert urls["page"] == f"https://www.wewantpeace.live/unsubscribe?token={t}"
    assert urls["one_click"].endswith(f"/newsletter/unsubscribe/one-click?token={t}")
    assert urls["one_click"].startswith("https://")
    h = mailer.one_click_headers(urls["one_click"])
    assert h == {"List-Unsubscribe": f"<{urls['one_click']}>",
                 "List-Unsubscribe-Post": "List-Unsubscribe=One-Click"}
    sub = mailer.subscriber_unsubscribe_urls("tok1234567890")
    assert sub["one_click"].endswith("/briefs/unsubscribe/one-click?token=tok1234567890")


@pytest.mark.asyncio
async def test_brief_one_click(client, db):
    sub = BriefSubscriber(email=f"oc-{uuid.uuid4().hex[:6]}@example.com", countries=["UA"], lang="en",
                          token=uuid.uuid4().hex, status="active", consent_at=datetime.now(timezone.utc))
    db.add(sub)
    await db.flush()

    r = await client.get("/briefs/unsubscribe/one-click", params={"token": sub.token})
    assert r.status_code == 303 and r.headers["location"].endswith(f"/brief/unsubscribe?token={sub.token}")
    assert sub.status == "active"  # GET 은 확인 화면으로만 보낸다

    # 메일 앱이 보내는 그대로: 쿼리에 토큰, 본문은 폼
    r = await client.post("/briefs/unsubscribe/one-click", params={"token": sub.token},
                          content="List-Unsubscribe=One-Click",
                          headers={"Content-Type": "application/x-www-form-urlencoded"})
    assert r.status_code == 200 and r.json() == {"status": "unsubscribed"}
    got = (await db.execute(select(BriefSubscriber).where(BriefSubscriber.id == sub.id))).scalar_one()
    assert got.status == "unsubscribed" and got.unsubscribed_at is not None

    r = await client.post("/briefs/unsubscribe/one-click", params={"token": "nope-nope-nope"})
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_member_one_click(client, db):
    user = User(firebase_uid=f"oc-{uuid.uuid4()}", plan="free", email=f"m-{uuid.uuid4().hex[:6]}@example.com",
                marketing_agreed_at=datetime.now(timezone.utc))
    db.add(user)
    await db.flush()
    token = mailer.member_unsubscribe_token(user.id)

    r = await client.get("/newsletter/unsubscribe/one-click", params={"token": token})
    assert r.status_code == 303 and r.headers["location"].endswith(f"/unsubscribe?token={token}")

    newsletter_router.limiter.enabled = False
    try:
        r = await client.post("/newsletter/unsubscribe/one-click", params={"token": token},
                              content="List-Unsubscribe=One-Click",
                              headers={"Content-Type": "application/x-www-form-urlencoded"})
        assert r.status_code == 200 and r.json()["status"] == "ok"
        assert user.marketing_agreed_at is None
        r = await client.post("/newsletter/unsubscribe/one-click", params={"token": token})
        assert r.json()["status"] == "already_unsubscribed"
    finally:
        newsletter_router.limiter.enabled = True


def test_weekly_send_has_both_headers():
    from worker.weekly import send as S

    r = S.Recipient(email="a@example.com", kind="subscriber", token="subtoken12345", lang="en")
    with patch("worker.weekly.render.render_email", return_value={"subject": "s", "html": "h", "text": "t"}), \
         patch("backend.app.core.mailer.send_email", return_value=True) as mail, \
         patch.object(S.time, "sleep"):
        out = S.send_edition({}, [r], "en")
    assert out["sent"] == 1
    headers = mail.call_args.kwargs["headers"]
    assert headers["List-Unsubscribe-Post"] == "List-Unsubscribe=One-Click"
    assert headers["List-Unsubscribe"].endswith("/briefs/unsubscribe/one-click?token=subtoken12345>")


@pytest.mark.asyncio
async def test_trial_email_sends_without_smtp(monkeypatch):
    """SMTP 변수가 없어도 (프로덕션 worker 그대로) Resend 경로로 나가고 수신거부가 붙는다."""
    for k in ("SMTP_USER", "SMTP_PASS", "SMTP_PASSWORD", "SMTP_FROM"):
        monkeypatch.delenv(k, raising=False)
    from worker import tasks

    uid = uuid.uuid4()
    with patch("backend.app.core.mailer.send_email", return_value=True) as mail:
        ok = await tasks._send_trial_email(
            user_email="t@example.com", user_name="T", subject="Pro 체험이 내일 끝나요",
            template_name="trial_expiring.html",
            template_vars={"user_name": "T", "missed_count": 2, "lang": "ko", "upgrade_url": "https://x/upgrade"},
            user_id=uid,
        )
    assert ok is True
    to, subject, html = mail.call_args.args[:3]
    assert to == "t@example.com"
    urls = mailer.member_unsubscribe_urls(uid)
    assert urls["page"] in html and "수신거부" in html
    assert mail.call_args.kwargs["headers"] == mailer.one_click_headers(urls["one_click"])
    assert "from_addr" not in mail.call_args.kwargs  # SMTP 계정 주소로 바뀌지 않고 기본 발신 주소


def test_admin_bulk_passes_headers(monkeypatch):
    from backend.app.routers import admin

    monkeypatch.setenv("RESEND_API_KEY", "k")
    with patch.object(admin, "_send_via_resend", return_value={}) as send:
        out = admin._send_email_bulk([("a@x.com", "s", "h", {"List-Unsubscribe": "<u>"}), ("b@x.com", "s", "h")])
    assert out["sent"] == 2
    assert send.call_args_list[0].args[5] == {"List-Unsubscribe": "<u>"}
    assert send.call_args_list[1].args[5] is None
    footer = admin._unsubscribe_footer("https://www.wewantpeace.live/unsubscribe?token=a&b")
    assert "token=a&amp;b" in footer and "수신거부" in footer and "Unsubscribe" in footer
