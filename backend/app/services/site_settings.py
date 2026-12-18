"""
서비스 운영 스위치 (관리 콘솔 > 설정).

관리자가 /admin/settings 로 바꾸고, 여기 read_site_settings() 로 읽는다.
- allow_signup: False 면 새 계정 만들기를 서버가 막는다 (core/auth.py _get_or_create_user).
- maintenance_mode, notice_banner: 공개 주소 GET /public/site-config 로 앱·웹이 읽는다.

가격(pro_price, pro_plus_price)은 여기서 정하지 않는다. 스토어(Google Play, App Store, Dodo)가 정한 값을 쓴다.
Redis 를 못 읽으면 기본값(가입 열림, 점검 꺼짐, 공지 없음)으로 동작한다. 설정 저장소가 잠깐 죽어도 서비스가 멈추지 않게.
"""
from __future__ import annotations

import json
import logging

from backend.app.core.redis import get_redis

logger = logging.getLogger(__name__)

SITE_SETTINGS_KEY = "admin:settings:v1"
NOTICE_MAX = 120
DEFAULTS: dict = {"maintenance_mode": False, "allow_signup": True, "notice_banner": ""}

# 서버가 실제로 반영하는 항목과, 앱·웹 화면 작업이 끝나야 보이는 항목.
# 관리 콘솔 설정 화면이 이 목록으로 "저장만 되는 항목" 안내를 띄운다.
# 12/18: 공지 띠·가입 중단 화면이 /v2 캐빈에, 점검 덮개가 캐빈·남는 페이지(V2App·V2Pages, components/v2/maint.tsx)에 들어가
# 세 항목 모두 화면에 보인다. 새 항목을 더하고 화면이 아직이면 PENDING_UI 에 넣는다.
APPLIED = ["allow_signup", "notice_banner", "maintenance_mode"]
PENDING_UI: list[str] = []


def clean_settings(raw: dict | None) -> dict:
    """알려진 칸만 남기고 모양을 맞춘다 (옛 pro_price 등은 버림)."""
    out = dict(DEFAULTS)
    if isinstance(raw, dict):
        if "maintenance_mode" in raw:
            out["maintenance_mode"] = bool(raw["maintenance_mode"])
        if "allow_signup" in raw:
            out["allow_signup"] = bool(raw["allow_signup"])
        if "notice_banner" in raw:
            out["notice_banner"] = str(raw.get("notice_banner") or "").strip()[:NOTICE_MAX]
    return out


async def read_site_settings() -> dict:
    try:
        cached = await get_redis().get(SITE_SETTINGS_KEY)
        if cached:
            return clean_settings(json.loads(cached))
    except Exception as e:  # Redis 장애·깨진 값 → 기본값
        logger.debug("site_settings: %s", e)
    return dict(DEFAULTS)


async def write_site_settings(values: dict) -> dict:
    """저장하고 정리된 값을 돌려준다. 저장 실패는 호출한 쪽이 알 수 있게 예외를 그대로 올린다."""
    clean = clean_settings(values)
    await get_redis().set(SITE_SETTINGS_KEY, json.dumps(clean))
    return clean
