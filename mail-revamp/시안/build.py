"""주간 편지(우주에서 보낸 편지) 3차 시안: 영어판·한국어판 HTML + 텍스트판.

콘셉트: 캐빈 W1에서 지구로 부친 항공우편. 봉투를 열면 편지지가 나오고, 편지지에는 사고 현장 사진(클립),
모눈종이 쪽지, 고무도장, 궤도 엽서(NASA 사진), 작은 인물 사진, 할 일 카드, 손글씨 인사·서명·추신이 붙어 있다.
정보(제목·숫자·출처·링크)는 전부 살아 있는 글자로 두고, 손으로 만든 물건만 그림으로 굽는다.

구성(다른 뉴스레터 조사 반영): 인사 → 이번 주 숫자 → 대표 기사(현장 사진·숫자 변화·확인 도장·출처)
→ 같은 사건 다른 제목 → 궤도 엽서 → 이번 주 다른 소식(사진 2장) → 다음 주 볼 것 → 맺음·추신·사진 출처.

사실은 2026-12-13 04:43~05:03 UTC 운영 서버(GET /issues, /issues/{id}, /public/weekly-summary)에서 읽은 데이터만 쓴다.
뉴스는 제목·링크·매체 이름만. 사진은 공공 저작물(NASA, 백악관)과 이용 허락(CC BY·CC BY-SA)이 있는 위키미디어 공용 사진만,
작가와 라이선스를 밝힌다. 기사에 실린 사진은 쓰지 않는다.
"""
import html
from pathlib import Path

OUT = Path(__file__).parent
SITE = "https://www.wewantpeace.live"
PAPER, INK, SUB, RULE, NIGHT = "#f3eee1", "#1c2127", "#4a4f55", "#cfc6b0", "#05080e"
NIGHT_INK, NIGHT_SUB = "#e9eef5", "#b9c2cc"
SERIF = "Georgia,'Times New Roman',serif"
SANS = "-apple-system,'Segoe UI',Arial,sans-serif"
MONO = "'Courier New',Courier,Menlo,monospace"
SERIF_KO = "Georgia,AppleMyungjo,'Noto Serif KR',Batang,serif"
SANS_KO = "'Apple SD Gothic Neo','Malgun Gothic','Noto Sans KR',sans-serif"

STORY = f"{SITE}/story/796562f6-74ae-4a46-9243-1e893a28c37d"
OUTLETS = [
    ("BBC World News", "BBC 월드 뉴스", "https://www.bbc.co.uk/news/articles/c6vg2xje8mz2o"),
    ("The New York Times", "뉴욕타임스", "https://www.nytimes.com/2026/12/12/world/europe/serbia-explosives-factory-disaster.html"),
    ("Danas (Serbia)", "다나스(세르비아)", "https://www.danas.rs/vesti/drustvo/direktor-fabrike-do-prve-eksplozije-doslo-u-objektu-t3-gde-se-susi-eksploziv/"),
]
# 같은 사건, 다른 제목: (매체, 나라 en, 나라 ko, 시각 UTC, 원제, 한국어 번역, 링크) 제목은 원문 그대로
HEADS = [
    ("Yonhap", "South Korea", "한국 연합뉴스", "07:33", "Hundreds injured in massive explosion at Serbian explosives factory",
     "세르비아 폭약 공장 대형 폭발로 수백 명 부상", "https://www.yna.co.kr/view/AKR20261212038900009"),
    ("Kyiv Post", "Ukraine", "우크라이나 키이우 포스트", "08:45", "Explosions at Serbia’s Prva Iskra Defense Plant Injure Over 600",
     "세르비아 프르바 이스크라 방산 공장 폭발로 600명 넘게 부상", "https://www.kyivpost.com/post/92780"),
    ("TASS", "Russia", "러시아 타스", "08:55", "Over 300 people hospitalized following defense plant blast in Serbia",
     "세르비아 방산 공장 폭발로 300명 넘게 입원", "https://tass.com/world/2234055"),
    ("France 24", "France", "프랑스 프랑스24", "19:24", "Accident or Sabotage? Serbia’s factory disaster",
     "사고인가 파괴 공작인가? 세르비아 공장 참사", "https://www.france24.com/en/tv-shows/spotlight/20261212-accident-or-sabotage-serbia-s-factory-disaster"),
]
CREDITS = [
    ("File photo, Prva Iskra, Barič, 2015: Bjoertvedt, CC BY 4.0, cropped", "자료 사진, 프르바 이스크라, 바리치, 2015: Bjoertvedt, CC BY 4.0, 일부 잘라 씀",
     "https://commons.wikimedia.org/wiki/File:Explosives_factory_Prva_Iskra_in_Bari%C4%8D_2015.jpg"),
    ("Belgrade from the ISS: NASA ISS034-E-61717, public domain", "국제우주정거장에서 본 베오그라드: NASA ISS034-E-61717, 공공 저작물",
     "https://images.nasa.gov/search?q=ISS034-E-61717"),
    ("Gadi Eisenkot: Yahav Trudler, CC BY-SA 3.0, cropped", "가디 아이젠코트: Yahav Trudler, CC BY-SA 3.0, 일부 잘라 씀",
     "https://commons.wikimedia.org/wiki/File:Gadi_Eisenkot_2_(cropped2).jpg"),
    ("Trump and Xi, Busan: The White House, public domain", "트럼프와 시진핑, 부산: 백악관, 공공 저작물",
     "https://commons.wikimedia.org/wiki/File:President_Donald_Trump_greets_Chinese_President_Xi_Jinping_before_a_bilateral_meeting_at_the_Gimhae_International_Airport_terminal_(54890669668).jpg"),
]

