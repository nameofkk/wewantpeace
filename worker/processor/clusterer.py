"""
EventClusterer: 24시간 윈도우 기반 이슈 클러스터링.

클러스터 키: {country_code}:{topic} 또는 {geohash4}:{topic}
같은 키 + Filtered Jaccard 유사도 검사 → 서브토픽별 분리.

Filtered Jaccard: 국가명/토픽 키워드를 제거한 후 콘텐츠 단어만으로
유사도 계산 → 같은 country:topic 버킷에서 다른 사건의 오병합 방지.
경계 영역(0.10~0.20)에서는 GPT-4o-mini AI 판정으로 보완.
"""
import json
import re
import logging
from datetime import datetime, timezone, timedelta
from functools import lru_cache
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.models.normalized_event import NormalizedEvent
from backend.app.models.issue_cluster import IssueCluster, ClusterEvent
from worker.processor.trending_engine import _calc_kscore
from backend.app.services.verification import verification_ok
from backend.app.services.change_log import verification_change_log
from backend.app.services.alert_i18n import repoint_notifications
from worker.processor.ai_title import generate_ai_title


def max_harm(*levels):
    """피해 단계(1~4) 중 가장 높은 것. 모두 비어 있으면 None (예전 기사·규칙 폴백)."""
    vals = [int(v) for v in levels if v]
    return max(vals) if vals else None


logger = logging.getLogger(__name__)

WINDOW_MINUTES = 1440  # 24시간 — 국제 뉴스 시차 고려, Filtered Jaccard로 오병합 방지
MAX_CLUSTER_AGE_HOURS = 120  # 클러스터 절대 수명 상한 — 72→120h, 주요 이벤트는 5일간 지속
SEVERITY_HALF_LIFE_HOURS = 48  # 클러스터 severity 가 최근 사건 기준이 되도록 과거 최고값을 감쇠


def decayed_severity(current: int, last_event_at: datetime | None, now: datetime) -> int:
    """과거 최고 severity 를 반감기로 줄인 값.

    예전에는 severity 를 한 번 찍힌 최고값으로 영원히 유지해서 오래 이어지는 이슈가
    전부 100에 붙어 버렸다(최근 48시간 21건 이상 클러스터 18개 중 18개가 90 이상).
    새 이벤트가 들어올 때 max(새 이벤트, 감쇠된 과거 최고값)으로 갱신한다.
    """
    if not current or not last_event_at:
        return current or 0
    hours = max(0.0, (now - last_event_at).total_seconds() / 3600)
    return int(round(current * 0.5 ** (hours / SEVERITY_HALF_LIFE_HOURS)))

# geohash 없는 버킷("0000:topic")의 최대 이벤트 수 — 초과 시 새 클러스터 생성
MAX_EVENTS_UNKNOWN_GEO = 2

# 클러스터당 최대 이벤트 수 — 초과 시 새 클러스터 생성
MAX_EVENTS_PER_CLUSTER = 50  # 25→50 복원, 대형 사건은 50건 이상 보도됨

# 제목 유사도 임계값 (Filtered Jaccard 기준 — 노이즈 단어 제거 후)
MIN_TITLE_OVERLAP = 0.15           # 0.25→0.15 복원, 15% 콘텐츠 단어 겹침
MIN_TITLE_OVERLAP_HIGH_SEV = 0.10  # 0.18→0.10 복원, 고심각도 완화
# AI 판정 경계 영역: 이 구간에서만 GPT-4o-mini로 "같은 사건?" 확인
AI_MATCH_LOW = 0.03   # 0.06→0.03 확대, 더 넓은 범위에서 AI 판정
AI_MATCH_HIGH = 0.25  # 0.40→0.25 복원, 0.25 이상은 자동 병합

# Sub-topic soft signal 보정값
SUBTOPIC_BONUS = 0.06    # 같은 sub_topic (둘 다 non-general) → sim +0.06
SUBTOPIC_PENALTY = 0.08  # 0.12→0.08 복원, 다른 sub_topic 적당한 분리

# 활성 클러스터 후보 최대 조회 수
MAX_CANDIDATE_CLUSTERS = 10

# ── 제목 유사도 (스테밍 + 이중 언어) ──────────────────────────────────────────

_STOP_WORDS = frozenset({
    "the", "a", "an", "in", "on", "at", "to", "of", "and", "or",
    "is", "are", "was", "were", "has", "have", "had", "for", "with",
    "that", "this", "it", "its", "by", "be", "as", "not", "but",
    "from", "after", "how", "what", "who", "why", "will", "says",
    "say", "said", "new", "been", "more", "over", "amid", "into",
})

# 국가 형용사 → 국가명 정규화
_DEMONYM_TO_STEM: dict[str, str] = {
    "russian": "russia", "russians": "russia",
    "iranian": "iran", "iranians": "iran",
    "israeli": "israel", "israelis": "israel",
    "american": "america", "americans": "america",
    "ukrainian": "ukraine", "ukrainians": "ukraine",
    "chinese": "china",
    "turkish": "turkey", "turks": "turkey", "türkiye": "turkey",
    "indian": "india", "indians": "india",
    "syrian": "syria", "syrians": "syria",
    "iraqi": "iraq", "iraqis": "iraq",
    "palestinian": "palestine", "palestinians": "palestine",
    "finnish": "finland", "finns": "finland",
    "yemeni": "yemen", "yemenis": "yemen",
    "lebanese": "lebanon",
    "pakistani": "pakistan", "pakistanis": "pakistan",
    "somali": "somalia", "somalis": "somalia",
    "sudanese": "sudan",
    "ethiopian": "ethiopia", "ethiopians": "ethiopia",
    "afghan": "afghanistan", "afghans": "afghanistan",
    "japanese": "japan",
    "korean": "korea", "koreans": "korea",
    "british": "britain", "brits": "britain",
    "french": "france",
    "german": "germany", "germans": "germany",
    "italian": "italy", "italians": "italy",
    "spanish": "spain",
    "egyptian": "egypt", "egyptians": "egypt",
    "saudi": "saudiarabia", "saudis": "saudiarabia",
    "kuwaiti": "kuwait", "kuwaitis": "kuwait",
    "emirati": "uae", "emiratis": "uae",
    "bahraini": "bahrain", "bahrainis": "bahrain",
    "qatari": "qatar", "qataris": "qatar",
    "omani": "oman", "omanis": "oman",
}


# ── Filtered Jaccard: 국가명/토픽 단어 필터 ────────────────────────────────
# cluster_key(country:topic)에 이미 반영된 정보를 Jaccard에서 제외하여
# 콘텐츠 유사도만 정확히 측정 → 오병합 방지 + 정당한 병합 허용

_COUNTRY_STEMS: frozenset[str] = frozenset({
    "iran", "iraq", "israel", "syria", "russia", "ukraine", "china", "turkey",
    "yemen", "lebanon", "pakistan", "somalia", "sudan", "ethiopia", "afghanistan",
    "korea", "egypt", "india", "palestine", "america", "britain", "france",
    "germany", "japan", "brazil", "mexico", "haiti", "venezuela", "libya",
    "nigeria", "taiwan", "myanmar", "cuba", "uae", "qatar", "bahrain", "kuwait",
    "oman", "saudiarabia", "finland",
})

_TOPIC_FILTER_STEMS: frozenset[str] = frozenset({
    # conflict — "arm"/"forc" 제거 (너무 공격적: "armed convoy" vs "forced evacuation" 구분 불가)
    "conflict", "war", "milit",
    # terror
    "terror", "violen", "extrem",
    # coup
    "coup", "overthrow",
    # sanctions
    "sanction", "embargo",
    # cyber
    "cyber", "hack",
    # protest
    "protest", "demonstrat",
    # diplomacy
    "diplomacy", "diplomat",
    # maritime
    "maritim", "naval",
    # disaster
    "disast",
    # health
    "health", "pandem", "epidem",
    # generic news words (클러스터 키와 무관하지만 모든 뉴스에 나타나서 가짜 유사도 생성)
    "govern", "offici", "report", "state", "minist", "presid",
    # 공통 보도 단어 — 뉴스에서 자주 나타나 가짜 유사도 생성하는 것만 제거
    # (attack/kill/strike 등은 사건 구별에 유용하므로 유지)
    "secur", "crisis",
})


def _stem_word(w: str) -> str:
    """영어 단어 기본 스테밍: 국가 형용사 통일 + 접미사 제거."""
    if w in _DEMONYM_TO_STEM:
        return _DEMONYM_TO_STEM[w]
    if len(w) > 4:
        if w.endswith("ies"):
            return w[:-3] + "y"
        if w.endswith("ing"):
            return w[:-3]
        if w.endswith("ed") and not w.endswith("eed"):
            return w[:-2]
        if w.endswith("es"):
            return w[:-2]
        if w.endswith("s") and not w.endswith("ss"):
            return w[:-1]
    return w


def _stemmed_en_words(text: str) -> set[str]:
    """영어 제목에서 스테밍된 단어 집합 추출."""
    tokens = re.findall(r"[a-zA-Z]+", text.lower())
    return {_stem_word(w) for w in tokens if w not in _STOP_WORDS and len(w) > 2}


def _ko_words(text: str) -> set[str]:
    """한국어 제목에서 2글자 이상 단어 집합 추출."""
    tokens = re.findall(r"[가-힣]+", text)
    return {w for w in tokens if len(w) >= 2}


def _filtered_en_words(text: str) -> set[str]:
    """국가명/토픽 키워드 제거 후 콘텐츠 단어만 추출 (Filtered Jaccard용)."""
    words = _stemmed_en_words(text)
    return {w for w in words if w not in _COUNTRY_STEMS and w not in _TOPIC_FILTER_STEMS}


def _title_similarity(
    en_a: str, en_b: str,
    ko_a: str | None = None, ko_b: str | None = None,
) -> float:
    """
    두 제목의 Filtered Jaccard 유사도 (0.0 ~ 1.0).

    영어: 국가명/토픽 단어를 제거한 Filtered Jaccard (콘텐츠 유사도만 측정).
    한국어: 기존 Jaccard 유지.
    max(영어, 한국어) 반환.

    Filtered Jaccard가 기존 Jaccard보다 나은 이유:
    - "Iran nuclear talks" vs "Iran missile strikes" → 기존: 0.11 (iran 공유) → 필터: 0.00 (분리)
    - "Syria Aleppo fighting" vs "Fighting in Aleppo" → 기존: 0.14 → 필터: 0.50 (병합)
    """
    # Filtered Jaccard (영어)
    a_filt = _filtered_en_words(en_a)
    b_filt = _filtered_en_words(en_b)
    en_sim = (len(a_filt & b_filt) / len(a_filt | b_filt)) if (a_filt and b_filt) else 0.0

    # 한국어 Jaccard
    ko_sim = 0.0
    if ko_a and ko_b:
        a_ko = _ko_words(ko_a)
        b_ko = _ko_words(ko_b)
        if a_ko and b_ko:
            ko_sim = len(a_ko & b_ko) / len(a_ko | b_ko)

    return max(en_sim, ko_sim)

# ── AI 클러스터 매칭 (경계 영역 보완) ─────────────────────────────────────────

_AI_MATCH_PROMPT = """\
You are a news event deduplication classifier.
Given two news headlines about the same country and topic, determine if they describe the SAME specific event/incident or DIFFERENT events.

Rules:
- SAME = same incident, just reported by different outlets or at different times
- DIFFERENT = different incidents, even if in the same country/topic category
- Focus on specific details: location, actors, timing, nature of event
- CRITICAL: Respond with ONLY a valid JSON object. No explanation, no markdown.
- Format: {"same": true} or {"same": false}"""


