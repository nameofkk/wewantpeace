# 디자인 쪽에 넘길 것: 유료 요금제 개편 (2026-12-14)

요금제 개편(B안: P0 + 업무용 입구 + Pro 바꾸기 + 보류했던 4개)의 서버와 연결 코드는 끝났다.
이 문서는 화면 모양과 문구를 디자인 세션이 맡아야 하는 것만 모았다. 기준 문서는 요금제 개편 PRD(Claude Doc)다.

## 읽는 법

- 브랜치: `claude/project-thread-8j0yye` (PR 기준 `claude/project-thread-oze81l`, #45 위). DB 0078.
- 괄호 안 숫자는 이 브랜치의 `design/prototype/index.html` 줄 번호다. 디자인 최신본과 몇 줄 다를 수 있어 찾을 글자도 같이 적었다.
- 시안 규칙 그대로: 시안(`design/prototype/index.html`)에서 먼저 고치고 `scripts/sync_v2.py`로 `frontend/public/v2/app.js`에 옮긴다. 이 브랜치는 `app.js`를 건드리지 않았다.
- 시안은 `window.WWP_API`가 있으면 실제 기능을 부른다. 새 기능은 전부 `window.WWP_API.pricing.*`에 있다(`frontend/lib/v2/pricing.ts`). 함수 이름과 돌려주는 값은 아래 "연결" 칸에 적었다.
- 영어 문장은 그대로 넣어도 되는 문안이다. 한국어와 나머지 8개 언어 사전은 문장이 정해진 뒤 문구·언어 스레드가 번역한다.
- 유료 구독자는 지금 없다(12/14 사용자 확인). 옛 Pro+ 손님을 위한 안내 화면은 만들지 않는다.

## 1. 요금제 숫자 (서버 기준, `backend/app/core/entitlements.py`)

시안의 숫자는 옛 요금제(Free 2·5·7일, Pro 5·20·30일, Pro+ 무제한·100·90일)다. 서버는 아래 숫자로 판단하고 `GET /plans`가 같은 값을 준다. 화면 숫자는 `WWP_API.pricing.plans()`의 `limits`에서 읽는 것을 권한다(가격 숫자는 근거가 없어 바뀔 수 있다).

| 항목 | Free | Pro | 업무용(Business) |
|---|---|---|---|
| 가격 | 0 | 월 6.99, 연 62.99, 평생 149.99달러. 카드 없는 7일 체험 | 월 49달러부터, 3명. 문의 뒤 계약 |
| 여행 패스 | 5.99달러, 30일 동안 Pro, 한 번 결제, 자동 갱신 없음 (웹만) | 살 수 없음 | 살 수 없음 |
| 관심 장소 (나라, 또는 도시+반경) | 2 | 10 | 50 |
| 하루 알림 상한 | 5 | 50 | 200 |
| 심각한 사건은 상한·요약과 상관없이 바로 | 아니요 | 예 | 예 |
| 알림 빈도 | 바로만 | 바로, 하루 요약, 주간 요약 | 같음 |
| 기록 되감기(time machine) | 7일 | 30일 | 90일 |
| 그 순간 공유 링크 만들기 | 받은 링크 열기만 | 예 | 예 |
| 장소에 여행 날짜, 여행 카드 공유 | 아니요 | 예 | 예 |
| 일정 파일(ICS) 가져오기 | 0 | 3 | 10 |
| 안부 연락처 | 1명 | 5명 | 20명 |
| 매일판 메일 | 아니요 | 예 | 예 |
| 업종 고르기, 업종별 영향 분석, 주간 리포트 | 아니요 | 아니요 | 예 (업종 8개) |
| 팀 받는 사람, Slack·Teams 웹훅, 팀 전체 공지 | 아니요 | 아니요 | 50명, 웹훅 5개 |
| CSV 내보내기 | 아니요 | 아니요 | 최근 90일, 한 번에 5,000줄 |
| 상업용 API | 아니요 | 아니요 | 키 3개, 하루 2,000회 |

Pro+는 팔지 않는다. 웹에서 Pro+ 결제를 열면 서버가 410(`PLAN_RETIRED`)을 준다.

## 2. 화면별 할 일

| # | 화면 위치 | 지금 시안 | 서버·연결 상태 | 권장안 | 연결 |
|---|---|---|---|---|---|
| P1 | 요금제 창 표 (2195~2230, `id="ovPlans"`) | Free, Pro, Pro+ 세 칸. Pro+ "Choose Pro+" 버튼(`#plusCta`) | Pro+ 판매 중단. 지금 `#plusCta`를 누르면 bridge가 `/business?from=plans`로 보낸다(임시). | Pro+ 칸을 없애고 Free, Pro 두 칸으로. 그 아래 두 줄을 더한다. ① 여행 패스 줄 (웹이고 `available`일 때만): "Travel pass: Pro for 30 days, $5.99 once. It does not renew." 버튼 "Buy a travel pass". ② 업무용 줄: "Using it for a team or company? Business plan from $49 a month for 3 people." 버튼 "Talk to us" (`/business`). 표의 숫자는 1장 표로 바꾼다. | 가격·한도 `pricing.plans()`. Pro 결제 `WWP_API.checkout('pro', cycle, trigger)`. 여행 패스 `WWP_API.buyPass(trigger)`. 패스 판매 여부 `plans().passes[0].available`. 업무용은 링크 `/business?from=plans`. 로그인 없이 바로 가야 한다(지금 시안의 `buy()`는 로그인 안 한 사람을 `#signup`으로 보내므로 업무용 줄은 `buy()`를 거치지 않는 그냥 링크로) |
| P2 | 요금제 요약 (2161, "plansum") | "Pro, ..." 옛 숫자 | 숫자만 바뀜 | 1장 숫자로: "Pro: 10 places, 50 alerts a day, daily or weekly summaries, 30 days of history." | 없음 |
| P3 | 구매 창 혜택 목록 (3452, `const GETS`) | Pro: 5 countries, 20 alerts. plus 목록 | Pro+ 없음 | Pro 목록: "Follow 10 places, countries or cities with a radius", "50 alerts a day, or a daily or weekly summary", "30 days in the time machine and share links", "Daily email edition". plus 목록은 지운다. | 없음 |
| P4 | 혜택 요약 (2612, `const PERK`) | Pro 5, 20 | 숫자만 | "Follow 10 places", "Up to 50 alerts a day", "30 days of history" | 없음 |
| P5 | 장소 상한 알림 (3238, 3308) | "Free follows 2 countries. Pro follows 5, Pro+ as many as you like." / "Pro follows 5 countries. ... move to Pro+" | 상한에 닿으면 서버가 403 `LIMIT_REACHED`와 `next_plan`(free면 pro, pro면 business)을 준다. bridge는 이것을 `code:'limit'`으로 돌려준다(예전에는 `auth`로 잘못 돌려줬음, 고침). | Free: "Free follows 2 places. Unfollow one, or follow 10 with Pro." Pro: "Pro follows 10 places. Unfollow one, or ask about the Business plan for teams." 링크는 Free면 `#plans`, Pro면 `/business?from=place_limit` | `r.code==='limit'`, `r.limit` |
| P6 | 알림 상한 표시 (3484, `planUI`의 `lim`) | plus 100, pro 20, free 5 | 50, 200 | `lim = tier==='business'?200 : plan?50 : 5` | `session().tier`, `session().plan` |
| P7 | 되감기 잠금 (2490, `maxDays`) | plus 90, pro 30, free 7 | 같은 숫자지만 90일은 업무용 | `maxDays = tier==='business'?90 : plan?30 : 7`. 90일 잠금 표시를 누르면 `/business?from=history` | `session().tier` |
| P8 | 구매 완료 알림 (3473) | "You can follow 5 countries now." | 숫자 | "You can follow 10 places now." | 없음 |
| P9 | 무료 체험 문구 (3457) | "Try Pro free for 7 days", 고정 날짜, "Continue to payment" | 웹 체험은 카드 없이 `/subscriptions/start-trial`로 연다(이미 연결). 끝나면 무료로 돌아가고 결제되지 않는다. | 화면·기능 맞추기 문서(`docs/design-gaps-1213.md` B1)의 권장안 그대로: "Try Pro for 7 days, no card needed. When the 7 days end you go back to Free. Nothing is charged unless you choose a plan." | `checkout('pro', cycle)`가 체험이 남은 사람에게는 체험을 연다 |
| P10 | 로그인 뒤 결제 이어짐 | 없음 | 로그인 전에 결제 버튼을 누르면 bridge가 고른 요금제를 30분 기억했다가 로그인이 끝나면 0.5초 뒤 결제창을 다시 연다(웹). | 이어서 여는 동안 짧은 표시: "Opening checkout for Pro". 결제창을 닫으면 원래 화면 그대로 둔다. | 자동. 화면 표시만 필요 |
| P11 | 계정 표시 (`#accP`, 구매 관리 창 3462~3468) | Pro, Pro+ | 여행 패스는 자동 갱신이 없다. 업무용은 관리자가 켠다(결제 화면 없음). | 패스: "Travel pass, ends on (날짜). It does not renew." 업무용: "Business plan. To change seats or billing, write to hello@wewantpeace.live." 해지 버튼은 패스·업무용에 보이지 않게. | `session().pass`, `session().ends`, `session().tier` |
| P12 | 관심 장소 고르기 (팔로우 판, `drawFollow` 2468) | 나라만 | 도시+반경 장소가 된다. 반경은 25, 50, 100, 200km 중 하나. Pro 이상은 여행 날짜(시작·끝)를 달 수 있다. | 장소 추가 창: 나라 / 도시 탭, 도시 검색 결과 목록(이름, 나라, 인구), 반경 4단 선택, 여행 날짜 2칸(Free는 잠금 표시와 "Trip dates come with Pro"). 도시 검색 결과 아래에 출처 줄 "City data: GeoNames (CC BY 4.0), geonames.org"를 꼭 보인다(라이선스 조건). 끝난 지 30일 지난 여행 장소는 서버가 꺼 두고 개수에서 빼니 "Trip ended" 표시. | `pricing.searchPlaces(q)` → `{items, attribution}`. `pricing.addPlace({geonameid, radius_km, starts_on, ends_on})`. `pricing.updatePlace(id, …)`. `pricing.removePlace(id)` |
| P13 | 콘솔 알림 설정 | 바로 받기만 | 알림 빈도 3가지. Free는 바로만(서버 403). 요약은 받는 사람 시간대 아침 8시(하루), 월요일 아침 8시(주간)에 묶어 보낸다. 심각도 80 이상은 요약 설정이어도 바로 보낸다. | 3단 스위치 "As it happens / Daily summary / Weekly summary", 아래 한 줄 "Critical events still arrive right away." Free는 요약 두 칸에 잠금. | `pricing.setFrequency('instant'|'daily'|'weekly')`, 지금 값은 `/me/preferences`의 `alert_frequency` |
| P14 | 되감기 (time machine `#tm`) | 날짜 칸만 | 지난 시점 목록 `historyAt(ts)`. 그 순간을 공유 링크로 만들 수 있다(Pro 이상, 하루 30개). | 되감기 화면에 "Share this moment" 버튼. 만들면 링크 복사 칸. Free는 잠금. | `pricing.historyAt(ts)`, `pricing.shareMoment({ts, lat, lon, zoom, note})` → `{slug, url}` |
| P15 | 공유 링크 페이지 `/m/{slug}` (새 페이지) | 없음 | 임시 화면을 만들어 둠(`frontend/app/m/[slug]`). 검색엔진 제외(noindex). 사건 목록과 "Open in WeWantPeace"(`/v2?moment=slug`). 지금 시안은 `?moment`를 읽지 않는다. | 디자인 다시. 출처 수·확인됨 표시는 시안 카드와 같게. 심각도 숫자는 보이지 않는다(서버가 주지 않음). 시안이 `?moment=slug`를 받으면 되감기를 그 시각으로 여는 것도 디자인 몫. | `pricing.moment(slug)` |
| P16 | 여행 카드 `/trip/{slug}` (새 페이지) | 없음 | 임시 화면(`frontend/app/trip/[slug]`). 장소 이름, 반경, 최근 7일 확인된 소식, 여행경보. 날짜는 만든 사람이 켰을 때만. noindex. | 디자인 다시. 장소 판에 "Share trip card" 버튼(날짜 같이 보이기 스위치) | `pricing.shareTrip(areaId, showDates)`, `pricing.unshareTrip(areaId)`, `pricing.trip(slug)` |
| P17 | 안부 보내기 (새 화면, 설정이나 콘솔) | 없음 | 연락처를 메일로 초대하고, 받은 사람이 링크로 확인해야 보낼 수 있다(확인 전 409). "I'm safe" / "I need help" 두 가지. 위치는 사용자가 고른 장소 이름만 보낸다(휴대폰 GPS 안 씀, 위치정보법). 초대 메일 다시 보내기는 24시간에 한 번(그 전에는 429와 `retry_after`). | 연락처 목록(상태: Waiting for confirmation, Confirmed), 추가 칸, 큰 버튼 두 개, 보낸 기록. 아래에 고정 안내 "This is not an emergency service. In an emergency call your local emergency number." | `pricing.contacts()`, `addContact(email, name)`, `resendContact(id)`, `removeContact(id)`, `sendCheckin('safe'|'need_help', note, place_label)`, `checkins()` |
| P18 | 일정 가져오기 (장소 판) | 없음 | ICS 파일 올리기와 구독 주소(구글·애플·아웃룩 공개 주소). 일정 장소를 도시로 찾아 여행 장소를 만든다. 못 찾은 일정은 목록으로 돌려준다. | "Import trips from a calendar" 버튼, 파일·주소 두 칸, 결과 "Added 3 trips. Could not place 1 event: (제목)". | `pricing.uploadCalendar(file)` → `{feed, result}`, `addFeed(url)`, `syncFeed(id)`, `removeFeed(id)`, `feeds()` |
| P19 | 업무용 소개 `/business` (새 페이지) | 없음 | 임시 화면과 문의 양식(`frontend/app/business`). 지금 되는 기능만 적었다. 가격 줄 "From $49 a month for 3 people. The final price depends on team size and features."(숫자는 `businessInfo().plan.prices.monthly_from`, `seats_included`). 너무 많이 보내면(한 IP 한 시간 3번) hello@ 메일 주소를 함께 안내한다. SLA, 24시간 대응 같은 약속은 쓰지 않는다. "Not offered" 칸에 문자(SMS), SLA, 전담 분석가, 투자 조언을 이유와 함께 보인다(`not_offered`: sms, sla, dedicated_analyst, investment_advice). | 디자인 다시(시안 톤). 양식 상태: 보냄, 오류, 너무 많이 보냄(429), 필수 칸. 숨은 봇 막기 칸 `website`는 그대로 둔다. | `pricing.businessInfo()`, `pricing.sendInquiry({...})` |
| P20 | 업무용 설정 (새 화면, 업무용만 보임) | 없음 | 업종 고르기(8개), 업종별 영향, 팀 받는 사람(연락처 kind team), Slack·Teams 웹훅(주소 검사), 팀 전체 공지, CSV 내려받기, API 키(만들 때 한 번만 보임). 업종 화면에는 "Not investment advice" 표시가 꼭 있어야 한다. | 설정 안 "Business" 칸. API 키는 만든 직후 한 번만 보이니 "Copy it now. We cannot show it again." | `sectors()`, `setSectors()`, `mySectors(lang)`, `addContact(email, name, 'team')`, `webhooks()`, `addWebhook()`, `testWebhook()`, `broadcast(msg)`, `downloadCsv(days, country)`, `apiKeys()`, `createApiKey()`, `revokeApiKey()` |
| P21 | 출처 표시 (방법 화면, 출처 판) | 없음 | 출처마다 마지막 새 글 시각과 24시간 글 수. 로그인 없이, 5분 캐시. | 방법 화면 출처 목록 옆에 "Last new report 12 min ago". 6시간 넘게 새 글이 없으면 흐리게. | `pricing.freshness()` → `{generated_at, items}` |
| P22 | 시세 칸 (영향 브리핑, 옛 화면 포함) | 밀·옥수수·금·운임 지수 등 | 원자재는 미국 에너지정보청(EIA) 4개(WTI, BRENT, NATGAS, JET_FUEL)만, 12/14 이전 숫자는 숨긴다. 시장 지수는 껐다(약관). 서버가 빠진 항목을 `stopped`로 알려 준다. | 빠진 항목은 칸을 지우거나 "Data paused" 한 줄. 출처 줄 "Prices: U.S. Energy Information Administration (EIA)". | `GET /impact/summary` 응답의 `market_snapshot.stopped` |
| P23 | 앱 결제 페이지 `/upgrade` (옛 화면, 앱·토스에서 남음) | Free, Pro, Pro+ | 이 브랜치에서 Pro+ 카드와 비교 표 칸을 숨기고 Pro 숫자(알림 50, 나라 10)만 고쳤다(`SHOW_PRO_PLUS=false`). 여행 패스는 앱에서 팔지 않는다. | 다시 그릴 때 Pro+ 코드를 지운다. 앱 안에서는 앱 밖 결제·문의로 보내는 안내가 스토어 정책에 걸릴 수 있어 업무용 링크는 웹(`platform==='web'`)에서만. | 남는 페이지 명세 `docs/surviving-pages-spec.md` 3장 |
| P24 | 관리자 `/admin/business` (새 페이지) | 없음 | 결제 단계 숫자(본 사람, 누른 사람, 로그인 필요, 이어짐, 결제창, 결제)와 업무용 문의 목록·상태·메모. 업무용 켜기는 관리자 사용자 화면에서 요금제를 business로 바꾼다. | 관리자 화면 톤에 맞추기만. 급하지 않음. | `/admin/paywall/funnel`, `/admin/business/funnel`, `/admin/business/inquiries` |

## 3. 연결할 때 주의

- `session()`의 `plan`은 Pro, 여행 패스, 업무용 모두 `'pro'`다(시안의 Pro 화면이 그대로 열리게). 업무용인지는 `session().tier==='business'`, 여행 패스인지는 `session().pass`로 본다.
- 시안의 `'plus'` 값은 더 쓰지 않는다. 지금은 `checkout('plus', …)`를 부르면 업무용 안내 페이지로 간다. P1을 고칠 때 이 길을 지운다.
- 결제 단계 기록: 요금제 창이 열리면(`#plans`) bridge가 알아서 `shown`을 남긴다. 버튼을 누르면 `checkout`/`buyPass`가 `click`과 `login_required`를 남긴다. 화면에서 따로 남기고 싶으면 `pricing.logPaywall(action, trigger)`. trigger 이름은 그 자리를 알 수 있게: `plans`, `place_limit`, `alert_limit`, `history`, `share`, `trip`, `checkin`.
- 서버 403 본문은 두 가지다. 기능 잠금은 `{code:'PLAN_REQUIRED', required:'pro'|'business', upgrade_url}`, 개수 상한은 `{code:'LIMIT_REACHED', what, limit, next_plan}`. `required`나 `next_plan`이 `business`면 요금제 창 대신 `/business`로 보낸다.
- DOM 이름(`#ovPlans`, `#proCta`, `#plusCta`, `#freeCta`, `#accP`, `#tm`)을 바꾸면 위 기록과 연결이 조용히 빠진다. 바꾸면 이 문서와 `frontend/lib/v2/pricing.ts`를 같이 고친다.
- 새 화면을 만들면 시안 검사 목록(`design/prototype/check/run.js`)에도 넣는다.

## 4. 언어

- 이 브랜치가 더한 화면 글자(`/business`, `/trip`, `/m`, 관리자)는 `frontend/lib/i18n.ts`에 한국어·영어만 있다(`biz_*`, `trip_*`, `moment_*`, `share_*`, `admin_business`). 나머지 8개 언어는 10개 언어 작업(#42) 방식으로 문구·언어 스레드가 더한다.
- 시안 문장(위 P1~P22)은 영어로 정한 뒤 `design/prototype/i18n/ko.js`와 나머지 언어 사전에 번역을 넣는다.

## 5. 사용자만 할 수 있는 것 (화면과 상관있는 것만)

- Dodo에 여행 패스 상품(5.99달러, 한 번 결제)을 만들고 상품 ID를 운영 변수 `DODO_PRODUCT_TRAVEL_PASS`에 넣기. 넣기 전에는 `available:false`라 여행 패스 줄을 숨긴다.
- Play Console의 Pro+ 상품을 판매 중지로 바꾸기(앱에서 Pro+를 살 수 없게).
- 업무용 첫 손님이 오면 관리자 화면에서 요금제를 business로 바꾸고, 청구는 Dodo 청구서나 계좌로.
