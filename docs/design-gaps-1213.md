# 디자인 쪽에서 고칠 곳: 새 화면(/v2)과 실제 기능이 다른 곳 (2026-12-13)

전체 검토(28건) 가운데 디자인 시안에서 고칠 것만 모았다. 서버 쪽 14건과 B1의 서버 부분은 프로젝트 스레드가 고친다.

## 읽는 법

- 검사 기준: 열린 PR 28개를 main(f5a0b0e) 위에 전부 합친 상태, 위젯 PR #43은 따로 확인. 운영 서버는 12/13 worker 로그와 `/health` 응답으로 확인.
- 괄호 안 숫자는 `design/prototype/index.html`의 줄 번호(디자인 최신본 #23 기준).
- 이 파일은 `scripts/sync_v2.py`로 `frontend/public/v2/app.js`가 되어 운영에 그대로 나간다. 시안에만 있어야 할 문장도 운영 화면에 보인다.
- 권장안의 영어 문장은 그대로 넣어도 되는 문안이다. 근거 칸의 주소는 직접 읽고 확인한 곳이다.
- 사용자 결정(12/13): 권장안대로 맞춘다.
- 문장을 바꾸면 한국어 사전(`design/prototype/i18n/ko.js`)과 10개 언어 사전도 바뀐 문장으로 다시 번역해야 한다(문구·언어 스레드 몫). 지금도 "Internet outage · last 7 days · Pro", "24 h · Pro", "7 days · Pro", "Try Pro free for 7 days"는 ko.js에 없다.

## 1. 둘 다 고쳐야 하는 것 (급함)

| # | 화면 위치 | 화면 내용 | 실제 서버 | 권장안 | 근거 | 몫 |
|---|---|---|---|---|---|---|
| B1 | 요금제 구매 창, 무료 체험 (3457~3459) | "Try Pro free for 7 days", "Today: $0.00, Then $X from (날짜). Cancel before then and you pay nothing; we remind you on 16 December."(날짜가 고정 글자), "Continue to payment" | 웹에서 이 버튼을 누르면 `frontend/lib/v2/bridge.ts`의 checkout()이 Dodo 결제 창을 체험 기간 없이 만든다. 바로 첫 결제가 된다. 서버에는 카드 없이 7일 Pro를 주는 `/subscriptions/start-trial`이 이미 있다(끝나면 자동 결제 없이 무료로 돌아감). | 서버(앱 연결): 웹 체험 버튼은 `/subscriptions/start-trial`을 부른다. 디자인: 문구를 "Try Pro for 7 days, no card needed. When the 7 days end you go back to Free. Nothing is charged unless you choose a plan."으로 바꾸고, 고정 날짜 문장과 "Continue to payment"를 뺀다. | Dodo 문서: 체험 기간(trial_period_days)을 쓸 수 있지만 "The first charge occurs automatically when the trial ends."(https://docs.dodopayments.com/features/subscription). 카드를 받는 체험이면 자동 결제가 되고, 한국 개정 전자상거래법(2025-02-14 시행)은 무료에서 유료로 넘어가기 전 30일 안에 바뀌기 전후 가격 동의와 해지 방법 안내를 따로 받아야 한다(https://www.korea.kr/news/policyNewsView.do?newsId=148939436 , https://www.lawtimes.co.kr/news/articleView.html?idxno=205545 , https://mobile.newsis.com/view/NISX20241230_0003015109). 카드 없는 체험은 자동 전환이 없어서 이 절차가 필요 없고, 서버에 이미 있다. | 디자인 + 서버 |

---

## 2. 디자인 쪽 몫 (원래 디자인 세션에 전달)

| # | 화면 위치 | 화면 내용 | 실제 서버 | 권장안 | 근거 | 몫 |
|---|---|---|---|---|---|---|
| D1 | 지도 레이어 판, 인터넷 끊김 범례·카드 (4388, 4426) | "7 days · Pro", "Internet outage · last 7 days · Pro" | 수집기가 48시간 지난 기록을 지운다. 앱은 96시간을 요청해도 약 2일치만 받는다(`frontend/lib/v2/layers.ts` 주석). 또 IODA는 상업 이용 서면 허락 전까지 꺼 두었다(#37). 그 전에는 `/signals/outage`가 503을 주고 Pro 사용자에게 빈 레이어가 보인다. | 허락을 받기 전: 인터넷 끊김 버튼을 숨긴다. 허락을 받은 뒤: "48 h · Pro", "Internet outage · last 48 hours · Pro"로 쓴다. | IODA API 응답에 "Copyright Georgia Tech Research Corporation. All Rights Reserved."가 붙고 공개 약관이 없다(허락 요청 메일 초안: /mnt/project-files/layers/ioda-permission-email.md, 아직 안 보냄). 코드: `backend/app/core/data_licenses.py`(#37), outage 수집기 48시간 삭제. | 디자인 |
| D2 | 지도 레이어 출처 줄 (4248) | "Fire data: NASA FIRMS (MODIS)" | 실제 수집은 MODIS와 VIIRS NOAA-20 두 가지(`worker/collector/firms_collector.py`). 서버 레이어 API 출처 문구도 "Fire data: NASA FIRMS (MODIS, VIIRS NOAA-20)" | "Fire data: NASA FIRMS (MODIS, VIIRS NOAA-20)"로 바꾸고, 옆에 "Disclaimer" 링크(https://www.earthdata.nasa.gov/data/projects/lance/disclaimer)를 단다. | FIRMS 안내서: "If you provide the LANCE / FIRMS data to a third party, we request you follow the guidelines in the citation and replicate or provide a link to the disclaimer."(https://nrt3.modaps.eosdis.nasa.gov/archive/FIRMS/README.pdf). Google Earth Engine의 FIRMS 이용 조건도 같은 말을 한다(https://developers.google.com/earth-engine/datasets/catalog/FIRMS). | 디자인 |
| D3 | 피해 지도 카드 (4413) | "In the app, zooming in draws the mapped areas..." | 앱은 피해 지도를 점으로만 찍는다. 영역을 그리는 코드가 없다(`frontend/lib/v2/layers.ts`). | 이 문장을 뺀다. | 코드 확인 | 디자인 |
| D4 | 요금제 Pro 혜택 목록 (2612) | "Your own alert rules" | 맞춤 알림 규칙 기능이 서버에 없다. #36(문구 정리)에서 뺐는데 디자인 최신본(#23)이 다시 넣었다. | 이 줄을 뺀다. | 없는 기능을 유료 혜택으로 적으면 표시광고법의 거짓·과장 광고에 해당할 수 있다(https://www.easylaw.go.kr/CSA/template/hwp/csm/1006/3-1-3-8/parsed/content.view.html). | 디자인 |
| D5 | 시안 안내 문장 6곳 (3459, 2484, 2485, 2513, 4228, 4413) | "Prototype: no payment is taken and no card is asked for...", "Turn the dial on the real console to set it lower.", "The editor opens here in the real service.", "One widget for now, and it is already on your desktop." / "Widget N added. It follows X...", "Sample event drawn for this prototype..." | 6개 문장 모두 `frontend/public/v2/app.js`에 들어 있어 운영 화면에 나간다. 실제로는 결제가 되고, 규칙 편집기는 없고, 위젯은 휴대폰 앱·PC 프로그램(#43)을 설치해야 생긴다. | 운영판에서 뺀다. 위젯 "Add a widget"은 설치 안내 화면으로 연결한다. 교전 카드 대체 문장은 "No recorded events here in the last 90 days."처럼 빈 상태 문장으로 바꾼다. 다이얼 안내는 실제 알림 설정(콘솔 알림 스위치)으로 연결하거나 뺀다. | `app.js`에서 각 문장 1번씩 확인. #43 문서 `docs/widgets.md`(위젯 설치 방법) | 디자인 |
| D6 | 주간 메일 스위치·설정 (2205, 2277) | "Weekly English email", "Weekly English brief", "It arrives on Mondays, in English." | 주간 메일은 사용자 언어 10개(en ko zh es ar pt fr ja ru id)로 보낸다(`worker/weekly/send.py`의 decide_user_lang). | "Weekly email", "Weekly brief", "It arrives on Monday mornings, in your language."로 바꾼다. | 사용자 결정(12/13): 홈페이지·서비스·메일 전부 사용자 언어, 없으면 영어. 코드 확인. | 디자인 |
| D7 | 방법 화면, 위치 설명 (2231) | "Pins sit at city or region level. Military positions are shown only as a region, and only after a delay." | 일반 핀은 대부분 나라 중심점이다. 기사에 도시 이름이 있을 때만 도시에 찍힌다(`worker/processor/normalizer.py`). 군사 위치는 약 55km(0.5도)로 흐리고, 6시간 안의 소식은 약 110km(1도)로 더 흐린다. 늦춰서 보여 주는 기능은 없다(`backend/app/services/geo_safety.py`). | "Most pins sit at the country's center, or at a city when reports name one. Military positions are blurred to about 55 km, and to about 110 km in the first 6 hours."로 바꾼다. | 코드 확인. 12/13 결정: 군사 좌표 약 50km 흐림, 6시간 안 100km(PR #20). | 디자인 |
| D8 | 지도 아래 흐림 표시 (4475, 4476) | "Locations blurred to about 55 km." | 위 D7과 같음. 6시간 안은 약 110km | "Locations blurred to about 55 km (about 110 km in the first 6 hours)." | 위와 같음 | 디자인 |
| D9 | 방법 화면, 자료 출처 (2234) | "About 230 news feeds, read in a full pass roughly every 20 minutes, plus GDELT and UCDP." GDELT·UCDP 링크 없음 | RSS 231개. 운영에서 한 바퀴에 26~35분 걸렸다(12/13 worker 로그 2089초, 1550초. 한 번은 2400초 제한에 걸림. 동시 수집 #16 배포 전 수치). 그 밖에 텔레그램 5개 채널, ReliefWeb, USGS 지진, 여행경보, NASA FIRMS도 읽는다(`worker/celery_app.py`). | 숫자는 서버가 주는 실제 값으로 바꾼다(S7). 출처 목록을 "Telegram channels, GDELT, UCDP, ReliefWeb, USGS, travel advisories and NASA FIRMS"까지 다 적고, GDELT는 이름과 https://www.gdeltproject.org/ 링크, UCDP는 이름과 인용 문헌 링크를 단다. | GDELT 약관: "any use or redistribution of the data must include a citation to the GDELT Project and a link to this website"(https://www.gdeltproject.org/about.html). UCDP: "licensed under CC BY 4.0 ... provided you cite the relevant publications listed with each dataset"(https://ucdp.uu.se/downloads/). | 디자인 (숫자는 서버 S7과 같이) |
| D10 | 방법 화면, 요약 설명 (2233) | "Summaries: Every summary sentence comes from the linked reports." | /v2는 AI 요약을 보여 주지 않는다(`frontend/lib/v2/brief.ts`에 요약 필드 없음). | 이 줄을 뺀다. 나중에 요약을 넣을 때 다시 쓴다. | 코드 확인 | 디자인 |
| D11 | 독자 링크 추가 (3427) | "if it holds up, it counts toward verification and toward your contributor badge" | 검증 커뮤니티(#27)에서 받아들인 독자 링크는 출처 목록에 붙지만, 확인 판정(독립 매체 수)에는 들어가지 않는다. | "if it holds up, it is added to the story's sources and counts toward your contributor badge."로 바꾼다. | 코드 확인: `frontend/lib/v2/team/enrich.ts` applyCommunity, 확인 판정은 `worker/processor/clusterer.py`가 우리 피드 등급으로만 한다. | 디자인 |
| D12 | 콘솔 알림 설명 (2480) | "Verified changes in countries I follow: 3 independent outlets, and above that country's 30-day range" | 확인 알림은 새로 확인되면 보낸다. "30일 범위 위" 조건은 없다(`worker/tasks.py`). 시안의 다른 4곳(2151, 2642, 3263 등)도 이 조건을 말하지 않는다. | "and above that country's 30-day range"를 뺀다. | 코드 확인, 시안 안의 다른 문장들과 맞춤 | 디자인 |
| D13 | 설정, 소리 | 캐빈 소리를 켜고 끄는 곳은 있지만 소리 출처 표기 자리가 없다. | 소리 PR #41은 CC BY 소리를 쓴다. 출처 표기가 꼭 필요하다. | 소리 설정 옆이나 정보 화면에 "Sounds" 출처 목록 자리를 만든다(목록은 #41이 준다). | CC BY 4.0은 저작자 표시가 이용 조건이다(https://creativecommons.org/licenses/by/4.0/). | 디자인 |

---

## 3. 서버를 고친 뒤 화면이 이어서 손볼 곳 (D14, 12/13 서버 S1~S14 반영 뒤)

서버 쪽 14건은 브랜치 `claude/project-thread-oze81l`에서 고쳤다. 아래는 서버가 이제 값을 주니 화면(시안과 /v2)이 그 값을 받아 써야 하는 곳이다. 앱 연결 코드(`frontend/lib/v2/*`)는 이미 값을 받아 두었고, 시안의 고정 글자와 그리는 방법만 남았다.

| # | 화면 위치 | 지금 | 서버가 주는 값 | 화면이 할 일 |
|---|---|---|---|---|
| D14-1 | 수집 상태 칸 "Last story" (2478) | `data-t="cap"`에 "3 min" 고정 | `/health`의 `last_story_at` → `HL.last` | "Last story" 칸을 `HL.last`로 그린다(몇 분 전). |
| D14-2 | 수집 상태 칸 피드 수·한 바퀴, 방법 화면 (2234, 2431, 2477) | `feeds:230`, `pass:'19 min'`, "About 230 news feeds ... every 20 minutes" 고정 | `/health`의 `collection.feeds`, `collection.last_pass_seconds`, `stories_24h` → `HL.feeds`, `HL.pass`, `D.checked` (값이 없으면 "--") | 고정 숫자 230·19 min·20 minutes를 빼고 서버 값을 쓴다. 방법 화면 문장도 "About {feeds} news feeds, read in a full pass about every {n} minutes"처럼 값을 끼운다. |
| D14-3 | 순위 줄의 작은 선 그래프 (2474, 2469) | `spk()`가 7개 값의 최소·최대에 맞춰 자동으로 눈금을 정한다 | 순위 항목마다 `week`(7일 값), `range_30d`([최소, 최대]), `usual_7d`, `direction` | 방법 화면(2228)이 말한 대로 "그 나라의 30일 범위"에 맞춰 눈금을 정한다(`range_30d`). 방향 표시는 `direction`(worse·ease·flat)을 그대로 쓴다. |
| D14-4 | 타임머신 (2183, 2211, 2271) | 시안의 S 목록(오늘 데이터)만 넘긴다 | `WWP_API.history(days, {country, before})` → `/history/stories?days=7|30|90`. 무료 7일, Pro 30일, Pro+ 90일. 플랜이 모자라면 403 `PLAN_REQUIRED`(required, current) | 타임머신을 열면 `history(7)`부터 부르고, 30·90일 칸은 403이면 요금제 안내를 띄운다. 지난 24시간은 빠져 있다(오늘 화면과 겹치지 않게). 다음 쪽은 `next_before`. |
| D14-5 | 기사 출처 이름 옆 | 이름만 | 기사마다 `terms`(credit, excerpt, translated_from, link_required) → `V2Outlet.x`(발췌만 가능), `V2Outlet.tl`(번역 원문 언어), `termsNote()` 문장 | 출처 이름 옆에 작은 글자로 "Excerpt only", "Translated from Russian" 같은 표시를 단다(10개 언어 문구는 `brief.ts`의 TXT.excerpt·TXT.translated). |
| D14-6 | 피해 단계 표시 (2540의 sevH·SVW) | 점수(severity)를 잘라 4단계를 만들던 값 | 이야기마다 `level`(1~4, AI가 화면 정의대로 따로 매김) | `level`을 그대로 쓴다. 1~4 단계 이름과 설명은 지금 시안 문장 그대로 두면 된다(서버 분류 지침이 그 문장을 따른다). |
| D14-7 | 매일판 스위치 (2278) | "Every morning at --:-- your time" | `/me/daily-edition`의 `timezone`, `local_hour`, `timezone_known`. 켤 때 앱이 기기 시간대를 보낸다 | 시각 자리에 "07:00"을 넣는다. `timezone_known`이 false면 "11:00 UTC"로 쓴다. 매일판은 이제 10개 언어로 나간다. |
| D14-8 | 순위 이름 | "Most verified reporting"(2264) | 순위 기준 = 지난 7일 확인된 독립 매체 수(`basis: verified_independent_outlets`) | 지금 문장이 맞다. 다른 곳에 "tension"이라는 말이 남아 있으면 같은 말로 바꾼다. |
| D14-9 | 빠른 알림·푸시 미리보기 | "each is marked Unconfirmed"(2480) | 확인 전 푸시 제목 앞에 "Unconfirmed ·"(언어별)를 붙인다. 조용한 시간이 끝나면 요약 1건 | 지금 문장과 같다. 푸시 미리보기 그림이 있으면 같은 표시를 넣는다. |