C = {
    "en": dict(
        lang="en", serif=SERIF, sans=SANS, bf=SERIF, body=(17, 27), h1=(30, 35),
        subject="Weekly letter No. 14: explosions near Belgrade, and 45 more verified stories",
        pre="Mina, this week 46 stories passed the three-outlet check. The biggest came from a factory town outside Belgrade.",
        top="Weekly letter · No. 14", view="View in browser", switch="한국어로 받기",
        env_alt="Airmail envelope from WeWantPeace, Cabin W1, postmarked 13 December 2026 at 07:00 UTC, addressed to Mina Park, Planet Earth",
        head=("WEEKLY LETTER No. 14", "CABIN W1 · SUN 13 DEC 2026"),
        dear_alt="Dear Mina,",
        open="This week 46 stories passed our three-outlet check. The biggest was a chain of explosions at a factory near Belgrade. Here is what we know, and when we knew it.",
        stampline="{m} min read · data as of 13 Dec, 05:02 UTC",
        three_t="This week in three lines",
        three=["Explosions at a Serbian explosives plant killed 11 and injured 1,772, by Friday evening's count.",
               "Former army chief Gadi Eisenkot is set to become Israel's prime minister.",
               "Trump will host Xi Jinping for dinner at the G20 summit in Miami."],
        whym=("Why it matters:", "Prva Iskra makes explosives for the defence industry, and houses sit right beside it. If investigators find sabotage, this becomes a security story, not only a disaster."),
        nums_t="This week in Cabin W1", nums_p="6 Dec to 13 Dec, 05:02 UTC",
        nums=[("22,590", "reports read", "last week 24,749"), ("8,025", "events grouped", "last week 9,526"), ("46", "verified by 3+ outlets", "of the top 400 events")],
        kicker="SERBIA · BARIČ · FRI 12 DEC",
        h1t="Explosions at an explosives factory near Belgrade kill 11",
        deck="Serbia has declared three days of mourning. Officials have not ruled out sabotage.",
        photo_alt="Clipped photo: the Prva Iskra explosives plant in Barič from the air, 2015, the Sava on the left. Photo by Bjoertvedt, CC BY 4.0, cropped. Handwritten note: the houses start just beyond the plant.",
        p1="The first blast hit building T3 at the Prva Iskra plant, where explosives are dried, the factory director told Danas. More detonations followed through the morning. Homes in Barič were damaged, and some will not be safe to live in, Danas reported.",
        p2="The injury count climbed all day as hospitals reported in: 300 in the morning, 1,772 by the evening. The death toll has stayed at 11 since early afternoon.",
        watch=("What to watch:", "whether investigators call it an accident or sabotage."),
        graph_alt="Hand-drawn chart of injured, as first reported on Friday 12 December (UTC): 300 at 07:30, 700 at 08:35, 1,000 at 12:01, 1,600 at 14:05, 1,772 at 18:36. Dead: 11, unchanged since 13:54.",
        stamp_alt="Red rubber stamp: Verified, 26 independent outlets, WWP desk, 13 December 2026",
        ver=("26 independent outlets reported this.", "First report: The Express Tribune, 03:47 UTC."),
        read="Read it from:",
        btn="Read the full story",
        heads_t="Same story, different headlines",
        heads_p="Four of the 26 outlets, in the order they published on Friday. The injury numbers differ because each was the count at that hour.",
        heads_note="TASS and Kyiv Post called it a defence plant. Yonhap called it an explosives factory. By evening France 24 was asking about sabotage.",
        pc_t="Postcard from orbit",
        pc_p="Each week we pick a NASA photo, taken from the space station, of the place in our lead story.",
        pc_alt="Postcard. Front: Belgrade seen from the International Space Station, NASA photo ISS034-E-61717, 5 March 2013, public domain. Back, handwritten: Belgrade from the station. Barič is about 25 km up the Sava, just outside this card.",
        also="Also this week",
        brief=[
            ("Israel.", "Former army chief Gadi Eisenkot is set to become prime minister after ousting Benjamin Netanyahu.", "20 outlets",
             ("polaIL", 140, 172, "Instant photo of Gadi Eisenkot, June 2026", "File photo, June 2026. Yahav Trudler, CC BY-SA 3.0, cropped")),
            ("Yemen.", "100 dead in clashes at besieged Taiz, military sources say.", "14 outlets", None),
            ("Ukraine.", "A car exploded in central Kyiv. Mayor Vitali Klitschko reported deaths.", "28 outlets", None),
            ("G20.", "Trump will host Xi Jinping for dinner at the end of the summit in Miami.", "12 outlets",
             ("printTX", 170, 148, "Photo of Donald Trump and Xi Jinping shaking hands in Busan, October 2025", "File photo, Oct 2025. The White House, public domain")),
            ("Japan.", "Tokyo unveils unprecedented defence spending. North Korea threatens Japanese bases.", "7 outlets", None),
        ],
        more="See all 46 verified stories",
        next_t="Next week, we're watching",
        nexts=[
            ("Miami.", "Trump and Xi at dinner after the G20 summit.", "12 outlets"),
            ("Israel.", "Whether Eisenkot can form a government as protests continue. Police arrested five protesters in Tel Aviv on Friday.", "11 outlets"),
            ("Serbia.", "What investigators say about the cause in Barič.", "26 outlets"),
        ],
        define="<b>Verified</b> means at least three independent outlets reported it. Fewer than three stays marked Unconfirmed.",
        sign_alt="See you next Sunday, the WWP crew",
        from_line="WeWantPeace, Cabin W1",
        ps_alt="P.S. Numbers in a breaking story keep moving. We write each one down with the time we saw it.",
        credit_t="Photos", credit_n="News: headlines and links only, from the outlets named. We do not use photos from news articles.",
        plate="WWP · WEEKLY LETTER · No. 14 · 2026-12-13",
        why="You're getting this because you asked for the weekly letter on wewantpeace.live.",
        links=("Email settings", "Unsubscribe", "Forward this letter", "한국어로 받기", "Report an error or add a source"),
    ),
    "ko": dict(
        lang="ko", serif=SERIF_KO, sans=SANS_KO, bf=SANS_KO, body=(16, 28), h1=(27, 35),
        subject="주간 편지 14호: 베오그라드 근교 공장 폭발 외 확인된 45건",
        pre="민아 님, 이번 주에는 46건이 매체 세 곳 확인을 통과했습니다. 가장 큰 소식은 베오그라드 근처 공장 마을에서 왔습니다.",
        top="주간 편지 · 14호", view="브라우저에서 보기", switch="Get it in English",
        env_alt="위원트피스 캐빈 W1에서 보낸 항공우편 봉투. 2026년 12월 13일 07:00 UTC 소인, 받는 사람 박민아 님, 지구",
        head=("주간 편지 14호", "CABIN W1 · 2026.12.13 (일)"),
        dear_alt="민아 님께,",
        open="이번 주에는 46건이 매체 세 곳 확인을 통과했습니다. 가장 큰 소식은 베오그라드 근처 공장에서 이어진 폭발입니다. 무엇을 언제 알게 됐는지 순서대로 적었습니다.",
        stampline="{m}분 읽기 · 데이터 기준 12월 13일 05:02 UTC",
        three_t="이번 주 세 줄",
        three=["세르비아 폭약 공장 연쇄 폭발로 11명이 숨지고 1,772명이 다쳤습니다(금요일 저녁 집계).",
               "가디 아이젠코트 전 참모총장이 이스라엘 총리에 오를 예정입니다.",
               "트럼프 대통령이 마이애미 G20 정상회의에서 시진핑 주석과 만찬을 엽니다."],
        whym=("왜 중요한가:", "프르바 이스크라는 방위산업용 폭약을 만드는 공장이고, 바로 옆에 주택가가 있습니다. 파괴 공작으로 밝혀지면 재난을 넘어 안보 문제가 됩니다."),
        nums_t="이번 주 캐빈 W1 집계", nums_p="12월 6일~13일, 05:02 UTC 기준",
        nums=[("22,590", "읽은 보도", "지난주 24,749"), ("8,025", "묶은 사건", "지난주 9,526"), ("46", "3곳 이상 확인", "상위 400개 사건 중")],
        kicker="세르비아 · 바리치 · 12월 12일(금)",
        h1t="베오그라드 근교 폭약 공장 연쇄 폭발, 11명 사망",
        deck="세르비아는 사흘간 애도 기간을 선포했습니다. 당국은 고의적인 파괴 공작 가능성도 배제하지 않았습니다.",
        photo_alt="클립으로 끼운 사진: 2015년 하늘에서 본 바리치의 프르바 이스크라 폭약 공장, 왼쪽은 사바강. 사진 Bjoertvedt, CC BY 4.0, 일부 잘라 씀. 손글씨 메모: 공장 바로 옆부터 주택가예요.",
        p1="프르바 이스크라 공장의 첫 폭발은 폭약을 말리는 T3동에서 일어났다고 공장장이 다나스에 밝혔습니다. 오전 내내 폭발이 이어졌습니다. 바리치의 집들도 부서져 일부는 다시 살기 어렵다고 다나스가 전했습니다.",
        p2="부상자 수는 병원 집계가 들어올 때마다 늘었습니다. 아침 300명에서 저녁 1,772명까지. 사망자는 오후 이른 시각부터 11명으로 그대로입니다.",
        watch=("앞으로 볼 것:", "수사 결과가 사고로 나올지, 파괴 공작으로 나올지."),
        graph_alt="손으로 그린 그래프. 12월 12일(금) 처음 보도된 부상자 수(UTC): 07:30 300명, 08:35 700명, 12:01 1,000명, 14:05 1,600명, 18:36 1,772명. 사망 11명, 13:54 이후 그대로.",
        stamp_alt="빨간 고무도장: 확인됨, 독립 매체 26곳, WWP, 2026.12.13",
        ver=("독립 매체 26곳이 보도했습니다.", "첫 보도: 익스프레스 트리뷴, 03:47 UTC."),
        read="원문으로 읽기:",
        btn="기사 전체 보기",
        heads_t="같은 사건, 다른 제목",
        heads_p="26곳 가운데 네 곳의 제목을 금요일에 올라온 순서대로 옮겼습니다. 부상자 수가 다른 건 그 시각의 집계였기 때문입니다.",
        heads_note="타스와 키이우 포스트는 ‘방산 공장’, 연합뉴스는 ‘폭약 공장’이라고 썼습니다. 저녁이 되자 프랑스24는 파괴 공작 가능성을 물었습니다.",
        pc_t="궤도 엽서",
        pc_p="매주 대표 기사가 일어난 곳을 국제우주정거장에서 찍은 NASA 사진 한 장으로 골라 보냅니다.",
        pc_alt="엽서. 앞면: 국제우주정거장에서 본 베오그라드, NASA 사진 ISS034-E-61717, 2013년 3월 5일, 공공 저작물. 뒷면 손글씨: 정거장에서 본 베오그라드예요. 바리치는 사바강 상류로 25km쯤, 이 엽서 바로 밖이에요.",
        also="이번 주 다른 소식",
        brief=[
            ("이스라엘.", "가디 아이젠코트 전 참모총장이 네타냐후 총리를 밀어내고 총리에 오를 예정입니다.", "매체 20곳",
             ("polaIL", 140, 172, "가디 아이젠코트 즉석 사진, 2026년 6월", "자료 사진(2026년 6월). Yahav Trudler, CC BY-SA 3.0, 일부 잘라 씀")),
            ("예멘.", "포위된 타이즈에서 충돌로 100명이 숨졌다고 군 소식통이 밝혔습니다.", "매체 14곳", None),
            ("우크라이나.", "키이우 도심에서 차량이 폭발했습니다. 클리치코 시장이 사망자 발생을 알렸습니다.", "매체 28곳", None),
            ("G20.", "트럼프 대통령이 마이애미 정상회의 끝에 시진핑 주석과 만찬을 엽니다.", "매체 12곳",
             ("printTX", 170, 148, "부산에서 악수하는 도널드 트럼프와 시진핑, 2025년 10월", "자료 사진(2025년 10월). 백악관, 공공 저작물")),
            ("일본.", "전례 없는 규모의 국방비를 발표했습니다. 북한은 일본 기지 타격을 위협했습니다.", "매체 7곳", None),
        ],
        more="이번 주 확인된 46건 모두 보기",
        next_t="다음 주에 지켜볼 것",
        nexts=[
            ("마이애미.", "G20 정상회의 뒤 트럼프·시진핑 만찬.", "매체 12곳"),
            ("이스라엘.", "시위 속에 아이젠코트가 정부를 꾸릴 수 있을지. 금요일 텔아비브에서 시위대 5명이 체포됐습니다.", "매체 11곳"),
            ("세르비아.", "바리치 폭발 원인에 대한 수사 발표.", "매체 26곳"),
        ],
        define="<b>확인됨</b>은 서로 독립된 매체 3곳 이상이 보도했다는 뜻입니다. 3곳이 안 되면 ‘확인 전’으로 둡니다.",
        sign_alt="다음 일요일에 또 쓸게요. WWP 승무원들",
        from_line="위원트피스, 캐빈 W1",
        ps_alt="추신. 속보의 숫자는 계속 바뀝니다. 그래서 숫자마다 본 시각을 같이 적어 둡니다.",
        credit_t="사진", credit_n="뉴스: 각 매체의 제목과 링크만 실었습니다. 기사에 실린 사진은 쓰지 않습니다.",
        plate="WWP · 주간 편지 · 14호 · 2026-12-13",
        why="wewantpeace.live에서 주간 편지 받기를 선택하셔서 보내 드립니다.",
        links=("메일 설정", "수신 거부", "이 편지 전달하기", "Get it in English", "오류 신고·출처 추가"),
    ),
}


