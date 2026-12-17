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
- IMF 교역 자료(IMTS, 교역 숫자): 상업 재사용은 IMF 서면 허락이 필요하다(요금제 개편 PRD P0-5).
  허락 전에는 업무용 결과물(CSV 내보내기, 상업용 API, 업종별 영향 분석·주간 PDF)에서 교역 숫자를 뺀다.
  허락을 받은 뒤 IMF_COMMERCIAL_PERMISSION=true 를 넣으면 다시 넣는다. 허락 요청 메일 초안: docs/legal/imf-permission-request.md
- 원자재 시세: 야후 파이낸스(yfinance)는 개인 용도 조건이라 뺐고, 원유·천연가스는 미국 에너지정보청(EIA, 공공 자료) 로 받는다.
  금·밀·옥수수·주가 지수는 상업 이용 가능한 무료 일별 자료가 없어 멈췄다(PRD P0-4).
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


def imf_commercial_permitted() -> bool:
    """IMF 서면 허락을 받아 IMF_COMMERCIAL_PERMISSION=true 가 들어 있을 때만 True."""
    return os.getenv("IMF_COMMERCIAL_PERMISSION", "").strip().lower() in _TRUE


# 원자재 시세: 상업 이용이 되는 것만 보여 준다(PRD P0-4).
# 원유(WTI, 브렌트)·천연가스(헨리허브)·제트연료는 EIA 공공 자료다.
LICENSED_COMMODITIES: tuple[str, ...] = ("WTI", "BRENT", "NATGAS", "JET_FUEL")
# 멈춘 품목. API 는 이 이름들을 "자료 중단"(stopped) 으로 돌려준다.
STOPPED_COMMODITIES: tuple[str, ...] = ("WHEAT", "CORN", "SOYBEAN", "RICE", "GOLD", "SILVER", "BDRY")
# 이 날짜 전의 원자재 행은 야후 파이낸스에서 받은 것이라 보여 주지 않는다(문자열 YYYY-MM-DD 비교).
COMMODITY_CUTOVER = "2026-12-14"


def market_indices_enabled() -> bool:
    """주가 지수는 상업 이용 가능한 무료 일별 자료가 없어 멈췄다. 계약을 맺으면 이 함수를 바꾼다."""
    return False
