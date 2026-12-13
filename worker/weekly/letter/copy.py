"""주간 편지의 고정 문구 (영·한). 시안 mail-revamp/시안/build.py 의 C 사전에서 그 주마다 바뀌지 않는 말만 옮겼다.

그 주 기사 문구(제목·요약·왜 중요한가·지켜볼 점·세 줄)는 edition.py 의 AI 문구를 그대로 쓴다.
문구를 바꾸려면 디자인 세션 지침(docs/DESIGN_GUIDE.md 9-5)을 따른다: 긴 줄표 금지, AI 말투 금지.
"""
from __future__ import annotations

from datetime import datetime

_DOW_EN = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
_MON_EN = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
_DOW_KO = ["월", "화", "수", "목", "금", "토", "일"]


def head_date(d: datetime, lang: str) -> str:
    """편지 머리 오른쪽: 'SUN 13 DEC 2026' / '2026.12.13 (일)' / 그 밖의 언어 '2026-12-13'"""
    if lang not in ("en", "ko"):
        return f"{d:%Y-%m-%d}"
    if lang == "ko":
        return f"{d:%Y.%m.%d} ({_DOW_KO[d.weekday()]})"
    return f"{_DOW_EN[d.weekday()]} {d.day} {_MON_EN[d.month - 1]} {d.year}"


def asof(d: datetime, lang: str) -> str:
    """'13 Dec, 05:02 UTC' / '12월 13일 05:02 UTC' / '2026-12-13 05:02 UTC'"""
    if lang not in ("en", "ko"):
        return f"{d:%Y-%m-%d %H:%M} UTC"
    if lang == "ko":
        return f"{d.month}월 {d.day}일 {d:%H:%M} UTC"
    return f"{d.day} {d:%b}, {d:%H:%M} UTC"


def day(d: datetime, lang: str) -> str:
    """대표 기사 날짜: 'FRI 12 DEC' / '12월 12일(금)' / '2026-12-12'"""
    if lang not in ("en", "ko"):
        return f"{d:%Y-%m-%d}"
    if lang == "ko":
        return f"{d.month}월 {d.day}일({_DOW_KO[d.weekday()]})"
    return f"{_DOW_EN[d.weekday()]} {d.day} {_MON_EN[d.month - 1]}"


def postmark(d: datetime, lang: str) -> tuple[str, str]:
    roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
    if lang != "en":
        return f"{d:%Y.%m.%d}", f"{d:%H:%M} UTC"
    return f"{d.day} {roman[d.month - 1]} {d.year}", f"{d:%H:%M} UTC"


def num(n: int) -> str:
    return f"{n:,}"


def outlets(n: int, lang: str) -> str:
    return c(lang)["outlets"].format(n=n)