@lru_cache(maxsize=256)
def _ai_same_event(
    title_a: str,
    title_b: str,
    topic: str,
    country_code: str | None,
    body_hint_a: str | None = None,
    body_hint_b: str | None = None,
) -> bool | None:
    """
    GPT-4o-mini로 두 제목이 같은 사건인지 판정 (경계 영역에서만 호출).
    LRU 캐시로 동일 쌍 중복 호출 방지.

    body_hint_a/b: 본문 앞 100자 (추가 맥락 제공)

    Returns: True(같은 사건), False(다른 사건), None(API 실패)
    """
    from worker.ai_config import is_available as _ai_ok, get_client as _get_client, get_model as _get_model, get_current_provider as _get_provider
    if not _ai_ok():
        return None

    user_msg = f"Country: {country_code or 'Unknown'}\nTopic: {topic}\n\nHeadline A: {title_a[:200]}\nHeadline B: {title_b[:200]}"
    if body_hint_a:
        user_msg += f"\nBody A (excerpt): {body_hint_a[:100]}"
    if body_hint_b:
        user_msg += f"\nBody B (excerpt): {body_hint_b[:100]}"

    provider = _get_provider()
    try:
        client = _get_client()
        _extra_kwargs = {}
        if provider == "gemini":
            _extra_kwargs["reasoning_effort"] = "minimal"
        resp = client.chat.completions.create(
            model=_get_model(),
            messages=[
                {"role": "system", "content": _AI_MATCH_PROMPT},
                {"role": "user", "content": user_msg},
            ],
            temperature=0.0,
            # openai/gpt-oss-120b(2026-09 Groq 모델 교체)는 추론 모델이라 {"same":true}
            # 하나 뱉기 전에 reasoning 토큰을 먼저 쓴다. 2026-09-16 배포 직후
            # 프로덕션 로그에서 max_tokens=250도 부족해 json_validate_failed가
            # 재현됨(classify/ai_title과 같은 패턴) — 동일하게 넉넉히 잡는다.
            max_tokens=1200,
            response_format={"type": "json_object"},
            **_extra_kwargs,
        )
        data = json.loads(resp.choices[0].message.content)
        result = data.get("same", False)
        logger.debug("AI 매칭 판정: %s vs %s → %s", title_a[:40], title_b[:40], result)
        return bool(result)
    except Exception as _exc:
        # 이 호출은 클러스터링 경계 판정에서만 쓰이지만 정규화(normalizer.py)와
        # 같은 Groq/Gemini 계정을 공유한다. 여기서도 429/인증 실패를 서킷
        # 브레이커에 반영해야, 이 호출이 먼저 막힌 걸 알아채는 경우에도
        # 죽은 제공자를 계속 두드리지 않고 바로 다음 제공자로 넘어간다.
        try:
            from openai import RateLimitError as _RateLimitError, AuthenticationError as _AuthError
            if isinstance(_exc, _AuthError):
                if provider == "openai":
                    from worker.ai_config import mark_openai_unavailable
                    mark_openai_unavailable(3600.0)
                elif provider == "gemini":
                    from worker.ai_config import mark_gemini_unavailable
                    mark_gemini_unavailable(3600.0)
            elif isinstance(_exc, _RateLimitError):
                _exc_str = str(_exc)
                if provider == "groq":
                    from worker.ai_config import mark_rate_limited
                    _wait = 300.0
                    _m = re.search(r"try again in (\d+)m([\d.]+)s", _exc_str)
                    if _m:
                        _wait = int(_m.group(1)) * 60 + float(_m.group(2)) + 30
                    mark_rate_limited(min(_wait, 900.0))
                elif provider == "gemini":
                    from worker.ai_config import mark_gemini_rate_limited
                    mark_gemini_rate_limited(60.0, _exc_str)
                elif provider == "openai" and ("insufficient_quota" in _exc_str or "exceeded your current quota" in _exc_str):
                    from worker.ai_config import mark_openai_unavailable
                    mark_openai_unavailable(3600.0)
        except Exception:
            pass
        logger.warning("AI 매칭 판정 실패, 폴백 (분리) (provider=%s)", provider)
        return None


# ── 클러스터 제목 생성 ────────────────────────────────────────────────────────

_TOPIC_LABELS_KO: dict[str, str] = {
    "conflict":  "무장 충돌",
    "terror":    "폭력·테러",
    "coup":      "정변·쿠데타",
    "sanctions": "경제 제재",
    "cyber":     "사이버 공격",
    "protest":   "시위·집회",
    "diplomacy": "외교",
    "maritime":  "해상 분쟁",
    "disaster":  "재난·재해",
    "health":    "감염병·보건",
    "unknown":   "이슈",
}

# AI 미작동 시 폴백용 — 동사 포함 간결체 (단순 명사보다 AI 스타일에 가까움)
_TOPIC_ACTION_KO: dict[str, str] = {
    "conflict":  "무장충돌 격화",
    "terror":    "폭탄 테러 발생",
    "coup":      "군사 쿠데타·정변",
    "sanctions": "경제 제재 강화",
    "cyber":     "사이버 공격",
    "protest":   "대규모 시위",
    "diplomacy": "외교 협상",
    "maritime":  "해상 분쟁",
    "disaster":  "재난·피해 발생",
    "health":    "감염병 확산",
    "unknown":   "주요 이슈",
}

_COUNTRY_NAMES_KO: dict[str, str] = {
    "US": "미국", "UA": "우크라이나", "RU": "러시아",
    "PS": "팔레스타인", "IL": "이스라엘", "IR": "이란",
    "CN": "중국", "KP": "북한", "KR": "한국", "TW": "대만",
    "SY": "시리아", "MM": "미얀마", "SD": "수단", "ET": "에티오피아",
    "SO": "소말리아", "VE": "베네수엘라", "HT": "아이티",
    "LB": "레바논", "IQ": "이라크", "AF": "아프가니스탄",
    "PK": "파키스탄", "IN": "인도", "MX": "멕시코",
    "GB": "영국", "FR": "프랑스", "DE": "독일",
    "JP": "일본", "BR": "브라질", "AU": "호주",
    "TR": "터키", "SA": "사우디", "YE": "예멘",
    "LY": "리비아", "NG": "나이지리아", "ML": "말리",
    # ── 추가 국가 ────────────────────────────────────────────────────────────
    "IT": "이탈리아", "ES": "스페인", "PT": "포르투갈",
    "NL": "네덜란드", "BE": "벨기에", "SE": "스웨덴",
    "NO": "노르웨이", "DK": "덴마크", "CH": "스위스",
    "AT": "오스트리아", "GR": "그리스", "CZ": "체코",
    "HU": "헝가리", "PL": "폴란드", "RO": "루마니아",
    "RS": "세르비아", "HR": "크로아티아", "EE": "에스토니아",
    "FI": "핀란드", "CA": "캐나다", "NZ": "뉴질랜드",
    "ZA": "남아공", "KE": "케냐", "GH": "가나",
    "MA": "모로코", "DZ": "알제리", "EG": "이집트",
    "TH": "태국", "VN": "베트남", "ID": "인도네시아",
    "MY": "말레이시아", "SG": "싱가포르", "PH": "필리핀",
    "BD": "방글라데시", "CO": "콜롬비아", "PE": "페루",
    "CL": "칠레", "AR": "아르헨티나", "BO": "볼리비아",
    "EC": "에콰도르", "UG": "우간다", "SN": "세네갈",
}


def _is_junk_title(title: str) -> bool:
    """해시태그만 있거나 의미 없는 제목인지 판별."""
    # 마크다운 볼드(**text**) 제거 → "**BREAKING: **The U" 같은 패턴 처리
    stripped = re.sub(r'\*{1,3}[^*]*\*{1,3}', '', title).strip()
    # 해시태그 + 이모지(국기 포함) + 특수문자 제거
    stripped = re.sub(r'#\S+', '', stripped)
    stripped = re.sub(
        '[\U0001F1E0-\U0001F1FF\U0001F000-\U0001FFFF\u2600-\u27BF'
        '\uFE00-\uFE0F\u200D\u20E3\U000E0020-\U000E007F'
        '⚡️🔴🟠🟡🟢⚠️🚨📰💥🔥❗️‼️]',
        '', stripped,
    ).strip()
    # 제거 후 남은 글자가 너무 짧으면 쓰레기 제목
    # 한국어 포함 시 5자, 영어만일 때 8자 (도시명만 남는 케이스 방지)
    has_ko = bool(re.search(r'[가-힣]', stripped))
    min_len = 5 if has_ko else 8
    if len(stripped) < min_len:
        return True
    low = stripped.lower()
    # 인사 패턴
    if re.match(r'^(good\s+(morning|afternoon|evening)|좋은\s+(아침|오후|저녁))', low):
        return True
    # 뉴스 메타 패턴 — 내용 없이 형식만 있는 제목
    if re.match(
        r'^(afternoon|morning|evening|daily|weekly|overnight)\s*'
        r'(recap|summary|update|brief|briefing|roundup|round-up|report|digest|wrap)',
        low,
    ):
        return True
    if re.match(r'^(live|breaking)\s*(briefing|update|blog)\s*[:.]?\s*$', low):
        return True
    # "BREAKING #..." or "BREAKING: ..." 단독 패턴 (해시태그 제거 후 breaking만 남음)
    if re.match(r'^breaking[:\s!]*$', low):
        return True
    if re.match(r'^breaking[:\s]+live\s+update', low):
        return True
    if re.match(r'^(오후|오전|아침|저녁|주간|일일)\s*(요약|브리핑|업데이트|정리|리포트)\s*$', low):
        return True
    # "국가명 + 토픽라벨"만 있는 2단어 제목 (예: "China Diplomacy", "Lebanon Disaster")
    _topic_words = {
        'conflict', 'diplomacy', 'sanctions', 'disaster', 'protest',
        'coup', 'crisis', 'dispute', 'attack', 'strikes', 'terror',
    }
    words = low.split()
    if len(words) <= 2:
        if any(w in _topic_words for w in words):
            return True
    # EDITORIAL / opinion 전용 접두사
    if re.match(r'^\(?(editorial|opinion|column|사설|칼럼)', low):
        return True
    # HTTP 에러 페이지 잔여물 (크롤러가 에러 페이지를 저장한 케이스)
    # "Error 500 (Server Error)!!1..." / "HTTP 404 Not Found"
    if re.match(r'^(?:error\s+\d{3}|http\s+\d{3}|server\s+error)', low):
        return True
    # "CENTCOM:" / "AFP:" 처럼 조직명+콜론만 있는 패턴 (내용 없음)
    if re.match(r'^[A-Za-z가-힣][A-Za-z가-힣\s.\-]{0,20}[A-Za-z가-힣]?\s*[：:]\s*$', stripped):
        return True
    # 날짜/도시만 있는 패턴 (예: "Tehran 20 February 2026 #1")
    date_stripped = re.sub(r'\d+', '', stripped).strip()
    date_stripped = re.sub(r'(january|february|march|april|may|june|july|august|'
                           r'september|october|november|december)', '', date_stripped,
                           flags=re.IGNORECASE).strip()
    has_ko_date = bool(re.search(r'[가-힣]', date_stripped))
    min_len_date = 5 if has_ko_date else 8
    if len(date_stripped) < min_len_date:
        return True
    return False


_TOPIC_LABELS_EN: dict[str, str] = {
    "conflict": "Conflict", "terror": "Terror Attack", "coup": "Coup",
    "sanctions": "Sanctions", "cyber": "Cyber Attack", "protest": "Protest",
    "diplomacy": "Diplomacy", "maritime": "Maritime Dispute",
    "disaster": "Disaster", "health": "Health Crisis", "unknown": "Issue",
}