def img(src, w, h, alt, cls="img", extra=""):
    return (f'<img class="{cls}" src="{src}" width="{w}" height="{h}" alt="{html.escape(alt)}" '
            f'style="display:block;width:{w}px;max-width:100%;height:auto;border:0;outline:none;font:14px {SANS};color:{SUB}{extra}">')


def bgi(src, pos):
    # 구김 겹침: 밑의 종이 타일이 비쳐 보이는 투명 PNG. 못 그리는 메일(Outlook)에선 그냥 생략됨
    return f"background-image:url({src});background-repeat:no-repeat;background-position:{pos};background-size:600px auto;"


def build(k):
    c = C[k]
    s, sans, bf = c["serif"], c["sans"], c["bf"]
    bs, bl = c["body"]
    hs, hl = c["h1"]
    keep = "word-break:keep-all;" if k == "ko" else ""
    a = lambda u, t, col=INK: f'<a href="{u}" style="color:{col};text-decoration:underline">{html.escape(t)}</a>'
    names = [o[1] if k == "ko" else o[0] for o in OUTLETS]
    src = " &nbsp;·&nbsp; ".join(a(o[2], n) for n, o in zip(names, OUTLETS))
    P = "padding-left:24px;padding-right:24px"
    h2 = lambda t: f'<div style="font:bold 21px/26px {s};color:{INK};{keep}">{html.escape(t)}</div>'
    sub = lambda t: f'<div style="margin-top:4px;font:14px/21px {sans};color:{SUB};{keep}">{html.escape(t)}</div>'

    three = "".join(
        f'<tr><td valign="top" width="26" style="width:26px;font:bold 14px/24px {MONO};color:{SUB}">{i + 1}.</td>'
        f'<td style="font:15px/24px {sans};color:{INK};{keep}">{html.escape(t)}</td></tr>'
        for i, t in enumerate(c["three"]))
    nums = "".join(
        f'<td class="nm" width="33%" valign="top" style="width:33%;padding:12px 8px 10px;{"border-left:1px solid " + RULE + ";" if i else ""}">'
        f'<div class="nmb" style="font:bold 26px/30px {MONO};color:{INK};white-space:nowrap">{v}</div>'
        f'<div style="margin-top:4px;font:bold 13px/17px {sans};color:{INK};{keep}">{html.escape(l)}</div>'
        f'<div style="margin-top:2px;font:12px/16px {MONO};color:{SUB};{keep}">{html.escape(n)}</div></td>'
        for i, (v, l, n) in enumerate(c["nums"]))

    heads = "".join(
        f'<tr><td style="padding:0 0 8px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'bgcolor="{"#f8f5ec" if i % 2 == 0 else "#efe9da"}" style="background:{"#f8f5ec" if i % 2 == 0 else "#efe9da"};border:1px solid #d6ccb4;border-bottom-color:#c4b99e"><tr>'
        f'<td style="padding:10px 14px 11px">'
        f'<div style="font:bold 11px/15px {MONO};letter-spacing:.06em;color:{SUB};{keep}">{html.escape(o if k == "en" else cko)}'
        f'{" · " + html.escape(cen) if k == "en" else ""} · <span style="white-space:nowrap">{t} UTC</span></div>'
        f'<div style="margin-top:3px;font:bold 17px/23px {SERIF};color:{INK}"><a href="{u}" style="color:{INK};text-decoration:none">“{html.escape(hd)}”</a></div>'
        + (f'<div style="margin-top:2px;font:14px/20px {sans};color:{SUB};{keep}">{html.escape(tko)}</div>' if k == "ko" else "")
        + '</td></tr></table></td></tr>'
        for i, (o, cen, cko, t, hd, tko, u) in enumerate(HEADS))

    def brief_row(x, y, n, ph):
        text = (f'<b>{html.escape(x)}</b> {html.escape(y)} '
                f'<span style="font:13px/{bl}px {MONO};color:{SUB};white-space:nowrap">{html.escape(n)}</span>')
        if not ph:
            return (f'<tr><td style="padding:12px 0;border-top:1px dashed {RULE};font:{bs}px/{bl}px {bf};color:{INK};{keep}">{text}</td></tr>')
        pid, w, h, alt, cr = ph
        return (f'<tr><td style="padding:12px 0;border-top:1px dashed {RULE}">'
                f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td class="ph" valign="top" width="{w}" style="width:{w}px;line-height:0">{img(f"img/{pid}.{k}.png", w, h, alt, cls="phi")}</td>'
                f'<td valign="top" style="padding-left:16px;font:{bs}px/{bl}px {bf};color:{INK};{keep}">{text}'
                f'<div style="margin-top:8px;font:12px/17px {sans};color:{SUB};{keep}">{html.escape(cr)}</div></td>'
                f'</tr></table></td></tr>')
    brief = "".join(brief_row(*b) for b in c["brief"])

    nexts = "".join(
        f'<tr><td style="padding:0 16px 0 18px;font:{bs}px/28px {bf};color:{INK};{keep}">'
        f'<b>{html.escape(x)}</b> {html.escape(y)} <span style="font:13px/28px {MONO};color:{SUB};white-space:nowrap">{html.escape(n)}</span></td></tr>'
        for x, y, n in c["nexts"])

    credits = "".join(
        f'<div style="font:12px/18px {sans};color:{SUB};{keep}">{a(u, en if k == "en" else ko, SUB)}</div>'
        for en, ko, u in CREDITS)
    links = " &nbsp;·&nbsp; ".join(f'<span style="white-space:nowrap">{a(f"{SITE}/settings/email", t, NIGHT_INK)}</span>' for t in c["links"])

    return f"""<!doctype html>
<html lang="{c['lang']}" xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light">
<title>{html.escape(c['subject'])}</title>
<style>
@media (max-width:620px){{
 .w{{width:100%!important}} .px{{padding-left:16px!important;padding-right:16px!important}}
 .h1{{font-size:25px!important;line-height:31px!important}}
 .col{{display:block!important;width:100%!important;padding:0!important}}
 .gph{{margin:4px auto 0!important;width:220px!important}}
 .img{{width:100%!important;height:auto!important}}
 .hd2{{display:none!important}}
 .nm{{padding:10px 4px 8px!important}} .nmb{{font-size:21px!important;line-height:25px!important}}
 .ph{{width:112px!important}} .phi{{width:112px!important;height:auto!important}}
}}
</style>
</head>
<body style="margin:0;padding:0;background:{NIGHT} url(img/stars.png);-webkit-text-size-adjust:100%">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:{NIGHT}">{html.escape(c['pre'])}&#8199;&#65279;&#847;&#8199;&#65279;&#847;&#8199;&#65279;&#847;&#8199;&#65279;&#847;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{NIGHT}" background="img/stars.png" style="background:{NIGHT} url(img/stars.png)">
<tr><td align="center" style="padding:0 0 24px">
<table role="presentation" class="w" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px">

<!-- 맨 위 줄 -->
<tr><td class="px" style="padding:16px 24px 12px">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
  <td style="font:12px/16px {sans};color:{NIGHT_SUB}">{html.escape(c['top'])}</td>
  <td align="right" style="font:12px/16px {sans};color:{NIGHT_SUB}">{a(SITE + '/letter/14', c['view'], NIGHT_SUB)} &nbsp;·&nbsp; {a(SITE + '/settings/email', c['switch'], NIGHT_SUB)}</td>
 </tr></table>
</td></tr>

<!-- 봉투 -->
<tr><td style="padding:0;line-height:0"><a href="{SITE}/letter/14">{img(f'img/env.{k}.png', 600, 292, c['env_alt'])}</a></td></tr>

<!-- 편지지 -->
<tr><td style="padding:10px 0 0">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{PAPER}" background="img/paper.jpg"
 style="background:{PAPER} url(img/paper.jpg);border-right:1px solid #b9ae94;border-bottom:2px solid #a89c80">
<tr><td style="padding:0;line-height:0">{img(f'img/strip.{k}.png', 600, 12, '')}</td></tr>

<!-- 편지 머리 + 인사 (오른쪽 위 모서리 구김) -->
<tr><td class="px" style="padding:22px 24px 0;{bgi('img/crumple-tr.png', 'right top')}">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-bottom:3px double {INK}"><tr>
  <td valign="bottom" style="padding:0 0 12px"><a href="{SITE}">{img('img/logo-dark.png', 170, 32, 'WeWantPeace', cls='')}</a></td>
  <td class="hd2" valign="bottom" align="right" style="padding:0 0 12px;font:bold 11px/16px {MONO};letter-spacing:.08em;color:{INK}">{html.escape(c['head'][0])}<br><span style="font-weight:normal;color:{SUB}">{html.escape(c['head'][1])}</span></td>
 </tr></table>
 <div style="padding:8px 0 0;font:12px/16px {MONO};color:{SUB};{keep}">{html.escape(c['stampline'].format(m=c['_min']))}</div>
 <div style="padding:18px 0 0;line-height:0">{img(f'img/dear.{k}.png', 290, 40, c['dear_alt'], cls='')}</div>
 <div style="padding:12px 0 0;font:{bs}px/{bl}px {bf};color:{INK};{keep}">{html.escape(c['open'])}</div>
</td></tr>

<!-- 이번 주 세 줄 -->
<tr><td class="px" style="padding:18px 24px 0">
 <div style="font:bold 11px/15px {MONO};letter-spacing:.08em;color:{INK};{keep}">{html.escape(c['three_t'])}</div>
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:6px">{three}</table>
</td></tr>

<!-- 이번 주 숫자 -->
<tr><td class="px" style="padding:22px 24px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-top:1px solid {INK};border-bottom:1px solid {INK}">
  <tr><td colspan="3" style="padding:9px 0 0;font:bold 11px/15px {MONO};letter-spacing:.08em;color:{INK};{keep}">{html.escape(c['nums_t'])} <span style="font-weight:normal;color:{SUB};white-space:nowrap">· {html.escape(c['nums_p'])}</span></td></tr>
  <tr>{nums}</tr>
 </table>
</td></tr>

<!-- 대표 기사 -->
<tr><td class="px" style="padding:28px 24px 0">
 <div style="font:bold 12px/16px {MONO};letter-spacing:.1em;color:{SUB}">{html.escape(c['kicker'])}</div>
 <h1 class="h1" style="margin:8px 0 0;font:bold {hs}px/{hl}px {s};color:{INK};letter-spacing:-.01em;{keep}">{html.escape(c['h1t'])}</h1>
 <p style="margin:10px 0 0;font:italic {bs}px/{bl - 2}px {s};color:{SUB};{keep}">{html.escape(c['deck'])}</p>
</td></tr>
<tr><td class="px" style="padding:12px 24px 0;line-height:0"><a href="{STORY}">{img(f'img/photo.{k}.png', 552, 530, c['photo_alt'])}</a></td></tr>
<tr><td class="px" style="padding:4px 24px 0;font:{bs}px/{bl}px {bf};color:{INK};{keep}">{html.escape(c['p1'])}
 <p style="margin:12px 0 0"><b>{html.escape(c['whym'][0])}</b> {html.escape(c['whym'][1])}</p></td></tr>
<tr><td style="padding:14px 0 0;line-height:0">{img('img/crease.png', 600, 10, '')}</td></tr>
<tr><td class="px" style="padding:8px 24px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
  <td class="col" valign="top" style="padding-right:18px;font:{bs}px/{bl}px {bf};color:{INK};{keep}">
   <p style="margin:0 0 14px">{html.escape(c['p2'])}</p>
   <p style="margin:0"><b>{html.escape(c['watch'][0])}</b> {html.escape(c['watch'][1])}</p>
  </td>
  <td class="col" valign="top" width="244" style="width:244px;line-height:0"><div class="gph" style="width:244px">{img(f'img/graph.{k}.png', 244, 280, c['graph_alt'], cls='')}</div></td>
 </tr></table>
</td></tr>

<!-- 확인 도장과 출처 -->
<tr><td class="px" style="padding:14px 24px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
  <td class="col" valign="middle" width="196" style="width:196px;line-height:0">{img(f'img/stampv.{k}.png', 196, 104, c['stamp_alt'], cls='')}</td>
  <td class="col" valign="middle" style="padding-left:12px;font:15px/23px {sans};color:{INK};{keep}">
   <b>{html.escape(c['ver'][0])}</b> <span style="color:{SUB}">{html.escape(c['ver'][1])}</span><br>
   <span style="color:{SUB}">{html.escape(c['read'])}</span> {src}
  </td>
 </tr></table>
</td></tr>

<!-- 같은 사건, 다른 제목 -->
<tr><td class="px" style="padding:26px 24px 0">
 {h2(c['heads_t'])}{sub(c['heads_p'])}
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:12px">{heads}</table>
 <div style="margin-top:4px;font:italic {bs}px/{bl}px {s};color:{INK};{keep}">{html.escape(c['heads_note'])}</div>
</td></tr>
<tr><td class="px" style="padding:18px 24px 28px">
 <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td bgcolor="{INK}" style="background:{INK};border-radius:2px">
  <a href="{STORY}" style="display:inline-block;padding:13px 22px;font:bold 15px/20px {sans};color:{PAPER};text-decoration:none">{html.escape(c['btn'])} &rarr;</a>
 </td></tr></table>
</td></tr>

<tr><td style="padding:0;line-height:0">{img('img/crease.png', 600, 10, '')}</td></tr>
<!-- 궤도 엽서 -->
<tr><td class="px" style="padding:20px 24px 0">{h2(c['pc_t'])}{sub(c['pc_p'])}</td></tr>
<tr><td class="px" style="padding:8px 24px 0;line-height:0">{img(f'img/postcard.{k}.png', 552, 338, c['pc_alt'])}</td></tr>

<!-- 이번 주 다른 소식 (오른쪽 가장자리 주름) -->
<tr><td class="px" style="padding:22px 24px 0;{bgi('img/crumple-r.png', 'right center')}">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-top:3px double {INK}">
  <tr><td style="padding:16px 0 6px">{h2(c['also'])}</td></tr>
  {brief}
  <tr><td style="padding:12px 0 0;border-top:1px dashed {RULE};font:bold 15px/20px {sans}">{a(SITE + '/letter/14#all', c['more'])}</td></tr>
 </table>
</td></tr>

<!-- 다음 주 볼 것: 줄 친 색인 카드 -->
<tr><td class="px" style="padding:26px 24px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#fbfaf4"
  style="background:#fbfaf4 url(img/ruled.png);border:1px solid #d8d0bc;border-right-color:#c9bfa6;border-bottom-color:#bfb498">
  <tr><td bgcolor="#fbfaf4" style="padding:10px 16px 6px 18px;height:24px;background:#fbfaf4;border-bottom:2px solid #d9938a;font:bold 18px/24px {s};color:{INK};{keep}">{html.escape(c['next_t'])}</td></tr>
  <tr><td style="height:14px;line-height:14px;font-size:0">&nbsp;</td></tr>
  {nexts}
  <tr><td style="height:12px;line-height:12px;font-size:0">&nbsp;</td></tr>
 </table>
</td></tr>
<tr><td class="px" style="padding:14px 24px 0;font:13px/20px {sans};color:{SUB};{keep}">{c['define']}</td></tr>

<tr><td style="padding:22px 0 0;line-height:0">{img('img/crease.png', 600, 10, '')}</td></tr>
<!-- 맺음 (왼쪽 아래 모서리 구김) -->
<tr><td class="px" style="padding:14px 24px 18px;{bgi('img/crumple-bl.png', 'left bottom')}">
 <div style="line-height:0">{img(f'img/sign.{k}.png', 270, 99, c['sign_alt'], cls='')}</div>
 <div style="padding:2px 0 0;font:12px/18px {MONO};letter-spacing:.06em;color:{SUB}">{html.escape(c['from_line'])}</div>
 <div style="padding:18px 0 18px;line-height:0">{img(f'img/ps.{k}.png', 552, 96, c['ps_alt'])}</div>
 <div style="font:bold 11px/16px {MONO};letter-spacing:.08em;color:{INK}">{html.escape(c['credit_t'])}</div>
 {credits}
 <div style="margin-top:6px;font:12px/18px {sans};color:{SUB};{keep}">{html.escape(c['credit_n'])}</div>
</td></tr>
<tr><td style="padding:0;line-height:0">{img(f'img/strip.{k}.png', 600, 12, '')}</td></tr>
</table>
</td></tr>

<!-- 바닥 -->
<tr><td class="px" style="padding:26px 24px 30px">
 <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td style="border:1px solid #4a535d;padding:7px 11px;font:bold 11px/14px {MONO};letter-spacing:.1em;color:#c9d1da">{html.escape(c['plate'])}</td></tr></table>
 <p style="margin:16px 0 0;font:13px/20px {sans};color:{NIGHT_SUB};{keep}">{html.escape(c['why'])}</p>
 <p style="margin:10px 0 0;font:13px/22px {sans};color:{NIGHT_INK};{keep}">{links}</p>
 <p style="margin:18px 0 0;font:12px/18px {sans};color:#8f99a3">WeWantPeace · wewantpeace.live</p>
</td></tr>

</table>
</td></tr>
</table>
</body>
</html>
"""


