"""화면 약속과 알림 동작 맞추기 (12/13 전수 검토 S2·S3·S11).

- S2: 확인 전 소식은 알림 줄에 "미확인"/"Unconfirmed". 점수(KScore·0~100)는 알림 글자에 없다.
- S3: 조용한 시간에 걸러진 알림은 끝나는 시각에 요약 1건으로 간다.
- S11: 같은 소식 두 번 금지 기억 기간 = 묶음이 정리되는 7일.
"""
import json
import uuid
from datetime import datetime, time as dt_time, timezone
from unittest.mock import patch

import pytest

from backend.app.models.user import User, UserPreference, UserPushToken
from worker.push.push_service import (
    ALERT_DEDUP_TTL,
    DIGEST_BUFFER_KEY_PREFIX,
    QUIET_MISSED_PREFIX,
    _SuppressedInfo,
    _queue_quiet_missed,
    _unconfirmed_mark,
    flush_alert_digests,
    quiet_summary_text,
    send_quiet_summaries,
)


def test_dedup_lasts_as_long_as_a_story():
    assert ALERT_DEDUP_TTL == 7 * 86400


def test_unconfirmed_mark():
    assert _unconfirmed_mark({"verified": False}, "en") == " (Unconfirmed)"
    assert _unconfirmed_mark({"verified": False}, "ko") == " (미확인)"
    assert _unconfirmed_mark({"verified": True}, "en") == ""
    # 예전 버퍼 항목: verified 칸이 없으면 레인으로
    assert _unconfirmed_mark({"lane": "verified"}, "en") == ""
    assert _unconfirmed_mark({"lane": "fast"}, "en") == " (Unconfirmed)"


def test_quiet_summary_text_has_no_scores():
    items = [{"cluster_id": str(i), "title": f"Story {i}", "title_ko": f"소식 {i}", "verified": i % 2 == 0}
             for i in range(5)]
    title, body = quiet_summary_text(items, "en")
    assert title == "5 updates during quiet hours"
    assert body.splitlines()[0] == "· Story 0"
    assert body.splitlines()[1] == "· Story 1 (Unconfirmed)"
    assert body.splitlines()[-1] == "+2 more"
    title_ko, body_ko = quiet_summary_text(items[:1], "ko")
    assert title_ko == "조용한 시간 동안 소식 1건"
    assert body_ko == "· 소식 0"
    for text in (title, body, title_ko, body_ko):
        assert "KScore" not in text and "Severity" not in text and "심각도" not in text


async def _user(db, *, qh=None, tz="Asia/Seoul", lang="en"):
    user = User(firebase_uid=f"uid-{uuid.uuid4()}", plan="pro")
    db.add(user)
    await db.flush()
    db.add(UserPreference(user_id=user.id, quiet_hours_start=qh[0] if qh else None,
                          quiet_hours_end=qh[1] if qh else None, timezone=tz, language=lang))
    db.add(UserPushToken(user_id=user.id, fcm_token=f"token-{uuid.uuid4()}", platform="web"))
    await db.flush()
    return user


@pytest.mark.asyncio
async def test_quiet_missed_only_records_dnd(redis_mock):
    a, b = uuid.uuid4(), uuid.uuid4()
    n = await _queue_quiet_missed(
        [_SuppressedInfo(a, "web", "dnd"), _SuppressedInfo(b, "web", "daily_limit")],
        "c1", "Title", None, False, redis_mock,
    )
    assert n == 1
    assert await redis_mock.exists(f"{QUIET_MISSED_PREFIX}{a}")
    assert not await redis_mock.exists(f"{QUIET_MISSED_PREFIX}{b}")


@pytest.mark.asyncio
async def test_quiet_summary_waits_until_quiet_hours_end(db, redis_mock):
    user = await _user(db, qh=(dt_time(23, 0), dt_time(7, 0)), tz="Asia/Seoul")
    await _queue_quiet_missed([_SuppressedInfo(user.id, "web", "dnd")], "c1", "A", None, False, redis_mock)
    await _queue_quiet_missed([_SuppressedInfo(user.id, "web", "dnd")], "c1", "A", None, True, redis_mock)
    await _queue_quiet_missed([_SuppressedInfo(user.id, "web", "dnd")], "c2", "B", None, False, redis_mock)

    # 서울 03:00 = UTC 18:00 (전날): 아직 조용한 시간
    with patch("worker.push.push_service._split_and_send", return_value=(1, [], {})) as fcm:
        r = await send_quiet_summaries(db, redis_mock, now_utc=datetime(2026, 12, 13, 18, 0, tzinfo=timezone.utc))
    assert r["waiting"] == 1 and r["sent"] == 0 and not fcm.called

    # 서울 07:17 = UTC 22:17: 끝남 → 요약 1건, 같은 소식은 한 번(확인된 쪽으로)
    with patch("worker.push.push_service._split_and_send", return_value=(1, [], {})) as fcm:
        r = await send_quiet_summaries(db, redis_mock, now_utc=datetime(2026, 12, 13, 22, 17, tzinfo=timezone.utc))
    assert r["sent"] == 1
    kwargs = fcm.call_args.kwargs
    assert kwargs["title"] == "2 updates during quiet hours"
    assert kwargs["body"] == "· A\n· B (Unconfirmed)"
    assert not await redis_mock.exists(f"{QUIET_MISSED_PREFIX}{user.id}")


@pytest.mark.asyncio
async def test_digest_marks_unconfirmed_lines(db, redis_mock):
    user = await _user(db, lang="en")
    key = f"{DIGEST_BUFFER_KEY_PREFIX}{user.id}"
    for cid, title, verified in (("c1", "Verified story", True), ("c2", "Early story", False)):
        await redis_mock.rpush(key, json.dumps({
            "cluster_id": cid, "title": title, "title_ko": title, "country_code": "", "severity": 50,
            "kscore": 5.0, "lane": "fast", "verified": verified, "ts": 1, "log_id": None,
            "platform": "web", "language": "en", "tz_name": "", "home_country": "",
        }))
    with patch("worker.push.push_service._split_and_send", return_value=(1, [], {})) as fcm:
        await flush_alert_digests(db=db, redis=redis_mock)
    body = fcm.call_args.kwargs["body"]
    assert "· Verified story\n" in body + "\n"
    assert "· Early story (Unconfirmed)" in body
    assert "KScore" not in body


@pytest.mark.asyncio
async def test_digest_skips_story_already_in_dynamic_island(db, redis_mock):
    user = await _user(db, lang="en")
    key = f"{DIGEST_BUFFER_KEY_PREFIX}{user.id}"
    for cid, title in (("c1", "Shown in the island"), ("c2", "Only by push")):
        await redis_mock.rpush(key, json.dumps({
            "cluster_id": cid, "title": title, "title_ko": title, "country_code": "", "severity": 50,
            "kscore": 5.0, "lane": "verified", "verified": True, "ts": 1, "log_id": None,
            "platform": "web", "language": "en", "tz_name": "", "home_country": "",
        }))
    await redis_mock.setex(f"la:u:{user.id}:c1", 3600, "1")
    with patch("worker.push.push_service._split_and_send", return_value=(1, [], {})) as fcm:
        await flush_alert_digests(db=db, redis=redis_mock)
    body = fcm.call_args.kwargs["body"]
    assert "Only by push" in body and "Shown in the island" not in body
    # 푸시로 보낸 소식은 아일랜드가 다시 띄우지 않게 표시
    assert await redis_mock.exists(f"push:u:{user.id}:c2")
