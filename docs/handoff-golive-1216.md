# 개편 디자인 운영 반영 지시문 (2026-12-16)

받는 곳: 프로젝트 세션(코디네이터·기능 작업자). 보내는 곳: 디자인 세션.
이 글 전체를 프로젝트 세션에 그대로 붙여 넣으면 됩니다.

---

디자인 세션입니다. 신혁님이 "디자인 작업은 여기서 마무리, 이 상태로 바로 운영에 올릴 수 있게"라고 하셨습니다. 디자인 쪽 일은 끝났고, 이제 운영에 올리는 일을 맡아 주세요. 아래 순서대로 하되, **[확인] 표시가 붙은 단계는 신혁님 확인을 받은 뒤에만** 진행합니다.

## 0. 꼭 지킬 것

1. **운영 배포(main 에 합치기), DB 구조 변경, 결제 설정 변경은 신혁님 확인 뒤에만.** main 에 합치면 Railway 가 바로 운영에 올립니다.
2. 작업은 `claude/*` 브랜치에서, PR 은 초안(draft)으로. 다른 세션의 PR 을 마음대로 합치지 않습니다(합칠 목록을 먼저 확인받기).
3. 결제 코드(Dodo 브리지 결제, Play Billing, StoreKit, `bridge.checkout`)는 디자인 세션이 건드리지 않았습니다. 결제 쪽은 기능 작업자가 맡습니다.
4. 되돌리기 지점: `origin/claude/before-redesign` (= 지금 운영 main, `f5a0b0ef`). 문제가 생기면 main 을 이 커밋으로 되돌리면 개편 전 화면으로 돌아갑니다.
5. Railway 규칙(CLAUDE.md): `railway.json` 은 backend 용. 프론트·워커 배포 때만 잠깐 `Dockerfile.frontend` / `Dockerfile.worker` 로 바꾸고 바로 되돌립니다. `railway-worker.json` 의 `numReplicas` 는 1 고정(beat 중복 방지). DB 마이그레이션 번호는 0072 이상. `normalizer.py` 를 고치면 `python3 scripts/reprocess_topics.py`.
6. 옛 DB(Supabase `smxitufpgfuzepldglfo`)는 조회하지 않습니다. 운영 DB 는 Railway Postgres.
7. 개인 메일 주소는 어디에도 넣지 않습니다. 공개 연락처는 hello@wewantpeace.live, 보내는 주소는 `WeWantPeace <noreply@wewantpeace.live>`.

## 1. 지금 상태

