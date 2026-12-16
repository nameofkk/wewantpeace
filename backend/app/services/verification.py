"""확인됨 조건 한 곳.

화면(/v2)·PRD·#20 이 모두 "확인됨 = 독립 매체 3곳"이라고 약속한다(12/13 전수 검토 S1).
worker/processor/clusterer.py(자동 판정)와 backend/app/routers/admin.py(관리자가 숫자를 고칠 때)가 같이 쓴다.
"""
from __future__ import annotations

from typing import Optional, Sequence

from backend.app.services.cause_relevance import VERIFIED_MIN_SOURCES

MIN_CONFIDENCE = 0.70


def verification_ok(confidence: Optional[float], tiers: Optional[Sequence[str]],
                    independent_sources: Optional[int]) -> bool:
    """신뢰도 0.70 이상 + A등급 매체 포함 + 독립 매체 3곳 이상."""
    return ((confidence or 0) >= MIN_CONFIDENCE and "A" in (tiers or [])
            and (independent_sources or 1) >= VERIFIED_MIN_SOURCES)
