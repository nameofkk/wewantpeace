# 개편 디자인 → 메인 서비스 이식 준비 지시문 (2026-12-14)

받는 곳: 프로젝트 스레드(코디네이터·기능 작업자). 보내는 곳: 디자인 세션.

이 문서는 "새 디자인(캐빈)을 지금 운영 중인 서비스로 옮기기 전에 무엇을 해야 하나"를 한 장으로 정리한 지시문입니다.
주소·파일·서버 함수 하나하나의 자세한 표는 `docs/handoff-inventory-1214.md` 에 있습니다. 이 문서의 각 줄 끝 `(목록 2-1)` 같은 표시는 그 문서의 절 번호입니다.

## 0. 먼저 지킬 것

- 운영 배포(main 에 합치기), DB 구조 변경, 결제 설정 변경은 **신혁님 확인을 받은 뒤에만** 합니다. 아래 표에서 **[DB] [결제] [배포]** 표시가 붙은 줄이 그 대상입니다.
- main 에 합치면 Railway 가 바로 운영에 올립니다. 작업은 `claude/*` 브랜치에서 하고 PR 은 초안(draft)으로 엽니다.
- 결제 코드(Dodo 브리지 결제, Play Billing, StoreKit)는 디자인 세션이 고치지 않았습니다. 아래 결제 줄은 기능 작업자가 맡습니다.
- 기준 브랜치: `claude/redesign-v2` (PR #23). 시안 원본은 `design/prototype/index.html`(캐빈), `design/prototype/pages.html`(캐빈 밖 페이지). 운영 미리보기 `/v2` 는 `scripts/sync_v2.py` 가 시안에서 복사해 만듭니다. 서버 연결은 `frontend/lib/v2/bridge.ts`, 데이터는 `frontend/lib/v2/brief.ts`.
- 합쳐지지 않은 브랜치 `origin/claude/project-thread-8j0yye`(아래 "8j0yye")에 필요한 서버 기능이 많이 들어 있습니다. 이 브랜치와 갈라져 있어서(이쪽 36커밋, 저쪽 161커밋) 합칠 때 `bridge.ts`, `main.py`, `me.py`, `dodopayments.py` 에서 충돌이 납니다.

## 1. 반드시 먼저 막을 것 (정식 전환 전 필수)

시안은 서버가 없을 때도 화면이 돌아가게 만들어서, 운영에 그대로 올리면 사실이 아닌 것을 사실처럼 보여 주는 곳이 있습니다.

| # | 무엇 | 왜 위험한가 | 할 일 |
|---|---|---|---|
| 1 | 교전 레이어 표본 데이터 (`index.html` `const WE=[]` ~ `const DEMO`) | 난수로 만든 170건과 이름 붙은 고정 사건 3건(키이우·오데사·에일라트)이 상단 티커에 "Strike confirmed" 로 나감 | 걷어내거나 실데이터(8j0yye `conflict.py`, DB 0064)로 교체. [DB] (목록 0-1, 3-23) |
| 2 | "Simulate a new report" 버튼(`#wDemo`)과 새 이슈 연출의 표본 (`runDemo`, `HK.news`, `alertFx`) | 12-14 에 넣은 새 이슈 연출(아래 2장 ⑤)이 이 버튼으로만 돌아감. 표본 알림에는 "This report is simulated for the design preview.", 보드 새 줄에는 "Simulated in this preview" 가 붙음 | 운영에서는 버튼을 빼고, 같은 연출을 실제 이벤트로 부르게 연결(2장 ⑤). 실제 이벤트에는 "Simulated" 문구를 붙이지 않음 |
| 3 | 안전 체크인 거짓 성공 (`let CK`, `ckSend`) | 표본 연락처 "Mina"(example.com)가 기본값. 아무것도 보내지 않고 "Sent to 1 contact" 를 띄움. 연락처 추가도 "Invite sent" 만 띄움 | 서버(8j0yye `safety.py`)를 붙이기 전까지 버튼 숨김. [DB] (목록 0-2, 3-16) |
| 4 | 순간 공유·여행 카드 링크 | 서버 없이 `/m/xxxxxx`, `/trip/xxxxxx` 아무 글자 링크를 만들어 줌. 운영에 그 페이지가 없어 받은 사람에게 404 | 서버(8j0yye `sharing.py`)와 페이지를 붙이기 전까지 버튼 숨김. [DB] (목록 3-15) |
| 5 | 고정값·시뮬레이션 숫자 | 지도 레이어 6종(12-13 05:20 스냅샷 `const LAYD`), 친구 초대 "1 of 3 joined", 주간 연속 읽기 "3 in a row", 기여 배지 수, 콘솔 "1 of 5 sent today", 수집 칸 "230 feeds" | 실데이터로 바꾸거나, 값이 없으면 칸을 숨김. "Live" 표시는 실데이터에만 (목록 2-1) |

## 2. 디자인에는 있는데 운영(라이브)에는 없는 것

디자인이 약속하는 기능 중 운영 서버·화면에 아직 없는 것입니다. 서버가 필요한 것은 "서버" 칸에 적었습니다.

| # | 디자인 기능 | 서버 | 할 일 |
|---|---|---|---|
| ① | 새 요금제: Free·Pro·Business·여행 패스 $5.99(30일, 웹 단건). 한도 Free 2곳·하루 5건·7일 / Pro 10곳·50건·30일 / Business 50곳·200건·90일 | 운영은 아직 Free·Pro·Pro+ | `users.plan` 제약, `PLANS`, 프로모 코드, 지역·알림·기록 한도, Dodo 상품, 스토어 상품 ID, 플랜 순서 전부 변경. Pro+ 판매 중지와 후원자 기능 내보내지 않기 포함. [DB][결제] (목록 3-9, 3-29) |
| ② | 7일 무료 체험(카드 없음) | `/subscriptions/start-trial` 있음 | `bridge.checkout` 이 부르지 않아 유료 결제창이 열림. 연결. [결제] (목록 3-10) |
| ③ | 결제 완료 → 캐빈 영수증 `#paid`(도장) | Dodo 복귀 주소가 `/upgrade/success` 로 고정 | `/upgrade/success` 에서 캐빈 `#paid` 로 넘기거나 복귀 주소 변경. 웹훅보다 먼저 도착하는 경우 처리. [결제][배포] (목록 3-8) |
| ④ | 위 막대 ALERTS 표시등 (12-14 새로 넣음) | `GET /me/notifications` 있음 | 로그인한 사람에게만 보임(알림은 계정과 팔로우한 곳이 있어야 오므로, 비로그인에는 숨김이 맞음). 안 읽은 수는 알림함 목록으로 이미 셈. **새 알림이 들어온 순간**을 알 길이 없음: FCM 포그라운드 메시지(`onMessage`) 또는 사용자별 실시간 채널이 오면 `lampNew()` 를 부르도록 bridge 에 훅을 열어 줘야 함(지금은 시안 내부 `HK.lampNew`). 누르면 나는 소리 파일은 `/v2/tex/snd/lamp-strike.mp3` |
| ⑤ | 새 이슈 들어올 때 연출 (12-14 새로 넣음): 보드 상단 띠가 끊기고 "New report …" 가 흐름, 보드 Live 등이 호박색, 왼쪽 메뉴 버튼의 메시지 대기 불 깜빡임, 확인되면 보드 맨 위에 형광펜 칠한 새 줄 + "Verified" 고무도장, 선반 기기 그림(폰 잠금화면·노트북 위젯) 갱신, 팔로우한 곳이면 ALERTS 표시등 + 메시지 줄 | `GET /live/stream`(SSE) 있음 (`live.py`) | 지금 `/v2` 는 티커를 처음 불러온 값만 씀. SSE 를 구독해서 "새 보고(1곳)" 이벤트는 `HK.news(1, e)`, "확인됨(독립 3곳)" 이벤트는 `HK.news(2, e)` 로 넘기면 됨. 이벤트에 필요한 값: 장소(place, area, 나라 코드), 제목, 매체 수, 시각, 사건 id. 연출이 몰리지 않게 한 번에 하나씩, 띠 끊김은 몇 분에 한 번만. (목록 확인 필요 12) |
| ⑥ | 광고성 정보 수신 동의: 이메일·푸시·야간 푸시(21~08시) 따로, 동의한 날짜, 결과 안내 | 이메일 동의 열 하나뿐 | 푸시·야간 동의 열과 각 시각, 결과 안내 메일, 2년마다 재확인 작업, 광고 메일 "(광고)" 머리와 수신거부 링크. 정보통신망법 제50조. [DB] (목록 3-2~3-5) |
| ⑦ | 설정 언어 10개 | 받아서 저장만 함 | 주간 메일·브리프·푸시·소식 제목·약관이 ko/en 만 나감. 10개 언어 사전(PR #42)이 합쳐지지 않음. 시안 문구는 영어만. (목록 5장) |
| ⑧ | 콘솔 알림 켜기·조용한 시간 | `/me/push-tokens`, `/me/preferences` 있음 | `/v2` 에 푸시 권한 요청·토큰 등록이 없어 스위치가 화면만 바뀜. `lib/fcm.ts` 재사용해 bridge 함수 추가 (목록 3-27) |
| ⑨ | Business 문의 2단계 | 없음 (8j0yye 에 `POST /business/inquiries`) | 지금은 hello@ 메일 창으로 대신함. 시안이 부르는 `bizInquiry` 와 8j0yye `pricing.sendInquiry` 이름을 맞춰 연결. 관리자 화면 `/admin/business` 포함. [DB] (목록 3-1) |
| ⑩ | 그 밖에 8j0yye 에 있는 서버 기능 | 8j0yye | 도시+반경·여행 날짜 장소, 알림 방식(즉시·하루·주간 요약), 매일판 07:00, 타임머신 기록 7·30·90일, 검증 참여·배지, 재방문·정정 공개 기록, 순위 API, 지도 레이어 실데이터, 출처 신선도, 위젯 토큰, 캘린더 가져오기, Business 도구(API 키·웹훅·CSV). 대부분 [DB] (목록 3-11~3-26) |
| ⑪ | 실제 홈 화면 위젯·다이내믹 아일랜드·PC 위젯 | 8j0yye `widget.py` | 디자인은 시안 `#widgets` 창으로 끝남. 실제 위젯은 앱을 새로 빌드해야 함. [DB][배포] |
| ⑫ | 웹 해지 때 Dodo 구독도 해지 | `/subscriptions/cancel` 이 DB 만 바꿈 | 연결. [결제] (목록 3-28) |

## 3. 운영(라이브)에는 있는데 디자인에 없는 것 (디자인을 더 만들어야 하나)

| 운영 기능 | 지금 디자인 | 결정할 것 |
|---|---|---|
| 커뮤니티 게시판 `/community/*` (글쓰기·북마크·내 글) | 없음. 티커의 공지 줄만 `/community/{id}` 로 연결 | 남길지 정해야 함. 남기면 캐빈 안 화면을 새로 디자인, 없애면 공지 줄의 연결 대상 변경 |
| 전체 이슈 검색 `/search` | 보드·신문 안 검색칸은 오늘 브리프 안에서만 찾음 | 지난 이슈 전체 검색을 디자인에 넣을지, 없앨지 |
| 토스 로그인, 앱 WebView 구글 리다이렉트 복귀 (`checkGoogleRedirectResult`) | 캐빈 로그인에 토스 없음. 복귀 처리는 `/login` 페이지에서만 | 캐빈 로그인에 옮겨야 함(디자인 추가는 버튼 하나) |
| 프로모 코드 입력 (`/upgrade`) | 요금제 창에 없음 | 계속 쓸지 정하고, 쓰면 요금제 창에 입력칸 추가 |
| 관리자 화면 21개 `/admin/*` | 개편 범위 밖 | 그대로 유지. `/admin/business` 만 새 화면 |
| 용어 사전 `/settings/glossary` (KScore·긴장도) | `#method` 계산법 | 점수는 폐지됐으므로 삭제 후보 |
| 온보딩 배너·환영 창·앱 설치 권유·스마트 앱 배너 | 캐빈 둘러보기(1 of 5), 선반의 앱 카드 | 옛 부품은 은퇴 |

## 4. 연결이 안 된 페이지·링크

| 어디서 | 어디로 | 문제 |
|---|---|---|
| 캐빈의 약관·개인정보·환불·삭제 링크 19곳 | `/v2/pages.html#terms` 등 | 운영 `/terms` 등이 아니라 표본 시안 페이지로 감. 정식 전환 때 운영 주소로 바꾸기 (`sync_v2.py`) |
| pages.html 전체 | `/v2/pages.html#…` | 표본 데이터(`data.sample.js`)만 읽음. 서버 연결 없음 |
| pages.html 가 가리키는 새 주소 | `/business`, `/m/{slug}`, `/trip/{slug}`, `/settings/business`, `/admin/business`, `/newsletter/daily/unsubscribe` | 이 브랜치 운영에 페이지 없음(8j0yye 에 일부) |
| 캐빈 이야기 태블릿 `#story-N` | 순번 해시 | 푸시·메일·공유의 `/issues/{uuid}` 를 캐빈 태블릿으로 바로 열 수 없음. id 로 여는 해시 필요 |
| `bridge.manage()` 플랜 관리·해지 | `/settings` → `/upgrade` | 옛 화면 두 개를 거침 |
| `bridge.checkout()` 앱·토스 | `/upgrade?plan=pro_plus…` | 옛 화면, Pro+ 이름 |
| 티커 공지 줄 | `/community/{id}` | 디자인에 없는 옛 화면 (3장 결정에 따라) |
| Business "Talk to us" | `mailto:hello@…` | 서버 접수 없음 (2장 ⑨) |

## 5. 아직 옛 모양인 페이지와 처리 (남길 것 / 바꿀 것 / 없앨 것)

### 5-1. 주소는 남기고 모양만 새 디자인으로 바꿀 것 (주소를 지우면 안 됨)

`/issues/{id}`(푸시·메일·공유·사이트맵이 씀), `/issues/country/{code}`, `/upgrade`(앱 결제), `/upgrade/success`(Dodo 복귀), `/terms` `/privacy` `/refund` `/account-deletion`(Play 정책·스토어 등록), `/brief` `/brief/confirm` `/brief/unsubscribe`, `/unsubscribe`, `/newsletter`, `/weekly/{week}`, `/reports/weekly`(권한을 Business 로), `/api-docs`, 404·오류·로딩, `offline.html`.
디자인은 pages.html 에 전부 있습니다(목록 2-4).

### 5-2. 기술 파일: 지우면 안 되고 내용만 고칠 것

| 파일 | 고칠 것 |
|---|---|
| `/manifest.json` | TWA 가 읽음. 바로가기 `/map` `/tension` `/feed` 와 "195개국" 문구 |
| `/.well-known/assetlinks.json` | 그대로 (TWA 주소창 안 뜨게) |
| `/sitemap.xml` | 은퇴할 주소 빼고 `/refund` `/account-deletion` `/brief` 넣기 |
| `/llms.txt` 두 곳 | ACLED, Pro+, 0~100 점수 문구 |
| `frontend/app/layout.tsx` 메타·JSON-LD, `middleware.ts` 봇 HTML, `app/page.tsx` 숨김 소개 | "195 countries", Tension Index, 옛 가격, KScore |
| 서버 문구 `me.py` "Pro+로 업그레이드해주세요", `push_service.py` "Pro+ 100건" | 새 요금제 문구 |
| 옛 메일 템플릿 (`templates/newsletter/*`, `trial_*.html`, `worker/tasks.py`) | `/map`, `/issues/view`, `/settings`, `/upgrade` 링크. 주소를 살리거나 리다이렉트 |
| 백엔드 웹훅 `/payments/dodo/webhook`, 스토어 RTDN·Apple 알림 | 주소 유지 (프론트 교체와 무관) |

### 5-3. 리다이렉트 걸고 은퇴시킬 옛 주소

| 옛 주소 | 새 자리 |
|---|---|
| `/onboarding` | 캐빈 홈 |
| `/home` | `#board` |
| `/map` | `#window` |
| `/tension` | `#board` (Most verified 순위) |
| `/feed` | `#list` |
| `/notifications` | `#inbox` (업링크 프린터) |
| `/settings` | `#settings` (계정 태블릿). 체험 안내 메일 템플릿을 고친 뒤 |
| `/settings/referral` | `#shelf` |
| `/settings/glossary` | `#method` |
| `/search`, `/community/*` | 3장 결정 뒤 |

`/issues/view`, `/issues/country-view`, `/community/post-view` 는 토스 미니앱을 계속 운영하면 남겨야 합니다.

### 5-4. 은퇴할 옛 부품

`(main)/layout.tsx` 의 `BottomNav`, `NewEventBanner`(영어 화면에 한국어 주제가 뜨는 버그 있음), `WelcomeModal`, `OnboardingBanner`, `PWAInstallPrompt`, `SmartAppBanner`. `components/dashboard/*` 14개(KScore·RiskRadar 등), 점수 막대·차트 4개, `PaywallModal`·`UpgradeNudgeBanner`(Pro+ 판매), `AppTour`, `splash-screen`, `app-header`, `live-strip`, `LoginModal`, `NewsletterCTA`.

## 6. 그 밖에 전달할 것

1. **최종 주소 결정**: 캐빈을 `/` 로 올릴지 `/v2` 로 둘지. 미들웨어 rewrite, 봇 HTML, noindex 해제(`app/v2/layout.tsx`, `sync_v2.py` 가 pages.html 에 넣는 noindex), 사이트맵이 이 결정을 따라갑니다. [배포]
2. **프론트 배포 규칙**: `railway.json` 은 backend 용. 프론트 배포 때만 잠깐 `Dockerfile.frontend` 로 바꾸고 바로 되돌립니다(CLAUDE.md). worker 는 `numReplicas=1` 유지(beat 중복 방지).
3. **앱 영향**: Play 앱(Expo WebView `mobile/`), TWA(`android-twa-legacy/`), iOS(WKWebView), 토스 미니앱이 같은 웹을 엽니다. 캐빈의 3D(WebGL)가 WebView 에서 잘 도는지, `/v2` 구글·애플 리다이렉트 로그인이 복귀 뒤 끝나는지, 앱 결제 메시지(`PURCHASE_REQUEST`, `RESTORE_PURCHASES`), FCM 토큰 주고받기를 실제 기기에서 확인해야 합니다. 새 요금제를 앱에서 팔려면 스토어 상품과 앱 빌드가 다시 필요합니다. [결제][배포] (목록 6장)
4. **연락처**: 시안의 연락처는 hello@wewantpeace.live, 보내는 주소는 `WeWantPeace <noreply@wewantpeace.live>`. 운영 `frontend/lib/legal-data.ts` 의 `CONTACT_EMAIL` 도 hello@ 로 맞춰야 합니다(지금 값이 다름).
5. **쿠키 동의**: 결정 기록에는 "쿠키 배너 없음"인데 시안에는 EU·영국·스위스용 쿠키 동의 줄과 설정 스위치가 있습니다. 어느 쪽인지 정해 주세요.
6. **주간 메일이 광고성 정보인지**: 시안은 주간 메일을 광고 동의 이메일 항목에 묶었습니다. 그렇다면 "(광고)" 표기가 필요한지 법률 확인이 필요합니다.
7. **문구 번역**: 12-13 이후 새 영어 문구(Business 칸, 영수증, 광고 동의, 업링크 프린터, ALERTS 표시등·메시지 줄, 새 이슈 연출 문구)는 아직 번역 전입니다. 목록은 `docs/design-directives-1214.md` 8장과 11장.
8. **화면 크기 검사**: 디자인을 고치면 `node design/prototype/check/run.js <이름>` 로 12가지 크기 × 모든 화면에서 문제 0건을 확인한 뒤 보고합니다(CLAUDE.md).
9. **소리 파일**: `/v2/sound/*`(효과음 51개, CC BY 크레딧 `sound/CREDITS.md`), `/v2/tex/snd/placard-tap.mp3`(명판), `/v2/tex/snd/lamp-strike.mp3`(ALERTS 표시등). 소리 설정은 기기에 저장되고, 동작 줄이기 설정을 따릅니다.
10. **확인 못 한 것**: 8j0yye 의 DB 마이그레이션 0064~0078 이 운영 DB 에 이미 적용됐는지(DB 조회 금지라 확인 못 함), `/r/{code}` 단축 링크가 가리키는 주소, `/account-deletion`·`/refund` 를 처음 여는 사람이 `/onboarding` 으로 튕기는지(`onboarding-guard.tsx` 의 `SHAREABLE_PATHS`), 지금 Play 에 올라간 앱이 Expo 인지 TWA 인지.

## 7. 권하는 순서

1. 1장(거짓 성공·표본 데이터 막기)
2. 8j0yye 합칠지 결정 → 합친다면 충돌 정리
3. 요금제 개편 서버 작업과 결제 복귀(2장 ①②③⑫) [DB][결제]
4. 실시간 연결(2장 ④⑤⑧): SSE·푸시 토큰
5. 옛 모양 페이지 교체(5-1)와 기술 파일 문구(5-2)
6. 번역(2장 ⑦, 6장 7)
7. 최종 주소 결정과 리다이렉트(5-3), 앱 기기 확인(6장 3) → 신혁님 확인 → 배포 [배포]
