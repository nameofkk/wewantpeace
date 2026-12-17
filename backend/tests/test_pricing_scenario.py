"""요금제 개편 PRD 10장 시나리오: 결제·권한·알림·메일·만료가 한 사람에게 이어서 맞게 도는지.

무료 사용자 → 로그인 전 결제 버튼 → 로그인 → 결제 이어짐 기록 → 여행 패스 결제 웹훅 → Pro 권한
(장소 10곳, 요약 알림, 30일 되감기, 안부 연락처 5명과 초대 메일, 매일판 메일) → 사건이 나면 반경 장소에만 알림
→ 패스가 끝나면 무료로 돌아가며 장소 상한 정리, 알림 빈도는 다시 바로 → 결제 단계 숫자.
"""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from sqlalchemy import select

from backend.app.models.paywall_event import PaywallEvent
from backend.app.models.subscription import Subscription
from backend.app.models.user import UserArea, UserPushToken
from backend.tests.pricing_helpers import client, make_user

pytestmark = pytest.mark.asyncio
BUSAN = (35.1796, 129.0756)
SESSION = "s-scenario-1"


class _TaskSession:
    """worker 작업이 여는 세션 자리에 테스트 세션을 넣는다 (begin 은 flush 만)."""

    def __init__(self, db):
        self._db = db

    def __getattr__(self, name):
        return getattr(self._db, name)

    def begin(self):
        db = self._db

        class _Tx:
            async def __aenter__(self):
                return db

            async def __aexit__(self, *exc):
                await db.flush()
                return False

        return _Tx()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


async def _targets(db, cc="KR", lat=None, lon=None):
    from worker.push.push_service import _get_target_tokens_by_platform
    res = await _get_target_tokens_by_platform(cc, False, 5.0, None, db, alert_kind="verified", lat=lat, lon=lon)
    return {t.fcm_token: t for t in res.tokens}