_COUNTRY_NAMES_EN: dict[str, str] = {
    "US": "US", "UA": "Ukraine", "RU": "Russia", "PS": "Palestine",
    "IL": "Israel", "IR": "Iran", "CN": "China", "KP": "North Korea",
    "KR": "South Korea", "TW": "Taiwan", "SY": "Syria", "MM": "Myanmar",
    "SD": "Sudan", "ET": "Ethiopia", "SO": "Somalia", "VE": "Venezuela",
    "HT": "Haiti", "LB": "Lebanon", "IQ": "Iraq", "AF": "Afghanistan",
    "PK": "Pakistan", "IN": "India", "MX": "Mexico", "GB": "UK",
    "FR": "France", "DE": "Germany", "JP": "Japan", "BR": "Brazil",
    "TR": "Turkey", "SA": "Saudi Arabia", "YE": "Yemen", "LY": "Libya",
    "NG": "Nigeria", "CU": "Cuba", "AE": "UAE", "QA": "Qatar",
    "BH": "Bahrain", "KW": "Kuwait", "EG": "Egypt",
}


# ── 번역투 → 간결체 후처리 ──────────────────────────────────────────────────
# Google Translate는 뉴스 제목을 번역 시 "~합니다/됩니다/있습니다" 형태로 끝냄.
# AI 시스템 프롬프트 style guide(명사형/간결체)를 모방하기 위해 어미를 제거·변환.
_TRANS_END_RE = re.compile(
    r'\s*(?:'
    # 진행형: 내용 동사를 보존하기 위해 보조동사 "하/되" 리터럴 매칭
    # 예) "강화하고 있습니다" → "강화" 보존 (강화하 전체가 제거되지 않도록)
    # lookbehind: 앞 음절이 한국어일 때만 하/되 suffix 제거 → 강화하, 노출되 등 내용어 보존
    r'(?<=[가-힣])\s*(?:하|되)고\s*있(?:습니다|습니까)'
    r'|세우고\s*있(?:습니다|습니까)'
    r'|[가-힣]고\s*있(?:습니다|습니까)'  # 단일 음절 보조형 (받고, 겪고, 나고 등)
    r'|될\s*것입니다|할\s*것입니다|할\s*수\s*있습니다|수\s*있습니다'
    r'|을\s*예고(?:합니다|됩니다|했습니다)'
    r'|을\s*발표(?:합니다|됩니다|했습니다)'
    r'|을\s*시사(?:합니다|됩니다|했습니다)'
    r'|을\s*촉구(?:합니다|됩니다|했습니다)'
    r'|이라고\s*(?:합니다|됩니다|했습니다|밝혔습니다)'
    r'|라고\s*(?:합니다|됩니다|했습니다|밝혔습니다)'
    # 인용 다고: "다'고 밝혔습니다" 등 인용부호 포함 변형
    r"|다['\u2019\u02bc]?\s*고\s*(?:합니다|됩니다|했습니다|밝혔습니다)"
    r'|밝혔습니다|합니다|됩니다|입니다|있습니다|겠습니다|봅니다|습니다'
    # 주의: "했습니다" 는 의도적으로 제외 — "습니다"가 처리하고 step2에서 "했다"로 변환됨
    # ("구했습니다" → "구했다", "경신했습니다" → "경신했다")
    r'|습니까|합니까|겠습니까'  # 의문형 (있습니까, 합니까 등)
    # 주의: "ㅂ니다" (불러일으킵니다, 보여줍니다 등)는 _B_NIDA_RE 전처리로 별도 처리
    r')[.!?！？。…]?\s*$',  # ASCII .!? + fullwidth ！？ + 。…
    re.UNICODE,
)

# 과거형 어미 syllable set (ㅆ받침): 했/됐/았/었/렸/났/겼/봤/왔 등
# Unicode: ㅆ종성은 (cp - 0xAC00) % 28 == 20
_PAST_TENSE_SYLS = frozenset(
    chr(c) for c in range(0xAC00, 0xD7A4)
    if (c - 0xAC00) % 28 == 20
)

# 번역 결과에서 이모지·마크다운 제거 (영문 제목에 이모지가 있으면 번역 결과에도 남음)
_TRANS_CLEANUP_RE = re.compile(
    r'[\U0001F1E0-\U0001F1FF\U0001F000-\U0001FFFF'
    r'\u2600-\u27BF\uFE00-\uFE0F\u200D\u20E3'
    r'\U000E0020-\U000E007F]+',
    re.UNICODE,
)

# ── 폴백 품질 향상용 추가 패턴 ────────────────────────────────────────────────

# ㅂ니다 형태 선처리 (불러일으킵니다, 보여줍니다 등)
# _TRANS_END_RE 에 포함하지 않는 이유: 습니다 경로에서 lexical ㅂ받침(꼽습니다→꼽)과 구분하기 위함
# 이 패턴은 "ㅂ받침 syllable + 니다" 구조만 매칭 → 어미 ㅂ임이 명확
_B_NIDA_RE = re.compile(r'니다[.!?！？。…]?\s*$')

# 출처 suffix 제거 ("- AP 뉴스", "- 로이터 통신", "- AFP", "| 저자명" 등)
# 번역투 어미 뒤에 붙어 _TRANS_END_RE의 $ 앵커를 무력화하는 패턴
# | 문자도 separator로 허용 (byline attribution 패턴)
_SOURCE_SUFFIX_RE = re.compile(
    r'\s*[-–—|]\s*'
    r'(?:'
    # 알려진 뉴스 에이전시 (짧은 약칭 우선)
    r'AP(?:\s*(?:뉴스|News))?|AFP|Reuters|로이터(?:\s*통신)?'
    r'|Bloomberg|BBC|CNN|연합뉴스|AP통신|UPI|Xinhua|신화통신|NHK|DW'
    # 긴 이름 뉴스 아웃렛 (명시적 목록, 슬래시 포함 이름 처리)
    r'|Radio\s+Free\s+Europe(?:\s*/\s*Radio\s+Liberty|\s*/\s*RL)?'
    r'|RFE(?:\s*/\s*RL)?'
    r'|(?:The\s+)?Jerusalem\s+Post'
    r'|(?:The\s+)?Guardian'
    r'|(?:The\s+)?New\s+York\s+Times|NYT'
    r'|(?:The\s+)?Wall\s+Street\s+Journal|WSJ'
    r'|Voice\s+of\s+America|VOA'
    r'|Middle\s+East\s+Eye|MEE'
    r'|Al\s+Jazeera|Aljazeera'
    r'|Times\s+of\s+Israel'
    r'|Haaretz|Ynet|i24\s*News'
    r'|Sky\s+News|ITV\s+News'
    r'|설명자|설명'         # "- 설명자" 등 타입 레이블
    # 한국어 번역된 주요 아웃렛명 (Google Translate가 출처명을 번역하는 경우)
    r'|라디오\s+프리\s+유럽(?:\s*/\s*라디오\s+리버(?:티)?)?'  # "라디오 리버" truncated 처리
    r'|보이스\s+오브\s+아메리카'
    r'|더\s+가디언|더\s+타임스|인디펜던트'
    # 짧은 한국어 출처/인용 태그 (2자 → 동적 패턴 최소 3자 요건 우회)
    r'|전문|대사|총리|장관|대변인|의원|당국|관리|의회|보고서|연구소|기관|책임자|대표'
    # 영문 기관명 + 한국어 직책 ("Hermitage 최고 책임자", "Kremlin 대변인" 등)
    r'|[A-Za-z][A-Za-z\s]{1,15}\s+(?:최고\s+)?(?:책임자|대표|소장|이사장|의장|회장|대변인|수석|관계자)'
    # 동적 패턴: 영문 전용 (한국어 지명·내용어의 오탐 방지)
    # 예: "Al Arabiya", "Korea Herald", "CENTCOM", "The Nation"
    r'|[A-Z][A-Za-z0-9\s/·&]{1,17}[A-Za-z0-9]'
    r')\s*$',
    re.IGNORECASE,
)

# ": 보고서", ": 야당", ": WHO" 등 콜론+레이블 suffix 제거
# 뉴스 영문 기사의 "source: label" 패턴이 번역될 때 생기는 형태
_LABEL_SUFFIX_RE = re.compile(
    r'\s*[：:]\s*'
    r'(?:'
    r'보고서|전문|설명자|야당|여당|관계자|전문가|관리|당국|연구소'
    r'|WHO|IAEA|IMF|UN|NATO|EU|AP|AFP|Reuters|로이터|연합뉴스'
    r'|코로나|COVID[-\s]?19?'
    r')\s*$',
    re.IGNORECASE,
)

# "X에 따르면/의하면" 앞머리 제거 (Google Translate가 "According to X" 직역)
# 예) "NTSB 데이터에 따르면 ..." → "..."  /  "당국에 따르면 ..." → "..."
# 괄호 포함 출처명도 허용: "알 하다스(Al Hadath)에 따르면" 등
_ACCORDING_TO_RE = re.compile(
    # \u200b (zero-width space) 허용 — 일부 출처명에 ZWS가 포함되는 경우 처리
    r'^[가-힣A-Za-z·\-\s()\u200b]{2,40}에\s+(?:따르면|의하면)\s+',
)

# "시청:", "요약:", "속보 |" 등 영문 직역 접두사 제거
# 例) "시청: 이스라엘..." → "이스라엘..."  "속보: 미국..." → "미국..."
# 제거 후 남은 내용이 5자 미만이면 적용 안 함
_VERBOSE_PREFIX_RE = re.compile(
    r'^(?:시청|영상|요약|분석|속보|긴급|갱신|업데이트|업데이트됨|독점'
    r'|Watch|Breaking|Exclusive|Update|Recap|Summary|Analysis|Video|Explainer'
    r'|전문|전문가 분석'
    # 영문 아웃렛명 prefix: "Financial Times: ..." "NYT:-"
    r'|Financial\s+Times|The\s+Economist|Wall\s+Street\s+Journal'
    r'|New\s+York\s+Times|Washington\s+Post|Bloomberg\s+News'
    # 일반 영문 뉴스 에이전시 패턴: "Tasnim News Agency: ..."
    r'|[A-Z][A-Za-z\s]{4,24}\s+(?:News\s+Agency|News|Times|Post|Herald|Tribune)'
    r')\s*[|：:\s][-\s]*',  # ":-" 구분자도 허용 (e.g. "NYT:- 기사")
    re.IGNORECASE,
)

# 국가·기관명 소유격(의) opener → 쉼표
# 예) "시리아의 아사드 시대 ..." → "시리아, 아사드 시대 ..."
_POSSESSIVE_OPENER_RE = re.compile(
    r'^(미국|영국|중국|러시아|우크라이나|이스라엘|이란|팔레스타인|가자|시리아'
    r'|레바논|이라크|예멘|수단|에티오피아|미얀마|북한|한국|대만|인도|파키스탄'
    r'|아프가니스탄|소말리아|리비아|나이지리아|이집트|터키|사우디|베네수엘라'
    r'|아이티|쿠바|일본|독일|프랑스|유엔|나토|EU|유럽연합|하마스|헤즈볼라)의\s+'
)

# "에 대한" 제거 → 명사 직접 연결 (목적어 수식 번역 단순화)
# 예) "관리들에 대한 재판" → "관리들 재판"  /  "가자에 대한 공습" → "가자 공습"
# leading \s+ 없음: "들에 대한" 처럼 조사 직결 형태도 커버
_E_DAEAN_RE = re.compile(r'에\s+대(?:한|해)\s+')


