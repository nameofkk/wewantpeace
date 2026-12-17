# 개편 화면 ↔ 본서비스 차이 목록 (인수인계용)

작성일 2026-12-14. 저장소를 읽기만 해서 만든 목록입니다. 운영 주소·DB·Railway 는 열어 보지 않았습니다.

**기준**
- 개편 쪽: 브랜치 `claude/redesign-v2`, 커밋 `1206d3ad` (2026-12-14 17:36 UTC). 작업 트리에 커밋 안 된 시안 수정 5개 파일이 있습니다(다른 세션이 작업 중). 그래서 시안 줄 번호는 대략(±몇 줄)입니다. 함수·상수 이름을 함께 적었습니다.
- 운영 쪽: `origin/main` = `f5a0b0ef` (2026-11-20). 이 환경에 받아 둔 원격 정보 기준이고 `git fetch` 는 하지 않았습니다. `claude/redesign-v2` 는 main 에 69 커밋을 더한 상태입니다. main 에는 `frontend/app/v2` 가 없어서 운영 `/v2` 는 404 입니다.
- 시안 원본: `design/prototype/index.html` (캐빈), `design/prototype/pages.html` (캐빈 밖 페이지). 운영 미리보기 사본은 `frontend/public/v2/` (`scripts/sync_v2.py` 가 만듦). 실제 서버 연결은 `frontend/lib/v2/bridge.ts`, 데이터는 `frontend/lib/v2/brief.ts` 가 맡습니다.
- **"8j0yye"** 는 아직 합쳐지지 않은 원격 브랜치 `origin/claude/project-thread-8j0yye` (마지막 커밋 2026-12-13)를 줄여 쓴 것입니다. 이 문서에서 "없음"이라고 적은 서버 기능 중 상당수가 이 브랜치에 들어 있습니다. 서버 라우터 17개, DB 마이그레이션 0064~0078, 더 많이 연결된 bridge(`pricing.ts`), 페이지 `/business`, `/m/[slug]`, `/trip/[slug]`, `/admin/business` 가 있습니다. 다만 이 브랜치와는 갈라져 있습니다(이쪽에만 36커밋, 저쪽에만 161커밋).
- 승인 표시: **[DB]** DB 구조 변경, **[결제]** 결제·구독, **[배포]** 운영 배포. 이 셋은 신혁님 승인이 필요합니다.

---

## 0. 핵심 요약

