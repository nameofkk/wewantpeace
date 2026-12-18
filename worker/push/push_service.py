"""
PushService: FCM Multicast 푸시 발송.

레인 분리:
  Verified 레인: is_verified=True AND notify_verified=True 사용자
  Fast    레인: notify_fast=True 사용자 (Pro만 해당, 미확인 포함)

쿨다운: severity >= 90 → 30분, 그 외 → 1시간 (Redis key)
필터:
  - topics: 사용자가 선택한 토픽에 해당 이슈 topic이 포함된 경우만 발송
  - quiet_hours: 사용자 현지 시각이 조용한 시간 범위이면 발송 제외

플랫폼별 분리:
  - web: data-only 메시지 (SW onBackgroundMessage에서 표시)
  - android/ios: notification + data 메시지 (시스템 트레이 자동 표시, 상단 배너)

Delivery Integrity (Sprint 2):
  - 전송 전 AlertDeliveryLog(decision='pending') INSERT
  - FCM ACK 후 decision → 'sent'
  - FCM 실패 후 decision → 'failed' + failure_reason
  - 억제 시 decision → 'suppressed' + suppression_reason
  - 멀티디바이스: 유저당 last_seen_at 최신 1개 토큰만 발송
  - collapse_key: spike_event_id 기반 중복 알림 완화
"""
import json
import logging
import time as _time
import uuid as _uuid
from collections import defaultdict
from datetime import datetime, timedelta, timezone, time as dt_time
from typing import Optional
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.user import User, UserArea, UserPreference, UserPushToken
from backend.app.models.notification import Notification
from backend.app.models.alert_delivery_log import AlertDeliveryLog
from backend.app.core.config import settings

logger = logging.getLogger(__name__)

# FCM 에러 중 토큰 무효를 나타내는 에러 코드들
_INVALID_TOKEN_ERRORS = {
    "UNREGISTERED",
    "INVALID_ARGUMENT",
    "SENDER_ID_MISMATCH",
    "NOT_FOUND",
}

COOLDOWN_SECONDS = 3600  # 1시간 (기본)
COOLDOWN_SECONDS_CRITICAL = 1800  # 30분 (severity >= 90)
_COOLDOWN_KEY_PREFIX = "push:cooldown:"

# ── Alert Digest Buffer: 개별 즉시 발송 → 유저별 요약 묶음 발송 ──────────────
DIGEST_BUFFER_KEY_PREFIX = "alert:digest:"
DIGEST_BUFFER_TTL = 7200  # 버퍼 최대 보존 2시간 (미수신 방지)
# 같은 소식 두 번 금지(화면 약속 "never the same event twice"). 묶음은 7일 뒤 정리되므로 7일 동안 기억한다
ALERT_DEDUP_TTL = 7 * 86400
# 조용한 시간에 못 보낸 알림: 끝나는 시각에 요약 1건(화면 약속 "you get one summary at 07:00")
QUIET_MISSED_PREFIX = "quiet:missed:"
QUIET_MISSED_TTL = 36 * 3600
QUIET_SUMMARY_MAX_LINES = 3
# 같은 소식을 푸시와 다이내믹 아일랜드로 겹쳐 보내지 않기 위한 표시 (사람·소식마다 48시간)
LIVE_ACTIVITY_SHOWN_PREFIX = "la:u:"   # live_activity.py 가 아일랜드로 보낸 뒤 남긴다
PUSH_SENT_PREFIX = "push:u:"           # 여기서 푸시로 보낸 뒤 남긴다
DIGEST_MAX_DISPLAY = 3  # 요약에 표시할 최대 이벤트 건수

# ── Spike Push Count: FREE 유저 spike 알림 횟수 추적 (Pro 전환 프롬프트) ──
_SPIKE_PUSH_COUNT_PREFIX = "spike_push_count:"
_SPIKE_PUSH_COUNT_TTL = 30 * 86400  # 30일

# T12: 일일 푸시 상한
# 요금제별 하루 상한은 core/entitlements.py 가 기준 (2026-12-14 개편: free 5, pro 50, business 200)
from backend.app.core.entitlements import limits_for as _limits_for, normalize_plan as _normalize_plan  # noqa: E402

DAILY_PUSH_LIMITS = {
    "free": _limits_for("free").daily_push,
    "pro": _limits_for("pro").daily_push,
    "pro_plus": _limits_for("pro_plus").daily_push,
    "business": _limits_for("business").daily_push,
}

# 알림 빈도(하루 요약·주간 요약)를 고른 사람의 대기열. 아침 8시(현지)에 다이제스트 버퍼로 옮겨 1건으로 보낸다.
SUMMARY_BUFFER_KEY_PREFIX = "alert:summary:"
SUMMARY_BUFFER_TTL = 8 * 86400
SUMMARY_SEND_HOUR = 8
_DAILY_PUSH_KEY_PREFIX = "push:daily:"
_DAILY_LIMIT_NOTIFIED_PREFIX = "push:daily_limit_notified:"

# 일일 상한 도달 알림 텍스트
_DAILY_LIMIT_MESSAGES = {
    "ko": {
        "free": {
            "title": "오늘의 알림 상한 도달",
            "body": "오늘 알림 {limit}건을 모두 받았습니다. Pro로 업그레이드하면 하루 50건까지, 또는 하루 요약 1건으로 받을 수 있습니다.",
        },
        "pro": {
            "title": "오늘의 알림 상한 도달",
            "body": "오늘 알림 {limit}건을 모두 받았습니다. 알림 빈도를 하루 요약으로 바꾸면 놓치지 않고 1건으로 받습니다.",
        },
        "pro_plus": {
            "title": "오늘의 알림 상한 도달",
            "body": "오늘 알림 {limit}건을 모두 받았습니다. 내일 자정에 초기화됩니다.",
        },
    },
    "en": {
        "free": {
            "title": "Daily alert limit reached",
            "body": "You've received all {limit} alerts for today. Upgrade to Pro for up to 50 a day, or get one daily summary.",
        },
        "pro": {
            "title": "Daily alert limit reached",
            "body": "You've received all {limit} alerts for today. Switch to a daily summary to get everything in one alert.",
        },
        "pro_plus": {
            "title": "Daily alert limit reached",
            "body": "You've received all {limit} alerts for today. Resets at midnight.",
        },
    },
}


def _cooldown_key(cluster_id: str) -> str:
    return f"{_COOLDOWN_KEY_PREFIX}{cluster_id}"


async def _is_in_cooldown(cluster_id: str, redis) -> bool:
    return bool(await redis.exists(_cooldown_key(cluster_id)))


async def _set_cooldown(cluster_id: str, redis, severity: int = 0):
    """쿨다운 설정. severity >= 90이면 30분, 그 외 1시간."""
    ttl = COOLDOWN_SECONDS_CRITICAL if severity >= 90 else COOLDOWN_SECONDS
    await redis.setex(_cooldown_key(cluster_id), ttl, "1")


def _daily_push_key(user_id: str, tz_name: str = "") -> str:
    if tz_name:
        try:
            today = datetime.now(ZoneInfo(tz_name)).strftime("%Y-%m-%d")
        except (ZoneInfoNotFoundError, Exception):
            today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    else:
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return f"{_DAILY_PUSH_KEY_PREFIX}{user_id}:{today}"


async def _check_and_increment_daily(user_id: str, plan: str, redis, tz_name: str = "") -> bool:
    """일일 푸시 상한 확인+증가 (atomic INCR 기반). 초과 시 True 반환.

    GET+SET race condition 방지: INCR로 atomic하게 카운터를 증가시키고,
    상한 초과 시 DECR로 되돌린다. 미초과 시 이미 카운트 증가 완료.
    """
    limit = DAILY_PUSH_LIMITS.get(plan, DAILY_PUSH_LIMITS["free"])
    key = _daily_push_key(user_id, tz_name=tz_name)
    pipe = redis.pipeline()
    pipe.incr(key)
    pipe.expire(key, 86400)  # 24시간 TTL
    results = await pipe.execute()
    current = results[0]  # INCR 결과 (증가 후 값)
    if current > limit:
        # 상한 초과: 되돌리기
        await redis.decr(key)
        return True
    return False


async def _increment_daily_push(user_id: str, redis, tz_name: str = ""):
    """일일 푸시 카운터 증가 (하위호환 유지)."""
    key = _daily_push_key(user_id, tz_name=tz_name)
    pipe = redis.pipeline()
    pipe.incr(key)
    pipe.expire(key, 86400)  # 24시간 TTL
    await pipe.execute()


def _is_in_quiet_hours(current: dt_time, start: dt_time, end: dt_time) -> bool:
    """현재 시각이 quiet_hours(start~end) 범위인지 확인. 자정 걸침 처리."""
    if start <= end:
        # 같은 날 범위: e.g., 09:00~18:00
        return start <= current <= end
    else:
        # 자정 걸침: e.g., 22:00~07:00
        return current >= start or current <= end


# ── 토큰 타입 (플랫폼 + user_id + 개인화 정보 포함) ──
class _TokenInfo:
    __slots__ = ("fcm_token", "platform", "user_id", "home_country", "language", "tz_name", "plan", "frequency")

    def __init__(
        self,
        fcm_token: str,
        platform: str,
        user_id: _uuid.UUID,
        home_country: str = "",
        language: str = "ko",
        tz_name: str = "",
        plan: str = "free",
        frequency: str = "instant",
    ):
        self.fcm_token = fcm_token
        self.platform = platform  # "web" | "android" | "ios"
        self.user_id = user_id
        self.home_country = home_country
        self.language = language
        self.tz_name = tz_name
        self.plan = plan
        # 실제로 쓰는 알림 빈도 (요금제가 허락하지 않으면 instant). effective_frequency 참고
        self.frequency = frequency


# ── 억제된 사용자 정보 ──
class _SuppressedInfo:
    __slots__ = ("user_id", "platform", "reason")

    def __init__(self, user_id: _uuid.UUID, platform: str, reason: str):
        self.user_id = user_id
        self.platform = platform
        self.reason = reason


class _TargetResult:
    """_get_target_tokens_by_platform 반환값: 발송 대상 + 억제된 유저."""
    __slots__ = ("tokens", "suppressed")

    def __init__(self, tokens: list[_TokenInfo], suppressed: list[_SuppressedInfo]):
        self.tokens = tokens
        self.suppressed = suppressed


def area_window_open(starts_on, ends_on, today=None) -> bool:
    """여행 날짜가 달린 장소의 알림 창: 시작 TRIP_LEAD_DAYS 일 전부터 끝난 다음 날까지 (PRD H-1).
    날짜가 없으면 언제나 열림."""
    if starts_on is None and ends_on is None:
        return True
    today = today or datetime.now(timezone.utc).date()
    if starts_on is not None and today < starts_on - timedelta(days=TRIP_LEAD_DAYS):
        return False
    if ends_on is not None and today > ends_on + timedelta(days=TRIP_TAIL_DAYS):
        return False
    return True