def _fix_translation_style(text: str) -> str:
    """Google Translate 번역투 어미 → AI 스타일 간결체 변환.

    변환 파이프라인:
     -1.  출처 suffix 제거 ("- AP 뉴스", "- 로이터" 등)
      0.  후행 마침표·줄임표 전처리 ("있습니다." → "있습니다")
      0.5 인용 종결부호 보존 ("다'고 밝혔습니다" → "다'")
      0.6 "X에 따르면/의하면" 앞머리 제거 → 핵심 사실만 남김
      1.  번역투 어미 제거 (합니다/됩니다/하고 있습니다/습니다 등)
      2.  과거형 stem + 다 (지연됐 → 지연됐다, 받았 → 받았다)
      3.  잔류 목적격 조사 제거 (압력을 → 압력)
      4.  주어(이/가) → 쉼표 (이스라엘이 → 이스라엘,)
      4.5 국가·기관명 소유격(의) opener → 쉼표 (시리아의 → 시리아,)
      5.  에서의/으로의 정제
      5.5 "에 대한" 제거 (관리들에 대한 재판 → 관리들 재판)
      6.  보고동사 제거 후 주격 조사 정리 (관리들이 → 관리들)
      7.  잔류 인용절 보고주체 정리 (X다고 국영기관 → X다)

    예시:
      "이스라엘이 가자에 대한 공습을 재개합니다"
        → "이스라엘, 가자 공습을 재개"
      "NTSB 데이터에 따르면 두 엔진이 꺼지고 충돌이 발생했다고 합니다. - AP 뉴스"
        → "두 엔진이 꺼지고 충돌이 발생했다"
      "시리아의 아사드 시대 관리들에 대한 첫 재판이 다마스쿠스에서 열렸습니다."
        → "시리아, 아사드 시대 관리들 첫 재판이 다마스쿠스에서 열렸다"
      "지연됐습니다" → "지연됐다"
      "회수됐다고 미군이 밝혔습니다" → "회수됐다"
      "공격했다'고 밝혔습니다" → "공격했다'"
    """
    # -2단계: 해시태그 국가 prefix 제거 "#러시아 - #프랑스: ..." → "..."
    # 소셜미디어 포스트의 국가 해시태그 체인이 그대로 제목에 포함된 경우
    prepped = text.strip()
    if prepped.startswith('#'):
        _htag = re.sub(
            r'^(?:#[A-Za-z가-힣]+\s*(?:\s+[-–—]+\s+|\s{2,}))+#[A-Za-z가-힣]+\s*[:：]\s*',
            '',
            prepped,
        )
        if _htag and len(_htag) >= 5:
            prepped = _htag

    # -1단계: 출처 suffix 제거 ("- AP 뉴스" 등이 $ 앵커 무력화하는 것 방지)
    # 루프로 최대 3회 반복: "- 설명자 - The Jerusalem Post" 같은 중첩 suffix 처리
    for _ in range(3):
        _new = _SOURCE_SUFFIX_RE.sub('', prepped).strip()
        _new = _LABEL_SUFFIX_RE.sub('', _new).strip()
        # 잘린(truncated) 영문 출처명 제거: "- Radio Free Europe/Rad..." 등
        # 조건: 대시 이후 한국어 없이 영문+공백+기호만 10자 이상이면 출처 잔여물로 간주
        _trunc = re.sub(r'\s*[-–—]\s*[A-Za-z][A-Za-z0-9\s/&.,\'"]{9,}\s*$', '', _new).strip()
        if len(_trunc) >= 5:
            _new = _trunc
        if _new == prepped or not _new:
            break
        prepped = _new
    # 극단적 truncation: "보도했습니다 - T" 처럼 단일 대문자 잔여물 제거
    _trunc1 = re.sub(r'\s*[-–—]\s*[A-Z]\s*$', '', prepped).strip()
    if _trunc1 and len(_trunc1) >= 5:
        prepped = _trunc1
    if not prepped:
        return text.strip()

    # -0.5단계: "다고 [출처]가 보도했다/전했다" suffix 제거
    # "~피해를 입었다고 SBU가 보도했다" → "~피해를 입었다"
    # "~공격받았다고 Wafa가 보도" → "~공격받았다"
    _report_sub = re.sub(
        r'다고\s+[가-힣A-Za-z·\s]{1,15}[가이]\s+(?:보도했다|전했다|발표했다|확인했다|보도)\s*$',
        '다',
        prepped,
    )
    if _report_sub != prepped and len(_report_sub) >= 5:
        prepped = _report_sub

    # 0단계: 후행 마침표·줄임표 전처리 ("있습니다." 패턴 대비)
    # 후행 대시(-) 단독도 제거: "...손실입니다 -" 같은 잘린 suffix 잔여물
    prepped = prepped.rstrip('.…')
    prepped = re.sub(r'\s*[-–—]\s*$', '', prepped).strip()
    # 선두 대시 제거: "— IRGC 사령관 마지드 무사비..." → "IRGC 사령관 마지드 무사비..."
    _lead_dash = re.sub(r'^[-–—]\s*', '', prepped).strip()
    if _lead_dash and len(_lead_dash) >= 5:
        prepped = _lead_dash

    # 0.04단계: | separator suffix 제거
    # "내용 | 이번 주 Rabbani와 함께하는 팔레스타인" → "내용"
    # 파이프 이후는 보통 팟캐스트/뉴스레터 메타 정보이므로 제거
    _pipe_rm = re.sub(r'\s*\|\s+.{5,}$', '', prepped).strip()
    if _pipe_rm and len(_pipe_rm) >= 8:
        prepped = _pipe_rm

    # 0.05단계: 후기 주석성 suffix 제거
    # "~사용한다.. 어떤 이야기인가?" → "~사용한다"
    # "~됐다... 이게 의미하는 것은?" 형태의 기자체 appendage
    # 줄임표(2개 이상)+공백 뒤에 오는 의문형 suffix
    prepped = re.sub(r'\s*[.…]{2,}\s+어떤\s+[가-힣]+인가[?？]?\s*$', '', prepped).strip()
    prepped = re.sub(r'\s*[.…]{2,}\s+이게?\s+[가-힣\s]+인가[?？]?\s*$', '', prepped).strip()
    # 의문문 후 짧은 한국어 주석 suffix 제거
    # "어디에 도달했습니까? 데이터 답변" → "어디에 도달했습니까?"
    # 의문부호 뒤 한국어 1~3 단어 (2~8자씩)
    _q_suffix = re.sub(r'([?？])\s+(?:[가-힣]{2,8}\s?){1,3}\s*$', r'\1', prepped).strip()
    if _q_suffix and len(_q_suffix) >= 8 and _q_suffix != prepped:
        prepped = _q_suffix

    # 0.1단계: 영문/라틴 괄호 병기 제거 ("한국어명(English Name)" → "한국어명")
    # "스카이드웰러(Skydweller) 드론이..." → "스카이드웰러 드론이..."
    # "수단 의사 네트워크(Sudan Doctors Network)는..." → "수단 의사 네트워크는..."
    # "펠리시앙 카부가(Félicien Kabuga)..." → "펠리시앙 카부가..."
    # 단: 괄호 첫 글자가 라틴 문자(ASCII+Extended)인 경우만 처리 (숫자·한국어 오탐 방지)
    _paren_stripped = re.sub(
        r'\s*\([A-Za-z\u00C0-\u024F][A-Za-z0-9\s\-\.\'/·\u00C0-\u024F]{1,39}\)',
        '',
        prepped,
    ).strip()
    if _paren_stripped and len(_paren_stripped) >= 5:
        prepped = _paren_stripped

    # 0.15단계: 복합 문장 분리 ("A합니다. B" → "B")
    # "이란은 홀로 서 있지 않습니다. 중국과 러시아가 자제력을 발휘" → "중국과 러시아가 자제력을 발휘"
    # '"우리가 승리했습니다." 이란은 전쟁 이후...' → "이란은 전쟁 이후..."
    if '니다' in prepped or '니까' in prepped:
        # 문장 경계: ./?/! + 선택적 닫는 따옴표 + 공백
        _parts = re.split(r'[.!?]+["\'\u2018\u2019\u201c\u201d]?\s+', prepped)
        if len(_parts) >= 2:
            for _cand in reversed(_parts[1:]):
                _cand = _cand.strip("'\"'\u2018\u2019\u201c\u201d：: ")
                if len(_cand) >= 8 and not re.search(r'니다|니까', _cand):
                    prepped = _cand
                    break

    # 0.16단계: "'QUOTE': 내용" → 내용 (선행 인용구가 번역투일 때, 또는 50자 초과일 때)
    # "'우리는 전쟁 중입니다': 샘 브라운백, 경고" → "샘 브라운백, 경고"
    # "'그들은 동물처럼 대했습니다': 가자지구 활동가 구금" → "가자지구 활동가 구금"
    # "'다음에는 무엇이 올 것인가?': 소말리아 해적 피해자 가족들이 두려움에" → "소말리아..."
    if '니다' in prepped or '니까' in prepped or len(prepped) > 50:
        _m_qc = re.match(
            r'^["\'\u2018\u201c]'               # 여는 따옴표
            r'.+?'                               # 인용 내용
            r'[.!?]?\s*["\'\u2019\u201d]'       # (선택) 문장부호 + 닫는 따옴표
            r'\s*[:：]\s*'                        # 콜론+공백
            r'(.{8,})$',                         # 이후 내용 (8자 이상)
            prepped,
        )
        if _m_qc:
            _cand = _m_qc.group(1).strip("'\"'\u2018\u2019\u201c\u201d：: ")
            if len(_cand) >= 8 and not re.search(r'니다|니까', _cand):
                prepped = _cand
        else:
            # 0.16b: 오프닝 따옴표 없는 케이스 — 한국어 글자 + [.!?]? + 닫는따옴표 + : 또는 —
            # "우리는 전쟁 중입니다': 샘 브라운백, ..." → "샘 브라운백, ..."
            # "없습니다' — EU는 우크라이나 난민의..." → "EU는 우크라이나 난민의..."
            # "때입니다.': 콩고민주공화국의 에볼라..." → "콩고민주공화국의 에볼라..."
            _m_qc2 = re.match(
                r'^.+[가-힣][.!?]?[\'"\u2019\u201d]\s*(?:[:：]|[-–—])\s*(.{8,})$',
                prepped,
            )
            if _m_qc2:
                _cand = _m_qc2.group(1).strip("'\"'\u2018\u2019\u201c\u201d：: ")
                if len(_cand) >= 8 and not re.search(r'니다|니까', _cand):
                    prepped = _cand

    # 0.17단계: "합니다/됩니다/입니다 + : + 내용" 패턴 처리
    # (a) 짧은 출처 suffix 제거 → 이후 단계가 번역투 정리
    #     "충돌합니다: 연구" → "충돌합니다"
    #     "초래합니다: 이스라엘 언론" → "초래합니다"
    # (b) 긴 내용 추출 (13자 이상 → 진짜 내용)
    #     "경고합니다: 석유 재고는 단 몇 주 동안만 충분" → "석유 재고는 단 몇 주 동안만 충분"
    #     "방어선입니다: 지역 경찰과 감시 탐지 격차" → "지역 경찰과 감시 탐지 격차"
    if '니다' in prepped or '니까' in prepped:
        # (b) 우선: 긴 내용 추출
        _m_vc_long = re.match(
            r'^.+?(?:합니다|됩니다|입니다|있습니까|습니까|습니다)[.!?]?\s*[:：]\s*(.{13,})$',
            prepped,
        )
        if _m_vc_long:
            _cand = _m_vc_long.group(1).strip("'\"'\u2018\u2019\u201c\u201d：: ")
            if len(_cand) >= 8 and not re.search(r'니다|니까', _cand):
                prepped = _cand
        else:
            # (a) 짧은 출처 제거 — 있습니다는 "고 있습니다" 문제로 제외, 나머지 습니다는 허용
            # (?<!있)습니다: "일으켰습니다" OK, "싸우고 있습니다" 제외
            _stripped_src = re.sub(
                r'((?:합니다|됩니다|입니다|(?<!있)습니다)[.!?]?)\s*[:：]\s*.{1,12}\s*$',
                r'\1',
                prepped,
            )
            if _stripped_src != prepped and len(_stripped_src) >= 8:
                prepped = _stripped_src
            else:
                # (c) "고 있습니다: 짧은출처" → "고 있다" (progressive form + source)
                # "싸우고 있습니다: 키예프" → "싸우고 있다"
                _go_issda = re.sub(
                    r'(고\s*있)습니다[.!?]?\s*[:：]\s*.{1,12}\s*$',
                    r'\1다',
                    prepped,
                )
                if _go_issda != prepped and len(_go_issda) >= 8:
                    prepped = _go_issda

    # 0.45단계: 전체가 인용구인 번역투 처리
    # "'평화위원회는 다른 수단으로 대량 학살을 추구하고 있습니다'" → "'추구하고 있다'"
    # 단: 여닫는 따옴표로 완전히 감싸진 경우에만 적용 (오탐 방지)
    _q_chars_open = ("'", '"', '\u2018', '\u201c')
    _q_chars_close = ("'", '"', '\u2019', '\u201d')
    if (prepped and prepped[0] in _q_chars_open and prepped[-1] in _q_chars_close
            and ('니다' in prepped or '니까' in prepped)):
        _inner = prepped[1:-1]
        # 인용구 내부 번역투 제거 (재귀 대신 1회 적용)
        # 1) "~하고 있습니다" → "~하고 있다" (진행형 보존)
        _inner_fixed = re.sub(r'(하고\s+있)습니다$', r'\1다', _inner)
        # 2) 나머지 습니다/합니다/됩니다 → 어미 제거
        _inner_fixed = re.sub(
            r'(?:합니다|됩니다|입니다|(?<!있)습니다|봅니다)$', '', _inner_fixed,
        ).strip()
        if _inner_fixed and _inner_fixed != _inner and len(_inner_fixed) >= 5:
            prepped = prepped[0] + _inner_fixed + prepped[-1]
    else:
        # 0.46단계: "설명: '...번역투'" 형태 — 콜론 뒤 인용구 내부 번역투 처리
        # "압력을 받고 있는 스타머: '많은 노동당 의원들은...볼 수 없습니다'" → "...없다'"
        if '니다' in prepped or '니까' in prepped:
            _m_dq = re.match(
                r'^(.{5,}[:：]\s*[\'"\u2018\u201c])'       # "설명: '
                r'(.{8,}(?:니다|니까)[.!?]?)'               # 내부 번역투
                r'([\'"\u2019\u201d])$',                    # 닫는 따옴표
                prepped,
            )
            if _m_dq:
                _pfx, _qi, _qc = _m_dq.groups()
                _qif = re.sub(r'(하고\s+있)습니다$', r'\1다', _qi)
                _qif = re.sub(r'없습니다$', '없다', _qif)  # "볼 수 없습니다" → "볼 수 없다"
                _qif = re.sub(r'(?:합니다|됩니다|입니다|(?<!있)습니다|봅니다)$', '', _qif).strip()
                if _qif and not re.search(r'니다|니까', _qif) and len(_qif) >= 5:
                    prepped = _pfx + _qif + _qc

    # 0.5단계: 인용 종결부호 보존
    # "공격했다'고 밝혔습니다" → "공격했다'"  (닫는 따옴표 보존)
    # _TRANS_END_RE의 다[']고... 패턴이 따옴표를 소비해 오픈 따옴표만 남는 버그 방지
    prepped = re.sub(
        r"다(['\u2018\u2019\u201c\u201d\u02bc])\s*고\s+"
        r"(?:밝혔습니다|합니다|됩니다|했습니다|말했습니다|전했습니다)[.！？]?\s*$",
        r'다\1',
        prepped,
    )

    # 0.54단계: 팟캐스트 prefix 제거
    # "Mark Pfeifle과 함께 Azzawi가 진행하는 팟캐스트: 트럼프..." → "트럼프..."
    # "Ritter의 팟캐스트: 이란과 핵 아마겟돈" → "이란과 핵 아마겟돈"
    _pod = re.sub(r'^.{3,50}팟캐스트\s*[:：]\s*', '', prepped).strip()
    if _pod and len(_pod) >= 5 and _pod != prepped:
        prepped = _pod

    # 0.55단계: "시청:", "요약:", "속보:" 등 영문 직역 접두사 제거
    # 예) "시청: 이스라엘..." → "이스라엘..."  "속보: 미국..." → "미국..."
    _stripped = _VERBOSE_PREFIX_RE.sub('', prepped).strip()
    if len(_stripped) >= 5:  # 제거 후 너무 짧아지면 원본 유지
        prepped = _stripped

    # 0.6단계: "X에 따르면/의하면" 앞머리 제거
    # 예) "NTSB 데이터에 따르면 ..." → "..."  /  "당국에 따르면 ..." → "..."
    prepped = _ACCORDING_TO_RE.sub('', prepped).strip()
    if not prepped:
        return text.strip()

    # 1단계: 번역투 어미 제거
    fixed = _TRANS_END_RE.sub("", prepped).strip()
    if not fixed:
        return text.strip()

    # 1.5단계: ㅂ니다 형태 후처리 (_TRANS_END_RE가 못 잡은 커스텀 ㅂ니다 동사)
    # "불러일으킵니다", "보여줍니다" 등 → 어간("불러일으키", "보여주")으로 변환
    # 원리: step1 후에도 "니다"로 끝나면 → _TRANS_END_RE가 처리 못한 ㅂ니다 형태
    #       앞 음절 ㅂ받침 제거로 어간 복원 (기 + ㅂ → 기, 주 + ㅂ → 주)
    # "꼽습니다"는 step1에서 "습니다" 제거로 "꼽" 남음 → 여기 도달 안 함 (안전)
    _m_b = _B_NIDA_RE.search(fixed)
    if _m_b:
        _before = fixed[:_m_b.start()]
        if _before:
            _cp = ord(_before[-1])
            if 0xAC00 <= _cp <= 0xD7A3 and (_cp - 0xAC00) % 28 == 17:  # ㅂ종성
                fixed = _before[:-1] + chr(_cp - 17)

    # 2단계: 과거형 bare stem → 신문체 (다) 추가
    # 例) "지연됐" → "지연됐다", "받았" → "받았다", "열렸" → "열렸다"
    last = fixed.rstrip()
    if last and last[-1] in _PAST_TENSE_SYLS:
        fixed = last + '다'

    # 3단계: 잔류 목적격 조사 제거 (진행형 제거 후 남은 목적어)
    # 例) "동의하라는 압력을 받고 있습니다" → "압력을" → "압력"
    fixed = re.sub(r'\s*(?:을|를)\s*$', '', fixed)

    # 4단계: 주어(이/가) → 쉼표 변환
    fixed = re.sub(r"^([가-힣a-zA-Z·\-]{2,12})(이|가)\s+", r"\1, ", fixed)

    # 4.5단계: 국가·기관명 소유격(의) opener → 쉼표
    # 예) "시리아의 아사드 시대 ..." → "시리아, 아사드 시대 ..."
    fixed = _POSSESSIVE_OPENER_RE.sub(r'\1, ', fixed)

    # 5단계: 에서의 → 에서, 으로의 → 로
    fixed = re.sub(r"에서의\s*", "에서 ", fixed)
    fixed = re.sub(r"으로의\s*", "로 ", fixed)

    # 5.5단계: "에 대한" 제거 → 명사 직접 연결
    # 예) "관리들에 대한 재판" → "관리들 재판"
    fixed = _E_DAEAN_RE.sub(' ', fixed)

    # 6단계: 보고동사 제거 후 남은 주격 조사 정리
    # 例) "관리들이 밝혔습니다" → "밝혔습니다" 제거 → "관리들이" → "관리들"
    # 주의: 가는 복합어 끝(증가, 국가)과 구분 불가하므로 이(이)만 제거
    fixed = re.sub(r"(?<=[가-힣])\s*이\s*$", "", fixed)

    # 7단계: 잔류 인용절 보고주체 정리
    # 例) "회수됐다고 미군" → "회수됐다"
    # 例) "증가하고 있다고 경고" → "증가하고 있다"
    # 보고동사 제거(1단계) 후 남은 "X다/라고 [보고주체명사]" 패턴 제거
    fixed = re.sub(
        r'([다라])고(?:\s+[가-힣·\-]{1,8}){1,4}\s*$',
        r'\1',
        fixed,
    )

    # 8단계: 이모지·마크다운 제거 (AI 타이틀 경로에서도 일관 적용)
    fixed = _TRANS_CLEANUP_RE.sub('', fixed).replace('**', '').strip()

    return fixed.strip()


