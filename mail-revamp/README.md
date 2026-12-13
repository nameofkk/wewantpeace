# 주간 메일 개편 시안: "우주에서 온 편지"

WeWantPeace 주간 메일을 **캐빈 W1에서 지구로 매주 부치는 편지**로 바꾼 시안입니다(주간 편지 14호, 한국어·영어).
항공우편 봉투, 우표와 소인, 타자기로 친 사진 설명 쪽지, 궤도 엽서, 손글씨 인사와 추신으로 편지처럼 보이게 했습니다.
제목·숫자·링크·출처 같은 정보는 모두 **진짜 글자**로 넣어, 이미지가 안 보여도 뉴스레터로서 읽힙니다.

- 숫자와 기사는 **실제 운영 데이터**(2026-12-13 05:02 UTC 기준, 읽기 전용 조회)입니다. 지어낸 숫자는 없습니다.
- 디자인 규칙은 `docs/DESIGN_GUIDE.md` 9장에 정리했습니다.

## 폴더 안내

| 경로 | 내용 |
|---|---|
| `시안/weekly-letter.ko.html`, `.en.html` | 메일 본문(HTML). 브라우저로 열면 바로 보입니다(`img/` 폴더가 옆에 있어야 함) |
| `시안/weekly-letter.ko.txt`, `.en.txt` | 같은 내용의 텍스트판(text/plain) |
| `시안/캡처/` | 데스크톱(600px 메일)·휴대폰(390px) 전체 캡처, 2배 해상도 JPG |
| `시안/img/` | 메일에 들어가는 이미지 전부(구운 부품, 사진, 종이 질감, 구김) |
| `시안/assets.html` | 손으로 만든 부품(봉투·사진 쪽지·엽서 등)을 그리는 원본 페이지 |
| `시안/data/` | 숫자 근거로 쓴 운영 데이터 조회 결과 |
| `참고/` | 지금 앱 화면 캡처(창문·상황판·신문, PC·휴대폰). 메일이 앱과 같은 세계로 보이는지 맞춰 보는 용도 |

## 메일 순서와 참고한 뉴스레터

"대표 이슈 하나 + 짧은 소식 여러 개"에서 끝나지 않도록, 실제 뉴스레터 15곳을 조사해 검증된 장치만 가져왔습니다.

| # | 칸 | 하는 일 | 참고한 곳 |
|---|---|---|---|
| 1 | 봉투(항공우편 테두리·우표·소인·밀랍 봉인) | 편지 컨셉 첫인상 | 스미스소니언 우편박물관 항공우편 봉투 |
| 2 | 편지 머리: 로고, 호수, "4분 읽기 · 데이터 기준 12월 13일 05:02 UTC"(영어판 3 min) | 얼마나 걸리는지, 언제 기준인지 | Axios(읽는 시간), 어피티(기준 시각) |
| 3 | 손글씨 인사 + 첫 문단 | 사람이 쓴 편지 느낌 | Austin Kleon, Ridgeline(개인 편지형) |
| 4 | 이번 주 세 줄 | 바쁜 사람용 요약 | 어피티, 뉴닉 |
| 5 | 이번 주 숫자: 읽은 보도 22,590 / 묶은 사건 8,025 / 확인됨 46 (지난주 비교) | 서비스가 실제로 한 일 | Economist Espresso(오늘의 숫자) |
| 6 | 대표 이슈: 제목, 요약, 현장 사진 + 타자 쪽지, 본문, **왜 중요한가** | 한 사건을 깊게 | Axios("Why it matters") |
| 7 | 모눈 메모 그래프 + 지켜볼 점 | 시간 흐름과 다음 관전 포인트 | Semafor(사실·관점 분리) |
| 8 | VERIFIED 고무 도장 + 출처 매체 | 확인 기준을 눈으로 | 자체(독립 매체 3곳 이상) |
| 9 | 같은 사건, 다른 제목 | 매체마다 다르게 쓴 제목 비교(번역 표시) | Semafor "The View From", 1440(편향 줄이기) |
| 10 | 궤도 엽서 | 대표 이슈 장소를 우주정거장에서 본 NASA 사진 | Semafor "One Good Photo", 뉴닉 오늘의 사진 |
| 11 | 이번 주 다른 소식 5개(사진 2장 포함) | 넓게 훑기 | NYT The Morning, Reuters Daily Briefing |
| 12 | 다음 주에 지켜볼 것(색인 카드) | 미리 보기 | Crisis Group CrisisWatch Outlook, Morning Brew 일정 |
| 13 | "확인됨"의 뜻 한 줄 | 기준 공개 | 자체 |
| 14 | 손글씨 서명·추신, 사진 출처 목록, 뉴스 이용 원칙 | 편지 마무리 + 투명성 | Marginalian(꼼꼼한 출처), Reuters("자료 사진") |
| 15 | 바닥글: 메일 설정, 수신 거부, **이 편지 전달하기**, 언어 바꾸기, 오류 신고 | 필수 링크 + 공유 | Reuters, Marginalian(전달 권유) |