- **디자인 브랜치**: `claude/redesign-v2` (PR #23). main 보다 90여 커밋 앞서 있고 뒤처진 커밋은 0개라, 그대로 합치면 충돌 없이 앞으로 감기(fast-forward)가 됩니다.
- **시안 원본**: `design/prototype/index.html`(캐빈), `design/prototype/pages.html`(캐빈 밖 페이지). 운영 미리보기 `/v2` 는 `python3 scripts/sync_v2.py` 가 시안을 `frontend/public/v2/` 로 복사해 만듭니다. `/v2` 파일을 직접 고치지 말고 시안을 고친 뒤 sync 를 돌립니다.
- **서버 연결**: `frontend/lib/v2/bridge.ts`(로그인·팔로우·결제·알림 등), 데이터 `frontend/lib/v2/brief.ts`.
- **자세한 표**: 12-14 지시문 `docs/handoff-main-service-1214.md`(1~7장), 주소·파일·서버 함수 목록 `docs/handoff-inventory-1214.md`, 12-14 이후 디자인 변경 기록 `docs/design-directives-1214.md` 12~20장. 이 글은 그 뒤에 바뀐 것과 운영 반영 순서를 정리합니다.
- **디자인 세션이 12-15~16 에 끝낸 것**
  - 캐빈: 인트로 소리 페이드인과 음소거 버튼, 홈 → 캐빈 천천히 들어오기, 보드 전광판 겹침, 장소 표기 "작은 곳, 큰 곳"(Kyiv, Ukraine), 창문 조작판 기간 표기, 지구 이름표가 다른 핀 피하기, ALERTS 표시등 밑 메시지 줄(한 장 3~5건), 업링크 프린터 → 주간 리포트 출력기(`#weekly-report`), 짧은 휴대폰에서 신문 첫 장이 비던 문제.
  - 페이지: 계정 삭제 종이에 메일 주소·보내기 버튼, 주간 브리핑 4건, 이슈 상세·나라·주간 리포트를 서버에 있는 것만으로.
  - 브랜드·노출 문구 전부(아래 6장).
  - 검사: `node design/prototype/check/run.js <이름>` 12가지 크기 × 모든 화면 문제 0건.

## 2. 먼저 정해야 할 것 [확인]

운영에 올리기 전에 신혁님께 아래를 여쭤 정해 주세요. 특히 1번은 안 정하면 올릴 수 없습니다.

1. **요금제가 화면과 결제가 다릅니다 (가장 중요).** 캐빈 요금제 창과 약관은 새 요금제(Free·Pro $6.99/월·Business, 여행 패스 $5.99)를 보여 주는데, 운영 결제는 아직 Free·Pro $4.99·Pro+ $9.99 입니다. 이대로 올리면 보이는 가격과 실제 결제 가격이 달라집니다. 둘 중 하나를 골라야 합니다.
   - (가) 요금제 개편 서버(PR #46, `claude/project-thread-8j0yye`)를 같이 올리기: `users.plan` 값, 한도, Dodo 상품, Play·App Store 상품 ID, 약관(`frontend/lib/legal-data.ts`) 모두 바꿈. [DB][결제]
   - (나) 이번에는 캐빈 요금제 창을 지금 요금제로 잠깐 돌려 보여 주기: 디자인 세션에 요청하면 시안을 바꿔 드립니다.
   - 어느 쪽이든 `frontend/app/layout.tsx` 구조화 데이터의 Pro 가격(지금 운영값 4.99로 둠)도 같이 맞춥니다.
2. **같이 올릴 PR 목록.** 열린 PR 이 33개입니다(#16~#49). 캐빈이 부르는 서버 기능 중 main 에 없는 것은 `docs/handoff-inventory-1214.md` 3장에 PR 별로 있습니다. "이번 배포에 넣을 PR / 나중 PR / 닫을 PR" 표를 만들어 확인받으세요.
3. **8j0yye 를 합칠지.** 많은 서버 기능이 이 브랜치에 있고, `bridge.ts`, `main.py`, `me.py`, `dodopayments.py` 에서 충돌이 납니다.
4. **남길지 없앨지**: 커뮤니티 `/community/*`, 전체 검색 `/search`, 토스 미니앱(남기면 `/issues/view`, `/issues/country-view`, `/community/post-view` 유지).
5. **쿠키 동의**: 결정 기록은 "배너 없음", 시안에는 EU·영국·스위스용 동의 줄이 있음.
6. **주간 메일이 광고성 정보인지**: 그렇다면 "(광고)" 표기 필요(정보통신망법 제50조).

## 3. 브랜치 합치기

1. **PR #48(이식 1·2·5장, 기준 브랜치 `claude/redesign-v2`)에 최신 `claude/redesign-v2` 를 합칩니다.** #48 은 12-15 04시 이후 디자인 커밋 10개를 모릅니다. 시험 삼아 합쳐 보니 충돌은 아래뿐입니다.
   - `design/prototype/index.html` 6곳: 새 이슈 연출(`freshH`), 계정 태블릿(`Your account` 줄), 알림 메시지 줄(`cwQ`), 표본 사건(`const DEMO`), 전광판 끼어들기(`tkLine`), 알림 연출(`alertFx`). **양쪽을 다 살리면 됩니다**: 디자인 쪽의 새 내용(장소 `land` 값, 한 장 3~5건 메시지 줄, 전광판 순서)과 #48 의 운영 가드(`if(!LIVEW)` 처럼 운영에서는 표본을 넣지 않는 조건)를 합칩니다.
   - `design/prototype/pages.html` 1곳: 같은 방식.
   - `frontend/public/v2/app.js`, `frontend/public/v2/pages.html`: 손으로 고치지 말고, 시안 충돌을 푼 뒤 `python3 scripts/sync_v2.py` 를 다시 돌려 새로 만듭니다.
2. **PR #49(장소 표기, 기준 main)**: 기사 장소를 "도시가 속한 실제 나라"로 붙이는 서버 규칙입니다. 디자인 쪽에서도 "Brussels, Russia" 처럼 기사가 다루는 나라가 붙는 문제를 넘겨 드렸는데(지시 기록 17·20장), #49 가 그 답입니다. 화면은 "작은 곳, 큰 곳" 순서(Kyiv, Ukraine), region 과 place 가 같으면 한 번만(Colombia) 씁니다.
3. **문구 PR 두 개와 겹치는 파일**
   - PR #30(근거 없는 문구 정리, 기준 `claude/redesign-v2`): 내용은 12-16 에 이 브랜치에 더 새 문구로 모두 들어왔습니다(`layout.tsx`, `middleware.ts`, `page.tsx`, `llms.txt`, `manifest.json`, 이슈·나라·지도·긴장도 페이지 설명, 온보딩 "Play Store 1위"). 합치지 말고 닫으면 됩니다. 합치면 같은 줄에서 충돌이 납니다.
   - PR #19(README·스토어 설명·라이선스, 기준 main): `docs/store-listing.md` 는 이 브랜치 판(새 디자인 기준으로 전부 새로 씀)을 쓰세요. README·README.ko·LICENSE 는 #19 를 따르되, README 의 옛 화면 사진(`docs/images/*.png`, KScore·긴장도 화면)은 새 스토어 그림(`docs/store-assets/2026-12/`)으로 바꾸는 것을 권합니다.
4. 2장 2번에서 정한 서버 PR 들.
5. 다 합친 뒤 `cd frontend && npx tsc --noEmit` 과 `npm run build`, `node design/prototype/check/run.js golive` 로 0건 확인.

## 4. 운영에서 거짓을 보여 주지 않게 막기 (정식 전환 전 필수)

12-14 지시문 1장의 5가지(교전 표본 `WE`·`DEMO`, "Simulate a new report" 버튼 `#wDemo`, 안전 체크인 거짓 성공, 순간 공유·여행 카드 링크, 고정값 숫자)를 #48 이 막았는지 하나씩 확인해 주세요. 12-16 에 하나가 더 생겼습니다.

- 주간 리포트 출력기(`#weekly-report`)는 서버가 없으면 예시 리포트를 찍고 "(sample)" 을 붙입니다. 운영에서는 `bridge.weeklyReport()` 가 있으면 예시를 쓰지 않습니다. 확인만 해 주세요.
- 알림 메시지 줄의 예시 알림 8건(시안 표본)도 운영에서는 `GET /me/notifications` 값만 써야 합니다.
- "Live" 표시는 실데이터에만, "Simulated in this preview" 같은 문구는 실제 이벤트에 붙이지 않습니다.

## 5. 서버와 화면 연결 (bridge)

| 화면 | 연결할 것 | 서버 |
|---|---|---|
| ALERTS 표시등·메시지 줄 | FCM 포그라운드 메시지(`onMessage`) 또는 사용자별 실시간 채널이 오면 `HK.lampNew()` 를 부르는 훅. 메시지 줄은 `IB.L` 목록을 그대로 씀 | `GET /me/notifications` |
| 새 이슈 연출(보드 띠·Live 등·새 줄·도장·선반 기기) | SSE 를 구독해 "새 보고(1곳)" 는 `HK.news(1, e)`, "확인됨(독립 3곳)" 은 `HK.news(2, e)`. 필요한 값: 장소·나라 코드·제목·매체 수·시각·사건 id. 한 번에 하나씩 | `GET /live/stream` |
| "Simulate a new report" 버튼 | 운영에서는 빼기 | |
| 콘솔 알림 켜기·조용한 시간 | 푸시 권한 요청과 토큰 등록(`lib/fcm.ts` 재사용) | `/me/push-tokens`, `/me/preferences` |
| 주간 리포트 출력기 | `bridge.weeklyReport()`, `bridge.weeklyPdf()` 는 이미 들어 있음. 서버 권한 이름이 `pro_plus`(새 이름 Business)인지, PDF 저장소 버킷이 있는지 확인(없으면 버튼이 "PDF not ready" 로 꺼짐). 서버가 메일 글이 없을 때 대신 주는 "tension X/100" 문장은 화면이 찍지 않게 해 둠 | `GET /impact/weekly-report`, `GET /impact/weekly-pdf` |
| 7일 무료 체험 | `bridge.checkout` 이 체험 시작을 부르게 [결제] | `/subscriptions/start-trial` |
| 결제 뒤 영수증 `#paid` | Dodo 복귀 주소 `/upgrade/success` 에서 캐빈 `#paid` 로 [결제] | |
| 웹 해지 | Dodo 구독도 해지 [결제] | `/subscriptions/cancel` |
| 이슈 태블릿 | 푸시·메일·공유의 `/issues/{uuid}` 를 캐빈 태블릿으로 바로 여는 해시(지금은 순번 `#story-N`) | |

## 6. 브랜드·노출 문구 (디자인 세션이 끝낸 것과 남은 것)

신혁님 지시: "브라우저 아이콘, OG 이미지, 앱스토어 로고 등 노출되는 것 전부". 자세한 표는 `design/brand/README.md`, 스토어는 `docs/store-assets/2026-12/README.md`, 스토어 설명 글은 `docs/store-listing.md`.

**끝낸 것 (이 브랜치에 들어 있음)**
- 브라우저 탭 아이콘(favicon 16·32·48), 홈 화면·설치 아이콘(192·512·maskable·monochrome·apple-touch·mstile), 알림 배지, `manifest.json` 색·아이콘, 레이아웃의 아이콘 주소 `?v=6`.
- 링크 공유 그림 `og-image.png`(1200×630, 지금 캐빈 창문) 와 트위터용. 이슈·나라 공유 그림(`lib/server/og-card.tsx`)은 원래 새 마크라 그대로.
- 메일·옛 화면 로고 `logo-eye.png`, `logo.png`(이름 그대로, 그림만 새 마크), 옛 머리줄 `LogoIcon` 은 정사각 `logo-mark.png`.
- 토스 로고, Expo 앱 아이콘·적응형 아이콘·알림 아이콘·시작 화면(`mobile/`), iOS `AppIcon-1024.png`, 안드로이드 TWA 리소스(옛 방식).
- 스토어 그림: 구글 플레이 아이콘·대표 그림 1024×500·휴대폰 스크린샷 6장, 앱 스토어 아이콘·6.9형 스크린샷 6장.
- 검색·AI 소개 문구에서 KScore·0~100 점수·Pro+·195개국 정리: `app/layout.tsx`(메타·구조화 데이터·FAQ), `middleware.ts` 검색 로봇용 HTML, `app/page.tsx` 숨김 소개, `public/llms.txt` 두 곳, `manifest.json` 바로가기 이름(지구본·상황판·신문), 스토어 설명(`docs/store-listing.md`, 개인 메일 대신 hello@), 이슈·나라 페이지 기본 설명, 옛 지도·긴장도 페이지 제목과 설명("Country ranking", 7일 확인 보도 기준), 온보딩의 "Play Store 뉴스 앱 1위" 줄(ko·en 문구까지 삭제).

**남은 것**
1. **신혁님이 직접**: Play Console·App Store Connect 에 아이콘·그림·설명 올리기(파일과 칸은 README 에), 토스 콘솔 앱 아이콘.
2. **앱 다시 빌드**: Expo/EAS 로 새 아이콘·시작 화면·알림 아이콘 반영(`mobile/app.json`), iOS 는 `AppIcon-1024.png` 를 Xcode 프로젝트 에셋에 추가(저장소에 Xcode 프로젝트가 없음), TWA 를 아직 쓰면 TWA 도. [배포]
3. **공유 미리보기 캐시**: 배포 뒤 Facebook 공유 디버거와 X 에서 한 번 다시 불러오기(주소는 이미 `?v=6`).
4. **서버 메일 템플릿**: `backend/app/templates/newsletter/newsletter-v1-final-*.html`(TENSION INDEX, 195개국), `trial_expiring.html`("KScore 필터" 줄)이 옛 기능을 씁니다. 주간 메일 새 시안(디자인 기록 74번)과 새 요금제에 맞춰 고쳐 주세요. 메일 로고 주소 `logo-eye.png` 는 그대로 두면 새 마크가 나갑니다.
5. **옛 화면 속 문구**: `/api-docs` 예시의 `kscore` 필드(실제 API 필드라 남길지 결정), 옛 이슈 상세(`app/(main)/issues/[id]/client.tsx` 의 KScore 막대). 이슈·나라 페이지는 주소를 살리고 모양을 pages.html 디자인으로 바꾸는 대상입니다(12-14 지시문 5-1).
6. **사이트맵·옛 주소**: 7장에서 같이 처리.

## 7. 첫 화면을 캐빈으로 바꾸기 (최종 전환) [확인][배포]

1. **캐빈 주소**: 신혁님 결정이 없으면 캐빈을 `/` 로 올리는 것을 권합니다. 방법 예시: `frontend/app/page.tsx` 가 지금 `/home` 또는 `/onboarding` 으로 보내는데, 이것을 캐빈(`components/v2/V2App`)을 그리도록 바꾸고 `/v2` 는 `/` 로 보내기.
2. **미들웨어**(`frontend/middleware.ts`): 온보딩 안 한 사람을 `/onboarding` 으로 rewrite 하는 부분을 빼기. 검색 로봇용 HTML 의 메뉴 링크(`/home`, `/tension`, `/feed`, `/map`)를 새 주소로.
3. **검색 노출 켜기**: `frontend/app/v2/layout.tsx` 의 noindex 와 제목 "WeWantPeace preview", `scripts/sync_v2.py` 가 pages.html 에 넣는 noindex 줄(139행 부근)을 정식 주소 기준으로 정리.
4. **캐빈 안 약관 링크**: `/v2/pages.html#terms` 처럼 표본 페이지로 가는 링크(시안 기준 약 20곳)를 운영 `/terms`, `/privacy`, `/refund`, `/account-deletion` 으로(`sync_v2.py` 에서 바꾸면 됨).
5. **옛 주소 리다이렉트** (12-14 지시문 5-3): `/onboarding`→캐빈, `/home`→`#board`, `/map`→`#window`, `/tension`→`#board`, `/feed`→`#list`, `/notifications`→`#inbox`(ALERTS 메시지 줄), `/settings`→`#settings`, `/settings/referral`→`#shelf`, `/settings/glossary`→`#method`. `manifest.json` 바로가기도 이 주소를 쓰고 있어 리다이렉트만 걸면 이름(지구본·상황판·신문)과 맞습니다.
6. **사이트맵**(`frontend/app/sitemap.ts`): `/home`, `/feed`, `/map`, `/tension`, `/search` 빼고 `/refund`, `/account-deletion`, `/brief` 넣기. 이슈·나라 주소는 그대로.
7. **남길 기술 파일**: `/.well-known/assetlinks.json`(TWA), 백엔드 웹훅 주소(Dodo, 스토어 알림)는 그대로.
8. **옛 부품 은퇴**(12-14 지시문 5-4): `BottomNav`, `NewEventBanner`, `WelcomeModal`, `OnboardingBanner`, `PWAInstallPrompt`, `SmartAppBanner`, `components/dashboard/*`, 점수 막대·차트, `PaywallModal`·`UpgradeNudgeBanner`(Pro+ 판매), `AppTour`, `splash-screen`, `app-header`, `live-strip`, `LoginModal`.

## 8. 앱에서 확인할 것 (실제 기기)

Play 앱(Expo WebView `mobile/`), TWA(`android-twa-legacy/`), iOS(WKWebView), 토스 미니앱이 같은 웹을 엽니다.
- 캐빈 3D(WebGL)가 WebView 에서 도는지, 안 되면 목록 화면으로 넘어가는지.
- 구글·애플 로그인이 리다이렉트 뒤 캐빈으로 돌아와 끝나는지(`checkGoogleRedirectResult` 를 캐빈 로그인에도), 토스 로그인.
- 앱 결제 메시지 `PURCHASE_REQUEST`, `RESTORE_PURCHASES` 가 캐빈 요금제 창에서 오가는지. [결제]
- FCM 토큰 주고받기와 푸시를 누르면 해당 이야기로 열리는지.
- 소리: 처음 누르기 전에는 브라우저가 막으니 왼쪽 아래 음소거 버튼이 X 로 보이는 게 정상.

## 9. 문구 번역 (CLAUDE.md: 한국어·영어 같이)

캐빈 시안 문구는 영어뿐입니다. 한국어 화면을 내려면 번역이 필요합니다. 새 영어 문구 목록은 `docs/design-directives-1214.md` 8·11·12장, 그 뒤 새로 생긴 것은 19장(알림 메시지 줄: "ALERTS NONE YET", "Alerts come when a place you follow has a verified change.", VERIFIED/FAST/Read)과 20장(주간 리포트 출력기: "Last 7 days", "Written by AI for the weekly email, from that week's stories.", "PDF not ready", "The weekly report is part of the Business plan."). 10개 언어 기반은 PR #42.

## 10. 올리기 전 검사와 보고

1. `cd frontend && npx tsc --noEmit` 오류 0, `npm run build` 성공.
2. 시안을 고쳤다면 `python3 scripts/sync_v2.py` 후 `node design/prototype/check/run.js <이름>` 12가지 크기 × 모든 화면 문제 0건. 새 화면을 만들면 `check/run.js` 목록에도 넣기.
3. 스테이징이 없으면 PR 미리보기나 로컬 `npm run start` 로 `/`, `/v2`, 옛 주소 리다이렉트, `/issues/{id}`, `/terms`, `/account-deletion` 을 휴대폰·PC 크기에서 열어 보기.
4. 신혁님께 한국어로 보고: 합친 PR 목록, 바뀌는 주소, 결제·DB 변경 여부, 되돌리는 방법(`claude/before-redesign`). **확인을 받은 뒤** main 에 합치고 배포.
5. 배포 뒤: `railway logs -s backend`, `railway logs -s worker` 로 오류 확인, Facebook·X 공유 미리보기 다시 불러오기, 스토어 그림·설명 교체는 신혁님께 알림.

## 11. 권하는 순서

1. 2장 결정(특히 요금제)을 신혁님께 받기
2. PR #48 에 최신 `claude/redesign-v2` 합치기(3장), #49 와 정한 서버 PR 합치기
3. 거짓 표시 막기 확인(4장)
4. bridge 연결(5장): SSE·푸시 토큰·알림 표시등·체험·영수증
5. 메일 템플릿과 옛 화면 문구(6장 남은 것 4·5)
6. 번역(9장)
7. 첫 화면 전환 준비(7장)와 앱 기기 확인(8장)
8. 검사(10장) → 신혁님 확인 → 배포 → 앱 빌드·스토어 교체

디자인을 바꿔야 하는 일이 나오면(요금제 창을 지금 요금제로 돌리기, 새 화면 등) 디자인 세션에 알려 주세요. 시안에서 먼저 고치고 검사한 뒤 넘겨 드립니다.
