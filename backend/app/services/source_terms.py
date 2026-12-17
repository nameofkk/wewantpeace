"""
뉴스 출처별 재사용 조건(약관) 표.

이 서비스는 Pro 구독을 팔기 때문에, 출처마다 "무엇을 어떻게 보여 줘도 되는지"가 다르다.
화면(디자인 세션)과 수집기(worker)가 같은 표를 보도록 여기 한 곳에 적는다.
GET /sources/terms 가 이 표를 그대로 내려 준다.

지금 적힌 출처 (약관 원문 2026-12-13 확인)
- RFE/RL 계열(라디오 파르다, Current Time, Radio Svoboda 등): https://about.rferl.org/use-our-content/
  판매·광고 사용 금지, AI 학습 사용 금지, 발췌는 "발췌" 표시 + 원문 링크,
  번역은 "번역"·원문 언어 표시 + 원문 링크, 사진·영상·음성은 서면 허락 없이 금지.
- Eurasianet: https://eurasianet.org/about/republishing (CC BY-ND 4.0)
  판매 금지(광고 붙은 페이지는 허용), 수정 금지(시간·표기 맞춤만 허용), 저자·Eurasianet 표기,
  원문 링크, 사진·영상 금지, 번역은 같은 규칙을 지키면 허용.

규칙 이름 뜻
- label_excerpt: 이 출처의 제목·요약을 보여 줄 때 옆에 "발췌(Excerpt)" 표시
- label_translation: 기계 번역한 제목·요약이면 "번역 · 원문 {언어}" 표시
- link_required: 원문 링크를 같은 자리에 둘 것
- credit: 출처 표기 문구. credit_author 가 True 면 RSS 저자 이름을 앞에 붙임("저자, Eurasianet")
- photos_allowed: 기사 사진·영상 사용 가능 여부 (False 면 사진 없이)
- free_text_required: 제목·발췌를 유료 전용 화면에만 두면 안 됨(판매 금지 조건).
  유료 전용 자리(예: 무료 범위를 넘은 기록, Pro 전용 메일)에선 출처 이름과 링크만.
- edit_allowed: 원문 문장을 고쳐 쓰면 안 됨(False). 우리 요약은 우리 글로 따로 표시
- ai_training_allowed: AI 학습에 쓰면 안 됨(False). 입력을 학습에 쓰는 AI(무료 등급 등)에 보내지 말 것
- max_text_chars: 수집기가 저장하는 본문 길이 상한. 피드가 나중에 전문을 실어도 발췌만 남긴다
- prepend_title: 피드 요약이 한 줄짜리라 품질 필터에 걸리는 출처. 수집할 때 제목을 앞에 붙인다
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from urllib.parse import urlsplit

CHECKED_AT = "2026-12-13"


@dataclass(frozen=True)
class SourceTerms:
    id: str
    name: str
    hosts: tuple[str, ...]
    terms_url: str
    license: str
    credit: str
    label_excerpt: bool
    label_translation: bool
    link_required: bool
    credit_author: bool
    photos_allowed: bool
    free_text_required: bool
    edit_allowed: bool
    ads_allowed: bool
    ai_training_allowed: bool
    max_text_chars: int | None = None
    prepend_title: bool = False
    notes: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["hosts"] = list(self.hosts)
        return d


# RFE/RL 이 운영하는 사이트 도메인 (하위 도메인 포함해서 맞춘다)
RFERL_HOSTS: tuple[str, ...] = (
    "rferl.org",            # 영어 본사 (gandhara.rferl.org 등 하위 포함)
    "radiofarda.com",       # 이란(페르시아어)
    "currenttime.tv",       # Current Time (러시아어)
    "svoboda.org",          # 러시아
    "radiosvoboda.org",     # 우크라이나
    "svaboda.org",          # 벨라루스
    "radiotavisupleba.ge",  # 조지아
    "azatutyun.am",         # 아르메니아
    "azadliq.org",          # 아제르바이잔
    "azattyq.org",          # 카자흐스탄
    "azattyk.org",          # 키르기스스탄
    "ozodi.org",            # 타지키스탄
    "ozodlik.org",          # 우즈베키스탄
    "azathabar.com",        # 투르크메니스탄
    "azadiradio.com",       # 아프가니스탄
    "mashaalradio.com",     # 파키스탄
    "europalibera.org",     # 루마니아·몰도바
    "slobodnaevropa.org",   # 발칸
    "evropaelire.org",      # 알바니아어
    "krymr.com",            # 크림
    "kavkazr.com",          # 북캅카스
    "radiomarsho.com",      # 체첸
    "idelreal.org",         # 볼가·우랄
    "sibreal.org",          # 시베리아
    "severreal.org",        # 러시아 북서부
)

LABELS = {
    "excerpt": {"ko": "발췌", "en": "Excerpt"},
    "translation": {"ko": "번역 · 원문 {lang}", "en": "Translated from {lang}"},
}

SOURCE_TERMS: tuple[SourceTerms, ...] = (
    SourceTerms(
        id="rferl",
        name="Radio Free Europe/Radio Liberty",
        hosts=RFERL_HOSTS,
        terms_url="https://about.rferl.org/use-our-content/",
        license="RFE/RL reuse permission (text only)",
        credit="RFE/RL",
        label_excerpt=True,
        label_translation=True,
        link_required=True,
        credit_author=False,
        photos_allowed=False,
        free_text_required=True,
        edit_allowed=False,
        ads_allowed=False,
        ai_training_allowed=False,
        max_text_chars=1200,
        notes={
            "ko": "발췌는 '발췌' 표시와 원문 링크, 번역은 '번역'·원문 언어 표시와 원문 링크가 필요. "
                  "사진·영상·음성·그래픽은 서면 허락 없이 못 씀. 광고·홍보물(스토어 화면, 마케팅 메일)에 쓰지 말 것. "
                  "AP·로이터 등 제3자 기사가 섞인 글은 그 회사 허락도 필요하므로 본문 재게시는 하지 않는다.",
            "en": "Excerpts must be marked as excerpts and link to the original. Translations must be marked, "
                  "name the original language and link to the original. No photos, audio, video or graphics "
                  "without written permission. Not for advertisements or endorsements.",
        },
    ),
    SourceTerms(
        id="eurasianet",
        name="Eurasianet",
        hosts=("eurasianet.org",),
        terms_url="https://eurasianet.org/about/republishing",
        license="CC BY-ND 4.0",
        credit="Eurasianet",
        label_excerpt=False,
        label_translation=True,
        link_required=True,
        credit_author=True,
        photos_allowed=False,
        free_text_required=True,
        edit_allowed=False,
        ads_allowed=True,
        ai_training_allowed=True,
        max_text_chars=600,
        prepend_title=True,
        notes={
            "ko": "저자와 Eurasianet 표기('저자 이름, Eurasianet'), 원문 링크. 판매 금지라 제목·요약을 유료 전용 화면에만 두지 말 것. "
                  "원문 문장 수정 금지. 사진·영상 금지. 번역은 허용(번역 표시).",
            "en": "Credit 'Author Name, Eurasianet' and link to the original. Do not sell: keep headlines and "
                  "summaries visible outside paid-only screens. No edits, no photos or multimedia.",
        },
    ),
)


def _host(url: str | None) -> str:
    if not url:
        return ""
    try:
        return (urlsplit(url.strip()).hostname or "").lower().rstrip(".")
    except ValueError:
        return ""


def _host_matches(host: str, hosts: tuple[str, ...]) -> bool:
    return any(host == h or host.endswith("." + h) for h in hosts)


def terms_for_url(url: str | None) -> SourceTerms | None:
    """기사·피드 주소의 호스트로 재사용 조건을 찾는다. 표에 없으면 None(기본 원칙: 제목·짧은 발췌·링크만)."""
    host = _host(url)
    if not host:
        return None
    for t in SOURCE_TERMS:
        if _host_matches(host, t.hosts):
            return t
    return None


# 같은 회사가 여러 이름으로 운영하는 채널 묶음. 독립 출처 수를 셀 때 한 곳으로 센다.
# (RFE/RL 지역 서비스들은 편집국은 달라도 같은 회사라 서로 독립 확인이 아니다)
SAME_OWNER_GROUPS: dict[str, tuple[str, ...]] = {
    "rferl": RFERL_HOSTS,
}


def owner_key(url: str | None) -> str | None:
    """피드·기사 주소가 같은 회사 묶음에 속하면 그 묶음 이름, 아니면 None."""
    host = _host(url)
    if not host:
        return None
    for key, hosts in SAME_OWNER_GROUPS.items():
        if _host_matches(host, hosts):
            return key
    return None


def ai_training_banned(*urls: str | None) -> bool:
    """주소 중 하나라도 'AI 학습 사용 금지' 출처(ai_training_allowed=False)면 True.

    이런 출처의 글은 입력을 학습·제품 개선에 쓸 수 있는 무료 AI(Gemini 무료 등급 등)와
    비공식 구글 번역에 보내지 않고, 유료 Claude API 로만 분류·번역한다(worker/ai_source_policy.py).
    피드 주소와 기사 주소를 같이 넘기면 GDELT 처럼 다른 채널로 들어온 같은 출처 기사도 잡힌다.
    """
    for url in urls:
        t = terms_for_url(url)
        if t is not None and not t.ai_training_allowed:
            return True
    return False


def apply_collect_rules(feed_url: str | None, title: str, text: str) -> str:
    """수집기가 raw_text 를 저장하기 전에 출처 조건을 적용한다.

    - prepend_title: 요약이 한 줄짜리인 피드는 제목을 앞에 붙인다(품질 필터에 다 걸려 버리지 않게).
    - max_text_chars: 발췌 길이 상한. 피드가 전문을 실어 와도 앞부분만 남긴다.
    표에 없는 출처는 text 를 그대로 돌려준다.
    """
    terms = terms_for_url(feed_url)
    if terms is None:
        return text
    title = (title or "").strip()
    if terms.prepend_title and title and title not in text:
        text = f"{title}. {text}" if text else title
    if terms.max_text_chars and len(text) > terms.max_text_chars:
        text = text[: terms.max_text_chars].rstrip()
    return text


def sale_banned(*urls: str | None) -> bool:
    """주소 중 하나라도 '판매 금지' 출처(free_text_required)면 True.

    유료 전용 자리(Pro 매일판 메일 등)에는 이런 출처의 제목·발췌를 싣지 않고 출처 이름과 링크만 둔다.
    """
    for url in urls:
        t = terms_for_url(url)
        if t is not None and t.free_text_required:
            return True
    return False


def display_terms(*urls: str | None, lang: str | None = None) -> dict | None:
    """기사 한 건을 화면·메일에 보일 때 붙일 표시 조건 (12/13 전수 검토 S9).

    urls: 기사 주소, 피드 주소 순으로 넘기면 먼저 맞는 것을 쓴다. lang: 원문 언어 코드(raw_events.lang).
    표에 없는 출처면 None. 돌려주는 값:
      id, credit, terms_url,
      excerpt: 제목·요약 옆에 "발췌(Excerpt)" 표시를 달 것
      translated_from: 기계 번역한 글이면 원문 언어 코드("fa" 등), 아니면 None. "번역 · 원문 {언어}" 표시
      link_required: 원문 링크를 같은 자리에 둘 것
      photos_allowed: 기사 사진을 써도 되는지
      paid_ok: 유료 전용 자리에 제목·발췌를 실어도 되는지 (False 면 이름과 링크만)
    """
    t = next((x for x in (terms_for_url(u) for u in urls) if x is not None), None)
    if t is None:
        return None
    code = (lang or "").split("-")[0].lower()
    return {
        "id": t.id,
        "credit": t.credit,
        "terms_url": t.terms_url,
        "excerpt": t.label_excerpt,
        "translated_from": code if t.label_translation and code and code not in ("en", "unknown") else None,
        "link_required": t.link_required,
        "photos_allowed": t.photos_allowed,
        "paid_ok": not t.free_text_required,
    }


def all_terms() -> dict:
    return {
        "checked_at": CHECKED_AT,
        "default": {
            "ko": "표에 없는 출처도 제목, 짧은 발췌, 원문 링크만 보여 준다. 기사 사진은 이용 허락이 확인된 곳만 쓴다(MEDIA_ALLOWED_HOSTS).",
            "en": "Sources not listed: headline, short excerpt and a link only. Photos only from hosts with confirmed permission.",
        },
        "labels": LABELS,
        "sources": [t.to_dict() for t in SOURCE_TERMS],
    }