조사는 했지만 이번 시안에 **넣지 않은 것**과 이유:
- **나빠짐/나아짐 장부**(CrisisWatch의 화살표): 지금 긴장도 점수가 100에 몰려 있어 방향을 믿을 수 없습니다. 긴장도 재설계(순위·30일 변화)가 끝나면 넣습니다.
- **정정 한 줄**(지난주 잘못 쓴 것 바로잡기): 정정 기록 데이터가 아직 없습니다.
- **답장 권유**("답장 주세요"): 답장을 받을 주소가 정해지지 않았고, 지킬 수 없는 약속은 쓰지 않는다는 지침 때문입니다.

## 재질과 손글씨 디테일

- **종이**: 512px 타일(`gen_paper.py`). 얼룩, 종이 결(요철에 빛을 왼쪽 위에서 비춤), 섬유 티 9개, 아주 옅은 체인·레이드 줄무늬.
- **구김 4곳**: 편지 오른쪽 위, 다른 소식 칸 오른쪽, 서명 칸 왼쪽 아래, 봉투(`gen_crumple.py`). 접힌 선 여러 개가 겹쳐 생기는 잔 능선을 높이 지도로 만들고 왼쪽 위 빛으로 음영을 줍니다. 밝은 쪽은 따뜻한 흰색, 그림자는 갈색. 종이 가장자리에만 두고 본문 글자 밑은 피했습니다.
- **접힌 자국**: 편지지를 접었다 편 것처럼 가로 접힘선 3곳.
- **손글씨**: 인사, 사진 쪽지 메모, 엽서 메시지, 즉석 사진 아래 메모, 서명, 추신. 영어 Caveat, 한국어 나눔손글씨 펜. 이미지 안 글자는 같은 내용을 `alt`에 그대로 적었습니다.
- **타자 글씨**: 사진 설명 쪽지, 엽서 설명. Courier Prime / 나눔고딕코딩.
- **세월**: 테이프 반투명 주름, 사진 모서리 앨범 코너, 엽서 휨 하이라이트, 고무 도장 잉크 번짐.

## 사진 원칙과 이번 호 사진 출처

**기사 사진은 쓰지 않습니다.** 예전 운영 메일(`backend/app/templates/newsletter/blocks/vol1-*.html`)은 CBS·Al Jazeera·BBC·MEE 기사 사진을 링크로 불러왔는데, 이용 허락이 없어 저작권 위험이 있었습니다. 그래서 커밋 `3106b28`("기사 사진은 이용 허락 확인된 사이트만 사용 (기본: 사용 안 함)")에서 기본값을 껐습니다.

대신 **누구나 써도 되는 사진**만 씁니다. 사건 당일 사진이 아니면 "자료 사진(촬영 연월)"을 붙이고(로이터 관행), 잘라 쓴 CC 사진은 "잘라 씀"을 적습니다.

| 사진 | 작가·출처 | 라이선스 | 링크 |
|---|---|---|---|
| 프르바 이스크라 폭약 공장, 바리치(2015, 하늘에서) | Bjoertvedt, 위키미디어 공용 | CC BY 4.0, 일부 잘라 씀 | https://commons.wikimedia.org/wiki/File:Explosives_factory_Prva_Iskra_in_Bari%C4%8D_2015.jpg |
| 국제우주정거장에서 본 베오그라드 | NASA ISS034-E-61717 | 공공 저작물 | https://images.nasa.gov/search?q=ISS034-E-61717 |
| 가디 아이젠코트(2026년 6월) | Yahav Trudler, 위키미디어 공용 | CC BY-SA 3.0, 일부 잘라 씀 | https://commons.wikimedia.org/wiki/File:Gadi_Eisenkot_2_(cropped2).jpg |
| 트럼프와 시진핑, 부산 김해공항(2025년 10월) | 백악관, 위키미디어 공용 | 공공 저작물 | https://commons.wikimedia.org/wiki/File:President_Donald_Trump_greets_Chinese_President_Xi_Jinping_before_a_bilateral_meeting_at_the_Gimhae_International_Airport_terminal_(54890669668).jpg |

구운 부품 안의 서체(Caveat, Nanum Pen Script, Gaegu, Courier Prime, Special Elite, Nanum Gothic Coding, Oswald, Newsreader)는 모두 구글 폰트(SIL Open Font License)입니다.

## 궤도 엽서 사진은 매주 바뀌나요?

네, 매주 바뀝니다. 그 주 **대표 이슈가 일어난 장소**를 우주정거장에서 찍은 사진으로 고릅니다.

1. NASA 이미지 라이브러리 검색 창구(`https://images-api.nasa.gov/search?q=<도시나 지역 이름>&media_type=image`)에서 장소 이름으로 찾습니다. 우주정거장 사진은 사진 번호가 `iss`로 시작합니다.
2. 편집자가 후보 중 1장을 고르고, 사진 번호를 출처에 적습니다(NASA 사진은 공공 저작물).
3. 맞는 사진이 없으면 바다·사막이라 그렇습니다. 이때는 같은 지역의 위성 지도(NASA Worldview 등 공공 자료)로 대신하고, 엽서 메시지에 그렇다고 적습니다.

