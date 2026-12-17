"""
원인 기사 관련성 검사 — "이 기사가 정말 이 나라 긴장도의 원인인가?"

배경 (PRD "뺄 것" 3번, 위험 항목 "잘못된 정보")
    이란 긴장도 원인 TOP5 에 "수병 14명 자살" 기사가, 러시아 원인에
    "인지전 대비" 기사가 '테러'로 붙어 나왔다. 수집·분류(worker) 단계의
    오분류를 서버 쪽에서 한 번 더 거르는 안전망이다.

결과는 세 가지다.
    show        — 그대로 보여 준다.
    unverified  — 보여 주되 "미확인" 라벨을 붙인다 (출처 1곳·확인 안 됨·확신 낮음).
    hide        — 원인 목록에서 뺀다 (나라 불일치, 주제 불일치, 사건이 아닌 기사).

이 모듈은 DB·네트워크를 쓰지 않는 순수 함수만 둔다.
점수(0~100 긴장도)는 다루지 않는다 — 점수 숨김 결정과 무관하게 쓸 수 있다.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Iterable, Optional, Sequence

SHOW = "show"
UNVERIFIED = "unverified"
HIDE = "hide"

# 확인됨으로 보는 독립 출처 수 (PRD: 독립 출처 3곳 이상이면 "확인됨")
VERIFIED_MIN_SOURCES = 3
# 이 값보다 확신이 낮으면 "미확인"
LOW_CONFIDENCE = 0.4

# 사건으로서 긴장도 원인이 될 수 있는 주제. unknown 은 원인이 될 수 없다.
_CAUSE_TOPICS = frozenset({
    "conflict", "terror", "coup", "sanctions", "cyber",
    "protest", "diplomacy", "maritime", "disaster", "health",
})
# 실제 폭력 사건이어야 하는 주제
_VIOLENT_TOPICS = frozenset({"conflict", "terror", "coup", "maritime"})


def _en(*words: str) -> re.Pattern[str]:
    """영어 단어 목록 → 단어 경계 정규식 (복수형·과거형 정도 허용)."""
    body = "|".join(re.escape(w) for w in words)
    return re.compile(rf"(?<![a-z])(?:{body})(?:s|es|ed|ing)?(?![a-z])")


def _ko(*words: str) -> re.Pattern[str]:
    """한국어 단어 목록 → 부분 일치 정규식 (조사가 붙어도 맞도록)."""
    return re.compile("|".join(re.escape(w) for w in words))


# ── 1) 개인 비극으로서의 자살 (자폭·자살 공격과 구분) ────────────────────────
_SUICIDE_EN = _en("suicide", "took their own life", "took his own life",
                  "took her own life", "killed himself", "killed herself", "self-harm")
_SUICIDE_KO = _ko("자살", "극단적 선택", "극단 선택", "스스로 목숨")
_SUICIDE_ATTACK_EN = _en("suicide bomb", "suicide bomber", "suicide attack",
                         "suicide drone", "suicide vest", "kamikaze", "suicide car bomb")
_SUICIDE_ATTACK_KO = _ko("자폭", "자살폭탄", "자살 폭탄", "자살테러", "자살 테러",
                         "자살공격", "자살 공격", "자살 드론", "자살드론")

# ── 2) 실제 공격이 아닌 정책·대비·논평 성격 (폭력 주제와 맞지 않음) ─────────
_NON_EVENT_EN = _en(
    "cognitive warfare", "information warfare", "psychological warfare",
    "disinformation", "propaganda", "preparedness", "contingency plan",
    "seminar", "symposium", "conference", "forum", "webinar", "workshop",
    "op-ed", "opinion", "editorial", "column", "explainer", "interview",
    "book review", "anniversary", "commemoration", "memorial service",
)
_NON_EVENT_KO = _ko(
    "인지전", "심리전", "정보전", "허위정보", "가짜뉴스", "선전전",
    "대비책", "대비 태세", "에 대비", "대비 훈련", "대응 훈련", "모의 훈련",
    "세미나", "심포지엄", "포럼", "토론회", "학술회의", "워크숍",
    "칼럼", "사설", "기고", "인터뷰", "해설", "기념식", "추모식", "주년",
)
# 위 표현이 있어도 실제 피해·공격이 함께 적혀 있으면 사건으로 본다.
_ACTION_EN = _en(
    "killed", "dead", "deaths", "wounded", "injured", "casualties",
    "attack", "attacked", "strike", "airstrike", "explosion", "blast",
    "bombing", "shelling", "shot", "gunmen", "clash", "hostage", "seized",
)
_ACTION_KO = _ko("사망", "숨져", "숨진", "부상", "사상자", "공격", "공습", "폭발",
                 "폭격", "포격", "피격", "총격", "교전", "인질", "점령", "장악")

# ── 3) 오락·스포츠 (분류기가 걸러야 하지만 한 번 더) ─────────────────────────
_ENTERTAINMENT_EN = _en("movie", "film", "box office", "tv series", "drama series",
                        "video game", "football match", "world cup", "concert",
                        "album", "celebrity")
_ENTERTAINMENT_KO = _ko("영화", "드라마", "예능", "게임 출시", "축구 경기", "월드컵",
                        "콘서트", "앨범", "연예인")


@dataclass(frozen=True)
class CauseCheck:
    status: str          # show / unverified / hide
    reason: str          # 사람이 읽는 짧은 이유 코드

    @property
    def visible(self) -> bool:
        return self.status != HIDE


def _text(title: Optional[str], title_ko: Optional[str]) -> tuple[str, str]:
    return (title or "").lower(), (title_ko or "")


def _hits(pattern_en: re.Pattern[str], pattern_ko: re.Pattern[str], en: str, ko: str) -> bool:
    # 영어 제목에 한국어가, 한국어 제목에 영어가 섞여 있어도 잡히도록 둘 다 본다.
    joined = f"{en}\n{ko.lower()}"
    return bool(pattern_en.search(joined) or pattern_ko.search(joined))


def assess_cause(
    *,
    title: Optional[str],
    title_ko: Optional[str] = None,
    topic: Optional[str],
    cluster_country: Optional[str],
    target_country: Optional[str] = None,
    independent_sources: Optional[int] = None,
    is_verified: Optional[bool] = None,
    confidence: Optional[float] = None,
) -> CauseCheck:
    """기사(사건 묶음) 하나가 target_country 의 긴장도 원인으로 보여도 되는지 판정."""
    # 1. 나라가 다르면 원인이 아니다
    if target_country and cluster_country and cluster_country.upper() != target_country.upper():
        return CauseCheck(HIDE, "country_mismatch")

    # 2. 사건 주제가 아니면 원인이 아니다
    if (topic or "").lower() not in _CAUSE_TOPICS:
        return CauseCheck(HIDE, "not_an_event_topic")

    en, ko = _text(title, title_ko)
    if not en and not ko:
        return CauseCheck(HIDE, "no_title")

    topic_l = (topic or "").lower()
    has_action = _hits(_ACTION_EN, _ACTION_KO, en, ko)

    # 3. 개인 비극으로서의 자살 — 자폭·자살 공격이 아니면 원인에서 뺀다
    if _hits(_SUICIDE_EN, _SUICIDE_KO, en, ko) and not _hits(
        _SUICIDE_ATTACK_EN, _SUICIDE_ATTACK_KO, en, ko
    ):
        return CauseCheck(HIDE, "personal_tragedy")

    # 4. 폭력 주제인데 정책·대비·논평 기사이고 실제 피해·공격 표현이 없으면 뺀다
    if topic_l in _VIOLENT_TOPICS and _hits(_NON_EVENT_EN, _NON_EVENT_KO, en, ko) and not has_action:
        return CauseCheck(HIDE, "topic_mismatch_not_an_attack")

    # 5. 오락·스포츠
    if _hits(_ENTERTAINMENT_EN, _ENTERTAINMENT_KO, en, ko) and not has_action:
        return CauseCheck(HIDE, "entertainment")

    # 6. 근거가 약하면 보여 주되 "미확인"
    sources = independent_sources or 0
    if not is_verified and sources < VERIFIED_MIN_SOURCES:
        return CauseCheck(UNVERIFIED, "few_independent_sources")
    if confidence is not None and confidence < LOW_CONFIDENCE:
        return CauseCheck(UNVERIFIED, "low_confidence")

    return CauseCheck(SHOW, "ok")


def _get(obj: Any, name: str) -> Any:
    if isinstance(obj, dict):
        return obj.get(name)
    return getattr(obj, name, None)


def assess_cluster(cluster: Any, target_country: Optional[str] = None) -> CauseCheck:
    """IssueCluster 모델·SQL 행·dict 어느 것이든 받아서 판정."""
    return assess_cause(
        title=_get(cluster, "title"),
        title_ko=_get(cluster, "title_ko"),
        topic=_get(cluster, "topic"),
        cluster_country=_get(cluster, "country_code"),
        target_country=target_country,
        independent_sources=_get(cluster, "independent_sources"),
        is_verified=_get(cluster, "is_verified"),
        confidence=_get(cluster, "confidence"),
    )


def filter_causes(
    clusters: Iterable[Any],
    target_country: Optional[str] = None,
    limit: Optional[int] = None,
) -> list[tuple[Any, CauseCheck]]:
    """원인 후보 목록에서 숨길 것을 빼고 (cluster, 판정) 쌍을 순서대로 돌려준다."""
    kept: list[tuple[Any, CauseCheck]] = []
    for c in clusters:
        check = assess_cluster(c, target_country)
        if not check.visible:
            continue
        kept.append((c, check))
        if limit is not None and len(kept) >= limit:
            break
    return kept


__all__: Sequence[str] = (
    "SHOW", "UNVERIFIED", "HIDE", "CauseCheck",
    "assess_cause", "assess_cluster", "filter_causes",
)