def _make_fallback_titles(
    topic: str,
    country_code: str | None,
) -> tuple[str, str]:
    """쓰레기 제목용 국가+토픽 폴백 (en, ko) 반환.

    AI 스타일을 모방해 단순 명사 대신 동사 포함 간결체 사용.
    예: "이란 무력충돌" → "이란, 무장충돌 격화"
    """
    topic_action_ko = _TOPIC_ACTION_KO.get(topic, _TOPIC_LABELS_KO.get(topic, "이슈"))
    topic_en = _TOPIC_LABELS_EN.get(topic, "Issue")
    country_ko = _COUNTRY_NAMES_KO.get(country_code or "", "")
    country_en = _COUNTRY_NAMES_EN.get(country_code or "", country_code or "")

    if country_ko:
        return f"{country_en} {topic_en}", f"{country_ko}, {topic_action_ko}"
    return topic_en, topic_action_ko


def _make_cluster_title_ko(
    title: str,
    topic: str,
    country_code: str | None,
) -> str | None:
    """클러스터 홈 카드용 한국어 제목 생성.

    1. 쓰레기 제목 → 국가+토픽 액션 폴백 (예: "이란, 무장충돌 격화")
    2. 일반 제목 → Google Translate + 번역투 후처리 (간결체 변환)
    3. 번역 실패 → 폴백
    """
    if _is_junk_title(title):
        _, title_ko = _make_fallback_titles(topic, country_code)
        return title_ko

    from worker.processor.normalizer import _translate_to_korean
    title_ko = _translate_to_korean(title)
    if not title_ko:
        logger.debug("한국어 번역 실패, 폴백 사용: %s", title[:50])
        _, title_ko = _make_fallback_titles(topic, country_code)
        return title_ko

    short = _fix_translation_style(title_ko.strip())
    if not short:
        _, short = _make_fallback_titles(topic, country_code)
        return short

    # 이모지·마크다운 제거 (영문 제목에 이모지가 포함된 경우 번역 결과에도 남음)
    short = _TRANS_CLEANUP_RE.sub('', short).replace('**', '').strip()
    if not short:
        _, short = _make_fallback_titles(topic, country_code)
        return short

    # 70자 초과 시 마지막 어절 경계에서 자르기
    if len(short) > 70:
        cut = short[:69].rsplit(' ', 1)[0]
        short = (cut if len(cut) >= 20 else short[:68]) + '…'
    return short


