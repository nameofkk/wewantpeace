"""
GDELT 자동 분류 교전 이벤트를 걸러 내는 규칙 (gdelt_events_collector 가 쓴다).

왜 필요한가 (2026-12-17 운영 실측)
  운영 교전 기록 52건 중 약 35건이 전쟁과 무관했다: 런던 술집 총격, 호주 경찰 총격, 인도 법원 판결·화재·
  조직 범죄, 영국 교도소 벌금, 캐나다 개인정보법 등. GDELT 는 "총을 쐈다", "공격했다" 를 전부 교전 코드(19)로
  분류하고, 예전 나라 문턱("그 나라에 72시간 안 우리 분쟁·테러 이슈가 하나라도 있으면")은 뉴스 묶음의 주제 분류
  잡음(예: "생선튀김 가게 두 곳 다툼" 이 conflict) 때문에 영국·호주·캐나다·인도까지 늘 열려 있었다.

지금 규칙 (둘 다 통과해야 지도에 '추정' 점으로 들어간다)
  1. 나라: 무력 분쟁이 실제로 벌어지는 나라 (아래 ARMED_CONFLICT_COUNTRIES, 사람이 검토한 목록)
     + UCDP 가 최근 1년 사이 사건을 3건 이상 기록한 나라 (conflict_events source='ucdp').
  2. 증거: 같은 날 같은 장소·유형을 보도한 서로 다른 매체 중 2곳 이상이 "전쟁 기사" 여야 한다.
     전쟁 기사 = 기사 주소에 전쟁 낱말(strike, missile, troops, houthi …)이 있거나, GDELT 가 행위자 종류를
     군·반군·무장 세력(MIL·REB·INS·SEP)으로 붙인 경우. 주소에 범죄·재판·사고 낱말(murder, court, jailed,
     fire …)만 있으면 그 매체는 증거로 세지 않는다.

같은 GDELT 파일로 견줌 (12/17 06~18시 UTC 49개, 12/15 하루 96개)
  12/17: 매체 3곳 이상 후보 56곳. 전쟁과 무관한 32곳 중 31곳이 빠졌다(남은 1곳: 나이지리아 기독교인 피습 기사가
  수도 아부자로 붙은 것). 실제 교전 12곳 중 9곳은 남았다(놓친 곳: 키이우 포격·제닌·플래토주, 증거 매체가 0~1곳).
  장소가 수도로 뭉뚱그려졌거나 애매한 12곳(예루살렘·모스크바·리야드·테헤란 등) 중 8곳이 남았다.
  12/15: 96곳 → 34곳. 남은 곳은 가자·우크라이나·레바논·수단·시리아·예멘·사우디(후티 미사일)·파키스탄 발루치스탄·
  방글라데시 치타공 산악 지대(KNF)·콜롬비아 게릴라 기사였고, 정치·외교 기사가 수도로 붙은 곳이 몇 곳(이슬라마바드·
  크렘린·하르툼) 섞였다.
  운영에 이미 들어간 52건에 keep_old_row 를 대면 15건이 남는다(영국·호주·인도·캐나다 등 37건 지움).

목록은 세상이 바뀌면 고쳐야 한다. 배포 없이 바꾸려면 GDELT_CONFLICT_COUNTRIES="UA,RU,..." (목록 전체를 대신함).
UCDP 는 한 달쯤 늦게 들어오므로 새로 터진 전쟁은 목록이나 환경 변수로 먼저 넣는다.
"""
from __future__ import annotations

import os
import re
from urllib.parse import unquote, urlparse

# 2026-12 기준. 나라 전역 또는 넓은 지역에서 교전·공습·포격·무장 단체 공격이 이어지는 곳.
# CORE: 나라 대부분이 전장이거나 공습 대상이라, 기사 주소에 낱말이 없어도 지명만으로 믿을 만한 곳.
CORE_WAR_COUNTRIES = frozenset({
    "UA",  # 러시아의 우크라이나 침공
    "PS",  # 가자·서안
    "IL",  # 가자·레바논·예멘·이란과의 교전, 로켓·미사일
    "LB",  # 이스라엘 공습, 헤즈볼라
    "SY",  # 이스라엘 공습·포격, IS 잔당, 북동부 교전
    "YE",  # 후티, 사우디 연합군
    "SD",  # 수단군 vs RSF
    "SS",  # 남수단 내전
    "SO",  # 알샤바브
    "MM",  # 미얀마 내전
    "ML", "BF", "NE",  # 사헬 무장 단체
    "CD",  # 콩고민주공화국 동부(M23 등)
    "CF",  # 중앙아프리카공화국
    "HT",  # 아이티 무장 갱 vs 정부·다국적군
})
# PARTIAL: 분쟁은 일부 지역뿐이고 나머지는 범죄·정치 기사가 많아 GDELT 가 자주 헛짚는 곳.
PARTIAL_WAR_COUNTRIES = frozenset({
    "RU",  # 우크라이나와 맞닿은 주, 우크라이나 드론 공격(본토 깊숙이)
    "IQ", "IR",  # 이란·이스라엘·미국 교전, 친이란 무장 단체
    "SA",  # 후티 미사일·드론 (지잔·리야드 등)
    "AF", "PK",  # 아프간·파키스탄 국경 교전, TTP, 발루치스탄 분리주의
    "IN",  # 카슈미르·마니푸르·마오이스트, 파키스탄 국경
    "BD",  # 치타공 산악 지대(KNF)
    "ET",  # 암하라·오로모·티그라이
    "NG",  # 보코하람·ISWAP·무장 도적·플래토주
    "CM", "TD", "BJ",  # 차드호·영어권 분리주의·사헬 확산
    "MZ",  # 카보델가두
    "LY",  # 민병대 교전
    "PH",  # 민다나오 무장 단체, NPA
    "CO",  # 게릴라(ELN·FARC 이탈파)
    "MX",  # 카르텔 간 무력 분쟁 (UCDP 비국가 분쟁)
})
ARMED_CONFLICT_COUNTRIES = CORE_WAR_COUNTRIES | PARTIAL_WAR_COUNTRIES

