"""
기사 장소 표기 규칙: "작은 곳, 큰 곳" (예: "Kyiv, Ukraine").

왜 필요한가
    이슈의 country_code 는 "기사가 다루는 나라"다. 일어난 곳과 다를 때가 있다.
      - EU 가 브뤼셀에서 러시아 제재를 정함 → country_code=RU, 일어난 곳은 브뤼셀(벨기에)
      - 러시아가 키이우를 공격 → AI 가 공격한 쪽(RU)으로 분류, 일어난 곳은 키이우(우크라이나)
    화면이 "도시, country_code 나라" 로 붙이면 "Brussels, Russia" 같은 틀린 표기가 나온다
    (디자인 지시문 docs/design-directives-1214.md 17-2).

규칙
    1. 기사 제목에서 지명 사전(아래 _CITIES·_WATERS·_DISPUTED)에 있는 곳을 찾는다.
       제목에서 먼저 나온 곳을 쓴다. 단,
       - 정부를 뜻하는 수도 이름은 장소로 안 본다: "Moscow says …", "Kyiv warns …",
         "talks with Beijing", "pressure on Moscow", "Iran-backed", "Geneva Conventions".
       - 매체 이름 속 지명도 안 본다: "The Jerusalem Post", "Kyiv Independent".
       - 기사 나라 밖 지명은 "그곳에서 일어났다"고 읽히는 자리에 있을 때만 쓴다:
         바로 앞이 in/at/on/near/targeting/outskirts of … 일 때(제목 맨 앞은 안 됨).
         ("Houthi Strikes on Saudi Arabia Claimed After Aden Attack" 의 Aden 은 안 씀)
    2. 장소의 나라는 그 지명이 실제로 속한 나라다(유엔이 인정하는 국경 기준).
       기사 나라(country_code)와 다르면 abroad=True. 기사 나라는 바꾸지 않는다
       (나라 페이지·필터·순위는 그대로 country_code 를 쓴다).
    3. 표기(label):
       - 도시가 있고 나라가 있으면 "도시, 그 도시의 나라"       → "Brussels, Belgium"
       - 바다·해협(어느 한 나라 것이 아님)                       → "Strait of Hormuz"
       - 주권 분쟁 중인 곳(나라를 붙이면 한쪽 편을 드는 곳)       → "Crimea", "Golan Heights"
       - 제목에 지명이 없으면 기사 나라 이름                      → "Ukraine"
       같은 이름을 두 번 쓰지 않는다(지명 사전에 나라 이름은 넣지 않음).

    도시 이름은 영어(name)와 한국어(name_ko)만 둔다. 다른 언어 화면은 영어 도시 이름 +
    화면 쪽 나라 이름(getCountryName)으로 조합한다.

이 파일은 순수 함수만 있다(DB·네트워크 없음). backend·worker 어디서든 불러 써도 된다.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Optional

# ── 지명 사전 ────────────────────────────────────────────────────────────────
# (영어 표기, 한국어 표기, 나라 코드, 찾을 이름들…). 찾을 이름은 소문자, 첫 번째가 대표.
# 나라 이름·국민 형용사(ukrainian 등)·기관·인물은 넣지 않는다.
# 한 이름이 여러 나라에 있는 곳(Tripoli, Santiago, Victoria, Kingston …)과
# 흔한 사람 이름과 겹치는 곳(Sofia, Golan 단독 …)은 틀리게 붙느니 빼 둔다.

_CITIES: tuple[tuple[str, ...], ...] = (
    # 우크라이나 (크림반도는 아래 _DISPUTED)
    ("Kyiv", "키이우", "UA", "kyiv", "kiev"),
    ("Kharkiv", "하르키우", "UA", "kharkiv", "kharkov"),
    ("Odesa", "오데사", "UA", "odesa", "odessa"),
    ("Lviv", "리비우", "UA", "lviv"),
    ("Dnipro", "드니프로", "UA", "dnipro", "dnipropetrovsk"),
    ("Zaporizhzhia", "자포리자", "UA", "zaporizhzhia", "zaporizhzhya", "zaporozhye", "zaporizhia"),
    ("Kherson", "헤르손", "UA", "kherson"),
    ("Mykolaiv", "미콜라이우", "UA", "mykolaiv", "nikolaev"),
    ("Donetsk", "도네츠크", "UA", "donetsk"),
    ("Luhansk", "루한스크", "UA", "luhansk", "lugansk"),
    ("Mariupol", "마리우폴", "UA", "mariupol"),
    ("Melitopol", "멜리토폴", "UA", "melitopol"),
    ("Berdiansk", "베르댠스크", "UA", "berdiansk", "berdyansk"),
    ("Enerhodar", "에네르호다르", "UA", "enerhodar"),
    ("Sumy", "수미", "UA", "sumy"),
    ("Chernihiv", "체르니히우", "UA", "chernihiv"),
    ("Poltava", "폴타바", "UA", "poltava"),
    ("Vinnytsia", "빈니차", "UA", "vinnytsia"),
    ("Zhytomyr", "지토미르", "UA", "zhytomyr"),
    ("Rivne", "리우네", "UA", "rivne"),
    ("Lutsk", "루츠크", "UA", "lutsk"),
    ("Kremenchuk", "크레멘추크", "UA", "kremenchuk"),
    ("Bila Tserkva", "빌라체르크바", "UA", "bila tserkva"),
    ("Vyshhorod", "비시호로드", "UA", "vyshhorod"),
    ("Boryspil", "보리스필", "UA", "boryspil"),
    ("Irpin", "이르핀", "UA", "irpin"),
    ("Bucha", "부차", "UA", "bucha"),
    ("Hostomel", "호스토멜", "UA", "hostomel"),
    ("Brovary", "브로바리", "UA", "brovary"),
    ("Pavlohrad", "파울로흐라드", "UA", "pavlohrad"),
    ("Kryvyi Rih", "크리비리흐", "UA", "kryvyi rih", "krivoy rog"),
    ("Nikopol", "니코폴", "UA", "nikopol"),
    ("Kramatorsk", "크라마토르스크", "UA", "kramatorsk"),
    ("Sloviansk", "슬로뱐스크", "UA", "sloviansk", "slovyansk"),
    ("Pokrovsk", "포크로우스크", "UA", "pokrovsk"),
    ("Kostiantynivka", "코스탄티니우카", "UA", "kostiantynivka", "kostyantynivka"),
    ("Kupiansk", "쿠퍈스크", "UA", "kupiansk", "kupyansk"),
    ("Bakhmut", "바흐무트", "UA", "bakhmut"),
    ("Avdiivka", "아우디이우카", "UA", "avdiivka"),
    ("Chasiv Yar", "차시우야르", "UA", "chasiv yar"),
    ("Huliaipole", "훌랴이폴레", "UA", "huliaipole", "hulyaipole"),
    ("Uman", "우만", "UA", "uman"),
    ("Cherkasy", "체르카시", "UA", "cherkasy"),
    ("Kropyvnytskyi", "크로피우니츠키", "UA", "kropyvnytskyi"),
    ("Khmelnytskyi", "흐멜니츠키", "UA", "khmelnytskyi"),
    ("Ternopil", "테르노필", "UA", "ternopil"),
    ("Ivano-Frankivsk", "이바노프란키우스크", "UA", "ivano-frankivsk"),
    ("Uzhhorod", "우주호로드", "UA", "uzhhorod"),
    ("Chernivtsi", "체르니우치", "UA", "chernivtsi"),
    ("Izmail", "이즈마일", "UA", "izmail"),
    ("Konotop", "코노토프", "UA", "konotop"),
    ("Dymer", "디메르", "UA", "dymer"),
    ("Skvyra", "스크비라", "UA", "skvyra"),
    ("Vasylkiv", "바실키우", "UA", "vasylkiv"),
    ("Ovruch", "오우루치", "UA", "ovruch"),
    # 러시아
    ("Moscow", "모스크바", "RU", "moscow"),
    ("St Petersburg", "상트페테르부르크", "RU", "st petersburg", "st. petersburg", "saint petersburg"),
    ("Belgorod", "벨고로드", "RU", "belgorod"),
    ("Kursk", "쿠르스크", "RU", "kursk"),
    ("Bryansk", "브랸스크", "RU", "bryansk"),
    ("Voronezh", "보로네시", "RU", "voronezh"),
    ("Rostov-on-Don", "로스토프나도누", "RU", "rostov-on-don", "rostov"),
    ("Krasnodar", "크라스노다르", "RU", "krasnodar"),
    ("Novorossiysk", "노보로시스크", "RU", "novorossiysk"),
    ("Tuapse", "투압세", "RU", "tuapse"),
    ("Sochi", "소치", "RU", "sochi"),
    ("Volgograd", "볼고그라드", "RU", "volgograd"),
    ("Saratov", "사라토프", "RU", "saratov"),
    ("Ryazan", "랴잔", "RU", "ryazan"),
    ("Kazan", "카잔", "RU", "kazan"),
    ("Murmansk", "무르만스크", "RU", "murmansk"),
    ("Kaliningrad", "칼리닌그라드", "RU", "kaliningrad"),
    ("Vladivostok", "블라디보스토크", "RU", "vladivostok"),
    ("Chechnya", "체첸", "RU", "chechnya"),
    ("Grozny", "그로즈니", "RU", "grozny"),
    ("Dagestan", "다게스탄", "RU", "dagestan"),
    # 벨라루스·몰도바·캅카스
    ("Minsk", "민스크", "BY", "minsk"),
    ("Chisinau", "키시너우", "MD", "chisinau", "chișinău"),
    ("Tbilisi", "트빌리시", "GE", "tbilisi"),
    ("Yerevan", "예레반", "AM", "yerevan"),
    ("Baku", "바쿠", "AZ", "baku"),
    ("Nagorno-Karabakh", "나고르노카라바흐", "AZ", "nagorno-karabakh", "karabakh"),
    # 이스라엘 (예루살렘·골란고원은 _DISPUTED)
    ("Tel Aviv", "텔아비브", "IL", "tel aviv"),
    ("Haifa", "하이파", "IL", "haifa"),
    ("Ashdod", "아슈도드", "IL", "ashdod"),
    ("Ashkelon", "아슈켈론", "IL", "ashkelon"),
    ("Beersheba", "브에르셰바", "IL", "beersheba", "beer sheva", "be'er sheva"),
    ("Netanya", "네타냐", "IL", "netanya"),
    ("Eilat", "에일라트", "IL", "eilat"),
    ("Sderot", "스데로트", "IL", "sderot"),
    ("Negev", "네게브", "IL", "negev"),
    # 팔레스타인 (가자지구·요르단강 서안)
    ("Gaza", "가자지구", "PS", "gaza strip", "gaza"),
    ("Gaza City", "가자시티", "PS", "gaza city"),
    ("Khan Younis", "칸유니스", "PS", "khan younis", "khan yunis"),
    ("Rafah", "라파", "PS", "rafah"),
    ("Jabalia", "자발리아", "PS", "jabalia", "jabaliya"),
    ("Deir al-Balah", "데이르알발라", "PS", "deir al-balah", "deir el-balah"),
    ("Nuseirat", "누세이라트", "PS", "nuseirat"),
    ("Beit Lahia", "베이트라히아", "PS", "beit lahia"),
    ("Beit Hanoun", "베이트하눈", "PS", "beit hanoun"),
    ("West Bank", "요르단강 서안", "PS", "west bank"),
    ("Jenin", "제닌", "PS", "jenin"),
    ("Nablus", "나블루스", "PS", "nablus"),
    ("Hebron", "헤브론", "PS", "hebron"),
    ("Ramallah", "라말라", "PS", "ramallah"),
    ("Tulkarm", "툴카름", "PS", "tulkarm"),
    ("Bethlehem", "베들레헴", "PS", "bethlehem"),
    ("Qalqilya", "칼킬리야", "PS", "qalqilya"),
    ("Masafer Yatta", "마사페르야타", "PS", "masafer yatta"),
    ("Halhul", "할훌", "PS", "halhul"),
    # 레바논 (Tripoli 는 리비아와 겹쳐 뺌)
    ("Beirut", "베이루트", "LB", "beirut"),
    ("Tyre", "티레", "LB", "tyre"),
    ("Sidon", "시돈", "LB", "sidon"),
    ("Nabatieh", "나바티예", "LB", "nabatieh", "nabatiyeh"),
    ("Baalbek", "바알베크", "LB", "baalbek"),
    ("Bekaa Valley", "베카 계곡", "LB", "bekaa valley", "bekaa", "beqaa"),
    ("Dahiyeh", "다히예", "LB", "dahiyeh", "dahieh"),
    # 시리아
    ("Damascus", "다마스쿠스", "SY", "damascus"),
    ("Aleppo", "알레포", "SY", "aleppo"),
    ("Homs", "홈스", "SY", "homs"),
    ("Hama", "하마", "SY", "hama"),
    ("Idlib", "이들리브", "SY", "idlib"),
    ("Latakia", "라타키아", "SY", "latakia"),
    ("Tartus", "타르투스", "SY", "tartus"),
    ("Deir ez-Zor", "데이르에즈조르", "SY", "deir ez-zor", "deir ezzor", "deir el-zour", "deir al-zour"),
    ("Raqqa", "락까", "SY", "raqqa"),
    ("Daraa", "다라", "SY", "daraa", "deraa"),
    ("Suwayda", "스웨이다", "SY", "suwayda", "sweida", "suweida"),
    ("Hasakah", "하사카", "SY", "hasakah", "hasaka"),
    ("Qamishli", "카미실리", "SY", "qamishli"),
    ("Quneitra", "쿠네이트라", "SY", "quneitra"),
    ("Palmyra", "팔미라", "SY", "palmyra"),
    # 이라크
    ("Baghdad", "바그다드", "IQ", "baghdad"),
    ("Basra", "바스라", "IQ", "basra"),
    ("Mosul", "모술", "IQ", "mosul"),
    ("Erbil", "에르빌", "IQ", "erbil", "irbil"),
    ("Kirkuk", "키르쿠크", "IQ", "kirkuk"),
    ("Fallujah", "팔루자", "IQ", "fallujah"),
    ("Najaf", "나자프", "IQ", "najaf"),
    ("Karbala", "카르발라", "IQ", "karbala"),
    ("Sulaymaniyah", "술라이마니야", "IQ", "sulaymaniyah"),
    # 이란
    ("Tehran", "테헤란", "IR", "tehran"),
    ("Isfahan", "이스파한", "IR", "isfahan", "esfahan"),
    ("Shiraz", "시라즈", "IR", "shiraz"),
    ("Mashhad", "마슈하드", "IR", "mashhad"),
    ("Tabriz", "타브리즈", "IR", "tabriz"),
    ("Ahvaz", "아와즈", "IR", "ahvaz", "ahwaz"),
    ("Bushehr", "부셰르", "IR", "bushehr"),
    ("Bandar Abbas", "반다르아바스", "IR", "bandar abbas"),
    ("Natanz", "나탄즈", "IR", "natanz"),
    ("Fordow", "포르도", "IR", "fordow", "fordo"),
    ("Kharg Island", "하르그섬", "IR", "kharg island", "kharg"),
    ("Qom", "콤", "IR", "qom"),
    ("Kerman", "케르만", "IR", "kerman"),
    ("Zahedan", "자헤단", "IR", "zahedan"),
    ("Chabahar", "차바하르", "IR", "chabahar"),
    # 걸프·아라비아반도
    ("Riyadh", "리야드", "SA", "riyadh"),
    ("Jeddah", "제다", "SA", "jeddah", "jidda"),
    ("Mecca", "메카", "SA", "mecca", "makkah"),
    ("Doha", "도하", "QA", "doha"),
    ("Abu Dhabi", "아부다비", "AE", "abu dhabi"),
    ("Dubai", "두바이", "AE", "dubai"),
    ("Manama", "마나마", "BH", "manama"),
    ("Kuwait City", "쿠웨이트시티", "KW", "kuwait city"),
    ("Muscat", "무스카트", "OM", "muscat"),
    ("Sanaa", "사나", "YE", "sanaa", "sana'a", "sana’a"),
    ("Aden", "아덴", "YE", "aden"),
    ("Hodeidah", "호데이다", "YE", "hodeidah", "hudaydah", "hodeida"),
    ("Marib", "마리브", "YE", "marib"),
    ("Taiz", "타이즈", "YE", "taiz"),
    ("Saada", "사다", "YE", "saada"),
    ("Amman", "암만", "JO", "amman"),
    # 이집트·튀르키예
    ("Cairo", "카이로", "EG", "cairo"),
    ("Sinai", "시나이반도", "EG", "sinai"),
    ("Suez Canal", "수에즈 운하", "EG", "suez canal"),
    ("Ankara", "앙카라", "TR", "ankara"),
    ("Istanbul", "이스탄불", "TR", "istanbul"),
    ("Izmir", "이즈미르", "TR", "izmir"),
    ("Gaziantep", "가지안테프", "TR", "gaziantep"),
    ("Diyarbakir", "디야르바키르", "TR", "diyarbakir", "diyarbakır"),
    ("Akkuyu", "아쿠유", "TR", "akkuyu"),
    ("Incirlik", "인지를리크", "TR", "incirlik"),
    ("Bosphorus", "보스포루스 해협", "TR", "bosphorus", "bosporus"),
    # 아프리카
    ("Khartoum", "하르툼", "SD", "khartoum"),
    ("Omdurman", "옴두르만", "SD", "omdurman"),
    ("Port Sudan", "포트수단", "SD", "port sudan"),
    ("El Fasher", "엘파셰르", "SD", "el fasher", "el-fasher", "al-fashir", "el fashir"),
    ("Nyala", "니알라", "SD", "nyala"),
    ("El Obeid", "엘오베이드", "SD", "el obeid", "el-obeid"),
    ("Darfur", "다르푸르", "SD", "darfur"),
    ("Kordofan", "코르도판", "SD", "kordofan"),
    ("Addis Ababa", "아디스아바바", "ET", "addis ababa"),
    ("Tigray", "티그라이", "ET", "tigray"),
    ("Mekelle", "메켈레", "ET", "mekelle"),
    ("Amhara", "암하라", "ET", "amhara"),
    ("Mogadishu", "모가디슈", "SO", "mogadishu"),
    ("Nairobi", "나이로비", "KE", "nairobi"),
    ("Mombasa", "몸바사", "KE", "mombasa"),
    ("Goma", "고마", "CD", "goma"),
    ("Kinshasa", "킨샤사", "CD", "kinshasa"),
    ("Lagos", "라고스", "NG", "lagos"),
    ("Abuja", "아부자", "NG", "abuja"),
    ("Maiduguri", "마이두구리", "NG", "maiduguri"),
    ("Borno", "보르노", "NG", "borno"),
    ("Benghazi", "벵가지", "LY", "benghazi"),
    ("Tunis", "튀니스", "TN", "tunis"),
    ("Algiers", "알제", "DZ", "algiers"),
    ("Bamako", "바마코", "ML", "bamako"),
    ("Niamey", "니아메", "NE", "niamey"),
    ("Ouagadougou", "와가두구", "BF", "ouagadougou"),
    ("Kampala", "캄팔라", "UG", "kampala"),
    ("Juba", "주바", "SS", "juba"),
    ("Johannesburg", "요하네스버그", "ZA", "johannesburg"),
    ("Cape Town", "케이프타운", "ZA", "cape town"),
    ("Harare", "하라레", "ZW", "harare"),
    ("Abidjan", "아비장", "CI", "abidjan"),
    ("Dakar", "다카르", "SN", "dakar"),
    ("Accra", "아크라", "GH", "accra"),
    ("Cotonou", "코토누", "BJ", "cotonou"),
    # 남·중앙아시아 (카슈미르는 _DISPUTED)
    ("Kabul", "카불", "AF", "kabul"),
    ("Kandahar", "칸다하르", "AF", "kandahar"),
    ("Herat", "헤라트", "AF", "herat"),
    ("Khost", "호스트", "AF", "khost"),
    ("Paktika", "팍티카", "AF", "paktika"),
    ("Islamabad", "이슬라마바드", "PK", "islamabad"),
    ("Karachi", "카라치", "PK", "karachi"),
    ("Lahore", "라호르", "PK", "lahore"),
    ("Peshawar", "페샤와르", "PK", "peshawar"),
    ("Quetta", "퀘타", "PK", "quetta"),
    ("Balochistan", "발루치스탄", "PK", "balochistan", "baluchistan"),
    ("Khyber Pakhtunkhwa", "카이베르파크툰크와", "PK", "khyber pakhtunkhwa"),
    ("Waziristan", "와지리스탄", "PK", "waziristan"),
    ("Bajaur", "바자우르", "PK", "bajaur"),
    ("Sindh", "신드", "PK", "sindh"),
    ("New Delhi", "뉴델리", "IN", "new delhi"),
    ("Delhi", "델리", "IN", "delhi"),
    ("Mumbai", "뭄바이", "IN", "mumbai"),
    ("Manipur", "마니푸르", "IN", "manipur"),
    ("Kathmandu", "카트만두", "NP", "kathmandu"),
    ("Dhaka", "다카", "BD", "dhaka"),
    ("Colombo", "콜롬보", "LK", "colombo"),
    # 동아시아
    ("Beijing", "베이징", "CN", "beijing"),
    ("Shanghai", "상하이", "CN", "shanghai"),
    ("Guangzhou", "광저우", "CN", "guangzhou"),
    ("Hong Kong", "홍콩", "CN", "hong kong"),
    ("Xinjiang", "신장", "CN", "xinjiang"),
    ("Tibet", "티베트", "CN", "tibet"),
    ("Taipei", "타이베이", "TW", "taipei"),
    ("Tokyo", "도쿄", "JP", "tokyo"),
    ("Osaka", "오사카", "JP", "osaka"),
    ("Okinawa", "오키나와", "JP", "okinawa"),
    ("Fukushima", "후쿠시마", "JP", "fukushima"),
    ("Seoul", "서울", "KR", "seoul"),
    ("Busan", "부산", "KR", "busan"),
    ("Pyongyang", "평양", "KP", "pyongyang"),
    ("Ulaanbaatar", "울란바토르", "MN", "ulaanbaatar", "ulan bator"),
    # 동남아시아
    ("Yangon", "양곤", "MM", "yangon", "rangoon"),
    ("Naypyidaw", "네피도", "MM", "naypyidaw", "naypyitaw", "nay pyi taw"),
    ("Mandalay", "만달레이", "MM", "mandalay"),
    ("Rakhine", "라카인", "MM", "rakhine"),
    ("Sagaing", "사가잉", "MM", "sagaing"),
    ("Kachin", "카친", "MM", "kachin"),
    ("Bangkok", "방콕", "TH", "bangkok"),
    ("Manila", "마닐라", "PH", "manila"),
    ("Mindanao", "민다나오", "PH", "mindanao"),
    ("Hanoi", "하노이", "VN", "hanoi"),
    ("Jakarta", "자카르타", "ID", "jakarta"),
    ("Phnom Penh", "프놈펜", "KH", "phnom penh"),
    ("Kuala Lumpur", "쿠알라룸푸르", "MY", "kuala lumpur"),
    # 유럽
    ("Brussels", "브뤼셀", "BE", "brussels"),
    ("The Hague", "헤이그", "NL", "the hague"),
    ("Amsterdam", "암스테르담", "NL", "amsterdam"),
    ("Geneva", "제네바", "CH", "geneva"),
    ("Davos", "다보스", "CH", "davos"),
    ("Vienna", "빈", "AT", "vienna"),
    ("Berlin", "베를린", "DE", "berlin"),
    ("Munich", "뮌헨", "DE", "munich"),
    ("Frankfurt", "프랑크푸르트", "DE", "frankfurt"),
    ("Paris", "파리", "FR", "paris"),
    ("Strasbourg", "스트라스부르", "FR", "strasbourg"),
    ("London", "런던", "GB", "london"),
    ("Manchester", "맨체스터", "GB", "manchester"),
    ("Belfast", "벨파스트", "GB", "belfast"),
    ("Edinburgh", "에든버러", "GB", "edinburgh"),
    ("Rome", "로마", "IT", "rome"),
    ("Milan", "밀라노", "IT", "milan"),
    ("Madrid", "마드리드", "ES", "madrid"),
    ("Barcelona", "바르셀로나", "ES", "barcelona"),
    ("Lisbon", "리스본", "PT", "lisbon"),
    ("Athens", "아테네", "GR", "athens"),
    ("Warsaw", "바르샤바", "PL", "warsaw"),
    ("Rzeszow", "제슈프", "PL", "rzeszow", "rzeszów"),
    ("Prague", "프라하", "CZ", "prague"),
    ("Budapest", "부다페스트", "HU", "budapest"),
    ("Bucharest", "부쿠레슈티", "RO", "bucharest"),
    ("Belgrade", "베오그라드", "RS", "belgrade"),
    ("Zagreb", "자그레브", "HR", "zagreb"),
    ("Sarajevo", "사라예보", "BA", "sarajevo"),
    ("Pristina", "프리슈티나", "XK", "pristina", "prishtina"),
    ("Vilnius", "빌뉴스", "LT", "vilnius"),
    ("Riga", "리가", "LV", "riga"),
    ("Tallinn", "탈린", "EE", "tallinn"),
    ("Helsinki", "헬싱키", "FI", "helsinki"),
    ("Stockholm", "스톡홀름", "SE", "stockholm"),
    ("Oslo", "오슬로", "NO", "oslo"),
    ("Copenhagen", "코펜하겐", "DK", "copenhagen"),
    ("Dublin", "더블린", "IE", "dublin"),
    ("Reykjavik", "레이캬비크", "IS", "reykjavik"),
    # 아메리카
    ("Washington, D.C.", "워싱턴 D.C.", "US", "washington, d.c.", "washington d.c.", "washington dc"),
    ("New York", "뉴욕", "US", "new york"),
    ("Los Angeles", "로스앤젤레스", "US", "los angeles"),
    ("Chicago", "시카고", "US", "chicago"),
    ("San Francisco", "샌프란시스코", "US", "san francisco"),
    ("Miami", "마이애미", "US", "miami"),
    ("Boston", "보스턴", "US", "boston"),
    ("Houston", "휴스턴", "US", "houston"),
    ("Dallas", "댈러스", "US", "dallas"),
    ("Atlanta", "애틀랜타", "US", "atlanta"),
    ("Seattle", "시애틀", "US", "seattle"),
    ("Philadelphia", "필라델피아", "US", "philadelphia"),
    ("Minneapolis", "미니애폴리스", "US", "minneapolis"),
    ("Detroit", "디트로이트", "US", "detroit"),
    ("Denver", "덴버", "US", "denver"),
    ("California", "캘리포니아", "US", "california"),
    ("Texas", "텍사스", "US", "texas"),
    ("Florida", "플로리다", "US", "florida"),
    ("Arizona", "애리조나", "US", "arizona"),
    ("Ohio", "오하이오", "US", "ohio"),
    ("Michigan", "미시간", "US", "michigan"),
    ("Minnesota", "미네소타", "US", "minnesota"),
    ("Illinois", "일리노이", "US", "illinois"),
    ("Alaska", "알래스카", "US", "alaska"),
    ("Hawaii", "하와이", "US", "hawaii"),
    ("Ottawa", "오타와", "CA", "ottawa"),
    ("Toronto", "토론토", "CA", "toronto"),
    ("Montreal", "몬트리올", "CA", "montreal"),
    ("Vancouver", "밴쿠버", "CA", "vancouver"),
    ("Mexico City", "멕시코시티", "MX", "mexico city"),
    ("Sinaloa", "시날로아", "MX", "sinaloa"),
    ("Jalisco", "할리스코", "MX", "jalisco"),
    ("Tijuana", "티후아나", "MX", "tijuana"),
    ("Havana", "아바나", "CU", "havana"),
    ("Port-au-Prince", "포르토프랭스", "HT", "port-au-prince"),
    ("Caracas", "카라카스", "VE", "caracas"),
    ("Bogota", "보고타", "CO", "bogota", "bogotá"),
    ("Medellin", "메데인", "CO", "medellin", "medellín"),
    ("Lima", "리마", "PE", "lima"),
    ("Quito", "키토", "EC", "quito"),
    ("Buenos Aires", "부에노스아이레스", "AR", "buenos aires"),
    ("Brasilia", "브라질리아", "BR", "brasilia", "brasília"),
    ("Rio de Janeiro", "리우데자네이루", "BR", "rio de janeiro"),
    ("Sao Paulo", "상파울루", "BR", "sao paulo", "são paulo"),
    ("Managua", "마나과", "NI", "managua"),
    ("Tegucigalpa", "테구시갈파", "HN", "tegucigalpa"),
    # 오세아니아
    ("Sydney", "시드니", "AU", "sydney"),
    ("Melbourne", "멜버른", "AU", "melbourne"),
    ("Canberra", "캔버라", "AU", "canberra"),
    ("Queensland", "퀸즐랜드", "AU", "queensland"),
    ("Auckland", "오클랜드", "NZ", "auckland"),
    ("Wellington", "웰링턴", "NZ", "wellington"),
)

# 바다·해협: 어느 한 나라 것이 아니라 나라를 붙이지 않는다.
# Sea of Japan / East Sea 는 제목에 쓰인 이름 그대로 보여 준다(한국어는 둘 다 "동해").
_WATERS: tuple[tuple[str, ...], ...] = (
    ("Strait of Hormuz", "호르무즈 해협", "strait of hormuz", "hormuz strait", "hormuz"),
    ("Persian Gulf", "페르시아만", "persian gulf"),
    ("Gulf of Oman", "오만만", "gulf of oman"),
    ("Red Sea", "홍해", "red sea"),
    ("Bab el-Mandeb", "바브엘만데브 해협", "bab el-mandeb", "bab al-mandab", "bab el mandeb"),
    ("Gulf of Aden", "아덴만", "gulf of aden"),
    ("Arabian Sea", "아라비아해", "arabian sea"),
    ("Black Sea", "흑해", "black sea"),
    ("Sea of Azov", "아조프해", "sea of azov", "azov sea"),
    ("Kerch Strait", "케르치 해협", "kerch strait", "strait of kerch"),
    ("Baltic Sea", "발트해", "baltic sea"),
    ("North Sea", "북해", "north sea"),
    ("Mediterranean", "지중해", "mediterranean sea", "mediterranean"),
    ("English Channel", "영국 해협", "english channel"),
    ("South China Sea", "남중국해", "south china sea"),
    ("East China Sea", "동중국해", "east china sea"),
    ("Taiwan Strait", "대만 해협", "taiwan strait"),
    ("Yellow Sea", "황해", "yellow sea"),
    ("East Sea", "동해", "east sea"),
    ("Sea of Japan", "동해", "sea of japan"),
    ("Strait of Malacca", "말라카 해협", "strait of malacca", "malacca strait"),
    ("Gulf of Guinea", "기니만", "gulf of guinea"),
    ("Gulf of Mexico", "멕시코만", "gulf of mexico"),
    ("Gulf of America", "멕시코만", "gulf of america"),
    ("Caribbean Sea", "카리브해", "caribbean sea"),
)

# 주권 분쟁 중인 곳: 나라를 붙이면 한쪽 편을 들게 되어 지명만 쓴다.
# (러시아가 2022년에 병합을 선언한 도네츠크·자포리자 등은 유엔 결의대로 우크라이나로 둔다.
#  크림반도는 이름 자체로 널리 쓰이고 병합 주장이 2014년부터 굳어져 있어 지명만 쓴다.)
_DISPUTED: tuple[tuple[str, ...], ...] = (
    ("Crimea", "크림반도", "crimean peninsula", "crimea"),
    ("Sevastopol", "세바스토폴", "sevastopol"),
    ("Simferopol", "심페로폴", "simferopol"),
    ("Feodosia", "페오도시야", "feodosia", "feodosiya"),
    ("Kerch", "케르치", "kerch"),
    ("Golan Heights", "골란고원", "golan heights"),
    ("Jerusalem", "예루살렘", "jerusalem"),
    ("East Jerusalem", "동예루살렘", "east jerusalem"),
    ("Kashmir", "카슈미르", "kashmir"),
    ("Jammu and Kashmir", "잠무카슈미르", "jammu and kashmir", "jammu & kashmir", "jammu kashmir"),
    ("Western Sahara", "서사하라", "western sahara"),
    ("Kuril Islands", "쿠릴 열도", "kuril islands", "kurile islands", "kurils"),
    ("Abkhazia", "압하지야", "abkhazia"),
    ("South Ossetia", "남오세티야", "south ossetia"),
    ("Transnistria", "트란스니스트리아", "transnistria"),
    ("Spratly Islands", "스프래틀리 군도", "spratly islands", "spratlys"),
    ("Paracel Islands", "파라셀 군도", "paracel islands", "paracels"),
    ("Senkaku Islands", "센카쿠 열도", "senkaku islands", "senkakus"),
    ("Diaoyu Islands", "댜오위다오", "diaoyu islands"),
)

# 표기용 영어 나라 이름. 화면(Intl.DisplayNames)과 같게 두되, 길거나 어색한 것만 짧게.
# 지명 사전에 나오는 나라만 있으면 된다. 없는 코드는 코드 그대로 쓴다.
COUNTRY_NAME_EN: dict[str, str] = {
    "AE": "United Arab Emirates", "AF": "Afghanistan", "AM": "Armenia", "AR": "Argentina", "AT": "Austria",
    "AU": "Australia", "AZ": "Azerbaijan", "BA": "Bosnia and Herzegovina", "BD": "Bangladesh", "BE": "Belgium",
    "BF": "Burkina Faso", "BH": "Bahrain", "BJ": "Benin", "BR": "Brazil", "BY": "Belarus", "CA": "Canada",
    "CD": "DR Congo", "CH": "Switzerland", "CI": "Côte d’Ivoire", "CN": "China", "CO": "Colombia", "CU": "Cuba",
    "CZ": "Czechia", "DE": "Germany", "DK": "Denmark", "DZ": "Algeria", "EC": "Ecuador", "EE": "Estonia",
    "EG": "Egypt", "ES": "Spain", "ET": "Ethiopia", "FI": "Finland", "FR": "France", "GB": "United Kingdom",
    "GE": "Georgia", "GH": "Ghana", "GR": "Greece", "HN": "Honduras", "HR": "Croatia", "HT": "Haiti",
    "HU": "Hungary", "ID": "Indonesia", "IE": "Ireland", "IL": "Israel", "IN": "India", "IQ": "Iraq", "IR": "Iran",
    "IS": "Iceland", "IT": "Italy", "JO": "Jordan", "JP": "Japan", "KE": "Kenya", "KH": "Cambodia",
    "KP": "North Korea", "KR": "South Korea", "KW": "Kuwait", "LB": "Lebanon", "LK": "Sri Lanka",
    "LT": "Lithuania", "LV": "Latvia", "LY": "Libya", "MD": "Moldova", "ML": "Mali", "MM": "Myanmar",
    "MN": "Mongolia", "MX": "Mexico", "MY": "Malaysia", "NE": "Niger", "NG": "Nigeria", "NI": "Nicaragua",
    "NL": "Netherlands", "NO": "Norway", "NP": "Nepal", "NZ": "New Zealand", "OM": "Oman", "PE": "Peru",
    "PH": "Philippines", "PK": "Pakistan", "PL": "Poland", "PS": "Palestine", "PT": "Portugal", "QA": "Qatar",
    "RO": "Romania", "RS": "Serbia", "RU": "Russia", "SA": "Saudi Arabia", "SD": "Sudan", "SE": "Sweden",
    "SN": "Senegal", "SO": "Somalia", "SS": "South Sudan", "SY": "Syria", "TH": "Thailand", "TN": "Tunisia",
    "TR": "Türkiye", "TW": "Taiwan", "UA": "Ukraine", "UG": "Uganda", "US": "United States", "VE": "Venezuela",
    "VN": "Vietnam", "XK": "Kosovo", "YE": "Yemen", "ZA": "South Africa", "ZW": "Zimbabwe",
}

# 정부를 뜻하는 수도 이름 걸러내기: "Moscow says", "Kyiv warns", "Beijing’s response …" 의 's 뒤 동사까지
_REPORTING_VERBS = (
    "says|said|say|warns|warned|accuses|accused|denies|denied|claims|claimed|urges|urged|condemns|condemned|"
    "rejects|rejected|blames|blamed|vows|vowed|threatens|threatened|insists|insisted|responds|responded|"
    "announces|announced|confirms|confirmed|demands|demanded|slams|slammed|tells|told|calls|called|"
    "dismisses|dismissed|reacts|reacted|signals|signaled|signalled|hits back|pledges|pledged|wants|seeks|sought|"
    "summons|summoned|expels|expelled|vetoes|vetoed|believes|fears|hopes|"
    "welcomes|welcomed|criticizes|criticises|criticized|criticised|retaliates|retaliated"
)
_METONYM_AFTER = re.compile(r"^(?:\s*['’]s)?\s+(?:" + _REPORTING_VERBS + r")\b", re.IGNORECASE)
_HYPHEN_AFTER = re.compile(r"^[-‑–]\w")  # Iran-backed, Kyiv-based, Moscow-led …
# 지명이 들어간 조약·협정 이름: "Geneva Conventions", "Minsk agreements", "Oslo Accords", "Paris Agreement"
_TREATY_AFTER = re.compile(r"^\s+(?:conventions?|agreements?|accords?|protocols?|format|declaration|charter)\b", re.IGNORECASE)
# 매체 이름 속 지명: "The Jerusalem Post", "Kyiv Independent", "Tehran Times", "New York Times" …
# 대문자로 시작하는 낱말만 본다("Gaza now faces …" 의 now 는 매체가 아님).
_OUTLET_AFTER = re.compile(
    r"^\s+(?:Post|Times|Independent|Herald|Tribune|Today|Globe|Star|Chronicle|Gazette|Journal|Daily|"
    r"Morning|Free Press|Insider|Now|Review|Observer|Telegraph|Standard|Courier|Sun|Shimbun|Bulletin|"
    r"Express|Inquirer)\b"
)
# 바로 앞이 이런 말이면 정부 뜻: "talks with Beijing", "pressure on Moscow", "envoy to Tehran"
_METONYM_BEFORE = re.compile(
    r"\b(?:with|pressure on|sanctions on|sanctions against|envoy to|ambassador to|embassy in)\s+$", re.IGNORECASE)
# 다른 나라 지명은 "그곳에서 일어났다"고 읽히는 자리에서만 장소로 쓴다:
# 바로 앞이 in/at/on/near/targeting/outskirts of … (사이에 the 와 한 단어까지 허용:
# "in the Belgrade explosions", "in northern Gaza", "on capital Kyiv").
# 제목 맨 앞은 안 된다. "Shanghai Vice Mayor Visits Taiwan", "Pyongyang intends to …" 처럼
# 사람·정부를 꾸미는 말인 경우가 많았다(운영 데이터 1,024건 확인, 2026-12-16).
# 예) "Houthi Strikes on Saudi Arabia Claimed After Aden Attack"(사우디 기사) 의 Aden 은 장소로 안 씀.
_LOCATIVE_BEFORE = re.compile(
    r"(?:\b(?:in|at|near|on|onto|into|over|off|outside|across|around|inside|throughout|"
    r"toward|towards|targeting|targets|targeted|from|to|of|hit|hits|struck|strikes?|bombs?|bombed|bombing|"
    r"shell(?:s|ed|ing)?|attacks?|attacked|raids?|raided|visits?|visited|reaches|reached|enters?|entered)"
    r"\s+(?:the\s+)?(?:[\w’'-]+\s+)?)$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class _Entry:
    name: str
    name_ko: str
    country_code: Optional[str]  # None = 바다·해협 또는 주권 분쟁 지역


@dataclass(frozen=True)
class PlaceLabel:
    """화면·메일·알림에 붙이는 장소 표기."""

    name: Optional[str]           # 도시·지역·바다 (영어). 제목에 지명이 없으면 None
    name_ko: Optional[str]
    country_code: Optional[str]   # name 이 실제로 속한 나라. 바다·분쟁 지역·지명 없음이면 None
    label: Optional[str]          # 바로 쓰는 영어 표기: "Brussels, Belgium" / "Strait of Hormuz" / "Ukraine"
    abroad: bool                  # 장소의 나라가 기사 나라(country_code)와 다름


@lru_cache(maxsize=1)
def _index() -> tuple[dict[str, _Entry], re.Pattern[str]]:
    entries: dict[str, _Entry] = {}

    def add(name: str, name_ko: str, cc: Optional[str], aliases: tuple[str, ...]) -> None:
        e = _Entry(name, name_ko, cc)
        for a in aliases:
            if a in entries and entries[a] != e:
                raise ValueError(f"place_label: 지명 '{a}' 가 두 번 등록됨")
            entries[a] = e

    for row in _CITIES:
        add(row[0], row[1], row[2], row[3:])
    for row in _WATERS + _DISPUTED:
        add(row[0], row[1], None, row[2:])
    alt = "|".join(re.escape(a) for a in sorted(entries, key=len, reverse=True))
    # 앞뒤가 글자가 아니어야 한다(“Kyiv's”, “Kyiv,” 는 됨 / “Kyivstar” 는 안 됨)
    pattern = re.compile(r"(?<![\w])(" + alt + r")(?![\w])", re.IGNORECASE)
    return entries, pattern


def country_name_en(code: Optional[str]) -> Optional[str]:
    if not code:
        return None
    return COUNTRY_NAME_EN.get(code.upper(), code.upper())


def _is_metonym(title: str, start: int, end: int) -> bool:
    after = title[end:]
    if (_HYPHEN_AFTER.match(after) or _METONYM_AFTER.match(after) or _TREATY_AFTER.match(after)
            or _OUTLET_AFTER.match(after)):
        return True
    return bool(_METONYM_BEFORE.search(title[:start]))


# re.IGNORECASE 는 터키어 İ·ı, 긴 s(ſ), 켈빈 기호(K) 같은 글자도 i·s·k 와 같은 글자로 보고 맞춘다.
# 그런데 "İstanbul".lower() 는 "i̇stanbul"(i 뒤에 위 점 U+0307)이라 사전 열쇠 "istanbul" 과 달라진다.
# 12/17 운영: 제목에 "İstanbul" 이 든 이슈 2건의 /issues/{id} 가 KeyError 로 500. 목록(/issues)에 들어왔으면 목록 전체가 깨질 뻔했다.
_FOLD = str.maketrans({"\u0130": "i", "\u0131": "i", "\u017f": "s", "\u212a": "k", "\u212b": "\u00e5"})


def _entry_for(entries: dict[str, _Entry], word: str) -> Optional[_Entry]:
    return entries.get(word.lower()) or entries.get(word.translate(_FOLD).lower().replace("\u0307", ""))


def find_place(title: Optional[str], country_code: Optional[str] = None) -> Optional[_Entry]:
    """제목에서 장소 하나를 고른다.

    먼저 나온 곳을 쓰되, 정부 뜻으로 쓴 수도 이름은 건너뛰고, 기사 나라 밖 지명은
    "그곳에서 일어났다"고 읽히는 자리(_LOCATIVE_BEFORE)에 있을 때만 쓴다.
    """
    if not title:
        return None
    cc = (country_code or "").upper() or None
    entries, pattern = _index()
    for m in pattern.finditer(title):
        word = m.group(1)
        # 소문자로만 쓰인 일반 단어("tyre", "nice to") 는 지명이 아니다. 첫 글자가 대문자여야 함
        if not word[0].isupper():
            continue
        if _is_metonym(title, m.start(1), m.end(1)):
            continue
        e = _entry_for(entries, word)
        if e is None:  # 맞춘 글자를 사전 열쇠로 되돌리지 못하면 이 낱말은 건너뛴다(예전엔 여기서 500)
            continue
        foreign = e.country_code is not None and cc is not None and e.country_code != cc
        if foreign and not _LOCATIVE_BEFORE.search(title[: m.start(1)]):
            continue
        return e
    return None


@lru_cache(maxsize=8192)
def place_label(title: Optional[str], country_code: Optional[str]) -> PlaceLabel:
    """이슈 제목·기사 나라 → 장소 표기. 규칙은 이 파일 맨 위 설명.

    /issues 는 한 번에 400건까지 내보내고 제목은 잘 안 바뀌어서 결과를 기억해 둔다.
    """
    cc = (country_code or "").upper() or None
    e = find_place(title, cc)
    if e is None:
        return PlaceLabel(None, None, None, country_name_en(cc), False)
    if e.country_code is None:
        return PlaceLabel(e.name, e.name_ko, None, e.name, False)
    label = f"{e.name}, {country_name_en(e.country_code)}"
    return PlaceLabel(e.name, e.name_ko, e.country_code, label, bool(cc) and e.country_code != cc)
