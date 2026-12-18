"""다음 주간 브리핑 미리보기 (관리 콘솔, 2026-12-18).

실제 호는 일요일 20:00 UTC(월 05:00 한국 시간)에 만들어 두 시간 뒤 한국어판을 보낸다. 그래서 운영자가
보내기 전에 내용을 볼 틈이 거의 없었다. 관리 콘솔의 "다음 호 미리 만들기" 단추를 누르면 worker 가
실제 호와 같은 순서(기사 고르기, AI 문구, 사진, 편지 부품)로 지금 데이터의 호를 만들어 Redis 에만 둔다.
DB(weekly_editions)에는 넣지 않으므로 발송기(edition.latest_edition)와 섞이지 않는다.

달라지는 점: 한국어판·영어판만 만든다(8개 언어 번역은 건너뜀). 실제 호는 일요일에 그때 데이터로 다시 만든다.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

DATA_KEY = "admin:weekly:preview:data"
STATE_KEY = "admin:weekly:preview:state"
TTL = 8 * 24 * 3600
STUCK_AFTER = timedelta(minutes=20)   # building 이 이보다 오래면 멈춘 것으로 보고 다시 만들 수 있게 한다
COOLDOWN = timedelta(minutes=30)      # 다 만든 뒤 다시 만들 수 있을 때까지


def _dt(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _aware(d: datetime | None) -> datetime | None:
    """DB 값이 시간대 없이 올 때(SQLite 검사) UTC 로 본다."""
    if d is None:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def blocked_reason(now: datetime) -> str | None:
    """지금 미리보기를 만들면 안 되는 이유 (없으면 None).

    일요일(UTC) 08시 이후는 실제 호를 만드는 날이다. 기사 문구를 쓰는 전용 AI 모델은 무료 할당량이
    하루 단위(태평양 자정 = 08:00 UTC 초기화)라, 그날 미리보기가 할당량을 쓰면 실제 호의 AI 기사가
    모자라 '확인 필요'로 멈출 수 있다. 그 시간엔 몇 시간 뒤 실제 호를 이 화면에서 보면 된다.
    """
    if now.weekday() == 6 and now.hour >= 8:
        return "sunday"
    return None


def state_view(state: dict | None, now: datetime) -> dict:
    """Redis 상태를 화면용으로. building 이 너무 오래면 failed 로 본다."""
    s = dict(state or {})
    st = s.get("state") or "none"
    if st == "building":
        started = _dt(s.get("started_at"))
        if started is None or now - started > STUCK_AFTER:
            st = "failed"
            s["error"] = s.get("error") or "만드는 중에 멈췄습니다"
    s["state"] = st
    return s


def can_build(state: dict | None, now: datetime) -> tuple[bool, str | None]:
    """(만들 수 있는지, 안 되는 이유 코드: building·cooldown·sunday)."""
    v = state_view(state, now)
    if v["state"] == "building":
        return False, "building"
    if v["state"] == "ready":
        built = _dt(v.get("built_at"))
        if built and now - built < COOLDOWN:
            return False, "cooldown"
    why = blocked_reason(now)
    if why:
        return False, why
    return True, None


def preview_is_current(state: dict | None, latest_created_at: datetime | None) -> bool:
    """미리보기가 가장 최근 실제 호보다 나중에 만든 것이면 '다음 호' 시안으로 쓴다."""
    built = _dt((state or {}).get("built_at"))
    if built is None:
        return False
    return latest_created_at is None or built > _aware(latest_created_at)


def next_is_saved(created_at: datetime | None, sent_ko_at, sent_en_at, now: datetime) -> bool:
    """가장 최근 실제 호가 아직 다 안 나갔으면(만든 지 이틀 안, 한국어판·영어판 중 하나라도 안 보냄) 그 호가 '이번에 나갈 호'."""
    if created_at is None:
        return False
    if now - _aware(created_at) > timedelta(days=2):
        return False
    return sent_ko_at is None or sent_en_at is None


def dumps(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, default=str)
