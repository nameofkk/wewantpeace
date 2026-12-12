"""
군사 위치 좌표 흐리기 — PRD 위험 항목 "군사적 악용" 대응.

정밀 좌표가 그대로 나가면 부대·진지·타격 지점 확인에 쓰일 수 있다.
API 로 내보내기 직전에 군사 성격의 사건만 격자 칸 가운데로 옮긴다.

규칙 (기본값, 아래 상수로 조정)
    - 대상 주제: conflict(교전), terror(테러), maritime(해상), coup(쿠데타)
    - 기본: 0.5도 격자 (위도 기준 약 55km) 칸의 가운데 점
    - 일어난 지 FRESH_HOURS(6시간)가 안 된 사건: 1.0도 격자 (약 110km)
    - 재난·시위·외교 등 나머지 주제는 그대로 둔다 (지진 위치는 정확해야 쓸모 있다)
    - 결과에 precision_km 를 함께 돌려줘서 화면이 "약 55km 범위"라고 쓸 수 있게 한다

DB 에 저장된 원본 좌표는 바꾸지 않는다. 내보낼 때만 흐린다.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

MILITARY_TOPICS = frozenset({"conflict", "terror", "maritime", "coup"})

BASE_GRID_DEG = 0.5
FRESH_GRID_DEG = 1.0
FRESH_HOURS = 6

_KM_PER_DEG = 111.0


@dataclass(frozen=True)
class SafePoint:
    lat: Optional[float]
    lon: Optional[float]
    precision_km: Optional[float]   # None = 흐리지 않음(원본 정밀도)
    blurred: bool


def _snap(value: float, grid: float) -> float:
    """value 가 들어 있는 격자 칸의 가운데 값."""
    return math.floor(value / grid) * grid + grid / 2


def _wrap_lon(lon: float) -> float:
    return ((lon + 180.0) % 360.0) - 180.0


def is_military(topic: Optional[str]) -> bool:
    return (topic or "").lower() in MILITARY_TOPICS


def grid_for(observed_at: Optional[datetime], now: Optional[datetime] = None) -> float:
    """사건 시각에 맞는 격자 크기(도). 시각을 모르면 더 굵은 격자를 쓴다."""
    if observed_at is None:
        return FRESH_GRID_DEG
    now = now or datetime.now(timezone.utc)
    if observed_at.tzinfo is None:
        observed_at = observed_at.replace(tzinfo=timezone.utc)
    age_h = (now - observed_at).total_seconds() / 3600
    return FRESH_GRID_DEG if age_h < FRESH_HOURS else BASE_GRID_DEG


def blur_point(
    lat: Optional[float],
    lon: Optional[float],
    topic: Optional[str],
    observed_at: Optional[datetime] = None,
    now: Optional[datetime] = None,
) -> SafePoint:
    """군사 주제면 좌표를 격자 칸 가운데로 옮긴다. 아니면 그대로."""
    if lat is None or lon is None or not is_military(topic):
        return SafePoint(lat, lon, None, False)

    grid = grid_for(observed_at, now)
    safe_lat = _snap(max(-90.0, min(90.0, lat)), grid)
    safe_lat = max(-90.0 + grid / 2, min(90.0 - grid / 2, safe_lat))
    safe_lon = _wrap_lon(_snap(_wrap_lon(lon), grid))
    return SafePoint(round(safe_lat, 4), round(safe_lon, 4), round(grid * _KM_PER_DEG), True)


__all__ = (
    "MILITARY_TOPICS", "BASE_GRID_DEG", "FRESH_GRID_DEG", "FRESH_HOURS",
    "SafePoint", "is_military", "grid_for", "blur_point",
)