C = {
    "en": dict(
        top="Weekly letter · No. {no}", view="View in browser", switch="한국어로 받기",
        head="WEEKLY LETTER No. {no}",
        subject="Weekly letter No. {no}: {s}",
        stampline="{m} min read · data as of {asof}",
        three_t="This week in three lines",
        nums_t="This week in Cabin W1", nums_p="{a} to {b}, {t} UTC",
        nums=("reports read", "events grouped", "verified by 3+ outlets"),
        prev="last week {x}", pool="of the top {x} events",
        whym="Why it matters:", watch="What to watch:",
        stamp=("VERIFIED", "{n} INDEPENDENT OUTLETS", "WWP DESK · {d}"),
        ver=("{n} independent outlets reported this.", "First report: {name}, {t} UTC."),
        read="Read it from:", btn="Read the full story",
        heads_t="Same story, different headlines",
        heads_p="{k} of the {n} outlets, in the order they published.",
        translated="",
        pc_t="Postcard from orbit",
        pc_p="Each week we pick a NASA photo, taken from the space station, of the place in our lead story.",
        pc_hdr="POST CARD · FROM ORBIT", pc_msg="{place} from the station.", pc_pd="Public domain",
        pc_alt="Postcard. Front: {place} seen from the International Space Station, NASA photo {nid}, {date}, public domain. Back, handwritten: {msg}",
        also="Also this week", more="See all {n} verified stories",
        next_t="Next week, we're watching",
        define="<b>Verified</b> means at least three independent outlets reported it. Fewer than three stays marked Unconfirmed.",
        sign=("See you next Sunday,", "the WWP crew"), from_line="WeWantPeace, Cabin W1",
        ps="P.S. Numbers in a breaking story keep moving. We write each one down with the time we saw it.",
        credit_t="Photos",
        credit_n="News: headlines and links only, from the outlets named. We do not use photos from news articles.",
        plate="WWP · WEEKLY LETTER · No. {no} · {d}",
        why="You're getting this because you asked for the weekly letter on wewantpeace.live.",
        why_sub="You're getting this because you signed up for the weekly letter on wewantpeace.live.",
        links=("Email settings", "Unsubscribe", "Forward this letter", "한국어로 받기", "Report an error or add a source"),
        env_ret=("WeWantPeace", "Cabin W1", "Low Earth Orbit"), env_lab=("PAR AVION", "BY ORBIT"),
        env_seal=("WWP", "WEEKLY", "No. {no}"), planet="Planet Earth", reader="Our reader",
        env_alt="Airmail envelope from WeWantPeace, Cabin W1, postmarked {pm}, addressed to {to}, Planet Earth",
        dear="Dear {name},", dear_none="Dear reader,",
        graph=("Reports on this story, per day", "{a} to {b}, UTC", "Total this week: {n}"),
        graph_alt="Hand-drawn chart of reports on this story per day, {a} to {b} (UTC): {pts}. Total {n}.",
        stamp_alt="Red rubber stamp: Verified, {n} independent outlets, WWP desk, {d}",
        sign_alt="See you next Sunday, the WWP crew",
        file_photo="File photo", outlets="{n} outlets",
    ),
    "ko": dict(
        top="주간 편지 · {no}호", view="브라우저에서 보기", switch="Get it in English",
        head="주간 편지 {no}호",
        subject="주간 편지 {no}호: {s}",
        stampline="{m}분 읽기 · 데이터 기준 {asof}",
        three_t="이번 주 세 줄",
        nums_t="이번 주 캐빈 W1 집계", nums_p="{a}~{b}, {t} UTC 기준",
        nums=("읽은 보도", "묶은 사건", "3곳 이상 확인"),
        prev="지난주 {x}", pool="상위 {x}개 사건 중",
        whym="왜 중요한가:", watch="앞으로 볼 것:",
        stamp=("확인됨", "독립 매체 {n}곳", "WWP · {d}"),
        ver=("독립 매체 {n}곳이 보도했습니다.", "첫 보도: {name}, {t} UTC."),
        read="원문으로 읽기:", btn="기사 전체 보기",
        heads_t="같은 사건, 다른 제목",
        heads_p="{n}곳 가운데 {k}곳의 제목을 올라온 순서대로 옮겼습니다.",
        translated="번역",
        pc_t="궤도 엽서",
        pc_p="매주 대표 기사가 일어난 곳을 국제우주정거장에서 찍은 NASA 사진 한 장으로 골라 보냅니다.",
        pc_hdr="POST CARD · 궤도 엽서", pc_msg="정거장에서 본 {place}예요.", pc_pd="공공 저작물",
        pc_alt="엽서. 앞면: 국제우주정거장에서 본 {place}, NASA 사진 {nid}, {date}, 공공 저작물. 뒷면 손글씨: {msg}",
        also="이번 주 다른 소식", more="이번 주 확인된 {n}건 모두 보기",
        next_t="다음 주에 지켜볼 것",
        define="<b>확인됨</b>은 서로 독립된 매체 3곳 이상이 보도했다는 뜻입니다. 3곳이 안 되면 ‘확인 전’으로 둡니다.",
        sign=("다음 일요일에 또 쓸게요.", "WWP 승무원들"), from_line="위원트피스, 캐빈 W1",
        ps="추신. 속보의 숫자는 계속 바뀝니다. 그래서 숫자마다 본 시각을 같이 적어 둡니다.",
        credit_t="사진",
        credit_n="뉴스: 각 매체의 제목과 링크만 실었습니다. 기사에 실린 사진은 쓰지 않습니다.",
        plate="WWP · 주간 편지 · {no}호 · {d}",
        why="wewantpeace.live에서 주간 편지 받기를 선택하셔서 보내 드립니다.",
        why_sub="wewantpeace.live에서 주간 편지를 신청하셔서 보내 드립니다.",
        links=("메일 설정", "수신 거부", "이 편지 전달하기", "Get it in English", "오류 신고·출처 추가"),
        env_ret=("위원트피스", "캐빈 W1", "지구 저궤도"), env_lab=("PAR AVION", "궤도 우편"),
        env_seal=("WWP", "주간 편지", "{no}호"), planet="지구", reader="독자님",
        env_alt="위원트피스 캐빈 W1에서 보낸 항공우편 봉투. {pm} 소인, 받는 사람 {to}, 지구",
        dear="{name} 님께,", dear_none="독자님께,",
        graph=("이 사건 보도 수, 날마다", "{a}~{b}, UTC", "이번 주 합계 {n}건"),
        graph_alt="손으로 그린 그래프. 이 사건 보도가 날마다 들어온 수({a}~{b}, UTC): {pts}. 합계 {n}건.",
        stamp_alt="빨간 고무도장: 확인됨, 독립 매체 {n}곳, WWP, {d}",
        sign_alt="다음 일요일에 또 쓸게요. WWP 승무원들",
        file_photo="자료 사진", outlets="매체 {n}곳",
    ),
}


