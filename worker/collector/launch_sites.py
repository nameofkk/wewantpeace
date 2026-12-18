"""
발사 지역 사전과 공격받는 도시 사전 (launch_origin_collector 가 쓴다, 2026-12-17).

발사 지역은 우크라이나 공군·이스라엘군이 매일 발표에서 이름을 밝히는 곳이다. 좌표는 그 도시·비행장 둘레의
공개 지도 좌표(도시 가운데)이고, km 는 화면에 그리는 '발사 지역(추정)' 원의 반지름이다. 나라나 바다처럼 넓은
곳은 원을 크게 잡는다. API 는 이 좌표도 교전 점과 같은 규칙(약 55km 격자, 6시간 안이면 약 110km)으로 흐려서 내보낸다.

공격받는 도시 사전은 "이 교전 점이 장거리 드론·미사일 공격을 받는 도시 근처인가" 를 가리는 데 쓴다.
전선의 지상전(포크로우스크 같은 곳)에는 발사 지역 경로를 붙이지 않는다. 수도 예루살렘·리야드는 GDELT 가
정치 기사를 수도 좌표로 붙이는 일이 많아 일부러 뺐다.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Site:
    id: str
    label: str                 # 화면에 쓰는 이름(영어 지명). 나라 이름은 화면이 그 언어로 붙인다
    cc: str | None             # 이 땅이 속한 나라(ISO). 바다는 None
    lat: float
    lon: float
    km: int                    # 발사 지역 원 반지름
    targets: frozenset[str]    # 이 곳에서 쏜 공격이 향하는 나라
    aliases: tuple[str, ...]   # 영어 낱말(정확히 일치)
    stems: tuple[str, ...] = field(default=())  # 우크라이나어·러시아어 어간(격 변화 때문에 앞부분만 맞춤)
    general: bool = False      # 크림·나라처럼 넓은 이름. 같은 문장에 더 좁은 곳이 있으면 뺀다


_UA = frozenset({"UA"})
_ME = frozenset({"IL"})

SITES: tuple[Site, ...] = (
    # 러시아 본토: 샤헤드 발사장·비행장 (우크라이나 공군 발표에 자주 나오는 곳)
    Site("kursk", "Kursk", "RU", 51.73, 36.19, 60, _UA, ("kursk",), ("курськ", "курск")),
    Site("oryol", "Oryol", "RU", 52.97, 36.06, 60, _UA, ("oryol", "orel"), ("орел", "орл", "орёл")),
    Site("bryansk", "Bryansk", "RU", 53.24, 34.36, 60, _UA, ("bryansk",), ("брянськ", "брянск")),
    Site("navlya", "Navlya", "RU", 52.83, 34.50, 55, _UA, ("navlya",), ("навл",)),
    Site("shatalovo", "Shatalovo", "RU", 54.34, 32.47, 55, _UA, ("shatalovo",), ("шаталов",)),
    Site("smolensk", "Smolensk", "RU", 54.78, 32.05, 60, _UA, ("smolensk",), ("смоленськ", "смоленск")),
    Site("millerovo", "Millerovo", "RU", 48.92, 40.40, 55, _UA, ("millerovo",), ("міллеров", "миллеров")),
    Site("primorsko", "Primorsko-Akhtarsk", "RU", 46.05, 38.17, 55, _UA,
         ("primorsko-akhtarsk", "prymorsko-akhtarsk", "primorsko akhtarsk", "prymorsko akhtarsk"),
         ("приморсько-ахтарськ", "приморско-ахтарск")),
    Site("belgorod", "Belgorod", "RU", 50.60, 36.59, 55, _UA, ("belgorod",), ("бєлгород", "белгород")),
    Site("voronezh", "Voronezh", "RU", 51.67, 39.18, 60, _UA, ("voronezh",), ("воронеж",)),
    Site("rostov", "Rostov", "RU", 47.23, 39.72, 60, _UA, ("rostov",), ("ростов",)),
    Site("taganrog", "Taganrog", "RU", 47.21, 38.94, 55, _UA, ("taganrog",), ("таганрог",)),
    Site("yeysk", "Yeysk", "RU", 46.71, 38.27, 55, _UA, ("yeysk", "yeisk"), ("єйськ", "ейск")),
    Site("morozovsk", "Morozovsk", "RU", 48.32, 41.83, 55, _UA, ("morozovsk",), ("морозовськ", "морозовск")),
    Site("lipetsk", "Lipetsk", "RU", 52.60, 39.60, 60, _UA, ("lipetsk",), ("липецьк", "липецк")),
    Site("tambov", "Tambov", "RU", 52.72, 41.45, 60, _UA, ("tambov",), ("тамбов",)),
    Site("savasleyka", "Savasleyka", "RU", 55.44, 42.31, 55, _UA, ("savasleyka", "savasleika"), ("саваслейк",)),
    Site("shaykovka", "Shaykovka", "RU", 54.23, 34.37, 55, _UA, ("shaykovka", "shaikovka"), ("шайковк",)),
    Site("soltsy", "Soltsy", "RU", 58.14, 30.33, 55, _UA, ("soltsy",), ("сольц",)),
    Site("engels", "Engels", "RU", 51.48, 46.20, 80, _UA, ("engels",), ("енгельс", "энгельс")),
    Site("saratov", "Saratov", "RU", 51.53, 46.03, 80, _UA, ("saratov",), ("саратов",)),
    Site("olenya", "Olenya", "RU", 68.15, 33.46, 80, _UA, ("olenya", "olenegorsk"), ("оленья", "оленегорськ", "оленегорск")),
    # 바다: 칼리브르(배)·Kh-101(폭격기) 발사 해역
    Site("caspian", "Caspian Sea", None, 42.50, 49.50, 250, _UA, ("caspian",), ("каспій", "каспи")),
    Site("black_sea", "Black Sea", None, 44.30, 36.80, 150, _UA, ("black sea",), ("чорного моря", "черного моря", "чорне море", "черное море")),
    Site("azov", "Sea of Azov", None, 46.20, 36.80, 120, _UA, ("sea of azov", "azov sea"), ("азовськ", "азовск")),
    # 점령지 (우크라이나 땅)
    Site("hvardiiske", "Hvardiiske (Crimea)", "UA", 45.11, 33.98, 55, _UA,
         ("hvardiiske", "hvardiyske", "gvardeyskoye", "gvardeiskoye", "gvardeyskoe"), ("гвардійськ", "гвардейск")),
    Site("chauda", "Cape Chauda (Crimea)", "UA", 45.00, 35.84, 55, _UA, ("chauda",), ("чауд",)),
    Site("saky", "Saky (Crimea)", "UA", 45.09, 33.60, 55, _UA, ("saky", "saki"), ("саки",)),
    Site("dzhankoi", "Dzhankoi (Crimea)", "UA", 45.71, 34.39, 55, _UA, ("dzhankoi", "dzhankoy"), ("джанко",)),
    Site("crimea", "Crimea", "UA", 45.30, 34.40, 120, _UA, ("crimea",), ("крим", "крым"), general=True),
    Site("donetsk", "Donetsk (occupied)", "UA", 48.00, 37.80, 60, _UA, ("donetsk",), ("донецьк", "донецк")),
    Site("luhansk", "Luhansk (occupied)", "UA", 48.57, 39.31, 60, _UA, ("luhansk", "lugansk"), ("луганськ", "луганск")),
    # 중동: 이스라엘을 향한 미사일·드론·로켓 (나라 단위라 원이 크다)
    Site("yemen", "", "YE", 15.60, 44.20, 250, frozenset({"IL", "SA"}), ("yemen", "yemeni"), general=True),
    Site("lebanon", "", "LB", 33.27, 35.40, 60, _ME, ("lebanon", "lebanese"), general=True),
    Site("gaza", "Gaza", "PS", 31.45, 34.40, 25, _ME, ("gaza",)),
    Site("iran", "", "IR", 33.50, 48.50, 350, _ME, ("iran", "iranian"), general=True),
    Site("iraq", "", "IQ", 33.30, 42.50, 250, _ME, ("iraq", "iraqi"), general=True),
    Site("syria", "", "SY", 33.50, 36.30, 120, _ME, ("syria", "syrian"), general=True),
)


def _alias_re(site: Site) -> re.Pattern:
    parts = [r"(?<![a-z])" + re.escape(a).replace(r"\ ", r"[\s-]+") + r"(?![a-z])" for a in site.aliases]
    parts += [r"(?<![а-яіїєґё])" + re.escape(s) for s in site.stems]
    return re.compile("|".join(parts), re.IGNORECASE)


_SITE_RES = [(s, _alias_re(s)) for s in SITES]
SITE_BY_ID = {s.id: s for s in SITES}


def find_sites(clause: str) -> list[Site]:
    """글 조각에서 발사 지역 이름을 찾는다 (나온 순서). 좁은 곳이 있으면 넓은 이름(크림)은 뺀다."""
    found: list[tuple[int, Site]] = []
    for s, rx in _SITE_RES:
        m = rx.search(clause)
        if m:
            found.append((m.start(), s))
    found.sort(key=lambda x: x[0])
    sites = [s for _, s in found]
    if any(not s.general and s.cc == "UA" and s.id not in ("donetsk", "luhansk") for s in sites):
        sites = [s for s in sites if s.id != "crimea"]
    return sites


@dataclass(frozen=True)
class City:
    name: str
    cc: str
    lat: float
    lon: float


# 장거리 드론·미사일이 날아드는 후방 도시. 전선 바로 뒤(헤르손 등 포격권)는 뺐다.
TARGET_CITIES: tuple[City, ...] = tuple(City(n, cc, la, lo) for n, cc, la, lo in (
    ("Kyiv", "UA", 50.45, 30.52), ("Lviv", "UA", 49.84, 24.03), ("Odesa", "UA", 46.48, 30.73),
    ("Dnipro", "UA", 48.46, 35.05), ("Kharkiv", "UA", 49.99, 36.23), ("Zaporizhzhia", "UA", 47.84, 35.14),
    ("Vinnytsia", "UA", 49.23, 28.47), ("Poltava", "UA", 49.59, 34.55), ("Sumy", "UA", 50.91, 34.80),
    ("Chernihiv", "UA", 51.49, 31.29), ("Kremenchuk", "UA", 49.07, 33.42), ("Kryvyi Rih", "UA", 47.91, 33.39),
    ("Mykolaiv", "UA", 46.97, 31.99), ("Rivne", "UA", 50.62, 26.25), ("Lutsk", "UA", 50.75, 25.33),
    ("Ternopil", "UA", 49.55, 25.59), ("Ivano-Frankivsk", "UA", 48.92, 24.71), ("Khmelnytskyi", "UA", 49.42, 26.99),
    ("Zhytomyr", "UA", 50.25, 28.66), ("Cherkasy", "UA", 49.44, 32.06), ("Kropyvnytskyi", "UA", 48.51, 32.26),
    ("Uzhhorod", "UA", 48.62, 22.29), ("Chernivtsi", "UA", 48.29, 25.94), ("Bila Tserkva", "UA", 49.80, 30.11),
    ("Izmail", "UA", 45.35, 28.84), ("Starokostiantyniv", "UA", 49.76, 27.22), ("Pavlohrad", "UA", 48.53, 35.87),
    ("Kamianske", "UA", 48.51, 34.61), ("Brovary", "UA", 50.51, 30.79), ("Konotop", "UA", 51.24, 33.20),
    ("Tel Aviv", "IL", 32.08, 34.78), ("Haifa", "IL", 32.79, 34.99), ("Eilat", "IL", 29.56, 34.95),
    ("Beersheba", "IL", 31.25, 34.79), ("Ashdod", "IL", 31.80, 34.65), ("Ashkelon", "IL", 31.67, 34.57),
    ("Sderot", "IL", 31.52, 34.60), ("Kiryat Shmona", "IL", 33.21, 35.57), ("Nahariya", "IL", 33.01, 35.10),
    ("Safed", "IL", 32.96, 35.50), ("Tiberias", "IL", 32.79, 35.53), ("Dimona", "IL", 31.07, 35.03),
    ("Netanya", "IL", 32.33, 34.86), ("Ben Gurion Airport", "IL", 32.01, 34.89),
    ("Jazan", "SA", 16.89, 42.55), ("Najran", "SA", 17.49, 44.13), ("Abha", "SA", 18.22, 42.50),
    ("Khamis Mushait", "SA", 18.31, 42.73), ("Jeddah", "SA", 21.49, 39.19),
))
TARGET_RADIUS_KM = 40


def km_between(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0 * 2 * math.asin(min(1.0, math.sqrt(a)))


def near_target_city(cc: str | None, lat: float, lon: float) -> City | None:
    best = None
    for c in TARGET_CITIES:
        if c.cc != cc:
            continue
        d = km_between(lat, lon, c.lat, c.lon)
        if d <= TARGET_RADIUS_KM and (best is None or d < best[0]):
            best = (d, c)
    return best[1] if best else None