async def test_free_to_pass_to_free_end_to_end(db, monkeypatch):
    from backend.app.core.config import settings
    from backend.app.routers import dodopayments as dp
    from backend.app.services import pricing_mail
    from backend.app.services.paywall import PAYWALL_FUNNEL, funnel
    from backend.app.services.places import search_cities

    monkeypatch.setattr(settings, "dodo_product_travel_pass", "prod_tp")
    mails: list[str] = []
    monkeypatch.setattr(pricing_mail, "send_contact_invite", lambda *a, **k: mails.append(a[0]) or True)

    # 1) 로그인 전: 요금제 화면을 보고 Pro 를 눌렀는데 로그인이 필요했다
    async with client(db) as c:
        for action in ("shown", "click", "login_required"):
            r = await c.post("/me/paywall-event", json={"trigger": "plans", "action": action, "session_id": SESSION})
            assert r.status_code == 201

    # 2) 가입·로그인한 무료 사용자. 나라 2곳까지만 된다
    u = await make_user(db, "free", email="traveler@example.com", display_name="T", min_kscore=0,
                        alert_frequency="instant")
    db.add(UserPushToken(user_id=u.id, fcm_token="tok-u", platform="web", status="active",
                         last_seen_at=datetime.now(timezone.utc)))
    await db.flush()
    busan = search_cities("Busan", limit=1)[0]
    async with client(db, u) as c:
        for cc in ("UA", "IL"):
            assert (await c.post("/me/areas", json={"area_type": "country", "country_code": cc})).status_code == 201
        r = await c.post("/me/areas", json={"area_type": "radius", "geonameid": busan.geonameid, "radius_km": 50})
        assert r.status_code == 403 and r.json()["detail"]["code"] == "LIMIT_REACHED"
        assert r.json()["detail"]["next_plan"] == "pro"
        assert (await c.patch("/me/preferences", json={"alert_frequency": "daily"})).status_code == 403
        # 로그인 뒤 화면이 저장해 둔 결제를 이어서 열었다
        for action in ("resume", "checkout_open"):
            r = await c.post("/me/paywall-event", json={"trigger": "plans", "action": action, "session_id": SESSION,
                                                        "plan": "travel_pass"})
            assert r.status_code == 201

    # 3) Dodo 결제 웹훅: 여행 패스 30일
    pay = SimpleNamespace(payment_id="pay_scn", subscription_id=None, product_id="prod_tp", total_amount=599,
                          currency="USD", metadata={"user_id": str(u.id), "session_id": SESSION},
                          created_at=datetime.now(timezone.utc))
    await dp._handle_payment_succeeded(pay, db)
    await db.refresh(u)
    assert u.plan == "pro"
    sub = (await db.execute(select(Subscription).where(Subscription.user_id == u.id))).scalar_one()
    assert sub.billing_interval == "pass_30d" and sub.auto_renewing is False

    # 4) Pro 권한: 장소 10곳(도시+반경 포함), 요약 알림, 30일 되감기, 안부 연락처 5명
    async with client(db, u) as c:
        me = (await c.get("/me")).json()
        assert me["plan"] == "pro"
        r = await c.post("/me/areas", json={"area_type": "radius", "geonameid": busan.geonameid, "radius_km": 50})
        assert r.status_code == 201, r.text
        for cc in ("JP", "TW", "IN", "PK", "SD", "CD", "MM"):
            assert (await c.post("/me/areas", json={"area_type": "country", "country_code": cc})).status_code == 201
        r = await c.post("/me/areas", json={"area_type": "country", "country_code": "YE"})
        assert r.status_code == 403 and r.json()["detail"]["limit"] == 10
        r = await c.patch("/me/preferences", json={"alert_frequency": "daily"})
        assert r.status_code == 200 and r.json()["alert_frequency"] == "daily"
        ts = (datetime.now(timezone.utc) - timedelta(days=25)).isoformat()
        assert (await c.get("/history/at", params={"ts": ts})).status_code == 200
        ts90 = (datetime.now(timezone.utc) - timedelta(days=60)).isoformat()
        assert (await c.get("/history/at", params={"ts": ts90})).status_code == 403  # 60일은 업무용
        for i in range(2):
            assert (await c.post("/me/contacts", json={"email": f"family{i}@example.com"})).status_code == 201
    assert mails == ["family0@example.com", "family1@example.com"]
    # 매일판 메일도 Pro 혜택이라 패스로 받는다 (켜는 API 는 commit 을 해서 여기선 켠 값만 넣고 발송 대상만 본다)
    from backend.app.models.user import UserPreference
    from worker.daily.send import collect_daily_recipients
    pref = await db.get(UserPreference, u.id)
    pref.daily_edition_at = datetime.now(timezone.utc)
    await db.flush()
    daily = await collect_daily_recipients(db, explicit_lang=set(), tz_confirmed=set())
    assert any(r.user_id == str(u.id) for r in daily)

    # 5) 부산 근처 사건: 반경 장소로 알림 대상, 요약(하루) 설정이 따라온다. 서울 사건은 대상 아님
    got = await _targets(db, lat=BUSAN[0] + 0.2, lon=BUSAN[1])
    assert "tok-u" in got and got["tok-u"].frequency == "daily" and got["tok-u"].plan == "pro"
    assert "tok-u" not in await _targets(db, lat=37.5665, lon=126.9780)

    # 6) 패스가 끝났다: 매일 도는 만료 작업이 무료로 돌린다
    sub.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    await db.flush()
    from worker import tasks
    monkeypatch.setattr(tasks, "AsyncSessionLocal", lambda: _TaskSession(db))
    monkeypatch.setattr(tasks, "run_async", lambda coro: coro)
    out = await tasks.expire_subscriptions.run()
    assert out["downgraded"] >= 1
    await db.refresh(u)
    assert u.plan == "free"
    areas = (await db.execute(select(UserArea).where(UserArea.user_id == u.id)
                              .order_by(UserArea.created_at))).scalars().all()
    assert len(areas) == 10  # 지우지 않고
    assert [a.country_code for a in areas if a.is_active] == ["UA", "IL"]  # 먼저 넣은 2곳만 켜 둔다

    # 7) 무료로 돌아온 뒤: 부산 반경 장소는 꺼졌고, 우크라이나 알림은 바로 받는다(저장된 daily 무시)
    assert "tok-u" not in await _targets(db, lat=BUSAN[0] + 0.2, lon=BUSAN[1])
    ua = await _targets(db, cc="UA")
    assert ua["tok-u"].frequency == "instant" and ua["tok-u"].plan == "free"
    daily = await collect_daily_recipients(db, explicit_lang=set(), tz_confirmed=set())
    assert not any(r.user_id == str(u.id) for r in daily)  # 켠 기록은 남고 발송은 멈춘다

    # 8) 결제 단계 숫자: 이 한 사람의 흐름이 모든 단계에 잡힌다
    rows = (await db.execute(select(PaywallEvent).where(PaywallEvent.session_id == SESSION)
                             .order_by(PaywallEvent.created_at))).scalars().all()
    assert [r.action for r in rows] == list(PAYWALL_FUNNEL)
    assert rows[0].user_id is None and rows[-1].user_id == u.id
    steps = {s["action"]: s["sessions"] for s in (await funnel(db, PAYWALL_FUNNEL, days=1))["steps"]}
    assert all(steps[a] >= 1 for a in PAYWALL_FUNNEL)
