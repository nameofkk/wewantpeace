"""심각도 4단계: 위젯·지구본·다이내믹 아일랜드가 같이 쓴다.

1 관심(Watch) · 2 주의(Serious) · 3 경계(Severe) · 4 심각(Critical)
운영 심각도(0~100)는 밖으로 내보내지 않고 이 단계로만 바꿔서 준다(0~100 점수 숨김 결정).
경계값은 /v2 화면(frontend/lib/v2/brief.ts sevOf)과 같다.
"""
from __future__ import annotations

# 사람이 다치지 않는 주제는 늘 1단계
CALM_TOPICS = {"sanctions", "diplomacy"}

LEVEL_WORDS = {
    "en": {1: "Watch", 2: "Serious", 3: "Severe", 4: "Critical"},
    "ko": {1: "관심", 2: "주의", 3: "경계", 4: "심각"},
}


def level_from(topic: str | None, severity: int | None) -> int:
    if topic in CALM_TOPICS:
        return 1
    s = severity or 0
    return 4 if s >= 85 else 3 if s >= 65 else 2 if s >= 35 else 1


def level_of(cluster) -> int:
    """IssueCluster(또는 topic·severity 를 가진 아무 객체) → 1~4."""
    return level_from(getattr(cluster, "topic", None), getattr(cluster, "severity", None))


def level_word(level: int, lang: str) -> str:
    return LEVEL_WORDS["ko" if lang == "ko" else "en"].get(level, LEVEL_WORDS["en"][1])