def effective_frequency(plan: str, pref_frequency: Optional[str]) -> str:
    """요금제가 허락하는 알림 빈도만 쓴다. 무료로 돌아간 사람은 저장값과 상관없이 instant (PRD 2장)."""
    f = (pref_frequency or "instant").lower()
    return f if f in _limits_for(plan).alert_frequencies else "instant"


TRIP_LEAD_DAYS = 3
TRIP_TAIL_DAYS = 1
RADIUS_MAX_KM = 200


async def _get_target_tokens_by_platform(
    country_code: Optional[str],
    notify_fast: bool,
    kscore: float,
    cluster_topic: Optional[str],
    db: AsyncSession,
    alert_kind: str = "",
    lat: Optional[float] = None,
    lon: Optional[float] = None,
) -> _TargetResult:
    """
    해당 국가(나라 장소) 또는 사건 좌표 반경 안(도시+반경 장소)에 관심 설정한 사용자의 FCM 토큰 + 플랫폼 수집.

    피벗(2026-12) 변경:
      Fast alert → notify_fast=True 로 직접 켠 관심국가 구독자만 (모든 플랜). 예전 v7 은 notify_fast 무관
      Verified alert → notify_verified=True (모든 플랜, 하루 상한은 _apply_daily_limits)
    요금제 개편(2026-12-14):
      도시+반경 장소(area_type='radius')는 나라 전체가 아니라 사건 좌표가 반경 안일 때만. 좌표 없는 사건은 안 보냄.
      여행 날짜가 달린 장소는 시작 3일 전 ~ 끝난 다음 날만 (area_window_open).
      토큰마다 요금제와 실제 알림 빈도를 같이 돌려준다(요약 모드 분리는 _split_summary_users).

    kscore: 사용자 min_kscore 이하인 경우만 발송
    cluster_topic: 사용자 topics 목록에 포함된 경우만 발송
    quiet_hours: 사용자 현지 시각이 조용한 시간이면 제외

    PRD 8.5 멀티디바이스: 유저당 last_seen_at 최신 1개 토큰만 반환.
    """
    has_point = lat is not None and lon is not None
    if not country_code and not has_point:
        return _TargetResult([], [])

    if alert_kind == "verified":
        flag = UserArea.notify_verified == True
    elif alert_kind == "fast" or notify_fast:
        # Fast alert → 신속 알림을 직접 켠 구독자만 (확인 전이라 틀릴 수 있음)
        flag = UserArea.notify_fast == True
    else:
        # legacy: verified lane
        flag = UserArea.notify_verified == True

    cols = (
        UserPushToken.user_id,
        UserPushToken.fcm_token,
        UserPushToken.platform,
        UserPushToken.last_seen_at,
        UserPreference.topics,
        UserPreference.quiet_hours_start,
        UserPreference.quiet_hours_end,
        UserPreference.timezone,
        UserPreference.home_country,
        UserPreference.language,
        UserPreference.alert_frequency,
        User.plan,
        UserArea.starts_on,
        UserArea.ends_on,
        UserArea.area_type,
        UserArea.lat,
        UserArea.lon,
        UserArea.radius_km,
    )

    def _base():
        return (
            select(*cols)
            .join(UserArea, UserArea.user_id == UserPushToken.user_id)
            .join(UserPreference, UserPreference.user_id == UserPushToken.user_id)
            .join(User, User.id == UserPushToken.user_id)
            .where(UserArea.is_active == True, flag,
                   UserPreference.min_kscore <= kscore, UserPushToken.status == "active")
        )

    rows: list = []
    if country_code:
        rows += (await db.execute(
            _base().where(UserArea.country_code == country_code, UserArea.area_type != "radius")
        )).fetchall()
    if has_point:
        from backend.app.services.places import bbox, haversine_km
        la0, la1, lo0, lo1 = bbox(lat, lon, RADIUS_MAX_KM)
        for r in (await db.execute(
            _base().where(UserArea.area_type == "radius", UserArea.lat.is_not(None), UserArea.lon.is_not(None),
                          UserArea.lat.between(la0, la1), UserArea.lon.between(lo0, lo1))
        )).fetchall():
            if haversine_km(lat, lon, r.lat, r.lon) <= float(r.radius_km or 50):
                rows.append(r)

    now_utc = datetime.now(timezone.utc)
    today = now_utc.date()

    # 1차: 유저별로 모든 토큰 수집 + 필터링 사유 판별
    user_rows: dict[_uuid.UUID, list[tuple]] = defaultdict(list)
    for (user_id, fcm_token, platform, last_seen_at, topics, qh_start, qh_end, tz_name, home_country, language,
         alert_frequency, plan, starts_on, ends_on, _area_type, _alat, _alon, _arad) in rows:
        suppression_reason = None

        # 여행 날짜 창 밖이면 이 장소로는 보내지 않음 (기록도 안 함)
        if not area_window_open(starts_on, ends_on, today):
            continue

        # topics 필터: cluster_topic이 사용자가 구독한 topic 목록에 없으면 스킵
        if cluster_topic and topics and cluster_topic not in topics:
            # topics 미구독은 발송 대상이 아님 (delivery log 기록 안 함)
            continue

        # quiet_hours 필터: 현재 사용자 로컬 시각이 조용한 시간 범위이면 억제
        if qh_start is not None and qh_end is not None:
            try:
                user_tz = ZoneInfo(tz_name or "Asia/Seoul")
                now_local = now_utc.astimezone(user_tz).time()
                if _is_in_quiet_hours(now_local, qh_start, qh_end):
                    suppression_reason = "dnd"
            except (ZoneInfoNotFoundError, Exception):
                pass  # timezone 파싱 실패 시 조용한 시간 무시

        plan_n = _normalize_plan(plan)
        freq = effective_frequency(plan_n, alert_frequency)
        # 요약 모드는 아침 8시에 보내므로 조용한 시간 규칙을 적용하지 않는다 (PRD R-2)
        if freq != "instant" and suppression_reason == "dnd":
            suppression_reason = None
        user_rows[user_id].append((fcm_token, platform or "web", last_seen_at, suppression_reason, home_country or "",
                                   language or "ko", tz_name or "", plan_n, freq))

    # 2차: 유저당 last_seen_at 최신 1개 토큰만 선택 (PRD 8.5)
    tokens: list[_TokenInfo] = []
    suppressed: list[_SuppressedInfo] = []

    for user_id, token_list in user_rows.items():
        # 억제 사유가 있는 토큰이 하나라도 있으면 유저 전체 억제
        # (같은 유저의 모든 토큰은 동일한 suppression_reason을 가짐)
        first_suppression = None
        for item in token_list:
            if item[3] is not None:
                first_suppression = item[3]
                break

        sorted_by_seen = sorted(
            token_list,
            key=lambda x: x[2] or datetime.min.replace(tzinfo=timezone.utc),
            reverse=True,
        )
        best = sorted_by_seen[0]
        if first_suppression:
            # 유저 억제: 가장 최신 토큰의 platform으로 기록
            suppressed.append(_SuppressedInfo(user_id, best[1], first_suppression))
            continue

        # 억제 아닌 경우: last_seen_at 최신 1개만 선택
        tokens.append(_TokenInfo(best[0], best[1], user_id, home_country=best[4], language=best[5], tz_name=best[6],
                                 plan=best[7], frequency=best[8]))

    return _TargetResult(tokens, suppressed)


def _split_summary_users(target: "_TargetResult", severity: int) -> tuple["_TargetResult", list[_TokenInfo]]:
    """하루·주간 요약을 고른 사람을 바로 보낼 목록에서 뺀다.
    심각도 80 이상은 Pro·업무용이면 요약 설정과 상관없이 바로 (PRD R-2, 지금 상한 무시 규칙과 같음)."""
    from worker.processor.calibration import CRITICAL_SEVERITY_MIN
    now_tokens: list[_TokenInfo] = []
    later: list[_TokenInfo] = []
    for t in target.tokens:
        if t.frequency != "instant" and not (
            severity >= CRITICAL_SEVERITY_MIN and _limits_for(t.plan).critical_bypass
        ):
            later.append(t)
        else:
            now_tokens.append(t)
    return _TargetResult(now_tokens, target.suppressed), later


async def _queue_summary_for_users(
    token_infos: list[_TokenInfo],
    token_to_log_id: dict[str, "_uuid.UUID"],
    cluster_id: str,
    cluster_title: str,
    cluster_title_ko: Optional[str],
    country_code: Optional[str],
    severity: int,
    kscore: float,
    lane: str,
    redis,
    verified: bool = False,
) -> int:
    """요약 대기열에 쌓는다. 항목 모양은 다이제스트 버퍼와 같아서, 8시에 그대로 옮기면 flush_alert_digests 가 보낸다."""
    n = 0
    for ti in token_infos:
        item = json.dumps({
            "cluster_id": cluster_id,
            "title": cluster_title,
            "title_ko": cluster_title_ko or cluster_title,
            "country_code": country_code or "",
            "severity": severity,
            "kscore": kscore,
            "lane": lane,
            "verified": bool(verified),
            "ts": int(_time.time()),
            "log_id": str(token_to_log_id.get(ti.fcm_token)) if token_to_log_id.get(ti.fcm_token) else None,
            "platform": ti.platform,
            "language": ti.language,
            "tz_name": ti.tz_name,
            "home_country": ti.home_country,
            "summary": ti.frequency,
        })
        key = f"{SUMMARY_BUFFER_KEY_PREFIX}{ti.user_id}"
        await redis.rpush(key, item)
        await redis.expire(key, SUMMARY_BUFFER_TTL)
        n += 1
    return n


def summary_due(frequency: str, tz_name: str, now_utc: Optional[datetime] = None) -> bool:
    """그 사람 시간으로 요약을 보낼 때인지: 하루 요약은 매일 8시, 주간 요약은 월요일 8시. 바로(instant)로 바꿨으면 바로."""
    if frequency == "instant":
        return True
    now_utc = now_utc or datetime.now(timezone.utc)
    try:
        local = now_utc.astimezone(ZoneInfo(tz_name or "UTC"))
    except (ZoneInfoNotFoundError, Exception):
        local = now_utc
    if local.hour != SUMMARY_SEND_HOUR:
        return False
    if frequency == "weekly":
        return local.weekday() == 0
    return True