def first_name(name: str, lang: str) -> str | None:
    """손글씨 인사에 쓸 이름. 영어는 첫 낱말, 한글 세 글자 이름은 성을 뺀다(박민아 → 민아). 이상하면 None."""
    import re

    n = re.sub(r"\s+", " ", (name or "")).strip()
    if not n or len(n) > 24 or "@" in n or re.search(r"\d{3,}", n):
        return None
    if re.fullmatch(r"[가-힣]{3}", n):
        return n[1:]
    if re.fullmatch(r"[가-힣]{2,4}", n):
        return n
    first = n.split(" ")[0]
    return first if re.fullmatch(r"[A-Za-zÀ-ÿ'\-]{1,20}", first) else (first if lang == "ko" and len(first) <= 10 else None)


# 영어·한국어 밖의 8개 언어는 매주 translate.py 가 영어 문구를 옮겨 data["letter"]["i18n"][언어]["copy"] 에 둔다.
# 옮기지 않는 것: 다른 언어로 바꾸는 링크 이름(그 언어 사용자에게는 "English" 로 보인다), 우편 표기.
NO_TRANSLATE = {"switch", "links", "env_lab"}
_CUR: dict = {}


def use(data: dict) -> None:
    """이번에 그릴 호를 정한다 (그 호의 번역 문구를 c() 가 쓰게)."""
    global _CUR
    _CUR = data or {}


def c(lang: str) -> dict:
    if lang in C:
        return C[lang]
    tr = (((_CUR.get("letter") or {}).get("i18n") or {}).get(lang) or {}).get("copy") or {}
    out = dict(C["en"])
    for k, v in tr.items():
        if k in out and k not in NO_TRANSLATE:
            out[k] = tuple(v) if isinstance(out[k], tuple) and isinstance(v, list) and len(v) == len(out[k]) else (
                v if isinstance(v, str) and not isinstance(out[k], tuple) else out[k])
    out["switch"] = "English"
    out["links"] = tuple(list(out["links"][:3]) + ["English"] + [out["links"][4]])
    return out
