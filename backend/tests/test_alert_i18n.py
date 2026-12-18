"""알림함 언어 (2026-12-18): 영어 화면에서도 알림 제목이 한국어로 보이던 것.

- 저장: 받는 사람 계정 언어로 제목·본문 첫 줄을 고른다.
- 읽기: GET /me/notifications?lang= 이 이슈 제목을 화면 언어로 다시 고른다.
- 이슈가 합쳐지면 알림도 남는 이슈로 옮긴다.
"""
import uuid
from datetime import datetime, timezone

import pytest
from sqlalchemy import select

from backend.app.models.content_translation import ContentTranslation
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.notification import Notification
from backend.app.models.user import UserArea
from backend.tests.pricing_helpers import client, make_user

pytestmark = pytest.mark.asyncio

EN = "Russia strikes Dnipro rail bridge"
KO = "러시아, 드니프로 철도교 타격"


async def _cluster(db, **kw) -> IssueCluster:
    t = datetime.now(timezone.utc)
    c = IssueCluster(id=uuid.uuid4(), cluster_key=f"k-{uuid.uuid4()}", geohash5="u8vxn", topic="conflict",
                     title=kw.pop("title", EN), title_ko=kw.pop("title_ko", KO), country_code="UA",
                     first_event_at=t, last_event_at=t, window_start=t, window_end=t, source_tiers=["A"], **kw)
    db.add(c)
    await db.flush()
    return c


async def _follow(db, user, cc="UA"):
    db.add(UserArea(user_id=user.id, area_type="country", country_code=cc, notify_verified=True, notify_fast=True))
    await db.flush()


async def test_saved_in_each_recipients_language(db):
    from worker.push.push_service import save_in_app_notifications
    ko = await make_user(db, "pro", lang="ko", home_country="KR")
    en = await make_user(db, "pro", lang="en", home_country="US")
    zh = await make_user(db, "pro", lang="zh")
    ja = await make_user(db, "pro", lang="ja")
    for u in (ko, en, zh, ja):
        await _follow(db, u)
    c = await _cluster(db)
    db.add(ContentTranslation(entity_type="cluster", entity_id=str(c.id), field="title", lang="zh",
                              text="俄罗斯袭击第聂伯罗铁路桥", source_hash="x", provider="claude", model="m"))
    await db.flush()

    n = await save_in_app_notifications(str(c.id), c.title, "UA", "fast", db, cluster_topic="conflict",
                                        cluster_title_ko=c.title_ko)
    assert n == 4
    got = {r.user_id: r for r in (await db.execute(select(Notification).where(Notification.cluster_id == c.id))).scalars()}
    assert got[ko.id].title == f"🚨 {KO}"
    assert got[ko.id].body.startswith("속보 알림")
    assert got[en.id].title == f"🚨 {EN}"
    assert got[en.id].body.startswith("Breaking alert")
    assert "관점" not in got[en.id].body and "/" not in got[en.id].body.split("\n")[0]
    assert got[zh.id].title == "🚨 俄罗斯袭击第聂伯罗铁路桥"
    assert got[ja.id].title == f"🚨 {EN}"  # 번역이 없으면 영어
    for u in (en, zh, ja):
        assert not any("\uac00" <= ch <= "\ud7a3" for ch in got[u.id].title + got[u.id].body)


async def test_inbox_follows_screen_language(db):
    user = await make_user(db, "pro", lang="ko", home_country="KR")
    c = await _cluster(db)
    # 예전처럼 한국어로 저장된 알림 (이슈 있음 / 이슈가 지워져 연결이 끊김) + 이슈 없는 안내
    db.add_all([
        Notification(user_id=user.id, type="fast", cluster_id=c.id, title=f"🚨 {KO}", body="속보 알림 / Breaking alert"),
        Notification(user_id=user.id, type="verified", cluster_id=None, title="⚠️ 아마존 노동자 시위", body="공식 확인된 이슈입니다 / Verified issue"),
        Notification(user_id=user.id, type="trial_nudge", cluster_id=None, title="Pro 체험 중 · 3일 경과", body="현재 관심 지역의 긴장도를 확인하세요"),
    ])
    await db.flush()

    async with client(db, user) as http:
        en = (await http.get("/me/notifications", params={"lang": "en"})).json()
        ko = (await http.get("/me/notifications", params={"lang": "ko"})).json()
        raw = (await http.get("/me/notifications")).json()
        zh = (await http.get("/me/notifications", params={"lang": "zh-CN"})).json()

    by = lambda L: {x["type"]: x for x in L}  # noqa: E731
    e = by(en)
    assert e["fast"]["title"] == f"🚨 {EN}"
    assert e["fast"]["body"].split("\n")[0] == "Breaking alert"
    assert e["fast"]["body"].count("\n") == 1 and "관점" not in e["fast"]["body"]
    assert e["verified"]["title"] == "⚠️ The story for this alert is no longer available."
    assert e["verified"]["body"] == "Verified issue"
    assert e["trial_nudge"]["title"] == "Pro 체험 중 · 3일 경과"  # 이슈 알림이 아닌 것은 손대지 않는다
    k = by(ko)
    assert k["fast"]["title"] == f"🚨 {KO}" and k["fast"]["body"].startswith("속보 알림\n")
    assert k["verified"]["title"] == "⚠️ 아마존 노동자 시위"
    r = by(raw)
    assert r["fast"]["title"] == f"🚨 {KO}" and r["fast"]["body"] == "속보 알림 / Breaking alert"
    z = by(zh)
    assert z["fast"]["title"] == f"🚨 {EN}" and z["fast"]["machine_translated"] is False


async def test_inbox_uses_saved_machine_translation(db):
    user = await make_user(db, "pro", lang="en")
    c = await _cluster(db)
    db.add(ContentTranslation(entity_type="cluster", entity_id=str(c.id), field="title", lang="fr",
                              text="La Russie frappe un pont ferroviaire à Dnipro", source_hash="x", provider="claude", model="m"))
    db.add(Notification(user_id=user.id, type="verified", cluster_id=c.id, title=f"⚠️ {KO}", body="x"))
    await db.flush()
    async with client(db, user) as http:
        fr = (await http.get("/me/notifications", params={"lang": "fr"})).json()
    assert fr[0]["title"] == "⚠️ La Russie frappe un pont ferroviaire à Dnipro"
    assert fr[0]["machine_translated"] is True


async def test_merge_moves_alerts_to_the_surviving_story(db):
    from backend.app.services.alert_i18n import repoint_notifications
    user = await make_user(db, "pro")
    winner = await _cluster(db)
    loser = await _cluster(db, title="Dnipro bridge hit", title_ko="드니프로 다리 피격")
    db.add(Notification(user_id=user.id, type="fast", cluster_id=loser.id, title="🚨 Dnipro bridge hit", body="Breaking alert"))
    await db.flush()
    await repoint_notifications(db, loser.id, winner.id)
    rows = (await db.execute(select(Notification.cluster_id).where(Notification.user_id == user.id))).scalars().all()
    assert rows == [winner.id]