UCDP_LOOKBACK_DAYS = 365
UCDP_MIN_EVENTS = 3
MIN_EVIDENCE_OUTLETS = 2


def static_countries() -> frozenset[str]:
    """사람이 검토한 분쟁 나라 목록. GDELT_CONFLICT_COUNTRIES 가 있으면 그것으로 대신한다."""
    env = os.environ.get("GDELT_CONFLICT_COUNTRIES", "").strip()
    if env:
        return frozenset(c.strip().upper() for c in env.split(",") if c.strip())
    return ARMED_CONFLICT_COUNTRIES


# 기사 주소(경로)의 낱말. 영어 매체가 대부분이라 영어 낱말만 본다. 주소에 제목이 없는 매체(숫자 id)는
# 아래 행위자 신호로만 판단한다.
WAR_WORDS = frozenset("""
war wars wartime warplane warplanes warship warships strike strikes airstrike airstrikes missile missiles drone drones
shelling shelled shells artillery rocket rockets mortar mortars troops soldier soldiers army armies military militia
militias militant militants rebel rebels insurgent insurgents insurgency jihadist jihadists idf hamas hezbollah houthi
houthis frontline frontlines offensive counteroffensive ceasefire truce bombardment bombing bombings bombed invasion
invade invaded invading occupation occupied clash clashes fighting combat battle battles peacekeeper
peacekeepers intercept intercepts intercepted interceptor interceptors separatist separatists terrorist terrorists
jihad isis shabaab haram rsf tank tanks gunship barrage paramilitary paramilitaries infiltration intruder intruders
bsf ballistic warhead raid raids incursion siege besieged massacre airbase
""".split())

CRIME_WORDS = frozenset("""
murder murders murdered murderer murdering killer killers jailed jail jails prison prisons inmate inmates court courts
trial jury verdict acquit acquits acquitted sentenced sentence sentencing rape raped gang gangs gangster gangsters crime
crimes criminal smuggling smuggler smugglers robbery robber theft burglary stabbing stabbed pub nightclub shooter firing
fire fires blaze inferno accident crash collision impeachment movie movies film films celeb celebs celebrity bollywood
stocks shares airbnb gallery galleries inquest bail custody arrested arrest lottery cricket football
""".split())

_WORD = re.compile(r"[a-z]+")


def url_words(url: str) -> set[str]:
    try:
        path = unquote(urlparse(url).path).lower()
    except ValueError:
        return set()
    return {w for w in _WORD.findall(path) if len(w) > 1}


def url_signal(url: str) -> tuple[bool, bool]:
    """(전쟁 낱말이 있다, 범죄·사고 낱말이 있다)"""
    w = url_words(url)
    return bool(w & WAR_WORDS), bool(w & CRIME_WORDS)


# GDELT 2.0 export 의 행위자 종류 열 (Actor1Type1~3, Actor2Type1~3).
# 알려진 단체 열(KnownGroupCode)은 안 본다: 무장 단체뿐 아니라 유엔(UNO)·EU 같은 기구도 들어 있어서
# "유엔이 경고했다" 같은 기사가 증거로 잡혔다 (12/15 다카).
C_ACTOR_TYPES = (12, 13, 14, 22, 23, 24)
ARMED_TYPES = frozenset({"MIL", "REB", "INS", "SEP"})  # UAF(정체불명 무장)는 범죄 총격에도 붙어서 뺀다


def armed_actor(row: list[str]) -> bool:
    try:
        return any(row[i] in ARMED_TYPES for i in C_ACTOR_TYPES)
    except IndexError:
        return False


def row_is_evidence(row: list[str], url: str) -> bool:
    """이 행(기사 하나)이 '전쟁 기사' 증거인가."""
    war, crime = url_signal(url)
    if crime and not war:
        return False
    return war or armed_actor(row)


def keep_old_row(country_code: str | None, url: str | None, allowed: set[str] | frozenset[str]) -> bool:
    """규칙을 바꾸기 전에 들어간 행(매체별 증거를 안 남겼다)을 남길지. 남은 단서는 나라와 대표 기사 주소 하나뿐이다."""
    if not country_code or country_code not in allowed:
        return False
    war, crime = url_signal(url or "")
    if crime and not war:
        return False
    return war or country_code in CORE_WAR_COUNTRIES
