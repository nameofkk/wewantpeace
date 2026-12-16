"""심각도 4단계: 위젯·지구본·다이내믹 아일랜드·/v2 가 같이 쓴다.

1 관심(Watch) · 2 주의(Serious) · 3 경계(Severe) · 4 심각(Critical)
화면 정의: 1 다친 사람·피해 없음, 2 피해·차질·부상, 3 사망 확인, 4 사망 10명 이상 또는 나라 전체 비상.

12/13 전수 검토 S10: 예전엔 AI 0~100 점수를 85/65/35 로 잘라 단계를 냈다. 그런데 AI 채점표는 20~39점에
"1-2 casualties" 를 넣어서, 사람이 숨진 사건이 "1 다친 사람 없음" 으로 보일 수 있었다.
지금은 AI 분류가 같은 호출에서 화면 정의대로 매긴 harm_level 을 쓴다. harm_level 이 없는 예전 기사·규칙 폴백만
점수 자르기로 어림한다. 운영 심각도(0~100)는 밖으로 내보내지 않는다.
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
    """IssueCluster(또는 topic·severity·harm_level 을 가진 아무 객체) → 1~4. harm_level 이 있으면 그 값."""
    harm = getattr(cluster, "harm_level", None)
    if isinstance(harm, int) and 1 <= harm <= 4:
        return harm
    return level_from(getattr(cluster, "topic", None), getattr(cluster, "severity", None))


def level_word(level: int, lang: str) -> str:
    return LEVEL_WORDS["ko" if lang == "ko" else "en"].get(level, LEVEL_WORDS["en"][1])