# ── 장소 충돌 거부권 (2026-10-02) ─────────────────────────────────────────────
# 제목 단어 유사도만 보면 "killed", "Palestinians", "drone" 같은 흔한 단어를 공유하는 다른 사건이 붙는다
# (실측: 시리아 쿠네이트라 공습 → 가자 택시 공습, 페오도시야 정유시설 → 오데사, 비시호로드 → 수미).
# 3일치 2,661건 재현 실험에서 임계값을 올리면 같은 사건도 대거 쪼개졌고(25건 중 15건 오분리),
# 장소가 서로 다를 때만 막으면 26건만 바뀌고 그중 약 20건이 맞게 갈라졌다(클러스터 수 1,914→1,926).
# 장소는 normalizer.COUNTRY_MAP 의 도시·지역(좌표가 나라 중심과 다른 항목). 철자가 달라도(Kiev/Kyiv)
# 좌표가 같으면 같은 곳으로 본다.
PLACE_VETO_MAX_SIM = 0.35   # 제목이 이만큼 겹치면 장소가 달라도 같은 사건으로 둔다
PLACE_NEAR_DEG = 0.6        # 위경도 0.6도(약 60km) 안이면 같은 곳


# COUNTRY_MAP 에 없는 분쟁 지역 도시·지역 (클러스터링 판정 전용 — 나라 추출에는 안 쓴다). 좌표는 대략값.
EXTRA_PLACES: dict[str, tuple[float, float]] = {
    # 가자·서안
    "gaza city": (31.50, 34.47), "khan younis": (31.35, 34.31), "khan yunis": (31.35, 34.31), "rafah": (31.29, 34.25),
    "jabalia": (31.53, 34.48), "deir al-balah": (31.42, 34.35), "nuseirat": (31.45, 34.39), "beit lahia": (31.55, 34.50),
    "jenin": (32.46, 35.30), "nablus": (32.22, 35.26), "hebron": (31.53, 35.10), "ramallah": (31.90, 35.20),
    "tulkarm": (32.31, 35.03), "jalud": (32.07, 35.36), "halhul": (31.58, 35.10), "bethlehem": (31.70, 35.20),
    "qalqilya": (32.19, 34.97), "masafer yatta": (31.40, 35.15), "al-aqsa": (31.78, 35.24),
    # 레바논·시리아
    "tyre": (33.27, 35.20), "sidon": (33.56, 35.37), "nabatieh": (33.38, 35.48), "baalbek": (34.01, 36.21),
    "dahiyeh": (33.85, 35.51), "quneitra": (33.13, 35.82), "daraa": (32.62, 36.10), "idlib": (35.93, 36.63),
    "latakia": (35.52, 35.78), "deir ez-zor": (35.34, 40.14), "raqqa": (35.95, 39.01), "suwayda": (32.71, 36.57),
    "hasakah": (36.50, 40.75), "qamishli": (37.05, 41.23),
    # 우크라이나·러시아
    "sumy": (50.91, 34.80), "kherson": (46.64, 32.62), "mykolaiv": (46.97, 31.99), "dnipro": (48.46, 35.05),
    "poltava": (49.59, 34.55), "chernihiv": (51.49, 31.29), "vinnytsia": (49.23, 28.47), "zhytomyr": (50.25, 28.66),
    "lviv": (49.84, 24.03), "rivne": (50.62, 26.25), "lutsk": (50.75, 25.33), "kremenchuk": (49.07, 33.42),
    "bila tserkva": (49.80, 30.12), "vyshhorod": (50.58, 30.49), "boryspil": (50.35, 30.95), "irpin": (50.52, 30.25),
    "brovary": (50.51, 30.79), "pavlohrad": (48.53, 35.87), "kryvyi rih": (47.91, 33.39), "nikopol": (47.57, 34.40),
    "kramatorsk": (48.72, 37.56), "sloviansk": (48.85, 37.60), "pokrovsk": (48.28, 37.18), "kostiantynivka": (48.53, 37.71),
    "kupiansk": (49.71, 37.62), "uman": (48.75, 30.22), "cherkasy": (49.44, 32.06), "kropyvnytskyi": (48.51, 32.26),
    "khmelnytskyi": (49.42, 26.99), "ternopil": (49.55, 25.59), "izmail": (45.35, 28.84), "feodosia": (45.03, 35.38),
    "sevastopol": (44.62, 33.52), "belgorod": (50.60, 36.59), "kursk": (51.73, 36.19), "bryansk": (53.24, 34.37),
    "novorossiysk": (44.72, 37.77), "tuapse": (44.10, 39.07), "konotop": (51.24, 33.20), "dymer": (50.79, 30.30),
    "hostomel": (50.57, 30.21), "skvyra": (49.73, 29.66), "vasylkiv": (50.18, 30.32), "ovruch": (51.32, 28.81),
    # 수단·예멘·아프리카
    "el fasher": (13.63, 25.35), "omdurman": (15.64, 32.48), "port sudan": (19.62, 37.22), "nyala": (12.05, 24.88),
    "el obeid": (13.18, 30.22), "sanaa": (15.37, 44.19), "aden": (12.79, 45.02), "hodeidah": (14.80, 42.95),
    "marib": (15.46, 45.32), "taiz": (13.58, 44.02), "saada": (16.94, 43.76), "mekelle": (13.50, 39.47),
    "goma": (-1.68, 29.22), "maiduguri": (11.85, 13.16), "mogadishu": (2.05, 45.32), "tripoli": (32.89, 13.19),
    # 남·동남아시아
    "peshawar": (34.01, 71.58), "quetta": (30.18, 66.98), "karachi": (24.86, 67.01), "khyber pakhtunkhwa": (34.5, 71.5),
    "balochistan": (28.5, 65.5), "kandahar": (31.61, 65.71), "paktika": (32.5, 68.8), "khost": (33.34, 69.92),
    "rakhine": (20.15, 92.90), "sagaing": (21.88, 95.98), "mandalay": (21.97, 96.08), "kashmir": (34.08, 74.80),
    "manipur": (24.66, 93.91),
}


@lru_cache(maxsize=1)
def _place_index():
    from collections import Counter, defaultdict
    from worker.processor.normalizer import COUNTRY_MAP

    by_cc = defaultdict(Counter)
    for _k, (cc, la, lo) in COUNTRY_MAP.items():
        by_cc[cc][(round(la, 1), round(lo, 1))] += 1
    centroid = {cc: c.most_common(1)[0][0] for cc, c in by_cc.items()}
    places = {k: (la, lo) for k, (cc, la, lo) in COUNTRY_MAP.items()
              if (round(la, 1), round(lo, 1)) != centroid[cc] and len(k) >= 4 and re.fullmatch(r"[a-z .'\-]+", k)}
    # 나라 이름·국민 형용사(palestinian, israeli …)는 장소가 아니다 — 나라 중심 좌표와 달라도 뺀다
    places = {k: v for k, v in places.items()
              if _stem_word(k) not in _COUNTRY_STEMS and not re.search(r"(ian|ean|ese|ish|ic|i)$", k)}
    # 기관·인물·건물 이름이 지명 사전에 섞여 있다 — 같은 사건이라도 '백악관 발표'와 '테헤란 공습'처럼 갈라지면 안 된다
    for k in ("al-shabaab", "congress", "senate", "federal reserve", "nato", "oval office", "pentagon", "state department",
              "wall street", "white house", "mar-a-lago", "yoon suk yeol", "yoon suk-yeol", "washington"):
        places.pop(k, None)
    places.update(EXTRA_PLACES)
    pattern = re.compile(r"\b(" + "|".join(sorted(map(re.escape, places), key=len, reverse=True)) + r")\b")
    return places, pattern


def _places(title: str | None) -> set[tuple[float, float]]:
    places, pattern = _place_index()
    return {places[m] for m in pattern.findall((title or "").lower())}


def places_conflict(event_title: str, cluster_titles: list[str]) -> bool:
    """사건 제목과 클러스터(제목+최근 기사) 양쪽에 장소가 있는데 가까운 곳이 하나도 없으면 True."""
    ev = _places(event_title)
    if not ev:
        return False
    cl: set = set()
    for t in cluster_titles:
        cl |= _places(t)
    if not cl:
        return False
    return not any(abs(a[0] - b[0]) <= PLACE_NEAR_DEG and abs(a[1] - b[1]) <= PLACE_NEAR_DEG for a in ev for b in cl)


def _cluster_key(event: "NormalizedEvent") -> str:
    """
    클러스터 키 생성 전략 (우선순위):
    1. country_code 있으면 → {country_code}:{topic}  (국가별 격리)
    2. geohash 4자리 있으면 → {geohash4}:{topic}  (좌표만 있는 경우)
    3. 없으면 → 0000:{topic}

    이전 버전은 geohash4를 우선해서 다른 나라 이벤트가
    같은 geohash 버킷에 혼입되는 문제가 있었음 (dqcj:diplomacy 등).
    국가 코드를 항상 우선하고, 같은 국가 내 다른 이슈는
    title_overlap 검사로 분리한다.
    """
    if event.country_code:
        return f"{event.country_code}:{event.topic}"
    geo4 = (event.geohash5 or "")[:4]
    if geo4:
        return f"{geo4}:{event.topic}"
    return f"0000:{event.topic}"