async def release_due_summaries(db: AsyncSession, redis, now_utc: Optional[datetime] = None) -> dict:
    """매시 5분(beat 'release-alert-summaries'): 보낼 때가 된 사람의 요약 대기열을 다이제스트 버퍼로 옮긴다.
    다음 다이제스트 flush(15분 주기)가 1건으로 묶어 보낸다. 지금 설정(빈도·시간대·요금제)을 다시 읽어 판단한다."""
    keys: list[str] = []
    async for key in redis.scan_iter(f"{SUMMARY_BUFFER_KEY_PREFIX}*"):
        keys.append(key.decode() if isinstance(key, bytes) else key)
    if not keys:
        return {"released_users": 0, "items": 0}
    uids = []
    for k in keys:
        try:
            uids.append(_uuid.UUID(k.removeprefix(SUMMARY_BUFFER_KEY_PREFIX)))
        except ValueError:
            continue
    prefs = {}
    if uids:
        res = await db.execute(
            select(UserPreference.user_id, UserPreference.alert_frequency, UserPreference.timezone, User.plan)
            .join(User, User.id == UserPreference.user_id)
            .where(UserPreference.user_id.in_(uids))
        )
        prefs = {r[0]: (r[1], r[2], r[3]) for r in res.fetchall()}
    released = 0
    moved = 0
    for uid in uids:
        freq, tz_name, plan = prefs.get(uid, ("instant", "UTC", "free"))
        freq = effective_frequency(plan, freq)
        if not summary_due(freq, tz_name, now_utc):
            continue
        src = f"{SUMMARY_BUFFER_KEY_PREFIX}{uid}"
        dst = f"{DIGEST_BUFFER_KEY_PREFIX}{uid}"
        items = await redis.lrange(src, 0, -1)
        if not items:
            continue
        await redis.delete(src)
        await redis.rpush(dst, *items)
        await redis.expire(dst, DIGEST_BUFFER_TTL)
        released += 1
        moved += len(items)
    return {"released_users": released, "items": moved}


async def _send_daily_limit_notification(
    token_info: _TokenInfo, plan: str, redis,
) -> None:
    """일일 상한 도달 시 1회 알림 발송 (Redis 키로 중복 방지)."""
    uid = str(token_info.user_id)
    tz_name = token_info.tz_name
    if tz_name:
        try:
            today = datetime.now(ZoneInfo(tz_name)).strftime("%Y-%m-%d")
        except (ZoneInfoNotFoundError, Exception):
            today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    else:
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    notified_key = f"{_DAILY_LIMIT_NOTIFIED_PREFIX}{uid}:{today}"
    # 이미 보냈으면 스킵
    already = await redis.get(notified_key)
    if already:
        return

    # 중복 방지 마킹
    await redis.setex(notified_key, 86400, "1")

    # 한국어 문구가 없는 언어(중국어·스페인어 등 8개)는 영어로 (예전에는 한국어로 갔다)
    lang = token_info.language or "en"
    lang_key = lang if lang in _DAILY_LIMIT_MESSAGES else "en"
    plan_key = plan if plan in _DAILY_LIMIT_MESSAGES[lang_key] else "free"
    limit = DAILY_PUSH_LIMITS.get(plan, DAILY_PUSH_LIMITS["free"])

    msgs = _DAILY_LIMIT_MESSAGES[lang_key][plan_key]
    title = msgs["title"]
    body = msgs["body"].format(limit=limit)
    data = {"type": "daily_limit", "plan": plan}

    try:
        _split_and_send(
            token_infos=[token_info],
            title=title,
            body=body,
            data=data,
            severity=0,
        )
        logger.info("일일 상한 도달 알림 발송: user=%s plan=%s limit=%d", uid, plan, limit)
    except Exception as e:
        logger.warning("일일 상한 알림 발송 실패: user=%s err=%s", uid, e)


async def _apply_daily_limits(
    target: _TargetResult, db: AsyncSession, redis,
    severity: int = 0,
) -> _TargetResult:
    """T12: 일일 푸시 상한 초과 유저를 tokens에서 제거하고 suppressed로 이동.

    v7 Critical 바이패스: severity >= CRITICAL_SEVERITY_MIN(80) AND 유료 요금제(critical_bypass)
    → 일일 상한 무시.

    상한 첫 도달 시 "오늘 알림 최대치 도달 + 업그레이드 안내" 알림 1회 발송.
    """
    from worker.processor.calibration import CRITICAL_SEVERITY_MIN
    if not target.tokens:
        return target

    # 유저 ID 수집
    user_ids = list({t.user_id for t in target.tokens})

    # 유저별 plan 조회
    plan_result = await db.execute(
        select(User.id, User.plan).where(User.id.in_(user_ids))
    )
    user_plans = {row[0]: row[1] for row in plan_result.fetchall()}

    allowed_tokens: list[_TokenInfo] = []
    extra_suppressed: list[_SuppressedInfo] = []

    for t in target.tokens:
        plan = _normalize_plan(user_plans.get(t.user_id, "free"))
        # v7: Critical 바이패스 · 유료(Pro·업무용) 사용자는 sev>=80 시 상한 무시 (entitlements.critical_bypass)
        if severity >= CRITICAL_SEVERITY_MIN and _limits_for(plan).critical_bypass:
            allowed_tokens.append(t)
            continue
        exceeded = await _check_and_increment_daily(str(t.user_id), plan, redis, tz_name=t.tz_name)
        if exceeded:
            extra_suppressed.append(_SuppressedInfo(t.user_id, t.platform, "daily_limit"))
            # 상한 첫 도달 시 알림 발송 (1회)
            await _send_daily_limit_notification(t, plan, redis)
            # v7: Free 유저 놓친 알림 카운터 추적
            if plan == "free":
                try:
                    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
                    missed_key = f"missed_alert_count:{t.user_id}:{today}"
                    await redis.incr(missed_key)
                    await redis.expire(missed_key, 7 * 86400)  # 7일 TTL
                except Exception:
                    pass
        else:
            allowed_tokens.append(t)

    return _TargetResult(allowed_tokens, target.suppressed + extra_suppressed)


async def _increment_daily_push_for_tokens(tokens: list[_TokenInfo], redis):
    """발송 성공한 토큰들의 유저에 대해 일일 카운터 증가."""
    seen_users = set()
    for t in tokens:
        uid = str(t.user_id)
        if uid not in seen_users:
            seen_users.add(uid)
            await _increment_daily_push(uid, redis, tz_name=t.tz_name)


async def _get_plan_locked_users(
    country_code: Optional[str],
    db: AsyncSession,
    alert_kind: str = "verified",
) -> list[_SuppressedInfo]:
    """v7: Free 유저 중 해당 국가를 관심 등록했지만 Verified 알림을 받을 수 없는 유저 조회.
    → 'plan_locked' suppression 사유로 delivery log에 기록.

    변경: 기존 Fast 잠금 → Verified 잠금 (Fast는 모든 플랜에서 가능)
    """
    if not country_code:
        return []
    if alert_kind != "verified":
        return []  # Fast alert는 plan 제한 없음
    result = await db.execute(
        select(User.id, UserPushToken.platform, UserPushToken.last_seen_at)
        .join(UserArea, UserArea.user_id == User.id)
        .join(UserPushToken, UserPushToken.user_id == User.id)
        .where(
            UserArea.country_code == country_code,
            UserArea.is_active == True,
            User.plan == "free",
            UserPushToken.status == "active",
        )
        .distinct(User.id)
    )
    # 유저당 1 레코드만 (DISTINCT)
    return [
        _SuppressedInfo(row.id, row.platform or "web", "plan_locked")
        for row in result.fetchall()
    ]


# ── "Why this matters" 컨텍스트 생성 ─────────────────────────────────────────

# 국가명 (컨텍스트 표시용, 짧은 이름)
_HOME_COUNTRY_NAMES_KO: dict[str, str] = {
    "KR": "한국", "US": "미국", "JP": "일본", "CN": "중국", "TW": "대만",
    "DE": "독일", "GB": "영국", "AU": "호주", "IN": "인도", "BR": "브라질",
}
_HOME_COUNTRY_NAMES_EN: dict[str, str] = {
    "KR": "Korea", "US": "US", "JP": "Japan", "CN": "China", "TW": "Taiwan",
    "DE": "Germany", "GB": "UK", "AU": "Australia", "IN": "India", "BR": "Brazil",
}

# 관계 설명 템플릿 (geo/sec/eco 최대 요인 기반)
# (factor_key, min_threshold) -> (ko_template, en_template)
# 50자 이내를 목표로 함
_RELATION_TEMPLATES_KO: dict[str, list[tuple[float, str]]] = {
    "geo": [
        (0.9, "직접 안보 위협 · 최고 경계"),
        (0.7, "인접국 긴장 · 주시 필요"),
        (0.4, "주변국 동향 · 영향 가능"),
    ],
    "sec": [
        (0.9, "핵심 안보 이해관계 · 경계"),
        (0.7, "안보 동맹/관련국 · 주시 필요"),
        (0.4, "안보 연관 · 동향 주시"),
    ],
    "eco": [
        (0.9, "핵심 경제 파트너 · 직접 영향"),
        (0.7, "주요 교역국 · 경제 영향 가능"),
        (0.4, "경제 연관 · 간접 영향 가능"),
    ],
}

_RELATION_TEMPLATES_EN: dict[str, list[tuple[float, str]]] = {
    "geo": [
        (0.9, "Direct threat · highest alert"),
        (0.7, "Neighboring tension · monitor"),
        (0.4, "Regional development · watch"),
    ],
    "sec": [
        (0.9, "Core security interest · alert"),
        (0.7, "Security ally/partner · monitor"),
        (0.4, "Security link · watch"),
    ],
    "eco": [
        (0.9, "Key economic partner · direct impact"),
        (0.7, "Major trade partner · potential impact"),
        (0.4, "Economic link · indirect impact"),
    ],
}


