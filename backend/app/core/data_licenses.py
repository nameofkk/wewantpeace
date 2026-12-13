"""
외부 데이터의 상업 이용 허락 여부.

이 서비스는 Pro 구독을 팔기 때문에, 상업 이용이 허락된 데이터만 수집하고 보여 준다.
API·교차검증·수집 태스크가 모두 여기서 판단해서 한 곳만 바꾸면 되게 한다.

- firms_hotspot (NASA FIRMS): NASA 데이터 CC0, 제한 없음 → 항상 켬
- ioda_outage (IODA, Georgia Tech): 응답에 "Copyright Georgia Tech Research Corporation.
  All Rights Reserved." 가 붙고 공개 이용 약관이 없다. 유료 서비스에서 쓰려면 서면 허락이
  필요하다(연락처 ioda-info@cc.gatech.edu). 허락을 받은 뒤 운영 환경 변수
  IODA_COMMERCIAL_PERMISSION=true 를 넣어야 수집·제공이 켜진다. 새 지도 레이어 API
  (/layers/outages)도 같은 변수를 본다.
- gps_jam (OpenSky)·cf_anomaly (Cloudflare Radar): 약관상 비상업 전용이라 2026-12-13 뺐다.
  수집기 코드도 지웠다. 상업 이용 계약 없이 다시 넣지 말 것.
"""
from __future__ import annotations

import os

_TRUE = ("1", "true", "yes")


def ioda_commercial_permitted() -> bool:
    """IODA 서면 허락을 받아 IODA_COMMERCIAL_PERMISSION=true 가 들어 있을 때만 True."""
    return os.getenv("IODA_COMMERCIAL_PERMISSION", "").strip().lower() in _TRUE


def active_signal_types() -> tuple[str, ...]:
    """지금 수집해서 보여 줄 수 있는 시그널 유형. 요청마다 불러서 환경 변수 변경을 바로 따른다."""
    types = ["firms_hotspot"]
    if ioda_commercial_permitted():
        types.append("ioda_outage")
    return tuple(types)