이번 시안에서는 베오그라드(사고가 난 바리치에서 사바강 하류로 약 25km) 사진을 직접 골랐습니다.

## 숫자는 어디서 왔나

| 숫자 | 근거 |
|---|---|
| 읽은 보도 22,590(지난주 24,749), 묶은 사건 8,025(지난주 9,526) | 운영 서버 공개 주간 요약 `weekly-summary` 조회값(`시안/data/t__public_weekly-summary.json`) |
| 확인됨 46 | 중요도 상위 400개 묶음 중 독립 매체 3곳 이상이 보도한 묶음 수. 하위 100개 중 확인된 묶음은 2개뿐이라 전체도 거의 같지만, 메일에는 "상위 400개 사건 중"으로 정확히 적었습니다 |
| 매체 수(예: 매체 26곳) | 각 사건 묶음의 출처 매체 수 |
| 같은 사건, 다른 제목 | 대표 이슈 묶음에 실제로 모인 Yonhap, Kyiv Post, TASS, France 24 기사 제목과 링크 |

## 다시 만드는 법

```bash
cd mail-revamp/시안
python3 gen_paper.py        # 종이 타일 img/paper.jpg
python3 gen_crumple.py      # 구김 PNG 4장(투명, 줄이지 않음)
node bake.js                # assets.html의 부품을 2배 투명 PNG로 굽기(Playwright 필요)
python3 quant.py            # 구운 부품을 256색으로 줄이기(원본은 img_raw/)
python3 build.py            # HTML·텍스트판 만들기(읽는 시간 자동 계산)
node shot.js 2              # 데스크톱·휴대폰 캡처
```

- 메일 크기: HTML 영어 29KB, 한국어 33KB(Gmail은 102KB가 넘으면 잘라 버림). 이미지는 한 통에 약 1.1MB.
- 긴 줄표(—) 0개, AI 말투 금지어 0개를 보내기 전에 확인합니다(규칙은 지침서 9장).

## 보내기 전에 남은 확인

- [ ] 실제 메일 프로그램 확인: Gmail(웹·iOS·Android), Apple Mail, Outlook(데스크톱·웹), 네이버 메일. 특히 **Gmail 앱 다크 모드**에서 투명 바탕 손글씨가 어두운 바탕에 묻히지 않는지 봐야 합니다.
- [ ] Outlook 데스크톱처럼 배경 이미지를 무시하는 곳에서는 종이 질감 대신 단색 종이색으로 보이는지(대체 색 지정은 되어 있음).
- [ ] 답장 받을 주소, 수신 거부 처리 주소 확정.
- [ ] 운영 적용(백엔드 템플릿 교체)은 신혁님 확인 뒤에.

## 참고 자료

**항공우편·편지**
- 스미스소니언 우편박물관, 항공우편 봉투: https://postalmuseum.si.edu/exhibition/fad-to-fundamental-airmail-in-america-airmail-object-showcase-stamps-and-covers/envelopes
- 미국 항공우편 빨강·파랑 테두리 역사(Linn's): https://www.linns.com/news/us-stamps-postal-history/2014/december/airmail-flew-with-red-and-blue-borders.html
- 항공우편 라벨(Collectors Club of Chicago): https://www.collectorsclubchicago.org/philatelic-encyclopedia/airmail-label/
- 만국우편연합(UPU)과 항공우편: https://www.upu.int/en/news/2025/december/the-upu-and-the-rise-of-airmail
- 우주정거장에서 쓴 실제 편지(프랭크 컬버트슨, 2001-09-11): https://www.nasa.gov/general/astronaut-frank-culbertson-letter-from-september-11-2001

**뉴스레터**
- Axios AM 분석: https://hackernoon.com/the-holy-grail-of-email-what-analyzing-1-300-axios-newsletters-taught-us-468c23617406
- Semafor Flagship: https://www.semafor.com/newsletters/flagship/latest , Semaform 설명: https://semafor.com/article/10/18/2022/what-is-a-semaform-anyway-and-why-should-you-care
- 1440: https://join1440.com/today
- Crisis Group CrisisWatch: https://www.crisisgroup.org/crisiswatch
- Rest of World 뉴스레터: https://mailchi.mp/restofworld/can-we-train-ai-to-choose-safety-over-speed
- 뉴닉: https://newneek.co/
- 어피티 머니레터: https://uppity.co.kr/newsletter/money-letter/
- Ridgeline(Craig Mod): https://www.craigmod.com/ridgeline/238/
- Austin Kleon: https://austinkleon.substack.com/p/i-know-a-place
- 그 밖에 조사: The Economist Espresso, NYT The Morning, Reuters Daily Briefing, Guardian First Edition, Morning Brew, The Marginalian

**사진 창구**
- NASA 이미지 라이브러리: https://images.nasa.gov (검색 창구 https://images-api.nasa.gov)
- 위키미디어 공용: https://commons.wikimedia.org