def generate_alert_context(
    home_country: str,
    event_country: str,
    topic: str,
    lang: str = "ko",
) -> str:
    """
    사용자 기준국과 이벤트 발생국의 관계를 1줄로 설명.
    IMPACT_FACTORS와 TOPIC_IMPACT_WEIGHTS를 기반으로 가장 두드러진 요인을 선택.
    50자 이내 목표.

    Returns: "한국: 직접 안보 위협 · 최고 경계" 형태의 문자열
    """
    from worker.processor.calibration import IMPACT_FACTORS, TOPIC_IMPACT_WEIGHTS

    # BASIC(빈 문자열) 기준국가 → 글로벌 알림
    if not home_country:
        if lang == "ko":
            return "📍 글로벌 긴장도 상승 · 주시 필요"
        return "📍 Global tension rising · monitor"

    factors = IMPACT_FACTORS.get(home_country, {}).get(event_country)
    if not factors:
        # 등록되지 않은 국가쌍: 글로벌 폴백
        if lang == "ko":
            return "📍 글로벌 긴장도 상승 · 주시 필요"
        return "📍 Global tension rising · monitor"

    # TOPIC_IMPACT_WEIGHTS로 가중 점수 계산, 가장 높은 요인 선택
    weights = TOPIC_IMPACT_WEIGHTS.get(topic, TOPIC_IMPACT_WEIGHTS["unknown"])
    weighted = {
        k: factors[k] * weights[k]
        for k in ("geo", "sec", "eco")
    }
    # 가중 점수가 가장 높은 요인 선택
    dominant_key = max(weighted, key=weighted.get)  # type: ignore[arg-type]
    dominant_val = factors[dominant_key]

    templates = _RELATION_TEMPLATES_KO if lang == "ko" else _RELATION_TEMPLATES_EN
    country_names = _HOME_COUNTRY_NAMES_KO if lang == "ko" else _HOME_COUNTRY_NAMES_EN

    home_label = country_names.get(home_country, home_country)

    # 임계값 내림차순으로 매칭
    desc = None
    for threshold, tmpl in templates[dominant_key]:
        if dominant_val >= threshold:
            desc = tmpl
            break

    if not desc:
        # 모든 요인이 낮은 경우 (< 0.4)
        if lang == "ko":
            desc = "글로벌 동향 · 참고"
        else:
            desc = "Global development · FYI"

    # 영어 문구에 "관점"이 한국어로 섞여 나가던 것을 고침 (2026-12-18)
    return f"📍 {home_label} 관점: {desc}" if lang == "ko" else f"📍 For {home_label}: {desc}"


# 하위호환 alias
generate_spike_context = generate_alert_context

FCM_BATCH_SIZE = 500  # FCM MulticastMessage 최대 토큰 수


def _collect_invalid_tokens(batch: list[str], response) -> list[str]:
    """FCM 응답에서 만료/무효 토큰을 수집."""
    invalid = []
    for token, send_response in zip(batch, response.responses):
        if send_response.success:
            continue
        exc = send_response.exception
        if exc is None:
            continue
        # firebase_admin.messaging 에러 코드 확인
        error_code = getattr(exc, "code", "") or ""
        error_class = type(exc).__name__
        if (
            error_class in ("UnregisteredError", "InvalidArgumentError", "SenderIdMismatchError", "NotFoundError")
            or any(code in error_code.upper() for code in _INVALID_TOKEN_ERRORS)
        ):
            invalid.append(token)
    return invalid


def _classify_fcm_failure(batch: list[str], response) -> dict[str, str]:
    """FCM 응답에서 토큰별 failure_reason 분류. 성공한 토큰은 포함 안 함."""
    failures: dict[str, str] = {}
    for token, send_response in zip(batch, response.responses):
        if send_response.success:
            continue
        exc = send_response.exception
        if exc is None:
            failures[token] = "gateway_error"
            continue
        error_code = getattr(exc, "code", "") or ""
        error_class = type(exc).__name__
        if (
            error_class in ("UnregisteredError", "InvalidArgumentError", "SenderIdMismatchError", "NotFoundError")
            or any(code in error_code.upper() for code in _INVALID_TOKEN_ERRORS)
        ):
            failures[token] = "token_expired"
        elif "QUOTA" in error_code.upper() or "RATE" in error_code.upper():
            failures[token] = "throttled"
        else:
            failures[token] = "gateway_error"
    return failures