def text(k):
    c = C[k]
    names = [o[1] if k == "ko" else o[0] for o in OUTLETS]
    L = [c["subject"], c["stampline"].format(m=c["_min"]), "", c["dear_alt"], "", c["open"], "", c["three_t"]]
    L += [f"{i + 1}. {t}" for i, t in enumerate(c["three"])]
    L += ["", f"{c['nums_t']} ({c['nums_p']})"]
    L += [f"- {v} {l} ({n})" for v, l, n in c["nums"]]
    L += ["", c["kicker"], c["h1t"], c["deck"], "", c["p1"], f"{c['whym'][0]} {c['whym'][1]}", "", c["p2"], f"{c['watch'][0]} {c['watch'][1]}", "",
          f"{c['ver'][0]} {c['ver'][1]}"]
    L += [f"- {n}: {o[2]}" for n, o in zip(names, OUTLETS)]
    L += ["", c["heads_t"], c["heads_p"]]
    for o, cen, cko, t, hd, tko, u in HEADS:
        L += [f"- {o if k == 'en' else cko}, {t} UTC: \"{hd}\"" + (f" ({tko})" if k == "ko" else ""), f"  {u}"]
    L += [c["heads_note"], "", f"{c['btn']}: {STORY}", "", c["pc_t"], c["pc_p"], c["pc_alt"], "", c["also"]]
    L += [f"- {x} {y} ({n})" for x, y, n, _ in c["brief"]]
    L += [f"{c['more']}: {SITE}/letter/14", "", c["next_t"]]
    L += [f"- {x} {y} ({n})" for x, y, n in c["nexts"]]
    L += ["", html.unescape(c["define"].replace("<b>", "").replace("</b>", "")), "", c["sign_alt"], c["ps_alt"], "", c["credit_t"]]
    L += [f"- {en if k == 'en' else ko}: {u}" for en, ko, u in CREDITS]
    L += [c["credit_n"], "", c["why"], f"{c['links'][0]}: {SITE}/settings/email", f"{c['links'][1]}: {SITE}/settings/email"]
    return "\n".join(L) + "\n"


import re
for k in C:
    C[k]["_min"] = 0
    t = re.sub(r"https?://\S+", "", text(k))
    n = len(t.split()) / 230 if k == "en" else len(re.sub(r"\s", "", t)) / 500
    C[k]["_min"] = max(1, round(n))
for k in C:
    (OUT / f"weekly-letter.{k}.html").write_text(build(k), encoding="utf-8")
    (OUT / f"weekly-letter.{k}.txt").write_text(text(k), encoding="utf-8")
print("built", {k: len(build(k).encode()) for k in C})