async def assign_cluster(
    event: NormalizedEvent,
    db: AsyncSession,
    *,
    skip_ai: bool = False,
) -> tuple[IssueCluster | None, bool]:
    """
    NormalizedEvent를 24시간 윈도우 내 같은 cluster_key의 IssueCluster에 할당.
    없으면 새 클러스터 생성.

    Filtered Jaccard + AI 경계 판정:
    - sim >= threshold  → 무조건 병합
    - AI_MATCH_LOW <= sim < threshold → GPT-4o-mini로 "같은 사건?" 판정
    - sim < AI_MATCH_LOW → 무조건 분리

    Args:
        skip_ai: True면 AI 판정 건너뜀 (재클러스터링 배치에서 비용 절약)

    Returns:
        (IssueCluster | None, just_verified: bool)

    severity < 20 또는 topic="unknown" + severity < 25이면 (None, False) 반환 (잡음 제거).
    """
    # 잡음 필터: 연예·스포츠 등 낮은 severity 이벤트 제외
    if event.severity < 20:
        return None, False
    if event.topic == "unknown" and event.severity <= 25:
        return None, False

    geohash5 = event.geohash5 or "00000"
    key = _cluster_key(event)
    window_cutoff = event.event_time - timedelta(minutes=WINDOW_MINUTES)

    # 윈도우 내 활성 클러스터 전체 조회 → 제목 유사도로 최적 매칭
    result = await db.execute(
        select(IssueCluster).where(
            IssueCluster.cluster_key == key,
            IssueCluster.window_end >= event.event_time,
        ).order_by(IssueCluster.last_event_at.desc()).limit(MAX_CANDIDATE_CLUSTERS)
    )
    candidates = list(result.scalars().all())
    now = datetime.now(timezone.utc)

    # 후보 클러스터마다 최근 기사 제목 8건 (장소 충돌 판정용) — 한 번에 조회
    recent_titles: dict = {}
    if candidates and _places(event.title):
        from sqlalchemy import text as _sa_text
        rows = (await db.execute(_sa_text(
            """
            SELECT cluster_id, title FROM (
              SELECT ce.cluster_id, ne.title,
                     row_number() OVER (PARTITION BY ce.cluster_id ORDER BY ne.event_time DESC) AS rn
              FROM cluster_events ce JOIN normalized_events ne ON ne.id = ce.event_id
              WHERE ce.cluster_id = ANY(:ids)
            ) t WHERE rn <= 8
            """), {"ids": [c.id for c in candidates]})).all()
        for cid, t in rows:
            recent_titles.setdefault(cid, []).append(t)

    # ── 후보 클러스터 중 최적 매칭 선택 ──────────────────────────────────────
    cluster: IssueCluster | None = None
    best_sim = -1.0
    # AI 경계 판정 후보: (sim, candidate) — 임계값 미만이지만 AI_MATCH_LOW 이상
    ai_candidates: list[tuple[float, IssueCluster]] = []

    for cand in candidates:
        no_country = not event.country_code
        no_geo = not event.geohash5

        # (0a) 클러스터 절대 수명 상한: window_start 기준 72시간 초과 시 매칭 제외
        if cand.window_start and (event.event_time - cand.window_start).total_seconds() > MAX_CLUSTER_AGE_HOURS * 3600:
            continue

        # (0b) 대형 클러스터 상한: 이벤트 50개 초과 시 매칭 제외
        if cand.event_count >= MAX_EVENTS_PER_CLUSTER:
            continue

        # (1) 지오/국가 미분류 버킷이 MAX_EVENTS 초과 → 이 후보 건너뛰기
        if no_country and no_geo and cand.event_count >= MAX_EVENTS_UNKNOWN_GEO:
            continue

        # (2) Filtered Jaccard 유사도 계산
        sim = _title_similarity(
            event.title, cand.title,
            ko_a=getattr(event, "title_ko", None),
            ko_b=cand.title_ko,
        )

        # (2b) Sub-topic soft signal 보정
        ev_sub = getattr(event, "sub_topic", "general") or "general"
        cand_sub = getattr(cand, "sub_topic", "general") or "general"
        if ev_sub != "general" and cand_sub != "general":
            if ev_sub == cand_sub:
                sim += SUBTOPIC_BONUS
            else:
                sim -= SUBTOPIC_PENALTY

        # 고심각도(양쪽 모두 >=50)는 낮은 임계값, 일반은 높은 임계값
        threshold = MIN_TITLE_OVERLAP_HIGH_SEV \
            if event.severity >= 50 and cand.severity >= 50 \
            else MIN_TITLE_OVERLAP

        # (2c) 장소 충돌 거부권 — 장소가 다르면 다른 사건 (AI 경계 판정도 건너뜀)
        if sim < PLACE_VETO_MAX_SIM and places_conflict(event.title, [cand.title] + recent_titles.get(cand.id, [])):
            logger.debug("장소 충돌로 병합 제외: event=%s / cluster=%s", event.title[:40], cand.title[:40])
            continue

        if sim >= threshold and sim > best_sim:
            best_sim = sim
            cluster = cand
        elif not skip_ai and AI_MATCH_LOW <= sim < threshold:
            # 경계 영역: AI 판정 후보로 등록
            ai_candidates.append((sim, cand))

    # ── AI 경계 판정: 임계값 미만이지만 AI가 "같은 사건"이라 판단하면 병합 ──
    if cluster is None and ai_candidates:
        # 유사도 높은 순으로 AI 판정 (최대 2개만 — 비용 절약)
        ai_candidates.sort(key=lambda x: x[0], reverse=True)
        for sim, cand in ai_candidates[:2]:
            ai_result = _ai_same_event(
                event.title, cand.title,
                event.topic, event.country_code,
                body_hint_a=(event.body or "")[:100] or None,
                body_hint_b=None,  # 클러스터에는 body 없음
            )
            if ai_result is True:
                cluster = cand
                best_sim = sim
                logger.info(
                    "AI 매칭 승인: event=%s → cluster=%s (sim=%.3f)",
                    event.title[:40], cand.title[:40], sim,
                )
                break

    if cluster:
        logger.debug(
            "클러스터 매칭: event=%s → cluster=%s (sim=%.3f, candidates=%d)",
            event.title[:40], cluster.title[:40], best_sim, len(candidates),
        )

    if cluster:
        n = cluster.event_count
        prev_last_event_at = cluster.last_event_at
        cluster.event_count = n + 1
        cluster.last_event_at = max(event.event_time, prev_last_event_at) if prev_last_event_at else event.event_time
        cluster.window_end = event.event_time + timedelta(minutes=WINDOW_MINUTES)
        # confidence: 이동 평균
        cluster.confidence = round(
            (cluster.confidence * n + event.confidence) / (n + 1), 3
        )
        # severity: 감쇠된 과거 최고값과 새 이벤트 중 큰 값
        cluster.severity = max(
            event.severity,
            decayed_severity(cluster.severity, prev_last_event_at, event.event_time),
        )
        # 피해 단계는 감쇠하지 않는다: 사망이 확인된 사건은 시간이 지나도 사망 확인 사건이다
        cluster.harm_level = max_harm(cluster.harm_level, getattr(event, "harm_level", None))
        # independent_sources: trending_engine에서 실제 독립출처 수로 갱신
        # (여기서는 source_channel 중복 확인 불가 → 5분 주기 배치에서 정확히 계산)
        # source_tiers: 새 tier 추가
        if event.source_tier:
            existing = list(cluster.source_tiers or [])
            existing.append(event.source_tier)
            cluster.source_tiers = existing
        # 제목 승격: 현재 제목이 쓰레기이고 새 이벤트 제목이 더 나으면 교체
        if _is_junk_title(cluster.title) and not _is_junk_title(event.title):
            ai = generate_ai_title(
                [{"title": event.title, "body": event.body or ""}, {"title": cluster.title}],
                event.topic, event.country_code or cluster.country_code,
            )
            if ai:
                cluster.title, _ko = ai
                cluster.title_ko = _fix_translation_style(_ko) if _ko else _ko
            else:
                cluster.title = event.title
                cluster.title_ko = _make_cluster_title_ko(
                    event.title, event.topic, event.country_code or cluster.country_code,
                )
            logger.info("클러스터 제목 승격: %s → %s", cluster.cluster_key, cluster.title[:50])
        # 제목은 괜찮은데 title_ko가 없으면 재생성 시도
        elif cluster.title_ko is None and not _is_junk_title(cluster.title):
            ai = generate_ai_title(
                [{"title": cluster.title, "body": event.body or ""}],
                cluster.topic, cluster.country_code,
            )
            if ai:
                cluster.title, _ko = ai
                cluster.title_ko = _fix_translation_style(_ko) if _ko else _ko
            else:
                cluster.title_ko = _make_cluster_title_ko(
                    cluster.title, cluster.topic, cluster.country_code,
                )
        # junk 이벤트 제목 교체: 이벤트 제목이 junk이고 클러스터 제목이 정상이면 교체
        if _is_junk_title(event.title) and not _is_junk_title(cluster.title):
            event.title = cluster.title
            logger.debug("junk 이벤트 제목 교체: %s → %s", event.id, cluster.title[:40])
        # sub_topic: 클러스터가 general이고 이벤트가 구체적이면 갱신
        ev_sub = getattr(event, "sub_topic", "general") or "general"
        if (getattr(cluster, "sub_topic", "general") or "general") == "general" and ev_sub != "general":
            cluster.sub_topic = ev_sub
        # image_url: 아직 없으면 이벤트 것으로 채우기
        if not cluster.image_url and event.image_url:
            cluster.image_url = event.image_url
        # geo: 아직 없으면 이벤트 것으로 채우기
        if cluster.lat is None and event.lat is not None:
            cluster.lat = event.lat
            cluster.lon = event.lon
            cluster.country_code = event.country_code
            cluster.geohash5 = event.geohash5
        # KScore 즉시 계산 (calculate_trending 의존 제거)
        age_hours = (now - cluster.last_event_at).total_seconds() / 3600 if cluster.last_event_at else 0.0
        cluster.kscore, _ = _calc_kscore(
            event_count=cluster.event_count,
            is_spike=False,
            confidence=cluster.confidence,
            severity=cluster.severity,
            independent_sources=cluster.independent_sources or 1,
            source_tiers=cluster.source_tiers or [],
            age_hours=age_hours,
        )
        cluster.updated_at = now
    else:
        ai = generate_ai_title(
            [{"title": event.title, "body": event.body or ""}], event.topic, event.country_code,
        )
        if ai:
            ai_title_en, _ko = ai
            title_ko = _fix_translation_style(_ko) if _ko else _ko
        else:
            ai_title_en = None
            title_ko = _make_cluster_title_ko(event.title, event.topic, event.country_code)
            # 쓰레기 제목일 때 영문도 폴백
            if _is_junk_title(event.title):
                ai_title_en, _ = _make_fallback_titles(event.topic, event.country_code)
        # KScore 즉시 계산
        initial_kscore, _ = _calc_kscore(
            event_count=1,
            is_spike=False,
            confidence=event.confidence,
            severity=event.severity,
            independent_sources=1,
            source_tiers=[event.source_tier] if event.source_tier else [],
        )
        cluster = IssueCluster(
            cluster_key=key,
            geohash5=geohash5,
            topic=event.topic,
            sub_topic=getattr(event, "sub_topic", "general") or "general",
            entity_anchor=event.entity_anchor,
            country_code=event.country_code,
            lat=event.lat,
            lon=event.lon,
            title=ai_title_en or event.title,
            title_ko=title_ko,
            event_count=1,
            severity=event.severity,
            harm_level=getattr(event, "harm_level", None),
            confidence=event.confidence,
            kscore=initial_kscore,
            is_spike=False,
            source_tiers=[event.source_tier] if event.source_tier else [],
            independent_sources=1,
            first_event_at=event.event_time,
            last_event_at=event.event_time,
            window_start=window_cutoff,
            window_end=event.event_time + timedelta(minutes=WINDOW_MINUTES),
            image_url=event.image_url,
            is_verified=False,
        )
        db.add(cluster)
        await db.flush()

    db.add(ClusterEvent(cluster_id=cluster.id, event_id=event.id))

    # is_verified 양방향 자동 판별: confidence 하락 시 해제
    # confidence >= 0.70 AND "A" 티어 소스 포함
    # AND 독립 매체 3곳 이상 (화면·PRD·#20 의 "확인됨 = 독립 매체 3곳" 약속과 같은 숫자, 12/13)
    tiers = cluster.source_tiers or []
    should_verify = verification_ok(cluster.confidence, tiers, cluster.independent_sources)

    just_verified = False
    if should_verify and not cluster.is_verified:
        cluster.is_verified = True
        just_verified = True
        logger.info(
            "클러스터 자동 검증됨: %s (confidence=%.2f, tiers=%s, sources=%d)",
            cluster.id, cluster.confidence, tiers,
            cluster.independent_sources or 1,
        )
    elif not should_verify and cluster.is_verified:
        cluster.is_verified = False
        logger.info(
            "클러스터 검증 해제됨: %s (confidence=%.2f, tiers=%s, sources=%d)",
            cluster.id, cluster.confidence, tiers,
            cluster.independent_sources or 1,
        )
        # "몰래 바꾸지 않는다"(방법 화면 약속): 자동 해제도 정정 기록에 남긴다
        db.add(verification_change_log(cluster, False))

    return cluster, just_verified


# ── Post-hoc 클러스터 병합 (소규모 → 대규모) ──────────────────────────────────

def can_merge_clusters(winner: IssueCluster, loser: IssueCluster, *, max_events: int) -> bool:
    """두 클러스터를 합친 결과가 크기·기간 상한 안에 들어오는지.

    예전 트렌딩 배치 병합은 winner 크기만 봤다. 그래서 오늘 생긴 작은 클러스터가 어제의
    거대 클러스터(loser)를 통째로 흡수하고, 다음 날 또 새 클러스터가 그걸 흡수하는 식으로
    3월 이벤트까지 끌고 다니는 1,000건짜리 이슈가 생겼다(9/29 기준 기간 14일 초과 활성 65개).
    """
    if (winner.event_count or 0) + (loser.event_count or 0) > max_events:
        return False
    firsts = [t for t in (winner.first_event_at, loser.first_event_at) if t]
    lasts = [t for t in (winner.last_event_at, loser.last_event_at) if t]
    if firsts and lasts and (max(lasts) - min(firsts)).total_seconds() > MAX_CLUSTER_AGE_HOURS * 3600:
        return False
    return True