def _send_fcm_for_web(
    tokens: list[str],
    title: str,
    body: str,
    data: dict,
    collapse_key: Optional[str] = None,
) -> tuple[int, list[str], dict[str, str]]:
    """
    웹 토큰용 FCM 발송: data-only 메시지 (SW onBackgroundMessage에서 표시).
    notification 필드 없음 -> 중복 알림 방지.
    Returns: (성공 수, 만료/무효 토큰 리스트, 토큰별 failure_reason)
    """
    if not tokens:
        return 0, [], {}
    total_success = 0
    all_invalid: list[str] = []
    all_failures: dict[str, str] = {}
    for i in range(0, len(tokens), FCM_BATCH_SIZE):
        batch = tokens[i:i + FCM_BATCH_SIZE]
        try:
            import firebase_admin.messaging as messaging
            msg_data = {k: str(v) for k, v in data.items()}
            msg_data["title"] = title
            msg_data["body"] = body

            webpush_headers = {"Urgency": "high"}
            if collapse_key:
                webpush_headers["Topic"] = collapse_key

            message = messaging.MulticastMessage(
                tokens=batch,
                data=msg_data,
                android=messaging.AndroidConfig(priority="high"),
                webpush=messaging.WebpushConfig(headers=webpush_headers),
            )
            response = messaging.send_each_for_multicast(message)
            total_success += response.success_count
            all_invalid.extend(_collect_invalid_tokens(batch, response))
            all_failures.update(_classify_fcm_failure(batch, response))
            logger.info("FCM 웹 배치[%d~%d]: %d/%d 성공", i, i + len(batch), response.success_count, len(batch))
        except ImportError:
            logger.warning(
                "FCM 미설치 (firebase_admin 없음): tokens=%d 미발송 title=%r",
                len(batch), title,
            )
            for t in batch:
                all_failures[t] = "gateway_error"
        except Exception as e:
            logger.error("FCM 웹 발송 오류 (배치 %d): %s", i // FCM_BATCH_SIZE, e)
            for t in batch:
                all_failures[t] = "gateway_error"
    return total_success, all_invalid, all_failures


def _send_fcm_for_native(
    tokens: list[str],
    title: str,
    body: str,
    data: dict,
    severity: int = 0,
    collapse_key: Optional[str] = None,
) -> tuple[int, list[str], dict[str, str]]:
    """
    Android/iOS 네이티브 토큰용 FCM 발송: notification + data 메시지.
    시스템 트레이에 자동 표시 + 상단 배너 (HIGH importance 채널).
    Returns: (성공 수, 만료/무효 토큰 리스트, 토큰별 failure_reason)
    """
    if not tokens:
        return 0, [], {}
    total_success = 0
    all_invalid: list[str] = []
    all_failures: dict[str, str] = {}
    channel_id = "wwp_critical" if severity >= 90 else "wwp_alerts"
    for i in range(0, len(tokens), FCM_BATCH_SIZE):
        batch = tokens[i:i + FCM_BATCH_SIZE]
        try:
            import firebase_admin.messaging as messaging
            msg_data = {k: str(v) for k, v in data.items()}

            # collapse_key for Android (PRD 8.4)
            android_config = messaging.AndroidConfig(
                priority="high",
                collapse_key=collapse_key if collapse_key else None,
                notification=messaging.AndroidNotification(
                    channel_id=channel_id,
                    priority="high" if severity < 90 else "max",
                    icon="notification_icon",
                ),
            )

            # apns-collapse-id for iOS (PRD 8.4)
            apns_headers = {}
            if collapse_key:
                apns_headers["apns-collapse-id"] = collapse_key

            apns_config = messaging.APNSConfig(
                headers=apns_headers if apns_headers else None,
                payload=messaging.APNSPayload(
                    aps=messaging.Aps(
                        sound="default",
                        badge=1,
                    ),
                ),
            )

            message = messaging.MulticastMessage(
                tokens=batch,
                notification=messaging.Notification(
                    title=title,
                    body=body,
                ),
                data=msg_data,
                android=android_config,
                apns=apns_config,
            )
            response = messaging.send_each_for_multicast(message)
            total_success += response.success_count
            all_invalid.extend(_collect_invalid_tokens(batch, response))
            all_failures.update(_classify_fcm_failure(batch, response))
            logger.info("FCM 네이티브 배치[%d~%d]: %d/%d 성공", i, i + len(batch), response.success_count, len(batch))
        except ImportError:
            logger.warning(
                "FCM 미설치 (firebase_admin 없음): tokens=%d 미발송 title=%r",
                len(batch), title,
            )
            for t in batch:
                all_failures[t] = "gateway_error"
        except Exception as e:
            logger.error("FCM 네이티브 발송 오류 (배치 %d): %s", i // FCM_BATCH_SIZE, e)
            for t in batch:
                all_failures[t] = "gateway_error"
    return total_success, all_invalid, all_failures


def _split_and_send(
    token_infos: list[_TokenInfo],
    title: str,
    body: str,
    data: dict,
    severity: int = 0,
    collapse_key: Optional[str] = None,
) -> tuple[int, list[str], dict[str, str]]:
    """토큰을 웹/네이티브로 분리하여 각각 발송. Returns: (성공 수, 무효 토큰 리스트, 토큰별 failure_reason)"""
    web_tokens = [t.fcm_token for t in token_infos if t.platform == "web"]
    native_tokens = [t.fcm_token for t in token_infos if t.platform in ("android", "ios")]

    sent_web, invalid_web, failures_web = _send_fcm_for_web(
        web_tokens, title, body, data, collapse_key=collapse_key,
    )
    sent_native, invalid_native, failures_native = _send_fcm_for_native(
        native_tokens, title, body, data, severity=severity, collapse_key=collapse_key,
    )

    all_failures = {**failures_web, **failures_native}
    return sent_web + sent_native, invalid_web + invalid_native, all_failures


def _split_and_send_with_context(
    token_infos: list[_TokenInfo],
    title: str,
    base_body: str,
    data: dict,
    event_country: Optional[str],
    topic: Optional[str],
    severity: int = 0,
    collapse_key: Optional[str] = None,
    title_ko: Optional[str] = None,
    body_ko: Optional[str] = None,
    body_en: Optional[str] = None,
) -> tuple[int, list[str], dict[str, str]]:
    """
    토큰을 (home_country, language)별로 그룹화하여 개인화된 컨텍스트를 body에 추가 발송.
    각 그룹마다 generate_alert_context()로 "why this matters" 1줄 생성.
    lang에 따라 title/body를 분기 (ko/en).
    Returns: (성공 수, 무효 토큰 리스트, 토큰별 failure_reason)
    """
    if not token_infos:
        return 0, [], {}

    # (home_country, language)별로 토큰 그룹화
    groups: dict[tuple[str, str], list[_TokenInfo]] = defaultdict(list)
    for ti in token_infos:
        groups[(ti.home_country, ti.language)].append(ti)

    total_sent = 0
    all_invalid: list[str] = []
    all_failures: dict[str, str] = {}

    for (home_country, lang), group_tokens in groups.items():
        # 언어별 title 선택
        group_title = (title_ko if lang == "ko" and title_ko else title)
        # 언어별 body 선택
        group_body = (body_ko if lang == "ko" and body_ko else body_en if lang != "ko" and body_en else base_body)

        # 컨텍스트 생성
        if event_country:
            context = generate_alert_context(home_country, event_country, topic or "unknown", lang)
        else:
            context = "글로벌 긴장도 상승 · 주시 필요" if lang == "ko" else "Global tension rising · monitor"

        # body에 컨텍스트 추가 (줄바꿈 구분)
        personalized_body = f"{group_body}\n{context}"

        # data에도 context 추가 (웹 SW에서 활용 가능)
        personalized_data = {**data, "context": context}

        sent, invalid, failures = _split_and_send(
            token_infos=group_tokens,
            title=group_title,
            body=personalized_body,
            data=personalized_data,
            severity=severity,
            collapse_key=collapse_key,
        )
        total_sent += sent
        all_invalid.extend(invalid)
        all_failures.update(failures)

    return total_sent, all_invalid, all_failures


async def cleanup_invalid_tokens(invalid_tokens: list[str], db: AsyncSession):
    """무효/만료 FCM 토큰을 status='expired'로 소프트 삭제."""
    if not invalid_tokens:
        return
    result = await db.execute(
        update(UserPushToken)
        .where(UserPushToken.fcm_token.in_(invalid_tokens))
        .values(status="expired")
    )
    updated = result.rowcount
    if updated:
        logger.info("만료/무효 FCM 토큰 %d개 expired 처리: %s", updated, invalid_tokens[:5])


# ── Delivery Log 헬퍼 ──────────────────────────────────────────────────────


async def _insert_pending_logs(
    token_infos: list[_TokenInfo],
    cluster_id: str,
    spike_event_id: Optional[str],
    alert_type: str,
    collapse_key: Optional[str],
    db: AsyncSession,
) -> dict[str, _uuid.UUID]:
    """발송 대상 토큰에 대해 pending delivery log를 배치 INSERT.
    Returns: {fcm_token -> log.id} 매핑
    """
    pipeline_mode = settings.alert_pipeline_mode
    cluster_uuid = _uuid.UUID(cluster_id)
    spike_uuid = _uuid.UUID(spike_event_id) if spike_event_id else None
    token_to_log_id: dict[str, _uuid.UUID] = {}

    logs = []
    for ti in token_infos:
        log = AlertDeliveryLog(
            user_id=ti.user_id,
            cluster_id=cluster_uuid,
            spike_event_id=spike_uuid,
            alert_type=alert_type,
            decision="pending",
            platform=ti.platform,
            pipeline_mode=pipeline_mode,
            collapse_key=collapse_key,
        )
        logs.append(log)

    if logs:
        db.add_all(logs)
        await db.flush()  # ID 할당
        for log, ti in zip(logs, token_infos):
            token_to_log_id[ti.fcm_token] = log.id

    return token_to_log_id


async def _update_logs_sent(log_ids: list[_uuid.UUID], db: AsyncSession):
    """발송 성공한 log들을 sent로 업데이트."""
    if not log_ids:
        return
    await db.execute(
        update(AlertDeliveryLog)
        .where(AlertDeliveryLog.id.in_(log_ids))
        .values(decision="sent", updated_at=datetime.now(timezone.utc))
    )


async def _update_logs_failed(
    log_ids_with_reason: list[tuple[_uuid.UUID, str]], db: AsyncSession,
):
    """발송 실패한 log들을 failed + failure_reason으로 업데이트."""
    if not log_ids_with_reason:
        return
    # 같은 failure_reason별로 묶어서 배치 업데이트
    reason_groups: dict[str, list[_uuid.UUID]] = defaultdict(list)
    for log_id, reason in log_ids_with_reason:
        reason_groups[reason].append(log_id)

    for reason, ids in reason_groups.items():
        await db.execute(
            update(AlertDeliveryLog)
            .where(AlertDeliveryLog.id.in_(ids))
            .values(
                decision="failed",
                failure_reason=reason,
                updated_at=datetime.now(timezone.utc),
            )
        )


async def _update_logs_suppressed(log_ids: list[_uuid.UUID], reason: str, db: AsyncSession):
    """보내려던 기록을 '걸러짐'으로 바꾼다 (예: 다이내믹 아일랜드로 이미 보여 줌)."""
    if not log_ids:
        return
    await db.execute(
        update(AlertDeliveryLog)
        .where(AlertDeliveryLog.id.in_(log_ids))
        .values(decision="suppressed", suppression_reason=reason, updated_at=datetime.now(timezone.utc))
    )


async def _insert_suppressed_logs(
    suppressed: list[_SuppressedInfo],
    cluster_id: str,
    spike_event_id: Optional[str],
    alert_type: str,
    db: AsyncSession,
):
    """억제된 유저에 대해 suppressed delivery log INSERT."""
    if not suppressed:
        return
    pipeline_mode = settings.alert_pipeline_mode
    cluster_uuid = _uuid.UUID(cluster_id)
    spike_uuid = _uuid.UUID(spike_event_id) if spike_event_id else None

    logs = []
    for si in suppressed:
        log = AlertDeliveryLog(
            user_id=si.user_id,
            cluster_id=cluster_uuid,
            spike_event_id=spike_uuid,
            alert_type=alert_type,
            decision="suppressed",
            suppression_reason=si.reason,
            platform=si.platform,
            pipeline_mode=pipeline_mode,
        )
        logs.append(log)

    if logs:
        db.add_all(logs)
        await db.flush()


async def _process_delivery_results(
    token_infos: list[_TokenInfo],
    token_to_log_id: dict[str, _uuid.UUID],
    fcm_failures: dict[str, str],
    db: AsyncSession,
):
    """FCM 발송 결과에 따라 delivery log를 sent/failed로 업데이트."""
    sent_ids: list[_uuid.UUID] = []
    failed_ids: list[tuple[_uuid.UUID, str]] = []

    for ti in token_infos:
        log_id = token_to_log_id.get(ti.fcm_token)
        if not log_id:
            continue
        if ti.fcm_token in fcm_failures:
            failed_ids.append((log_id, fcm_failures[ti.fcm_token]))
        else:
            sent_ids.append(log_id)

    await _update_logs_sent(sent_ids, db)
    await _update_logs_failed(failed_ids, db)


# ── Spike Push Count 추적 (Pro 전환 프롬프트용) ────────────────────────────


async def _increment_spike_push_counts(
    target_verified: _TargetResult,
    target_fast: _TargetResult,
    db: AsyncSession,
    redis,
):
    """
    Spike 알림이 실제 발송된 FREE 유저의 spike_push_count를 Redis에서 증가.
    Verified + Fast 레인 모두의 발송 대상 유저에서 FREE 유저만 카운트.
    """
    # 발송 대상 유저 ID 수집 (중복 제거)
    sent_user_ids = set()
    for ti in target_verified.tokens:
        sent_user_ids.add(ti.user_id)
    for ti in target_fast.tokens:
        sent_user_ids.add(ti.user_id)

    if not sent_user_ids:
        return

    # FREE 유저만 필터
    user_ids_list = list(sent_user_ids)
    plan_result = await db.execute(
        select(User.id, User.plan).where(User.id.in_(user_ids_list))
    )
    free_user_ids = [row[0] for row in plan_result.fetchall() if row[1] == "free"]

    for uid in free_user_ids:
        key = f"{_SPIKE_PUSH_COUNT_PREFIX}{uid}"
        try:
            count = await redis.incr(key)
            if count == 1:
                await redis.expire(key, _SPIKE_PUSH_COUNT_TTL)
        except Exception:
            logger.debug("spike_push_count incr 실패: user_id=%s", uid)


# ── Alert Digest: 큐잉 + 플러시 ────────────────────────────────────────────


async def _queue_digest_for_users(
    token_infos: list["_TokenInfo"],
    token_to_log_id: dict[str, "_uuid.UUID"],
    cluster_id: str,
    cluster_title: str,
    cluster_title_ko: Optional[str],
    country_code: Optional[str],
    severity: int,
    kscore: float,
    lane: str,
    redis,
    verified: bool = False,
) -> int:
    """각 사용자 다이제스트 버퍼에 알림 큐잉. 반환: 큐잉된 사용자 수.

    verified: 확인된 소식인지. 아니면 알림 줄에 "미확인"을 붙인다(화면 약속: 빠른 알림은 Unconfirmed 표시).
    """
    queued = 0
    for ti in token_infos:
        uid = str(ti.user_id)
        log_id = token_to_log_id.get(ti.fcm_token)
        item = json.dumps({
            "cluster_id": cluster_id,
            "title": cluster_title,
            "title_ko": cluster_title_ko or cluster_title,
            "country_code": country_code or "",
            "severity": severity,
            "kscore": kscore,
            "lane": lane,
            "verified": bool(verified),
            "ts": int(_time.time()),
            "log_id": str(log_id) if log_id else None,
            "platform": ti.platform,
            "language": ti.language,
            "tz_name": ti.tz_name,
            "home_country": ti.home_country,
        })
        key = f"{DIGEST_BUFFER_KEY_PREFIX}{uid}"
        await redis.rpush(key, item)
        await redis.expire(key, DIGEST_BUFFER_TTL)
        queued += 1
    return queued


def _unconfirmed_mark(it: dict, lang: str) -> str:
    """확인되지 않은 소식 줄 끝에 붙이는 표시. 예전 버퍼 항목(verified 없음)은 레인으로 판단."""
    verified = it.get("verified")
    if verified is None:
        verified = it.get("lane") == "verified"
    if verified:
        return ""
    return " (미확인)" if lang == "ko" else " (Unconfirmed)"


async def flush_alert_digests(db: AsyncSession, redis) -> dict:
    """버퍼된 알림을 유저별 다이제스트 1건으로 묶어 FCM 발송.

    Celery beat 'flush-alert-digests' 태스크(15분 주기)에서 호출.
    각 유저의 pending 알림을 요약 텍스트 1건으로 합쳐서 발송.
    """
    keys: list[str] = []
    async for key in redis.scan_iter(f"{DIGEST_BUFFER_KEY_PREFIX}*"):
        keys.append(key.decode() if isinstance(key, bytes) else key)

    if not keys:
        return {"status": "ok", "flushed_users": 0, "sent": 0}

    total_sent = 0
    flushed_users = 0

    for key in keys:
        user_id_str = key.removeprefix(DIGEST_BUFFER_KEY_PREFIX)

        items_raw = await redis.lrange(key, 0, -1)
        if not items_raw:
            continue
        await redis.delete(key)

        items = []
        for raw in items_raw:
            try:
                items.append(json.loads(raw))
            except Exception:
                pass
        if not items:
            continue

        # 동일 cluster_id 중복 제거
        seen: set[str] = set()
        unique: list[dict] = []
        for it in items:
            cid = it.get("cluster_id", "")
            if cid and cid not in seen:
                seen.add(cid)
                unique.append(it)
        items = unique

        # 아이폰 다이내믹 아일랜드로 이미 보여 준 소식은 푸시로 또 보내지 않는다
        # (Apple 지침: 같은 소식을 라이브 액티비티와 푸시로 겹쳐 보내지 말 것. worker/push/live_activity.py)
        shown_in_island: list[_uuid.UUID] = []
        kept: list[dict] = []
        for it in items:
            if await redis.exists(f"{LIVE_ACTIVITY_SHOWN_PREFIX}{user_id_str}:{it.get('cluster_id', '')}"):
                if it.get("log_id"):
                    shown_in_island.append(_uuid.UUID(it["log_id"]))
                continue
            kept.append(it)
        if shown_in_island:
            await _update_logs_suppressed(shown_in_island, "live_activity", db)
        items = kept
        if not items:
            continue

        # 심각도 내림차순 정렬
        items.sort(key=lambda x: x.get("severity", 0), reverse=True)

        # 현재 활성 FCM 토큰 조회
        try:
            result = await db.execute(
                select(UserPushToken).where(
                    UserPushToken.user_id == _uuid.UUID(user_id_str),
                    UserPushToken.status == "active",
                ).order_by(UserPushToken.last_seen_at.desc()).limit(1)
            )
            token_row = result.scalar_one_or_none()
        except Exception:
            logger.warning("digest flush: 토큰 조회 실패 user=%s", user_id_str)
            continue

        if not token_row:
            fail_pairs = [
                (_uuid.UUID(it["log_id"]), "no_active_token")
                for it in items if it.get("log_id")
            ]
            if fail_pairs:
                await _update_logs_failed(fail_pairs, db)
            continue

        lang = items[0].get("language", "ko")
        count = len(items)
        top = items[0]

        # 요약 메시지 구성
        # 하루·주간 요약으로 모아 둔 알림이면 제목을 요약으로 (R-2)
        summary_kind = next((it.get("summary") for it in items if it.get("summary") in ("daily", "weekly")), None)
        if lang == "ko":
            title = "🚨 위기 알림" if count == 1 else f"🚨 위기 알림 {count}건"
            if summary_kind:
                title = f"{'하루' if summary_kind == 'daily' else '이번 주'} 요약 {count}건"
            lines = [f"· {it['title_ko']}{_unconfirmed_mark(it, 'ko')}" for it in items[:DIGEST_MAX_DISPLAY]]
            if count > DIGEST_MAX_DISPLAY:
                lines.append(f"외 {count - DIGEST_MAX_DISPLAY}건 더...")
            ctx_str = generate_alert_context(
                home_country=top.get("home_country", "KR"),
                event_country=top.get("country_code", ""),
                topic="unknown",
                lang="ko",
            ) if top.get("country_code") else "최근 위기 상황 요약"
        else:
            title = "🚨 Crisis Alert" if count == 1 else f"🚨 {count} Crisis Alerts"
            if summary_kind:
                title = f"{'Daily' if summary_kind == 'daily' else 'Weekly'} summary: {count}"
            lines = [f"· {it['title']}{_unconfirmed_mark(it, 'en')}" for it in items[:DIGEST_MAX_DISPLAY]]
            if count > DIGEST_MAX_DISPLAY:
                lines.append(f"+{count - DIGEST_MAX_DISPLAY} more...")
            ctx_str = generate_alert_context(
                home_country=top.get("home_country", "KR"),
                event_country=top.get("country_code", ""),
                topic="unknown",
                lang="en",
            ) if top.get("country_code") else "Recent crisis summary"

        lines.append(ctx_str)
        body = "\n".join(lines)

        data = {
            "type": "digest",
            "count": str(count),
            "top_cluster_id": top.get("cluster_id", ""),
            "severity": str(top.get("severity", 0)),
            "lane": top.get("lane", "fast"),
            "cluster_ids": ",".join(it.get("cluster_id", "") for it in items[:5]),
        }

        token_info = _TokenInfo(
            fcm_token=token_row.fcm_token,
            platform=token_row.platform or "web",
            user_id=_uuid.UUID(user_id_str),
            home_country=top.get("home_country", ""),
            language=lang,
            tz_name=top.get("tz_name", ""),
        )

        try:
            sent, invalid, failures = _split_and_send(
                token_infos=[token_info],
                title=title,
                body=body,
                data=data,
                severity=top.get("severity", 0),
                collapse_key=f"digest:{user_id_str}",
            )
            total_sent += sent
            flushed_users += 1
            if sent:
                # 다이내믹 아일랜드가 같은 소식을 다시 띄우지 않게 표시해 둔다
                for it in items:
                    await redis.setex(f"{PUSH_SENT_PREFIX}{user_id_str}:{it.get('cluster_id', '')}", 48 * 3600, "1")

            # 전달 로그 업데이트
            sent_log_ids: list[_uuid.UUID] = []
            failed_log_pairs: list[tuple[_uuid.UUID, str]] = []
            for it in items:
                if not it.get("log_id"):
                    continue
                lid = _uuid.UUID(it["log_id"])
                if token_row.fcm_token in failures:
                    failed_log_pairs.append((lid, failures[token_row.fcm_token]))
                else:
                    sent_log_ids.append(lid)
            await _update_logs_sent(sent_log_ids, db)
            await _update_logs_failed(failed_log_pairs, db)

            if invalid:
                await cleanup_invalid_tokens(invalid, db)

        except Exception as e:
            logger.warning("digest flush FCM 오류 user=%s: %s", user_id_str, e)
            fail_pairs = [
                (_uuid.UUID(it["log_id"]), "fcm_error")
                for it in items if it.get("log_id")
            ]
            if fail_pairs:
                await _update_logs_failed(fail_pairs, db)

    logger.info("alert digest flush 완료: users=%d, sent=%d", flushed_users, total_sent)
    return {"status": "ok", "flushed_users": flushed_users, "sent": total_sent}


# ── 조용한 시간 요약 (12/13) ─────────────────────────────────────────────
# 화면 약속: "Nothing buzzes from 23:00 to 07:00; you get one summary at 07:00."
# 조용한 시간에 걸러진(dnd) 알림을 사람마다 Redis 에 모았다가, 그 사람의 조용한 시간이 끝나면 요약 1건으로 보낸다.
# 아이폰 '예약 요약'과 같은 방식(급하지 않은 알림을 모아 두었다가 정한 시각에 한 번에).

async def _queue_quiet_missed(suppressed: list["_SuppressedInfo"], cluster_id: str, title: str,
                              title_ko: Optional[str], verified: bool, redis) -> int:
    n = 0
    for s in suppressed:
        if s.reason != "dnd":
            continue
        key = f"{QUIET_MISSED_PREFIX}{s.user_id}"
        await redis.rpush(key, json.dumps({
            "cluster_id": cluster_id, "title": title, "title_ko": title_ko or title,
            "verified": bool(verified), "ts": int(_time.time()),
        }))
        await redis.expire(key, QUIET_MISSED_TTL)
        n += 1
    return n


def quiet_summary_text(items: list[dict], lang: str) -> tuple[str, str]:
    """(제목, 본문). 같은 소식은 한 번, 최대 3줄 + 나머지 개수. 점수 없음."""
    n = len(items)
    if lang == "ko":
        title = f"조용한 시간 동안 소식 {n}건"
        lines = [f"· {it.get('title_ko') or it.get('title')}{_unconfirmed_mark(it, 'ko')}"
                 for it in items[:QUIET_SUMMARY_MAX_LINES]]
        if n > QUIET_SUMMARY_MAX_LINES:
            lines.append(f"외 {n - QUIET_SUMMARY_MAX_LINES}건")
    else:
        title = "1 update during quiet hours" if n == 1 else f"{n} updates during quiet hours"
        lines = [f"· {it.get('title')}{_unconfirmed_mark(it, 'en')}" for it in items[:QUIET_SUMMARY_MAX_LINES]]
        if n > QUIET_SUMMARY_MAX_LINES:
            lines.append(f"+{n - QUIET_SUMMARY_MAX_LINES} more")
    return title, "\n".join(lines)


async def send_quiet_summaries(db: AsyncSession, redis, now_utc: Optional[datetime] = None) -> dict:
    """조용한 시간이 끝난 사람에게 모아 둔 알림을 요약 1건으로 보낸다. 15분마다(beat)."""
    now_utc = now_utc or datetime.now(timezone.utc)
    keys: list[str] = []
    async for key in redis.scan_iter(f"{QUIET_MISSED_PREFIX}*"):
        keys.append(key.decode() if isinstance(key, bytes) else key)
    sent = waiting = 0
    for key in keys:
        try:
            uid = _uuid.UUID(key.removeprefix(QUIET_MISSED_PREFIX))
        except ValueError:
            await redis.delete(key)
            continue
        pref = (await db.execute(
            select(UserPreference.quiet_hours_start, UserPreference.quiet_hours_end,
                   UserPreference.timezone, UserPreference.language).where(UserPreference.user_id == uid)
        )).first()
        if pref is None:
            await redis.delete(key)
            continue
        qh_start, qh_end, tz_name, language = pref
        if qh_start is not None and qh_end is not None:
            try:
                local = now_utc.astimezone(ZoneInfo(tz_name or "Asia/Seoul")).time()
            except (ZoneInfoNotFoundError, ValueError):
                local = now_utc.time()
            if _is_in_quiet_hours(local, qh_start, qh_end):
                waiting += 1
                continue  # 아직 조용한 시간
        raw = await redis.lrange(key, 0, -1)
        await redis.delete(key)
        items: list[dict] = []
        seen: set[str] = set()
        for r in raw:
            try:
                it = json.loads(r)
            except Exception:
                continue
            cid = it.get("cluster_id") or ""
            if cid in seen:
                # 같은 소식이 확인 전·후로 두 번 걸렸으면 확인된 쪽으로 합친다
                if it.get("verified"):
                    for prev in items:
                        if prev.get("cluster_id") == cid:
                            prev["verified"] = True
                continue
            seen.add(cid)
            items.append(it)
        if not items:
            continue
        token = (await db.execute(
            select(UserPushToken).where(UserPushToken.user_id == uid, UserPushToken.status == "active")
            .order_by(UserPushToken.last_seen_at.desc()).limit(1)
        )).scalar_one_or_none()
        if token is None:
            continue
        lang = "ko" if (language or "ko") == "ko" else "en"
        title, body = quiet_summary_text(items, lang)
        info = _TokenInfo(token.fcm_token, token.platform or "web", uid, language=lang, tz_name=tz_name or "")
        try:
            n, invalid, _failures = _split_and_send(
                token_infos=[info], title=title, body=body,
                data={"type": "quiet_summary", "count": str(len(items)),
                      "cluster_ids": ",".join(it.get("cluster_id", "") for it in items[:5])},
                collapse_key=f"quiet:{uid}",
            )
            sent += n
            if invalid:
                await cleanup_invalid_tokens(invalid, db)
        except Exception as e:  # noqa: BLE001
            logger.warning("조용한 시간 요약 발송 실패 user=%s: %s", uid, e)
    logger.info("조용한 시간 요약: sent=%d, waiting=%d", sent, waiting)
    return {"status": "ok", "sent": sent, "waiting": waiting}


# ── 메인 발송 함수 (v7: KScore 기반 알림 모델) ────────────────────────────

_VERIFIED_COOLDOWN_KEY_PREFIX = "push:verified_cooldown:"


async def send_alert(
    cluster_id: str,
    cluster_title: str,
    country_code: Optional[str],
    severity: int,
    kscore: float,
    is_verified: bool,
    cluster_topic: Optional[str],
    alert_kind: str,
    db: AsyncSession,
    redis,
    spike_event_id: Optional[str] = None,
    cluster_title_ko: Optional[str] = None,
    signal_corroboration_count: int = 0,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
) -> dict:
    """
    v7 통합 알림 발송.
    alert_kind: "fast" | "verified" | "combined"
      - fast: 모든 플랜의 관심국가 구독자에게 신속 알림
      - verified: Pro/Pro+ 구독자에게 신뢰 알림
      - combined: fast+verified 동시 충족 → 1건만 발송

    1. Redis 중복방지 (클러스터 단위, 7일 TTL: 묶음이 정리되는 7일보다 짧으면 같은 소식이 다시 갈 수 있다)
    2. Critical 바이패스 (sev>=80 AND Pro/업무용)
    3. 놓친 알림 카운터 (Free 상한 초과 시)
    요금제 개편(2026-12-14):
    4. 사건 좌표(lat, lon)로 도시+반경 장소도 찾는다. 안 넘기면 issue_clusters 에서 읽는다.
    5. 하루·주간 요약을 고른 사람은 요약 대기열로 (release_due_summaries 가 8시에 보냄)
    6. 업무용 사용자의 팀 받는 사람·웹훅으로도 보낸다 (worker.tasks.forward_team_alert)
    """
    # Redis 중복방지 (같은 cluster_id)
    if alert_kind in ("fast", "combined"):
        dedup_key = f"alert:fast:{cluster_id}"
        if await redis.exists(dedup_key):
            logger.info("Fast alert 중복 스킵: cluster_id=%s", cluster_id)
            # combined은 fast+verified 동시 발송이므로 fast 키 존재 시 전체 스킵
            if alert_kind in ("fast", "combined"):
                return {"status": "dedup", "sent": 0}
    if alert_kind in ("verified", "combined"):
        dedup_key_v = f"alert:verified:{cluster_id}"
        if await redis.exists(dedup_key_v):
            logger.info("Verified alert 중복 스킵: cluster_id=%s", cluster_id)
            if alert_kind in ("verified", "combined"):
                return {"status": "dedup", "sent": 0}

    # Cross-cluster 유사도 중복방지: 같은 국가 + 유사 제목의 다른 클러스터에
    # 이미 알림 보냈으면 스킵 (6시간 내)
    if country_code and cluster_title:
        try:
            from backend.app.models.issue_cluster import IssueCluster
            from worker.processor.clusterer import _title_similarity
            _cutoff = datetime.now(timezone.utc) - timedelta(hours=6)
            _recent = await db.execute(
                select(IssueCluster.id, IssueCluster.title, IssueCluster.title_ko).where(
                    IssueCluster.country_code == country_code,
                    IssueCluster.severity > 0,
                    IssueCluster.id != _uuid.UUID(cluster_id),
                    IssueCluster.last_event_at >= _cutoff,
                )
            )
            for _row in _recent:
                _sim = _title_similarity(
                    cluster_title, _row.title or "",
                    ko_a=cluster_title_ko, ko_b=_row.title_ko,
                )
                if _sim >= 0.20:
                    _other_key = f"alert:fast:{_row.id}"
                    if await redis.exists(_other_key):
                        logger.info(
                            "Cross-cluster 중복 스킵: %s (sim=%.3f with %s)",
                            cluster_id, _sim, _row.id,
                        )
                        return {"status": "cross_dedup", "sent": 0, "similar_cluster": str(_row.id)}
        except Exception:
            logger.debug("Cross-cluster dedup check 실패 (무시)", exc_info=True)

    if lat is None or lon is None:
        try:
            from backend.app.models.issue_cluster import IssueCluster
            _pt = (await db.execute(
                select(IssueCluster.lat, IssueCluster.lon).where(IssueCluster.id == _uuid.UUID(cluster_id))
            )).first()
            if _pt and _pt[0] is not None and _pt[1] is not None:
                lat, lon = float(_pt[0]), float(_pt[1])
        except Exception:
            logger.debug("사건 좌표 읽기 실패 (반경 장소는 건너뜀)", exc_info=True)

    collapse_key = cluster_id
    sent_verified = 0
    sent_fast = 0
    queued_summary = 0
    all_invalid: list[str] = []
    verified_user_ids: set[_uuid.UUID] = set()  # combined 모드에서 fast 레인 중복 제거용

    # ── Verified 레인 (combined 또는 verified) ──
    if alert_kind in ("verified", "combined") and is_verified:
        target_v = await _get_target_tokens_by_platform(
            country_code, notify_fast=False, kscore=kscore,
            cluster_topic=cluster_topic, db=db, alert_kind="verified", lat=lat, lon=lon,
        )
        logger.info(
            "FCM 대상 (verified): tokens=%d, suppressed=%d, cluster=%s, cc=%s, kscore=%.1f",
            len(target_v.tokens), len(target_v.suppressed), cluster_id, country_code, kscore,
        )
        target_v, later_v = _split_summary_users(target_v, severity)
        target_v = await _apply_daily_limits(target_v, db, redis, severity=severity)

        # plan_locked: Free 유저가 Verified를 받으려 하는 경우
        plan_locked_v = await _get_plan_locked_users(country_code, db, alert_kind="verified")
        await _insert_suppressed_logs(
            target_v.suppressed + plan_locked_v, cluster_id, spike_event_id, "verified", db,
        )

        token_to_log_v = await _insert_pending_logs(
            target_v.tokens, cluster_id, spike_event_id, "verified", collapse_key, db,
        )

        # 알림 글자는 flush_alert_digests 가 만든다(제목 줄 + 관점 한 줄). 0~100 점수·KScore 는 넣지 않는다(12/13 점수 숨김).
        # 조용한 시간이라 못 보낸 사람은 끝나는 시각에 요약 1건으로 받는다(send_quiet_summaries)
        await _queue_quiet_missed(target_v.suppressed, cluster_id, cluster_title, cluster_title_ko, True, redis)
        # 즉시 FCM 발송 대신 다이제스트 버퍼에 큐잉 (15분 주기 flush)
        sent_verified = await _queue_digest_for_users(
            token_infos=target_v.tokens,
            token_to_log_id=token_to_log_v,
            cluster_id=cluster_id,
            cluster_title=cluster_title,
            cluster_title_ko=cluster_title_ko,
            country_code=country_code,
            severity=severity,
            kscore=kscore,
            lane="verified",
            redis=redis,
            verified=True,
        )
        logger.info("digest 큐잉 (verified): %d명, cluster=%s", sent_verified, cluster_id)
        # 요약 모드: 하루 상한은 요약 1건으로 셈하므로 여기서 세지 않는다
        if later_v:
            log_later_v = await _insert_pending_logs(
                later_v, cluster_id, spike_event_id, "verified", collapse_key, db,
            )
            queued_summary += await _queue_summary_for_users(
                later_v, log_later_v, cluster_id, cluster_title, cluster_title_ko, country_code,
                severity, kscore, "verified", redis, verified=True,
            )
        # 일일 카운터는 _check_and_increment_daily에서 이미 atomic하게 증가됨
        verified_user_ids = {t.user_id for t in target_v.tokens} | {t.user_id for t in later_v}

        # Redis 중복방지 설정
        await redis.setex(f"alert:verified:{cluster_id}", ALERT_DEDUP_TTL, "1")

    # ── Fast 레인 (combined 또는 fast) ──
    if alert_kind in ("fast", "combined"):
        target_f = await _get_target_tokens_by_platform(
            country_code, notify_fast=True, kscore=kscore,
            cluster_topic=cluster_topic, db=db, alert_kind="fast", lat=lat, lon=lon,
        )
        logger.info(
            "FCM 대상 (fast): tokens=%d, suppressed=%d, cluster=%s, cc=%s, kscore=%.1f",
            len(target_f.tokens), len(target_f.suppressed), cluster_id, country_code, kscore,
        )

        # combined 모드: verified 레인에서 이미 발송한 유저 제외 (중복 알림 방지)
        if alert_kind == "combined" and verified_user_ids:
            target_f = _TargetResult(
                tokens=[t for t in target_f.tokens if t.user_id not in verified_user_ids],
                suppressed=target_f.suppressed,
            )

        target_f, later_f = _split_summary_users(target_f, severity)
        target_f = await _apply_daily_limits(target_f, db, redis, severity=severity)

        await _insert_suppressed_logs(
            target_f.suppressed, cluster_id, spike_event_id, "fast", db,
        )

        token_to_log_f = await _insert_pending_logs(
            target_f.tokens, cluster_id, spike_event_id, "fast", collapse_key, db,
        )

        # 확인 전 소식은 알림 줄에 "미확인"이 붙는다(flush_alert_digests). 점수는 넣지 않는다.
        await _queue_quiet_missed(target_f.suppressed, cluster_id, cluster_title, cluster_title_ko, is_verified, redis)
        # 즉시 FCM 발송 대신 다이제스트 버퍼에 큐잉 (15분 주기 flush)
        sent_fast = await _queue_digest_for_users(
            token_infos=target_f.tokens,
            token_to_log_id=token_to_log_f,
            cluster_id=cluster_id,
            cluster_title=cluster_title,
            cluster_title_ko=cluster_title_ko,
            country_code=country_code,
            severity=severity,
            kscore=kscore,
            lane="fast",
            redis=redis,
            verified=is_verified,
        )
        logger.info("digest 큐잉 (fast): %d명, cluster=%s", sent_fast, cluster_id)
        if later_f:
            log_later_f = await _insert_pending_logs(
                later_f, cluster_id, spike_event_id, "fast", collapse_key, db,
            )
            queued_summary += await _queue_summary_for_users(
                later_f, log_later_f, cluster_id, cluster_title, cluster_title_ko, country_code,
                severity, kscore, "fast", redis, verified=is_verified,
            )
        # 일일 카운터는 _check_and_increment_daily에서 이미 atomic하게 증가됨

        # Redis 중복방지 설정
        await redis.setex(f"alert:fast:{cluster_id}", ALERT_DEDUP_TTL, "1")

    # 업무용 팀 알림: 이 사건이 관심 장소에 걸린 업무용 사용자 (기기 토큰이 없어도)
    team_owners: list[str] = []
    try:
        team_owners = await _business_owners_for_event(
            country_code, lat, lon, db,
            alert_kind="verified" if (alert_kind in ("verified", "combined") and is_verified) else "fast",
            kscore=kscore,
        )
        if team_owners:
            from worker.tasks import forward_team_alert
            forward_team_alert.delay(team_owners, {
                "id": cluster_id, "title": cluster_title, "title_ko": cluster_title_ko,
                "country_code": country_code or "", "verified": bool(is_verified),
            })
    except Exception:
        logger.warning("팀 알림 예약 실패 (개인 알림은 그대로): cluster=%s", cluster_id, exc_info=True)

    return {
        "status": "queued",
        "alert_kind": alert_kind,
        "queued_verified": sent_verified,
        "queued_fast": sent_fast,
        "queued_summary": queued_summary,
        "team_owners": len(team_owners),
        "total_queued": sent_verified + sent_fast,
    }


async def _business_owners_for_event(
    country_code: Optional[str], lat: Optional[float], lon: Optional[float], db: AsyncSession,
    alert_kind: str = "verified", kscore: float = 0.0,
) -> list[str]:
    """이 사건이 관심 장소(나라 또는 반경, 여행 날짜 창 안)에 걸린 업무용 사용자 id. 팀 받는 사람이나 웹훅이 있는 사람만."""
    from backend.app.core.entitlements import BUSINESS
    from backend.app.models.pricing import TeamWebhook, UserContact
    has_point = lat is not None and lon is not None
    if not country_code and not has_point:
        return []
    flag = UserArea.notify_fast == True if alert_kind == "fast" else UserArea.notify_verified == True
    base = (
        select(UserArea.user_id, UserArea.starts_on, UserArea.ends_on, UserArea.area_type,
               UserArea.lat, UserArea.lon, UserArea.radius_km)
        .join(User, User.id == UserArea.user_id)
        .where(User.plan == BUSINESS, UserArea.is_active == True, flag)
    )
    rows = []
    if country_code:
        rows += (await db.execute(
            base.where(UserArea.country_code == country_code, UserArea.area_type != "radius")
        )).fetchall()
    if has_point:
        from backend.app.services.places import bbox, haversine_km
        la0, la1, lo0, lo1 = bbox(lat, lon, RADIUS_MAX_KM)
        for r in (await db.execute(
            base.where(UserArea.area_type == "radius", UserArea.lat.between(la0, la1), UserArea.lon.between(lo0, lo1))
        )).fetchall():
            if haversine_km(lat, lon, r.lat, r.lon) <= float(r.radius_km or 50):
                rows.append(r)
    today = datetime.now(timezone.utc).date()
    owners = {r.user_id for r in rows if area_window_open(r.starts_on, r.ends_on, today)}
    if not owners:
        return []
    with_targets = set((await db.execute(
        select(UserContact.user_id).where(UserContact.user_id.in_(owners), UserContact.kind == "team",
                                          UserContact.status == "confirmed")
    )).scalars().all())
    with_targets |= set((await db.execute(
        select(TeamWebhook.user_id).where(TeamWebhook.user_id.in_(owners))
    )).scalars().all())
    return sorted(str(u) for u in with_targets)


async def send_spike_alert(
    cluster_id: str,
    cluster_title: str,
    country_code: Optional[str],
    severity: int,
    kscore: float,
    is_verified: bool,
    cluster_topic: Optional[str],
    db: AsyncSession,
    redis,
    spike_event_id: Optional[str] = None,
    signal_corroboration_count: int = 0,
) -> dict:
    """하위호환 wrapper: send_alert()로 위임."""
    alert_kind = "combined" if is_verified else "fast"
    return await send_alert(
        cluster_id=cluster_id,
        cluster_title=cluster_title,
        country_code=country_code,
        severity=severity,
        kscore=kscore,
        is_verified=is_verified,
        cluster_topic=cluster_topic,
        alert_kind=alert_kind,
        db=db,
        redis=redis,
        spike_event_id=spike_event_id,
        signal_corroboration_count=signal_corroboration_count,
    )


async def send_verified_alert(
    cluster_id: str,
    cluster_title: str,
    country_code: Optional[str],
    severity: int,
    kscore: float,
    cluster_topic: Optional[str],
    db: AsyncSession,
    redis,
    spike_event_id: Optional[str] = None,
    signal_corroboration_count: int = 0,
) -> dict:
    """하위호환 wrapper: send_alert(alert_kind="verified")로 위임."""
    return await send_alert(
        cluster_id=cluster_id,
        cluster_title=cluster_title,
        country_code=country_code,
        severity=severity,
        kscore=kscore,
        is_verified=True,
        cluster_topic=cluster_topic,
        alert_kind="verified",
        db=db,
        redis=redis,
        spike_event_id=spike_event_id,
        signal_corroboration_count=signal_corroboration_count,
    )


async def save_in_app_notifications(
    cluster_id: str,
    cluster_title: str,
    country_code: Optional[str],
    notif_type: str,
    db: AsyncSession,
    cluster_topic: Optional[str] = None,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    cluster_title_ko: Optional[str] = None,
) -> int:
    """
    해당 국가 관심지역(나라 장소) 또는 사건 좌표가 반경 안인 도시 장소 사용자에게 인앱 Notification 레코드 배치 INSERT.
    여행 날짜가 달린 장소는 날짜 창(시작 3일 전 ~ 끝난 다음 날) 안일 때만 (요금제 개편 2026-12-14).
    notif_type: "verified" | "fast" (v7: "spike" → "fast")
    cluster_title: 이슈의 원문 제목(issue_clusters.title), cluster_title_ko: 한국어 제목.
      받는 사람 계정 언어로 골라 저장한다: ko → 한국어 제목, 그 밖 → 저장된 기계 번역(없으면 원문).
      예전에는 모두에게 한국어 제목을 저장해 영어 화면에서도 한국어로 보였다(2026-12-18).
      화면 언어가 계정 언어와 다르면 GET /me/notifications?lang= 이 읽을 때 다시 고른다.
    cluster_topic: 이벤트 토픽 (컨텍스트 생성용)
    Returns: 생성된 알림 수
    """
    from backend.app.services import alert_i18n
    has_point = lat is not None and lon is not None
    if not country_code and not has_point:
        return 0

    # 같은 cluster_id로 6시간 내 인앱 알림이 이미 있으면 스킵
    cluster_uuid = _uuid.UUID(cluster_id)
    cutoff = datetime.now(timezone.utc) - timedelta(hours=6)
    dup_check = await db.execute(
        select(Notification.id)
        .where(
            Notification.cluster_id == cluster_uuid,
            Notification.type == notif_type,
            Notification.created_at >= cutoff,
        )
        .limit(1)
    )
    if dup_check.scalar_one_or_none():
        logger.info("인앱 알림 중복 스킵: cluster=%s type=%s (6시간 내 기존 존재)", cluster_id, notif_type)
        return 0

    if notif_type == "verified":
        flag = UserArea.notify_verified == True
    else:
        # Fast alert → 신속 알림을 직접 켠 구독자만
        flag = UserArea.notify_fast == True

    # 대상 사용자 user_id + home_country + language 수집 (중복 제거)
    base = (
        select(UserArea.user_id, UserPreference.home_country, UserPreference.language,
               UserArea.starts_on, UserArea.ends_on, UserArea.lat, UserArea.lon, UserArea.radius_km)
        .join(UserPreference, UserPreference.user_id == UserArea.user_id)
        .where(UserArea.is_active == True, flag)
    )
    raw_rows = []
    if country_code:
        raw_rows += (await db.execute(
            base.where(UserArea.country_code == country_code, UserArea.area_type != "radius")
        )).fetchall()
    if has_point:
        from backend.app.services.places import bbox, haversine_km
        la0, la1, lo0, lo1 = bbox(lat, lon, RADIUS_MAX_KM)
        for r in (await db.execute(
            base.where(UserArea.area_type == "radius", UserArea.lat.between(la0, la1), UserArea.lon.between(lo0, lo1))
        )).fetchall():
            if haversine_km(lat, lon, r.lat, r.lon) <= float(r.radius_km or 50):
                raw_rows.append(r)
    today = datetime.now(timezone.utc).date()
    rows = []
    seen_uids: set = set()
    for r in raw_rows:
        if r.user_id in seen_uids or not area_window_open(r.starts_on, r.ends_on, today):
            continue
        seen_uids.add(r.user_id)
        rows.append((r.user_id, r.home_country, r.language))

    if not rows:
        return 0

    # 한국어·영어 밖의 언어는 저장된 기계 번역 제목 (없으면 원문)
    mt_titles: dict[str, str] = {}
    for lang in {(r[2] or "en") for r in rows} - {"ko", "en"}:
        tr = await alert_i18n.cluster_title_translations(db, [cluster_id], lang)
        if tr.get(cluster_id):
            mt_titles[lang] = tr[cluster_id]

    notifications = []
    for uid, home_country, language in rows:
        # 계정 언어가 비어 있으면 영어 (프로젝트 규칙: 사용자 언어, 없으면 영어)
        lang = language or "en"
        text, _ = alert_i18n.pick_title(lang, cluster_title, cluster_title_ko, mt_titles.get(lang))
        title = alert_i18n.alert_prefix(notif_type) + text
        base_body = alert_i18n.alert_label(notif_type, lang)
        # 유저별 개인화된 컨텍스트 생성
        context = generate_alert_context(
            home_country=home_country or "KR",
            event_country=country_code or "",
            topic=cluster_topic or "unknown",
            lang=lang,
        ) if country_code else ""
        body = f"{base_body}\n{context}" if context else base_body

        notifications.append(
            Notification(
                user_id=uid,
                type=notif_type,
                cluster_id=cluster_uuid,
                title=title[:256],
                body=body[:512],
            )
        )

    db.add_all(notifications)
    await db.flush()

    logger.info(
        "인앱 알림 %d건 저장: type=%s, cluster_id=%s",
        len(notifications), notif_type, cluster_id,
    )
    return len(notifications)