1. `/v2` 의 교전 레이어는 **가짜 표본 데이터**를 씁니다. 난수로 만든 170건과 이름 붙은 고정 사건 3건(키이우·오데사·에일라트)이 상단 티커에 "Strike confirmed" 로 나갑니다. "Simulate a new report" 버튼도 그대로 있습니다. 위치는 `index.html` 의 `const WE=[]` ~ `const DEMO` (~6511-6525) 입니다. 정식 전환 전에 반드시 걷어내거나 실데이터(8j0yye `conflict.py`)로 바꿔야 합니다.
2. 서버가 없을 때 **"보냈다·만들었다"고 거짓으로 알리는 곳**이 `/v2` 에 있습니다. 로그인한 사람이면 누구나 계정 태블릿의 "Safety check-in" 을 열 수 있는데, 표본 연락처 "Mina"(example.com, 확인됨 상태)가 미리 들어 있고, 누르면 아무것도 보내지 않으면서 "Sent to 1 contact: you are safe / you need help" 라고 띄웁니다(`index.html` `let CK` ~5263, `ckSend` ~5279-5283). 연락처 추가도 "Invite sent to …" 라고만 띄우고 메일을 보내지 않습니다(~5309). 순간 공유·여행 카드는 `https://www.wewantpeace.live/m/xxxxxx`, `/trip/xxxxxx` 같은 아무 글자 링크를 만들어 주는데, 그 페이지는 운영에 없어서 받은 사람에게는 죽은 링크입니다(~5247, ~5256). 안전과 관련된 기능이라 정식 전환 전에 반드시 막거나 서버(8j0yye `safety.py`, `sharing.py`)를 붙여야 합니다. 그 밖에 지도 레이어 6종은 12-13 05:20 에 찍어 둔 고정 스냅샷(`const LAYD`, ~6601)이고, 친구 초대 수·주간 연속 읽기·기여 배지 수도 고정값이거나 시뮬레이션입니다.
3. 요금제가 서버와 다릅니다. 시안은 Free·Pro·Business·여행 패스이고, 서버·앱은 아직 Free·Pro·Pro+ 입니다. 한도(장소 수, 하루 알림 수), DB 플랜 제약, Dodo 상품, 스토어 상품 ID 를 모두 바꿔야 합니다. [DB][결제]
4. 결제가 끝나면 Dodo 가 `/upgrade/success` 로 돌려보내도록 고정돼 있습니다(`backend/app/routers/dodopayments.py:272,340`). 그래서 캐빈의 `#paid` 영수증 화면으로 오는 길이 없습니다. [결제]
5. Business 문의를 받는 서버 주소가 이 브랜치에 없어서 메일 창(hello@)으로 대신합니다. 8j0yye 에는 `POST /business/inquiries` 가 있지만, 시안이 부르는 이름은 `bizInquiry` 이고 그쪽 이름은 `pricing.sendInquiry` 라서 서로 맞지 않습니다.
6. 광고성 정보 동의는 이메일 하나뿐입니다. 푸시·야간 푸시 동의 열, 결과 안내 메일, 2년 재확인 작업이 없습니다. 관리자 광고 메일에는 "(광고)" 머리도 수신거부 링크도 없습니다. [DB]
7. 화면 언어는 10개를 고를 수 있지만, 실제로 나가는 것은 ko/en 두 개뿐입니다. 주간 메일, 푸시, 소식 제목, 약관이 그렇고, 시안 문구는 영어만 있습니다. 10개 언어 사전(PR #42)은 합쳐지지 않은 브랜치에만 있습니다.
8. 7일 무료 체험(카드 없음)이 연결돼 있지 않습니다. 서버 `/subscriptions/start-trial` 은 있지만 bridge 가 부르지 않아서, 체험 버튼을 누르면 유료 결제창이 열립니다.
9. `/v2` 에는 푸시 알림 권한을 요청하고 토큰을 등록하는 흐름이 없습니다. 콘솔의 알림·조용한 시간 스위치는 화면만 바뀝니다. 앱 사용자가 캐빈으로만 들어오면 새 사용자에게 푸시가 안 갑니다.
10. 법적 문서의 연락처가 다릅니다. 시안은 hello@ 이고, 운영 `frontend/lib/legal-data.ts` 의 `CONTACT_EMAIL` 은 hello@ 가 아닙니다(값은 적지 않음).

---

## 1. 본서비스 라우트 → 디자인 대응

권고: **그대로 대체**(주소는 두고 새 디자인으로 다시 구현) / **디자인 추가 필요** / **리다이렉트** / **삭제 후보** / **유지**(개편 범위 밖이거나 기술 파일).

### 1-1. 페이지

| 주소 | 하는 일 | 디자인 대응 | 권고 | 파일 |
|---|---|---|---|---|
| `/` | 첫 화면. 미들웨어가 온보딩 안 한 사람은 `/onboarding` 으로 rewrite, 검색 봇에게는 따로 만든 HTML. 브라우저는 `/home` 또는 `/onboarding` 으로 이동 | index.html `#home` | 그대로 대체. 미들웨어 rewrite·봇 HTML 문구도 교체 [배포] | `frontend/app/page.tsx`, `frontend/middleware.ts` |
| `/onboarding` | 소개 + 나라 고르기 | `#home` 스크롤 단계, `#signup` 나라 2곳 | 리다이렉트 → 캐빈 홈 | `frontend/app/(auth)/onboarding/page.tsx` |
| `/login` | 로그인·가입(구글·애플·이메일·토스). 앱 WebView 구글 리다이렉트 복귀 처리(`checkGoogleRedirectResult`) | `#login`, `#signup` | 리다이렉트 → `#login`. 토스 로그인과 리다이렉트 복귀 처리를 먼저 옮겨야 함 | `frontend/app/(auth)/login/page.tsx` |
| `/home` | 옛 대시보드(트렌딩 카드, KScore, 리스크 레이더, 영향 분석) | `#window`, `#board` | 리다이렉트 → `#board` | `frontend/app/(main)/home/*` |
| `/map` | MapLibre 지도 | `#window` 지구본 + 레이어 | 리다이렉트 → `#window` | `frontend/app/(main)/map/*` |
| `/tension` | 나라별 긴장도 0~100 점수·차트 | `#board` "Most verified" 순위 + `#method` (점수는 디자인에서 폐지) | 리다이렉트 → `#board` | `frontend/app/(main)/tension/*` |
| `/feed` | 실시간 분쟁 피드 | `#list` 오늘의 신문 | 리다이렉트 → `#list` | `frontend/app/(main)/feed/*` |
| `/search` | 전체 이슈 검색(`/issues/search`) | 보드·신문 안 검색칸(오늘 브리프 안에서만 찾음) | 결정 필요: 디자인 추가 필요(전체 검색) 또는 삭제 후보 | `frontend/app/(main)/search/page.tsx` |
| `/issues/{id}` | 이슈 상세. 푸시·메일·공유·사이트맵이 여기로 옴 | pages.html `#issue/{i}`, 캐빈 `#story-N` 태블릿 | 그대로 대체(주소 유지) | `frontend/app/(main)/issues/[id]/*` |
| `/issues/view?id=` | 토스 정적 빌드용 이슈 상세 | 위와 같음 | 유지(토스). 웹에서는 `/issues/{id}` 로 리다이렉트 | `frontend/app/(main)/issues/view/page.tsx` |
| `/issues/country/{code}` | 나라 페이지 | pages.html `#country/{cc}`, 캐빈 `#place-CC` | 그대로 대체 | `frontend/app/(main)/issues/country/[code]/*` |
| `/issues/country-view?code=` | 토스용 나라 목록 | 위와 같음 | 유지(토스) | `frontend/app/(main)/issues/country-view/*` |
| `/community`, `/community/{postId}`, `/community/{postId}/edit`, `/community/new`, `/community/my`, `/community/bookmarks`, `/community/post-view` | 커뮤니티 게시판 | 디자인에 없음. 티커의 공지 줄만 `/community/{id}` 로 연결 | 결정 필요: 디자인 추가 필요 또는 삭제 후보 | `frontend/app/(main)/community/*` |
| `/notifications` | 알림함 | 캐빈 `#inbox`(업링크 프린터), pages.html `#inbox` | 리다이렉트 → `#inbox` (pages.html 의 `MOVED` 표와 같은 뜻) | `frontend/app/(main)/notifications/page.tsx` |
| `/settings` | 설정: 관심 지역, 알림·조용한 시간, 푸시 권한, 언어 ko/en, 테마, 광고 동의, 탈퇴 | 계정 태블릿 `#settings`, `#account` | 리다이렉트 → `#settings`. 체험 안내 메일과 `bridge.manage()` 가 아직 이 주소를 씀 | `frontend/app/(main)/settings/page.tsx` |
| `/settings/referral` | 친구 초대 | 선반 "Invite 3 friends" 카드 | 리다이렉트 → `#shelf` | `frontend/app/(main)/settings/referral/page.tsx` |
| `/settings/glossary` | 용어 사전(KScore·긴장도) | `#method` 계산법 | 삭제 후보(→ `#method`) | `frontend/app/(main)/settings/glossary/page.tsx` |
| `/upgrade` | 요금제·결제: Dodo 웹, Play Billing, iOS StoreKit, 체험, 프로모 코드, 해지 | 캐빈 `#plans`, pages.html `#upgrade` | 그대로 대체(주소 유지). 앱 결제 코드는 그대로 옮겨야 함 [결제] | `frontend/app/(main)/upgrade/client.tsx` |
| `/upgrade/success` | Dodo 결제 뒤 돌아오는 곳 | pages.html `#upgrade-done` → 캐빈 `#paid` | 그대로 대체(주소 유지, 3초 뒤 캐빈 `#paid` 로) [결제] | `frontend/app/(main)/upgrade/success/page.tsx` |
| `/reports/weekly` | 유료 주간 리포트·PDF (지금은 Pro+ 전용) | pages.html `#weekly` (Business 리포트) | 그대로 대체(권한을 Business 로) | `frontend/app/(main)/reports/weekly/page.tsx` |
| `/api-docs` | 공개 API 문서(`/public/*`) | pages.html `#api` (Business API 키) | 그대로 대체(12-13 결정: API 문서 유지) | `frontend/app/(main)/api-docs/page.tsx` |
| `/terms`, `/privacy`, `/refund` | 약관·개인정보·환불 (ko/en) | 선반 문서 바인더(`#ovDocs`), pages.html `#terms` `#privacy` `#refund` | 그대로 대체(주소 유지: 스토어·메일·심사) | `frontend/app/terms/`, `privacy/`, `refund/`, `frontend/lib/legal-data.ts` |
| `/account-deletion` | 로그인 없이 여는 계정 삭제 안내 (Play 데이터 보안 양식 주소) | 바인더 "Deletion", pages.html `#deletion`, 태블릿 del1/del2 | 그대로 대체(주소 유지 필수) | `frontend/app/account-deletion/page.tsx` |
| `/brief`, `/brief/confirm`, `/brief/unsubscribe` | 비회원 주간 브리프 구독·확인·해지 | pages.html `#brief`, `#brief-ok`, `#brief-off` | 그대로 대체 | `frontend/app/brief/*` |
| `/unsubscribe` | 회원 주간 메일 해지·언어 바꾸기 | pages.html `#unsub` | 그대로 대체 | `frontend/app/unsubscribe/page.tsx` |
| `/newsletter` | 지난 메일 보관함 | pages.html `#archive` | 그대로 대체 | `frontend/app/newsletter/page.tsx` |
| `/v2` | 개편 미리보기 (noindex, 운영 404) | index.html 전체 | 정식 주소로 올리기(noindex 해제, 최종 주소 결정) [배포] | `frontend/app/v2/*`, `frontend/components/v2/V2App.tsx` |
| `/admin` 외 21개 (`comments` `content` `feedbacks` `guide` `issues` `kpi` `links` `logs` `marketing` `monitoring` `newsletter` `partners` `pipeline` `posts` `settings` `social` `sources` `subscriptions` `users` `weekly-report` `weekly`) | 직원용 관리 화면 | 개편 범위 밖. 단 pages.html `#adminbiz` = `/admin/business` 는 새 화면 | 유지. `/admin/business` 는 디자인 추가 필요(8j0yye 에 페이지 있음) | `frontend/app/admin/*` |

### 1-2. 라우트 핸들러·기술 파일

| 주소 | 하는 일 | 디자인 대응 | 권고 | 파일 |
|---|---|---|---|---|
| `/weekly/{week}` (route.ts) | 주간 메일 웹판. 백엔드 `/newsletter/weekly/{week}` HTML 을 그대로 내보냄. lang 은 ko/en 만 | pages.html `#weekly-web` ("서버가 그림") | 유지. 모양은 `worker/weekly/render.py` 가 정함 | `frontend/app/weekly/[week]/route.ts` |
| `/issues/{id}/og`, `/issues/country/{code}/og` (route.tsx) | 링크 미리보기 이미지 1200×630 | pages.html `#og` | 유지(12-14 에 새 디자인 이미 반영) | `frontend/lib/server/og-card.tsx`, 두 `og/route.tsx` |
| `/sitemap.xml` (sitemap.ts) | `/` `/home` `/feed` `/map` `/tension` `/search` `/upgrade` `/terms` `/privacy` (+`?lang=en`), 나라·이슈 | 없음 | 고쳐야 함: 은퇴할 주소는 빼고, 새 주소와 `/refund` `/account-deletion` `/brief` 등은 넣기 | `frontend/app/sitemap.ts` |
| `/robots.txt` | 크롤러 규칙 | 없음 | 유지(새 주소 반영) | `frontend/public/robots.txt` |
| `/manifest.json` | PWA·TWA 매니페스트. 바로가기 `/map` `/tension` `/feed`, "195개국" 문구 | 없음 | 고쳐야 함(바로가기·문구). TWA 가 읽는 파일이라 지우면 안 됨 | `frontend/public/manifest.json` |
| `/.well-known/assetlinks.json` | 안드로이드 TWA 앱 연결 확인 | 없음 | 그대로 유지(필수) | `frontend/public/.well-known/assetlinks.json` |
| `/llms.txt`, `/.well-known/llms.txt` | AI 크롤러 안내. 옛 기능·가격·Pro+·ACLED·AI 분류 모델 이름이 적혀 있음 | 없음 | 고쳐야 함 | `frontend/public/llms.txt`, `frontend/public/.well-known/llms.txt` |
| `/offline.html`, `/sw.js`, `/firebase-messaging-sw.js` | PWA 오프라인 화면, 푸시를 누르면 `/issues/{cluster_id}` 로 이동 | pages.html `#offline` | offline.html 은 새 디자인으로, 서비스워커는 유지 | `frontend/public/*` |
| `not-found.tsx`, `error.tsx`, `(main)/error.tsx`, `issues/[id]/loading.tsx` | 404·오류·로딩 | pages.html `#notfound`, `#error`, 각 화면의 로딩 상태 | 그대로 대체 | `frontend/app/*` |
| Next API 라우트 | 없음 (`frontend/app/api` 가 없고 API 는 모두 FastAPI) | | | |

---

## 2. 디자인 화면 → 본서비스·서버 대응

"서버" 칸은 이 브랜치(`claude/redesign-v2`)의 `backend/app/routers/*.py` 기준입니다. 라우터 접두어는 `backend/app/main.py:285-303` 에서 등록합니다.
"bridge" 칸: **예**(실제 연결) / **부분** / **표본만**(시안 예시·고정값) / **메일 대체** / **아니오**(연결 없음).

### 2-1. 캐빈 벽과 기능 (index.html)

| 화면 (해시) | 무엇 | 운영 페이지 | 필요한 서버 주소 | 서버 (이 브랜치) | bridge |
|---|---|---|---|---|---|
| `#home` | 인트로, 3D 지구 24시간 재생, 단계별 소개, 요금 요약 | `/`, `/onboarding` | `GET /issues`, `/issues/{id}`, `/tension/all`, `/tension/country/{cc}/history`, `/community/pinned-notices`, `/health` | 있음 (`issues.py`, `tension.py`, `community.py`, `main.py`) | 예 (`brief.ts` `loadBrief`) |
| `#window` 지구본·핀·카드 | 오늘 확인된 소식 | `/map`, `/home` | 위와 같음 | 있음 | 예 |
| `#window` 상단 티커 | 확인·정정·공지·교전 줄 | `/home` live-strip | `GET /live/stream`(SSE), `/live/ticker` | 있음 (`live.py`) | 부분: 처음 불러온 값만 쓰고 실시간 갱신이 없음. 공지는 옛 `/community/{id}` 로 연결 |
| `#window` 교전 레이어 | 교전 표시, 발사 지점 추정, "Simulate a new report" | 없음 | `GET /conflict/events` | 없음 (8j0yye `conflict.py`, DB 0064) | **표본만(가짜)**: 난수로 만든 170건 + 고정 3건이 티커에 "Strike confirmed" 로 나감 (`const WE`, `DEMO`) |
| `#window` 지도 레이어 6종 | 야간 조명, 피해 지도, 난민, 공역 경고, 화재(Pro), 인터넷 끊김(Pro, 숨김) | `/map` 일부 | `/layers/*`, `/signals/firms`, `/signals/outage` | `/signals/firms`·`/outage` 있음 (`signals.py`), `/layers/*` 없음 (8j0yye `layers.py`) | 표본만: 12-13 05:20 고정 스냅샷 (`const LAYD`) |
| `#window`/`#console` 타임머신 7·30·90일 | 지난 이야기 다시 보기(요금제 한도) | `/home` 기록 | `GET /history/stories` | 없음 (8j0yye `history.py`, DB 0077) | 아니오 (bridge 에 `history()` 없음) |
| `#board` 오늘 바뀐 것·필터·Following | 목록, 팔로우한 곳 | `/home`, `/feed`, `/settings` | brief + `/me/areas` | 있음 (`me.py:239-350`) | 예 (나라만. 도시+반경은 2-3) |
| `#board` Most verified 순위 | 7일 독립 매체 수 순위, 30일 범위 선 | `/tension` | `GET /tension/rank` | 없음 (8j0yye `tension_rank.py`) | 부분: `brief.ts` 가 24시간 `/issues` 합계 + 7일 `/tension` 기록으로 근사. `range`·`dir` 없음 |
| `#board` Corrections 공개 기록 | 정정 목록 | 없음 | `GET /corrections` | 없음 (8j0yye `changes.py`, DB 0065) | 부분: `/issues/{id}` 의 48시간 change_logs 만 |
| `#board` 재방문 쪽지 | 지난 방문 뒤 바뀐 것 | 없음 | `GET /changes/since` | 없음 (8j0yye `changes.py`) | 아니오: `bridge.changes()` 는 있는데 시안이 부르지 않음. 기기에 저장한 시각으로만 셈 |
| `#board` Collection·Live status | 수집 상태, 출처별 최신 시각 | 관리자 화면만 | `/health`, `/sources/freshness` | `/health` 있음, freshness 없음 (8j0yye `sources.py`) | 부분: 피드 230개·"about 20 min" 이 고정값 (`brief.ts:301-303`). 출처 목록은 빈칸 |
| `#console` 알림 켜기·조용한 시간 | 푸시 켜고 끄기, 23~07시 조용히 | `/settings` | `POST /me/push-tokens`, `PATCH /me/preferences` (quiet_hours) | 있음 (`me.py:388-519`) | 아니오: 스위치가 화면만 바꿈. 푸시 권한 요청 없음 |
| `#console` "1 of 5 sent today", 다음 알림 미리보기 | 오늘 보낸 알림 수 | 없음 | 하루 발송 수 | `/me/paywall-cap` 이 있으나 뜻이 같은지 확인 필요 | 표본만(고정값) |
| `#console` 순간 공유 | 지금 지구본 링크 만들기 | 없음 | `POST /share/moments` | 없음 (8j0yye `sharing.py`) | 아니오. `pricing.shareMoment` 가 없으면 아무 글자로 `https://www.wewantpeace.live/m/xxxxxx` 링크를 만들어 보여 줌(~5247). 운영에 `/m/` 페이지가 없어 죽은 링크 |
| `#console` 주간 메일 | 월요일 메일 켜기 | `/settings` | `PATCH /me` `marketing_agreed_at` | 있음 (`me.py:211`) | 예 (`setMarketing`) |
| `#console` 매일판 07:00 | 아침 요약 메일 | 없음 | `/me/daily-edition` | 없음 (8j0yye `daily_edition.py`, DB 0069) | 아니오 |
| `#console` 알림 방식(즉시·하루·주간 요약) | | 없음 | `PATCH /me/preferences` `alert_frequency` | 없음 (8j0yye DB 0078) | 아니오 (`pricing.setFrequency` 없음) |
| `#shelf` 기기 미리보기·위젯 카드·안드로이드 앱 링크·소리 패널 | | `smart-app-banner` | 없음 | — | 화면만 (소리 설정은 기기에 저장) |
| `#shelf` 주간 연속 읽기 "3 in a row" | | 없음 | 읽음 기록 | 어느 브랜치에서도 찾지 못함 | 표본만(고정 3) |
| `#shelf` Help verify·기여 배지 | 출처 추가, 오류 신고, 배지 수 | 없음 | `POST /verification/clusters/{id}/sources`·`/reports`, `GET /verification/me` | 없음 (8j0yye `verification.py`, DB 0068) | 신고·출처: `/auth/feedback` 로 대신 보냄(있음, `auth.py:515`). 배지: 고정 2 (`bridge.badges()` 는 있는데 안 부름) |
| `#shelf` 공유 카드 | X·Reddit·Telegram 공유 | `ShareButton` | `/issues/{id}/og` | 있음(Next) | 예 (`WWPH.og`) |
| `#shelf` 친구 초대 "1 of 3 joined" | | `/settings/referral` | `GET /me/referral` | 있음 (`me.py:888`) | 아니오: 공유를 누르면 숫자가 오르는 시뮬레이션 (`let invJ`, ~5397) |
| `#list` 오늘의 신문 | 같은 브리프를 인쇄본으로, 장 넘김 | `/feed` | brief | 있음 | 예 |
| 장소 고르기 (도시+반경, 여행 날짜) | | 없음 | `GET /places/search`, `POST /me/areas` (radius) | 없음 (8j0yye `pricing.py`, DB 0078) | 아니오 (`pricing.addPlace`·`searchPlaces` 없음) |
| 여행 카드 공유 | 장소 하나와 반경의 7일 기록 링크 | 없음 | `POST/DELETE /me/areas/{id}/share`, `GET /share/trips/{slug}` | 없음 (8j0yye `sharing.py`) | 아니오. `pricing.shareTrip` 이 없으면 아무 글자로 `/trip/xxxxxx` 링크를 만들어 보여 줌(~5256). 죽은 링크 |
| 안전 체크인·연락처 | 확인 메일 받은 사람에게 안부 보내기. 계정 태블릿 "Safety check-in" 버튼(~4411)으로 로그인한 누구나 열 수 있음 | 없음 | `/me/contacts*`, `/me/checkins`, `/contacts/confirm`, `/contacts/unsubscribe` | 없음 (8j0yye `safety.py`) | 아니오, **거짓 성공**. 표본 연락처 "Mina"(example.com, 확인됨)가 기본값(`let CK` ~5263). `pricing.sendCheckin` 이 없으면 아무것도 보내지 않고 "Sent to 1 contact…" 표시(`ckSend` ~5279-5283). 연락처 추가도 "Invite sent to …" 토스트만(~5309) |
| 캘린더(ICS) 가져오기 | 여행 일정으로 장소 자동 추가 | 없음 | `/me/calendar-feeds*` | 없음 (8j0yye `business_tools.py`) | 아니오 |
| `?moment=` 다시 보기 | 받은 순간 링크 재생 | 없음 | `GET /share/moments/{slug}` 또는 `/history/at` | 없음 (8j0yye) | 아니오 |
| 쿠키 동의 줄·설정 스위치 | GA 쿠키 동의 | 없음 | — | — | 기기 저장 (확인 필요 참조) |
| 둘러보기 투어 (1 of 5) | | `AppTour` | — | — | 화면만 |

### 2-2. 오버레이 (OVH 목록)

| 화면 | 무엇 | 운영 페이지 | 필요한 서버 주소 | 서버 (이 브랜치) | bridge |
|---|---|---|---|---|---|
| `#plans` | Free/Pro 비교, 월·연·평생, 7일 무료(카드 없음) | `/upgrade` | `POST /payments/dodo/create-checkout`, `POST /subscriptions/start-trial`, `GET /plans`(여행 패스 판매 여부) | checkout·체험 있음 (`dodopayments.py:230`, `subscriptions.py:163`). `/plans` 없음 (8j0yye `pricing.py`) | 부분: 웹은 Dodo 결제창을 바로 열고, 앱·토스는 `/upgrade` 로 보냄. 체험은 start-trial 을 부르지 않아 유료 결제창이 열림. Pro+(`plus`) 연결이 남아 있음 (`bridge.ts:165-166, 508`) |
| `#plans` 여행 패스 $5.99 | 30일, 웹 결제만, 자동 갱신 없음 | 없음 | 단건 결제 상품 | 없음 (8j0yye bridge 에 `buyPass`) | 아니오 |
| `#plans` 구매 복원 | | `/upgrade` | `POST /subscriptions/store/restore` | 있음 (`store_subscriptions.py:185`) | 예 (iOS 만 기기 기록을 다시 보냄) |
| `#business`, `#business-plans`, `#business-history`, `#business-places` | 요금제 창 안 Business 칸: 포함 항목 11개, 제공하지 않는 것 4개, 문의 2단계 | 없음 | `POST /business/inquiries` | 없음 (8j0yye `pricing.py` 에 있음) | 메일 대체: `bizInquiry` 가 없으면 hello@ 로 내용을 채운 메일 창을 엶 (~3999-4051) |
| `#method` | 계산법 | `/settings/glossary` | `/sources/freshness` (출처 수·주기) | 없음 | 정적 문구. 출처 수는 값이 없어 "--" |
| `#widgets` | 위젯·다이내믹 아일랜드 시안 창 | 없음 | 실제 앱용 `/widget/*` | 없음 (8j0yye `widget.py`, DB 0074) | 시뮬레이션(의도된 것) |
| `#inbox` | 업링크 프린터 알림함 | `/notifications` | `GET /me/notifications`, `PATCH .../{id}/read`, `/read-all`, `/{id}/feedback` | 있음 (`me.py:564-640`) | 예 |
| `#signup`, `#login` | 아래 2-3 | | | | |
| `#account`, `#settings`, `#paid` | 아래 2-3 | | | | |
| `#story-N` | Incident file 태블릿: 사건 상세, 매체, 정정, 신고·출처 | `/issues/{id}` | `/issues/{id}`, `/issues/{id}/signals` | 있음 | 부분: 오늘 브리프에 고른 소식(최대 12개)만 보임. 해시가 순번이라 cluster id 로 열 수 없음(푸시·공유 링크를 캐빈으로 못 받음) |
| `#place-CC` | Country file 태블릿: 순위, 30일 흐름, 이야기, 정정 | `/issues/country/{cc}` | `/issues/country/{cc}/context`, `/tension/rank/{cc}` | context 있음, rank 없음 | 부분: 브리프 안의 소식·순위만 |
| `#ovDocs` 문서 바인더 | 약관·개인정보·환불·삭제, ko/en, 장 넘김 | `/terms` 등 | 없음(본문이 시안에 들어 있음) | — | 본문 내장. index.html·pages.html 의 `LEGAL` 은 `legal-data.ts` 와 문장이 같고, 연락처만 `{{CONTACT}}` → hello@. sync_v2.py 는 두 시안끼리만 비교하고 `legal-data.ts` 와는 비교하지 않음 |

### 2-3. 계정 태블릿 단계 (`acGo`, `ACM`)

| 단계 | 무엇 | 운영 페이지 | 필요한 서버 주소 | 서버 (이 브랜치) | bridge |
|---|---|---|---|---|---|
| `#signup` 0~3, done | 구글·애플·이메일 → 별명·생년·약관·광고 동의 → 나라 2곳 → 알림(확인됨·빠른) | `/login`, `/onboarding` | Firebase, `GET /auth/check-nickname`, `POST /auth/register`, `POST /me/areas` | 있음 (`auth.py:332,469`, `me.py:251`) | 예. 토스 로그인 없음 |
| `#login`, reset, sent | 로그인, 비밀번호 재설정 | `/login` | Firebase | — | 예 |
| `#account` (0) | 내 계정: 플랜, 다음 결제일, 관리·해지, 구매 복원, 알림함·문서·삭제 입구 | `/settings` | `GET /me`, `/subscriptions/my`, `/me/areas` | 있음 | 부분: 관리·해지는 `/settings`(옛 화면)로 나가고 다시 `/upgrade` 로 감. `tier`(business)·`pass` 값이 없음 |
| `#settings` (set) | 별명, 언어 10개, 의견 보내기, 쿠키, 광고 동의 입구 | `/settings` | `PATCH /me`, `PATCH /me/preferences` (language), `POST /auth/feedback` | 있음. 언어 값 검증이 없고 `language_source` 열이 없음 (8j0yye DB 0075) | 예 |
| settings → mkt | 광고성 정보 수신: 이메일·푸시·야간 푸시 따로, 동의한 날짜, 결과 안내 | `/settings` (이메일 하나) | 이메일: `marketing_agreed_at`. 푸시·야간: 없음 | 이메일만 있음 (`models/user.py:38`) | 부분: 이메일만. `setAdPush` 가 없으면 푸시·야간 줄은 숨김 (~4400) |
| `#paid` | 결제 완료 영수증, "PAYMENT RECEIVED" 도장 | `/upgrade/success` | 결제 복귀 주소 → 캐빈 `#paid` | 복귀 주소가 `/upgrade/success` 로 고정 (`dodopayments.py:272,340`) | 아니오: 화면은 실제 세션 값으로 그릴 수 있지만 운영에서 들어오는 길이 없음. `?paid=` 는 시안 단독(API 없음)일 때만 읽음 (~6834) |
| del1, del2, gone | 계정 삭제 2단계 | `/settings`, `/account-deletion` | `POST /subscriptions/cancel`, `DELETE /auth/account` | 있음 (`subscriptions.py:114`, `auth.py:574`) | 예. 단 cancel 은 DB 만 바꾸고 Dodo 쪽 구독은 끊지 않음 (`bridge.ts:394` 주석) |

### 2-4. pages.html 화면 (`const R`, 목록 `const PAGES` ~611)

`/v2/pages.html` 은 `data.js`(= `data.sample.js` 표본)만 읽습니다. **모든 화면이 표본만이고 서버 연결이 없습니다.** 아래 "운영"은 같은 주소의 Next 페이지가 있는지를 뜻합니다.

| 목표 주소 | pages.html | 운영 | 필요한 서버 주소 / 상태 |
|---|---|---|---|
| `/issues/{id}` | `issue`, `issue/7`(확인 전), `issue/x`(없어짐 404) | 있음(옛 모양) | `/issues/{id}`, `/signals` 있음 |
| `/issues/country/{cc}` | `country` | 있음 | `/issues/country/{cc}/context`, `/tension/country/{cc}/history` 있음. 순위 `/tension/rank/{cc}` 없음. UCDP 기록 칸의 출처 API 는 확인 필요 |
| `/upgrade` | `upgrade` | 있음 | 2-2 `#plans` 와 같음 |
| `/upgrade/success` | `upgrade-done` | 있음 | 결제 복귀 주소 (위) |
| `/business` | `business` | 없음 (8j0yye 에 페이지) | `/business/info`, `/business/inquiries` 없음 |
| `/settings` | `settings` | 있음 | 캐빈 태블릿으로 옮김 |
| `/notifications` | `inbox` | 있음 | 있음 |
| `/reports/weekly` | `weekly` (Business 리포트·PDF) | 있음 | `/impact/weekly-report`, `/impact/weekly-pdf` 있음 (`impact.py:3544,3932`). 권한이 `pro_plus` 로 돼 있고, `core/auth.py:204` 의 플랜 순서에 business 가 없음 |
| `/settings/business` | `bizset` (업종, 팀, 웹훅, CSV, API 키) | 없음 (8j0yye 에도 페이지 없음) | `/me/sectors`, `/me/webhooks`, `/me/api-keys`, `/business/export/stories.csv` 없음 (8j0yye `business_tools.py`) |
| `/terms`, `/privacy`, `/refund`, `/account-deletion` | `terms`, `privacy`, `refund`, `deletion` | 있음 | 정적 |
| `/brief`, `/brief/confirm`, `/brief/unsubscribe` | `brief`, `brief-ok`, `brief-off` | 있음 | `/briefs/subscribe`·`/confirm`·`/unsubscribe` 있음 (`briefs.py`) |
| `/unsubscribe` | `unsub` | 있음 | `/newsletter/unsubscribe`, `/newsletter/lang` 있음 |
| `/newsletter` | `archive` | 있음 | `/newsletter/archive` 있음 |
| `/weekly/{week}` | `weekly-web` | 있음(route.ts) | `/newsletter/weekly/{week}` 있음 |
| `/newsletter/daily/unsubscribe` | `daily-off` (원클릭, RFC 8058) | 없음 | 없음 (8j0yye `daily_edition.py` 백엔드 주소) |
| 404 / 오류 / 오프라인 | `notfound`, `error`, `offline` | 있음 | — |
| `/issues/{id}/og` | `og` | 있음(새 디자인 반영) | — |
| `/api-docs` | `api` (Business 키) | 있음 | API 키 발급 없음 (8j0yye) |
| `/m/{slug}` | `moment` | 없음 (8j0yye 에 페이지) | `/share/moments/{slug}` 없음 |
| `/trip/{slug}` | `trip` | 없음 (8j0yye 에 페이지) | `/share/trips/{slug}` 없음 |
| `/admin/business` | `adminbiz` | 없음 (8j0yye 에 페이지) | `/admin/business/inquiries`, `/admin/business/funnel` 없음 |

---

## 3. 서버 쪽에 새로 필요한 것

"상태"는 이 브랜치 기준입니다. 8j0yye 에 있다고 적은 것도 합치기 전까지는 운영에 없습니다. 8j0yye 의 마이그레이션 0064~0078 이 운영 DB 에 이미 적용됐는지는 이 작업에서 확인할 수 없었습니다(이 브랜치의 마지막 마이그레이션은 `backend/alembic/versions/0063_weekly_editions.py`).

| # | 필요한 것 | 디자인 근거 | 상태 / 손댈 곳 | 승인 |
|---|---|---|---|---|
| 1 | Business 문의 접수 `POST /business/inquiries` + 표 `business_inquiries` + 관리자 목록·상태·메모 + 결제 단계 깔때기 + 접수 알림 메일 | `#business` 문의 2단계, pages.html `adminbiz` | 없음. 8j0yye `pricing.py` + 0078 에 있음. bridge 에 `bizInquiry` 를 만들어 그쪽 `pricing.sendInquiry` 와 이어야 함 | [DB] |
| 2 | 광고성 **푸시**·**야간 푸시**(21~08시) 동의 열과 각 동의·철회 시각 (예: `users.marketing_push_agreed_at`, `marketing_night_agreed_at`), `PATCH /me` 받기, `user_consents` 기록, bridge `setAdPush`·`setAdNight`, 광고 푸시를 보낼 때 이 값 확인 | settings → mkt (정보통신망법 제50조) | 없음 (어느 브랜치에도 없음). 지금은 `users.marketing_agreed_at` 하나 (`models/user.py:38`) | [DB] |
| 3 | 동의·철회 **결과 안내 메일** (보낸 곳·날짜·무엇이 바뀌었는지) | mkt 토스트 "결과 안내" (제50조 제7항) | 없음. 메일 템플릿 + 동의가 바뀔 때 발송 | |
| 4 | **2년마다 수신 동의 재확인** 안내 작업 | 광고 동의 유지 요건 | 없음. worker beat 작업 + 메일. beat 는 worker 에 붙어 있으니 `railway-worker.json` `numReplicas=1` 유지 | [배포] |
| 5 | 광고 메일 제목에 **"(광고)"**, 본문 아래 **수신거부 링크·보낸 곳** | 시안 "Every email has a link to stop it" | `backend/app/routers/admin.py:2152` `send_marketing_email` 이 `body.subject` 를 그대로 보내고 바닥글이 없음. 원클릭 해지 헤더(`List-Unsubscribe-Post`)는 어디에도 없음. 주간 메일만 `List-Unsubscribe` 를 붙임 (`worker/weekly/send.py:154`) | |
| 6 | **주간 메일 8개 언어** 추가 (zh es ar pt fr ja ru id) | "in your language", 설정 언어 10개 | en/ko 만: `worker/weekly/render.py:308`, `polish.py:209`, `backend/app/routers/newsletter.py:263,285,343,360` (`^(en\|ko)$`), `briefs.py:88`, `frontend/app/weekly/[week]/route.ts` | |
| 7 | 푸시 문구·소식 제목 10개 언어 | 설정 언어 10개 | `worker/push/push_service.py` 는 ko 가 아니면 en. 소식 제목은 `title`/`title_ko` 뿐. 8j0yye `translations.py` + 0072 | [DB] |
| 8 | **결제 성공 → 캐빈 `#paid`** | 결제 완료 → 캐빈 영수증·도장 | Dodo `return_url` 이 `/upgrade/success` 로 고정 (`dodopayments.py:272,340`, 8j0yye 도 같음). `/upgrade/success` 에서 캐빈 `#paid` 로 넘기거나 복귀 주소를 바꾸기. 웹훅이 반영되기 전에 도착하는 경우도 처리해야 함 | [결제][배포] |
| 9 | **요금제 개편**: Pro+ 판매 중지, Business 값 추가. 한도 Free 2곳·하루 5건·7일 / Pro 10곳·50건·30일 / Business 50곳·200건·90일. 여행 패스 $5.99·30일·웹 단건 | `#plans` 표, `PERK` 상수 | 지금: `users.plan` CHECK free/pro/pro_plus (`models/user.py:64`), `PLANS` (`subscriptions.py:29`), 프로모 코드 pro_plus (`subscriptions.py:22`), 관심 지역 한도 2/5/무제한 (`me.py:30-31`, `services/area_activation.py:14`), 하루 알림 5/20/100 (`push_service.py:67-69`), 기록 7/30/90일 (`trending.py:506`), Dodo 상품 매핑 (`dodopayments.py:31-75`), 스토어 가격 (`core/store_products.py:29-30`), 플랜 순서 (`core/auth.py:204`). 8j0yye 0078 이 business 값을 추가함 | [DB][결제] |
| 10 | 7일 무료 체험 연결 | "Try Pro for 7 days, No card needed" | 서버 `/subscriptions/start-trial` 은 있음. `bridge.checkout` (`bridge.ts:508`) 이 부르지 않음 | [결제] |
| 11 | 도시+반경·여행 날짜 장소 | 장소 고르기 | 8j0yye: `/places/search`, `user_areas` 새 열(geonameid·반경·시작일·종료일·출처) | [DB] |
| 12 | 알림 방식(즉시·하루·주간 요약) + 요약 발송 작업 | 콘솔 | 8j0yye: `user_preferences.alert_frequency` 열. 요약 발송 작업이 있는지는 확인 필요 | [DB][배포] |
| 13 | 매일판 07:00 + 원클릭 해지 | 콘솔, pages.html `daily-off` | 8j0yye `daily_edition.py` + 0069 | [DB] |
| 14 | 타임머신 기록 | 7·30·90일 | 8j0yye `history.py` + 이야기 보관함 0077 | [DB] |
| 15 | 순간 공유·여행 카드 + 페이지 `/m/{slug}`, `/trip/{slug}` | 콘솔·선반, pages.html | 8j0yye `sharing.py` + `share_moments` | [DB] |
| 16 | 안전 체크인·연락처(이메일 확인 메일 포함). 서버를 붙이기 전까지는 시안의 거짓 성공 대체 동작(표본 "Mina", "Sent to 1 contact")을 걷어내고 버튼을 숨겨야 함 | 체크인 창 | 8j0yye `safety.py` + 표 2개 | [DB] |
| 17 | 캘린더 가져오기 | ICS 창 | 8j0yye `business_tools.py` calendar-feeds | [DB] |
| 18 | Business 도구: 업종, API 키, 웹훅, CSV, 팀 알림, `/api/v1/stories` | pages.html `bizset`, `api` | 8j0yye `business_tools.py` (설정 페이지는 어느 브랜치에도 없음) | [DB] |
| 19 | 검증 참여: 출처 제안, 오류 신고, 배지, 사람 검토 | 선반 Help verify | 8j0yye `verification.py` + 0068 | [DB] |
| 20 | 재방문·정정 공개 기록 | 보드 | 8j0yye `changes.py` + 0065 | [DB] |
| 21 | 순위 API | Most verified | 8j0yye `tension_rank.py` | |
| 22 | 지도 레이어 실데이터 | 레이어 6종 | 8j0yye `layers.py`. IODA 는 상업 이용 허락 전이라 끔 | |
| 23 | 교전 실데이터 + **시안 표본 교전 제거** | 교전 레이어·티커 | 8j0yye `conflict.py` + 0064. 시안 `const WE` 표본은 걷어내야 함 | [DB] |
| 24 | 출처 신선도 | 보드, 계산법 | 8j0yye `sources.py` `/sources/freshness` | |
| 25 | 위젯·라이브 액티비티 토큰 | `#widgets` | 8j0yye `widget.py` + 0074. 실제 위젯은 앱을 새로 빌드해야 함 | [DB][배포] |
| 26 | `language_source` 열 | 설정 언어 | 8j0yye 0075 | [DB] |
| 27 | /v2 에서 푸시 권한 요청·토큰 등록 | 콘솔 알림 켜기 | 서버(`/me/push-tokens`)는 있음. bridge 함수가 필요 (`frontend/lib/fcm.ts` `requestAndGetFCMToken` 재사용) | |
| 28 | 웹 해지 때 Dodo 구독도 해지 | 해지·탈퇴 | `/subscriptions/cancel` 이 DB 만 바꿈 (`bridge.ts:394`) | [결제] |
| 29 | 후원자(Pro+ 혜택) 기능은 내보내지 않기 | Pro+ 폐지 | bridge 의 `supporters*` 함수 (`bridge.ts:624-628`)와 8j0yye `supporters.py`·0070 | |
| 30 | 법적 문서 연락처를 hello@wewantpeace.live 로 통일 | 시안 연락처 | `frontend/lib/legal-data.ts` 의 `CONTACT_EMAIL` 이 hello@ 가 아님(값은 적지 않음) | |
| 31 | /v2 정식 전환 배포: noindex 해제(`frontend/app/v2/layout.tsx`, `sync_v2.py` 가 pages.html 에 넣는 noindex), 첫 화면 미들웨어, 프론트 배포 때 `railway.json` 을 잠깐 바꾸는 규칙(CLAUDE.md) | — | main 에 합치면 Railway 가 바로 운영에 올림 | [배포] |
| 32 | bridge 오류 분류 고치기: 관심 지역 한도 초과(403)가 "limit" 이 아니라 "auth"(로그인 필요)로 바뀜. `codeOf` 는 `detail.error` 를 보는데 서버는 `detail.code`(`FREE_AREA_LIMIT`, `PRO_AREA_LIMIT`)를 보냄. 한도에 걸린 사람에게 업그레이드 대신 로그인 안내가 뜰 수 있음 | 팔로우 한도 → 요금제 안내 | `frontend/lib/v2/bridge.ts:74-85`, `backend/app/routers/me.py:264-280` | |

---

## 4. 안 이어진 링크·구버전 잔존

### 4-1. 디자인 링크 중 운영에 없는 곳·옛 화면으로 가는 곳

| 어디서 | 어디로 | 문제 | 파일 |
|---|---|---|---|
| 캐빈의 `/v2/pages.html#` 링크 19곳 (약관 3, 개인정보 4, 환불 3, 삭제 3, `${k}` 변수 2, 해시 없음 2, moment 1, trip 1) | `/v2/pages.html#terms` 등 (sync_v2.py 가 바꿔 씀) | 운영 `/terms` `/privacy` `/refund` `/account-deletion` 이 아니라 표본 시안 페이지로 감 | `scripts/sync_v2.py:95,107`, `frontend/public/v2/app.js` |
| 순간 공유·여행 카드가 만든 링크 | `https://www.wewantpeace.live/m/xxxxxx`, `/trip/xxxxxx` (아무 글자) | 서버 없이 링크를 지어냄. 운영에 `/m/`·`/trip/` 페이지가 없어 받은 사람에게 404 | index.html ~5247, ~5256 |
| 요금제 Business "Talk to us" | `mailto:hello@...` | 서버 접수 없음(메일 대체) | index.html `bzDraw` (~3999) |
| `bridge.manage()` (플랜 관리·해지) | `/settings` → 다시 `/upgrade` | 옛 화면 두 개를 거침. 해지 버튼은 `/upgrade/client.tsx:315` 에 있음 | `bridge.ts:560` |
| `bridge.checkout()` 앱·토스 | `/upgrade?plan=pro_plus...` | 옛 화면. Pro+ 이름이 남음 | `bridge.ts:515` |
| 티커의 공지 줄 | `/community/{id}` | 디자인에 없는 옛 커뮤니티 화면 | `brief.ts` `notices`, `communityPostPath` |
| pages.html | `/business`, `/m/{slug}`, `/trip/{slug}`, `/settings/business`, `/admin/business`, `/newsletter/daily/unsubscribe` | 운영(이 브랜치)에 페이지 없음 | `design/prototype/pages.html` `PAGES` |
| pages.html 표본 페이지 전체 | `/v2/pages.html#...` | 표본 데이터만. 실제 주소의 Next 페이지는 옛 모양 | `frontend/public/v2/pages.html` |
| 시안 `#story-N` | 순번 해시 | 푸시·메일의 `/issues/{uuid}` 를 캐빈 태블릿으로 바로 열 방법이 없음 | index.html `route()` (~6417) |

### 4-2. 옛 모양으로 남은 운영 화면·부품 (개편이 대체할 것)

| 종류 | 대상 | 비고 |
|---|---|---|
| 메인 레이아웃 | `frontend/app/(main)/layout.tsx`: `BottomNav`, `NewEventBanner`, `WelcomeModal`, `OnboardingBanner`, `PWAInstallPrompt`, `SmartAppBanner` | `new-event-banner.tsx` 가 영어 화면에 한국어 주제를 띄우는 버그가 남아 있음(지시 대조표 6장 ②) |
| 대시보드 부품 | `frontend/components/dashboard/*` 14개 (KScore, RiskRadar, Sankey, 영향 카드 등) | 점수·KScore 는 디자인에서 폐지 |
| 이슈·긴장도 부품 | `components/issue/KScoreBar.tsx`, `ConfidenceBar.tsx`, `components/tension/TensionHistoryChart.tsx`, `components/trending/KScoreHistoryChart.tsx` | 0~100 점수 표시 |
| 결제 유도 | `components/ui/PaywallModal.tsx`, `UpgradeNudgeBanner.tsx`, `(main)/upgrade/*` | Pro+ 를 팖 |
| 기타 UI | `components/ui/AppTour.tsx`, `splash-screen.tsx`, `app-header.tsx`, `live-strip.tsx`, `components/auth/LoginModal.tsx`, `components/NewsletterCTA.tsx` | |
| 옛 모양 페이지 | 1장에서 "그대로 대체"로 적은 페이지 전부(이슈·나라·요금·결제 완료·약관·브리프·메일·API 문서·리포트·404·오류·offline.html) | 주소는 두고 모양만 바꿔야 함 |
| 검색·소개 문구 | `frontend/app/layout.tsx` (메타·JSON-LD: "195 countries", Tension Index, 옛 가격 $4.99·Pro+), `frontend/middleware.ts` 봇 HTML(195개국, 0~100 점수, KScore), `frontend/app/page.tsx` 숨김 소개, `public/manifest.json`, `public/llms.txt` (ACLED, Pro+, 0~100) | 12-12 결정(점수 숨김, "195개국" 삭제, ACLED 안 씀)과 어긋남 |
| 서버 문구 | `me.py:279` "Pro+로 업그레이드해주세요", `push_service.py` 하루 한도 알림의 "Pro+ 100건", `subscriptions.py` PLANS·프로모 코드 Pro+ | 요금제 개편과 어긋남 |
| 옛 메일 템플릿 | `backend/app/templates/newsletter/*` (vol1: `/map`, `/issues/view`, `/upgrade` 링크), `trial_expiring.html`·`trial_expired_offer.html` (`/settings` 링크), `worker/tasks.py:2537,2846,2910` (`/upgrade`) | 링크가 가리키는 주소를 살려 두거나 리다이렉트해야 함 |

### 4-3. 꼭 계속 열려야 하는 옛 주소

| 주소 | 누가 쓰나 | 파일 |
|---|---|---|
| `/issues/{id}` (`?ref=weekly`, `?ref=threads`) | 웹 푸시(`firebase-messaging-sw.js`, `lib/fcm.ts:185`), 앱 푸시(`mobile/src/services/push.ts:169,182,206`), 주간 메일(`worker/weekly/render.py`), 스레드 카드(`worker/social/brief.py`), 사이트맵, 공유 | |
| `/issues/{id}/og`, `/issues/country/{code}/og` | 링크 미리보기 | |
| `/issues/country/{code}` | 사이트맵, 소셜 카드, 메일 | |
| `/issues/view?id=`, `/issues/country-view` | 토스 정적 빌드, 옛 뉴스레터 템플릿 | `frontend/build-toss.sh` |
| `/upgrade` | 앱 결제(Play Billing·StoreKit·RN IAP), 체험 안내 메일(`worker/tasks.py`), 옛 뉴스레터, `bridge.checkout` | `(main)/upgrade/client.tsx`, `lib/play-billing.ts` |
| `/upgrade/success` | Dodo 결제 복귀 주소 | `dodopayments.py:272,340` |
| `/settings` | 체험 안내 메일 템플릿, `bridge.manage()` | `backend/app/templates/trial_*.html` |
| `/terms`, `/privacy`, `/refund`, `/account-deletion` | Google Play 등록 정보·데이터 보안 양식, 메일, 사이트맵 | |
| `/brief`, `/brief/confirm?token=`, `/brief/unsubscribe?token=`, `/unsubscribe?token=`, `/newsletter`, `/weekly/{week}?lang=` | 메일의 확인·해지·웹판 링크 | `briefs.py:27`, `worker/weekly/send.py:128-130`, `render.py` |
| `/login` | 앱 WebView 구글 리다이렉트 복귀, 토스 로그인 | `frontend/lib/auth.ts` |
| `/map`, `/tension`, `/feed`, `/home` | 매니페스트 바로가기, llms.txt, 봇 HTML, 사이트맵, 옛 메일·소셜 링크(`/map` 16곳) → 404 대신 리다이렉트 | |
| `/r/{code}` | 단축 링크(백엔드 `links.py`). 가리키는 대상이 옛 페이지일 수 있음 | DB `short_links` |
| `/.well-known/assetlinks.json`, `/manifest.json`, `/icons/*`, `/firebase-messaging-sw.js`, `/sw.js`, `/offline.html`, `/robots.txt`, `/sitemap.xml`, `/llms.txt` | TWA 연결, PWA, 푸시, 크롤러 | `frontend/public/*` |
| 백엔드 웹훅(프론트 교체와 무관, 주소 유지) | `/payments/dodo/webhook`, `/subscriptions/store/google/rtdn`, `/subscriptions/store/apple/notifications` | `dodopayments.py:353`, `store_subscriptions.py:259,354` |

### 4-4. 은퇴할 수 있는 옛 주소 (리다이렉트를 걸고 정리)

`/onboarding`(→ 캐빈 홈), `/home`(→ `#board`), `/map`(→ `#window`), `/tension`(→ `#board`), `/feed`(→ `#list`), `/notifications`(→ `#inbox`), `/settings`(→ `#settings`, 메일 템플릿을 고친 뒤), `/settings/referral`(→ `#shelf`), `/settings/glossary`(→ `#method`), `/search`(결정 뒤), `/community/*`(결정 뒤), 그리고 위 4-2 의 부품.
`/issues/view`, `/issues/country-view`, `/community/post-view` 는 토스 미니앱을 계속 운영한다면 남겨야 합니다.

---

## 5. 문구·언어

| 어디 | 지금 | 빠진 것 / 할 일 |
|---|---|---|
| 캐빈 화면 문구 (index.html) | 영어만. 한국어는 약관 바인더·언어 이름·주석뿐 | 10개 언어 사전(PR #42 `design/prototype/i18n/*.js`, `WWPL10N`)은 합쳐지지 않은 브랜치(`project-thread-o9g2go`, `oze81l`, `8j0yye`)에만 있음. 시안은 `window.WWPL10N` 이 있을 때만 "Screen, alerts and emails" 라고 씀 |
| 12-13 이후 새 영어 문구 | 번역 안 됨 | `docs/design-directives-1214.md` 8장, `docs/design-gaps-1213-applied.md` 3장 목록. 그 뒤에 들어간 Business 칸, 영수증, 광고 동의, 업링크 프린터 문구도 번역 필요 |
| pages.html 전체 | 영어만(약관 본문만 ko/en) | ko/en 이상 필요. 업무용 관리자 화면 포함 |
| 약관 (`legal-data.ts`, 시안 `LEGAL`) | ko/en 두 개만 (TERMS/PRIVACY/REFUND, 삭제 안내 DEL_KO/DEL_EN) | 8개 언어판이 없음. "한국어판과 영어판이 다르면 한국어판을 따릅니다" 조항이 있음 |
| 운영 `frontend/lib/i18n.ts` | `export type Lang = "ko" \| "en"` (3줄). 새 화면은 이 파일을 쓰지 않음 | CLAUDE.md 의 "ko+en 동시 수정" 규칙이 새 화면 문구에는 아직 적용되지 않는 상태. 어디에 둘지 결정 필요 |
| `/v2` 껍데기 | `V2App.tsx` 가 ko/en 중 하나만 고름. `brief.ts` `Lang` 도 ko/en | 8개 언어로 고르면 소식 제목·장소 이름·문장이 영어로 나옴 |
| 설정 언어 10개 저장 | `PATCH /me/preferences` 가 받기는 함(값 검증 없음) | 푸시(ko 아니면 en, `push_service.py`), 주간 메일(en/ko), 브리프(en/ko), 소식 제목(`title`/`title_ko`)이 따라오지 못함. bridge 주석에 적힌 `frontend/lib/languages.ts`·백엔드 `SUPPORTED_LANGS` 는 이 브랜치에 없음 |
| 날짜·숫자 표기 | 시안이 `en-GB` 날짜, `en-US` 숫자로 고정 (`fmtD`) | 현지화 필요 |
| 메일 | 주간 메일·브리프 en/ko, 체험 안내 템플릿 ko/en, 관리자 광고 메일은 한 가지 | 3장 6번 |
| 시안이 하는 약속과 실제 | "It arrives on Monday mornings, in your language" | 실제로는 en/ko 만 → 문구를 바꾸거나 3장 6번을 먼저 해야 함 |

---

## 6. 앱(안드로이드 등) 영향

저장소에 앱 감싸개가 네 가지 있습니다. Capacitor 는 없습니다.

| 앱 | 무엇을 여나 | 깨지면 안 되는 것 | 파일 |
|---|---|---|---|
| `mobile/` (Expo React Native WebView, `com.wewantpeace.app`, versionCode 16 / 3.1.0) | `https://www.wewantpeace.live` + 시작 경로. 푸시를 누르면 `/issues/{cluster_id}`. wewantpeace.live·www·`api.wewantpeace.live` 는 앱 안에서, 나머지는 바깥 브라우저로. 구글·애플·카카오 로그인 도메인은 앱 안에서 처리 | `/` 시작 화면(캐빈의 3D·WebGL 이 WebView 에서 잘 도는지), `/issues/{id}`, `/upgrade` 결제 메시지(`PURCHASE_REQUEST`·`RESTORE_PURCHASES`), FCM 토큰 주고받기(`GET_FCM_TOKEN`, `lib/fcm.ts`). 상품 ID 가 pro·pro_plus 의 월·연·평생뿐이라 Business·여행 패스가 없음 | `mobile/src/utils/constants.ts`, `mobile/src/components/AppWebView.tsx:106-132`, `mobile/src/services/push.ts`, `mobile/App.tsx` |
| `android-twa-legacy/` (Bubblewrap TWA, versionCode 13) | `startUrl "/"`, Play Billing 켜짐, `webManifestUrl` = `/manifest.json` | `/.well-known/assetlinks.json`(지문 2개)와 `/manifest.json` 이 그대로 있어야 TWA 주소창이 안 뜸. `/upgrade` 의 Play Billing(`lib/play-billing.ts`) | `android-twa-legacy/twa-manifest.json`, `app/src/main/AndroidManifest.xml:147-155` |
| `ios/` (Swift WKWebView + StoreKit) | `https://www.wewantpeace.live` | 상품 ID 가 pro·proplus 뿐. 시안에는 "iPhone app planned" 라고 적혀 있음 | `ios/WeWantPeace/Config/AppConfig.swift` |
| 토스 미니앱 | 같은 프론트를 정적으로 내보낸 빌드. 동적 라우트를 끄고 `/issues/view`, `/issues/country-view`, `/community/post-view` 를 씀. 토스 로그인은 `/login` | `/v2` 는 정적 빌드에서 확인한 적 없음. 시안에 토스 로그인이 없음. 결제는 bridge 가 `/upgrade` 로 보냄 | `frontend/build-toss.sh`, `frontend/next.config.toss.js`, `frontend/granite.config.ts` |

공통 주의
- 앱 WebView 에서 `/v2` 구글·애플 로그인은 리다이렉트로 넘어갑니다(`bridge.ts:282-283`). 그런데 복귀 결과를 처리하는 `checkGoogleRedirectResult` 는 `/login` 페이지에서만 부릅니다(`frontend/app/(auth)/login/page.tsx:120`).
- `/v2` 에는 푸시 권한 요청이 없습니다. `providers.tsx` 의 `refreshTokenIfNeeded` 는 이미 있는 토큰만 갱신합니다. 앱에서 캐빈으로만 들어오는 새 사용자는 푸시 토큰이 등록되지 않습니다.
- 새 요금제(Business·여행 패스·Pro 새 한도)를 앱에서 팔려면 스토어 상품 설정과 앱 빌드가 다시 필요합니다. [결제][배포]
- 실제 홈 화면 위젯·다이내믹 아일랜드는 앱 빌드가 필요합니다(지시 대조표 6장 ①).
- 스토어 스크린샷은 새로 찍었습니다(`design/brand/store/1~6.png`). 등록 문구 `docs/store-listing.md` 는 옛 기능 기준인지 확인이 필요합니다.

---

## 확인 필요

1. 캐빈의 최종 주소: `/` 로 올릴지, `/v2` 로 둘지. 미들웨어 rewrite·봇 HTML·noindex·사이트맵이 이 결정을 따라갑니다.
2. 8j0yye 를 합칠지, 언제 합칠지. 이 브랜치와 갈라져 있어 `bridge.ts`·`main.py`·`me.py`·`dodopayments.py` 에서 충돌이 예상됩니다. 마이그레이션 0064~0078 이 운영 DB 에 적용됐는지도 모릅니다(DB 조회 금지라 확인 못 함).
3. 커뮤니티를 남길지. 지시 대조표에 "결정 9개 중 커뮤니티"라고만 있고 내용이 문서에 없습니다.
4. `/account-deletion`·`/refund` 를 처음 여는 사람이 `/onboarding` 으로 튕기는지. `components/ui/onboarding-guard.tsx` 의 `SHAREABLE_PATHS` 에 두 주소가 없습니다. Play 정책 주소라 브라우저로 직접 확인해야 합니다.
5. 앱 WebView 에서 `/v2` 구글·애플 리다이렉트 로그인이 복귀 뒤 끝나는지(6장).
6. 지금 Play 에 올라간 앱이 `mobile/`(Expo) 인지 TWA 인지, iOS 앱이 출시됐는지.
7. 쿠키: 지시 대조표에는 "쿠키 배너 없음" 결정이 있는데, 시안에는 쿠키 동의 줄(`#ckb`)과 설정 스위치가 있습니다(EU·영국·스위스만 동의 필요라는 문구). 어느 쪽이 맞는지 정해야 합니다.
8. 주간 메일을 광고성 정보로 볼지. 시안은 "Weekly brief by email … Includes product news" 를 광고 수신 동의 이메일 항목으로 묶었습니다. 그렇다면 주간 메일에도 "(광고)" 표기가 필요한지 법률 확인이 필요합니다.
9. `/r/{code}` 단축 링크가 가리키는 대상 주소들(DB).
10. `/me/paywall-cap` 이 콘솔 "오늘 보낸 알림 수"로 쓸 수 있는 값인지. 나라 페이지의 UCDP 기록 칸은 어느 API 에서 가져올지.
11. 공유 이미지(`og-card.tsx`)가 언어별로 그려지는지.
12. 티커를 `/live/stream` 으로 실시간 갱신할 계획인지. 지금은 처음 불러온 값만 씁니다.