async def merge_fragmented_clusters(
    db: AsyncSession,
    *,
    dry_run: bool = False,
    max_merges: int = 200,
) -> list[tuple[str, str]]:
    """
    소규모 클러스터(event_count <= 2)를 같은 country:topic의
    더 큰 클러스터에 병합하여 파편화 해소.

    주기적으로 호출 (예: trending_engine의 5분 배치).

    Returns: [(absorbed_cluster_id, target_cluster_id), ...]
    """
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=7)

    # 1) 소규모 활성 클러스터 조회 (event_count <= 2, 7일 이내)
    small_q = (
        select(IssueCluster)
        .where(
            IssueCluster.is_active == True,  # noqa: E712
            IssueCluster.event_count <= 2,
            IssueCluster.first_event_at >= cutoff,
            IssueCluster.country_code.isnot(None),
        )
        .order_by(IssueCluster.event_count.asc(), IssueCluster.first_event_at.desc())
        .limit(500)
    )
    small_result = await db.execute(small_q)
    small_clusters = list(small_result.scalars().all())

    if not small_clusters:
        return []

    merged: list[tuple[str, str]] = []

    for small in small_clusters:
        if len(merged) >= max_merges:
            break

        # 2) 같은 country_code + topic의 더 큰 활성 클러스터 찾기
        target_q = (
            select(IssueCluster)
            .where(
                IssueCluster.is_active == True,  # noqa: E712
                IssueCluster.country_code == small.country_code,
                IssueCluster.topic == small.topic,
                IssueCluster.event_count > 2,
                IssueCluster.id != small.id,
                # 5일 이내 시간 근접성
                IssueCluster.first_event_at >= small.first_event_at - timedelta(days=5),
                IssueCluster.last_event_at <= small.last_event_at + timedelta(days=5),
            )
            .order_by(IssueCluster.event_count.desc())
            .limit(5)
        )
        target_result = await db.execute(target_q)
        targets = list(target_result.scalars().all())

        best_target = None
        best_sim = -1.0

        for target in targets:
            # 합친 크기·기간이 상한을 넘으면 제외 — window_end 를 늘려서 오래된 클러스터를 되살리지 않는다
            if not can_merge_clusters(target, small, max_events=MAX_EVENTS_PER_CLUSTER):
                continue
            sim = _title_similarity(
                small.title, target.title,
                ko_a=small.title_ko, ko_b=target.title_ko,
            )
            # 병합용 임계값 (0.12) — AI 호출 제거 (DB 트랜잭션 내 외부 API 호출 금지)
            if sim >= 0.12 and sim > best_sim:
                best_sim = sim
                best_target = target

        if best_target is None:
            continue

        if dry_run:
            merged.append((str(small.id), str(best_target.id)))
            logger.info(
                "[DRY-RUN] 병합 후보: %s (events=%d) → %s (events=%d), sim=%.3f",
                small.title[:40], small.event_count,
                best_target.title[:40], best_target.event_count, best_sim,
            )
            continue

        # 3) ClusterEvent 레코드 이동 (알림도 남는 이슈로: 빈 이슈가 지워지면 알림 연결이 끊긴다)
        await db.execute(
            update(ClusterEvent)
            .where(ClusterEvent.cluster_id == small.id)
            .values(cluster_id=best_target.id)
        )
        await repoint_notifications(db, small.id, best_target.id)

        # 4) 타겟 클러스터 업데이트
        total_events = best_target.event_count + small.event_count
        best_target.event_count = total_events
        best_target.severity = max(best_target.severity, small.severity)
        best_target.harm_level = max_harm(best_target.harm_level, small.harm_level)
        if small.last_event_at and (not best_target.last_event_at or small.last_event_at > best_target.last_event_at):
            best_target.last_event_at = small.last_event_at
            best_target.window_end = small.last_event_at + timedelta(minutes=WINDOW_MINUTES)
        if small.first_event_at and (not best_target.first_event_at or small.first_event_at < best_target.first_event_at):
            best_target.first_event_at = small.first_event_at
        # confidence 가중 평균
        best_target.confidence = round(
            (best_target.confidence * (total_events - small.event_count)
             + small.confidence * small.event_count) / total_events, 3
        )
        # source_tiers 합치기
        existing_tiers = list(best_target.source_tiers or [])
        existing_tiers.extend(small.source_tiers or [])
        best_target.source_tiers = existing_tiers
        # KScore 재계산
        age_hours = (now - best_target.last_event_at).total_seconds() / 3600 if best_target.last_event_at else 0.0
        best_target.kscore, _ = _calc_kscore(
            event_count=best_target.event_count,
            is_spike=best_target.is_spike or False,
            confidence=best_target.confidence,
            severity=best_target.severity,
            independent_sources=best_target.independent_sources or 1,
            source_tiers=best_target.source_tiers or [],
            age_hours=age_hours,
        )
        best_target.updated_at = now

        # 5) 소규모 클러스터 비활성화
        small.is_active = False
        small.updated_at = now

        merged.append((str(small.id), str(best_target.id)))
        logger.info(
            "클러스터 병합: %s (events=%d) → %s (events=%d), sim=%.3f",
            small.title[:40], small.event_count,
            best_target.title[:40], best_target.event_count, best_sim,
        )

    if merged and not dry_run:
        await db.flush()
        logger.info("총 %d개 클러스터 병합 완료", len(merged))

    return merged


# ── 대형 클러스터 자동 분할 ──────────────────────────────────────────────────

SPLIT_MIN_EVENTS = 15  # 분할 대상 최소 이벤트 수


async def split_oversized_clusters(
    db: AsyncSession,
    *,
    min_events: int = SPLIT_MIN_EVENTS,
) -> list[tuple[str, str]]:
    """
    대형 클러스터를 sub_topic 기반으로 분할.

    - event_count >= min_events인 활성 클러스터 조회
    - 클러스터 내 이벤트들의 sub_topic 분포 확인
    - distinct non-general sub_topic 2개 이상이면 분리
    - 가장 큰 그룹은 원본 유지, 나머지 새 클러스터 생성

    Returns: [(original_cluster_id, new_cluster_id), ...]
    """
    from collections import Counter

    now = datetime.now(timezone.utc)

    # 1) 대형 활성 클러스터 조회
    big_q = (
        select(IssueCluster)
        .where(
            IssueCluster.is_active == True,  # noqa: E712
            IssueCluster.event_count >= min_events,
        )
        .order_by(IssueCluster.event_count.desc())
        .limit(100)
    )
    big_result = await db.execute(big_q)
    big_clusters = list(big_result.scalars().all())

    if not big_clusters:
        return []

    splits: list[tuple[str, str]] = []

    for cluster in big_clusters:
        # 2) 클러스터 내 이벤트 + sub_topic 조회
        ev_q = (
            select(NormalizedEvent)
            .join(ClusterEvent, ClusterEvent.event_id == NormalizedEvent.id)
            .where(ClusterEvent.cluster_id == cluster.id)
        )
        ev_result = await db.execute(ev_q)
        events = list(ev_result.scalars().all())

        # sub_topic 분포 계산 (general 제외)
        sub_counter: Counter[str] = Counter()
        events_by_sub: dict[str, list[NormalizedEvent]] = {}
        for ev in events:
            sub = getattr(ev, "sub_topic", "general") or "general"
            sub_counter[sub] += 1
            events_by_sub.setdefault(sub, []).append(ev)

        # non-general sub_topic이 2개 이상이어야 분할
        non_general = {k: v for k, v in sub_counter.items() if k != "general"}
        if len(non_general) < 2:
            continue

        # 3) 가장 큰 그룹 결정 (general + 최다 non-general → 원본 유지)
        largest_sub = max(non_general, key=lambda k: non_general[k])
        keep_subs = {"general", largest_sub}

        # 분리할 이벤트 그룹
        split_groups: dict[str, list[NormalizedEvent]] = {
            k: v for k, v in events_by_sub.items() if k not in keep_subs
        }

        if not split_groups:
            continue

        # 4) 각 분리 그룹에 대해 새 클러스터 생성
        for sub, sub_events in split_groups.items():
            if not sub_events:
                continue

            # 대표 이벤트 (severity 최고)
            rep = max(sub_events, key=lambda e: e.severity)

            # 제목 생성 (AI 학습 금지 출처 기사면 Claude 로만: worker/ai_source_policy.py)
            from worker.ai_source_policy import restricted_raw_ids
            from worker.ai_config import paid_ai_only
            with paid_ai_only(bool(await restricted_raw_ids(db, [rep.raw_event_id]))):
                ai = generate_ai_title(
                    [{"title": rep.title, "body": rep.body or ""}],
                    rep.topic, rep.country_code,
                )
            if ai:
                new_title, _ko = ai
                new_title_ko = _fix_translation_style(_ko) if _ko else _ko
            else:
                new_title = rep.title
                new_title_ko = _make_cluster_title_ko(rep.title, rep.topic, rep.country_code)

            new_severity = max(e.severity for e in sub_events)
            new_confidence = sum(e.confidence for e in sub_events) / len(sub_events)
            first_at = min(e.event_time for e in sub_events)
            last_at = max(e.event_time for e in sub_events)
            tiers = [e.source_tier for e in sub_events if e.source_tier]

            age_hours = (now - last_at).total_seconds() / 3600
            kscore, _ = _calc_kscore(
                event_count=len(sub_events),
                is_spike=False,
                confidence=round(new_confidence, 3),
                severity=new_severity,
                independent_sources=1,
                source_tiers=tiers,
                age_hours=age_hours,
            )

            new_cluster = IssueCluster(
                cluster_key=cluster.cluster_key,
                geohash5=cluster.geohash5,
                topic=cluster.topic,
                sub_topic=sub,
                entity_anchor=rep.entity_anchor,
                country_code=cluster.country_code,
                lat=cluster.lat,
                lon=cluster.lon,
                title=new_title,
                title_ko=new_title_ko,
                event_count=len(sub_events),
                severity=new_severity,
                harm_level=max_harm(*(getattr(e, "harm_level", None) for e in sub_events)),
                confidence=round(new_confidence, 3),
                kscore=kscore,
                is_spike=False,
                source_tiers=tiers,
                independent_sources=1,
                first_event_at=first_at,
                last_event_at=last_at,
                window_start=first_at - timedelta(minutes=WINDOW_MINUTES),
                window_end=last_at + timedelta(minutes=WINDOW_MINUTES),
                image_url=rep.image_url,
                is_verified=False,
            )
            db.add(new_cluster)
            await db.flush()

            # ClusterEvent 이동
            for ev in sub_events:
                await db.execute(
                    update(ClusterEvent)
                    .where(
                        ClusterEvent.cluster_id == cluster.id,
                        ClusterEvent.event_id == ev.id,
                    )
                    .values(cluster_id=new_cluster.id)
                )

            splits.append((str(cluster.id), str(new_cluster.id)))
            logger.info(
                "클러스터 분할: %s [%s] → new %s (%d events, sub=%s)",
                cluster.title[:40], cluster.id,
                new_cluster.id, len(sub_events), sub,
            )

        # 5) 원본 클러스터 event_count 갱신
        remaining = len(events) - sum(len(v) for v in split_groups.values())
        cluster.event_count = remaining
        cluster.sub_topic = largest_sub
        # severity 재계산
        keep_events = events_by_sub.get("general", []) + events_by_sub.get(largest_sub, [])
        if keep_events:
            cluster.severity = max(e.severity for e in keep_events)
            cluster.harm_level = max_harm(*(getattr(e, "harm_level", None) for e in keep_events))
        cluster.updated_at = now

    if splits:
        await db.flush()
        logger.info("총 %d개 클러스터 분할 완료", len(splits))

    return splits
