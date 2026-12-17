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

운영에 올리기 전에 신혁님께 아래를 여쭤 정해 주세요.

1. **요금제: 정해짐 (12-16 신혁님 "가").** 새 요금제로 운영을 바꿉니다. 요금제 개편 서버 PR #46(`claude/project-thread-8j0yye`, 기준 브랜치 `claude/project-thread-oze81l`)을 캐빈과 같이 올립니다.
   - 새 요금제(서버 `backend/app/core/entitlements.py` 값, 캐빈 요금제 창·약관과 한 글자까지 같음을 12-16 확인):
     - Free: 관심 장소 2곳, 알림 하루 5건, 기록 7일, 안부 연락처 1명.
     - Pro: 월 $6.99, 연 $62.99, 평생 $149.99. 7일 무료 체험(카드 없이). 장소 10곳, 알림 하루 50건(심각한 사건은 한도와 상관없이), 기록 30일, 여행 날짜·공유 링크(하루 30개), 일정 3개, 안부 연락처 5명, 매일판 메일.
     - 여행 패스: $5.99 한 번, 30일 동안 Pro, 자동 갱신 없음, 웹에서만 판매.
     - Business: 월 $49부터 3명, 문의 후 견적(바로 결제 없음). 장소 50곳, 알림 하루 200건, 기록 90일, 업종 8개, 팀 메일·Slack·Teams, CSV, API.
     - Pro+: 판매 중단(`pro_plus` 값은 Pro 로 취급, 12-14 기준 가진 사람 없음).
   - **바로잡기**: 이 글 첫 판에 "운영 결제는 Pro $4.99"라고 썼는데 틀렸습니다. 운영 결제·약관·스토어 상품은 이미 Pro $6.99 였고, $4.99 는 `layout.tsx` 검색용 구조화 데이터 한 곳에만 잘못 남아 있던 값입니다(12-16 $6.99 로 고침). 그래서 Pro 가격과 Play·App Store 의 Pro 상품은 그대로이고, 바뀌는 것은 Pro+ 판매 중단, 여행 패스·Business 추가, 한도입니다.
   - 신혁님 확인이 필요한 것 [DB][결제]: PR #46 은 앞 브랜치(oze81l)까지 합쳐 **DB 마이그레이션 11개(0064~0078, 마지막이 `0078_pricing_revamp`)**를 운영 DB 에 적용합니다. Railway 변수 `DODO_PRODUCT_TRAVEL_PASS`(Dodo 에서 여행 패스 상품을 신혁님이 만든 뒤 그 id), Play Console·App Store Connect 에서 Pro+ 상품 판매 중지. 적용 전에 백업과 순서를 보고하고 확인받으세요.
2. **같이 올릴 PR 목록.** 열린 PR 이 33개입니다(#16~#49). 캐빈이 부르는 서버 기능 중 main 에 없는 것은 `docs/handoff-inventory-1214.md` 3장에 PR 별로 있습니다. #46 은 이제 넣는 것으로 정해졌고, 나머지를 "이번 배포에 넣을 PR / 나중 PR / 닫을 PR" 표로 만들어 확인받으세요.
3. **8j0yye 합치기: 정해짐(합침).** 1번 결정으로 합칩니다. `bridge.ts`, `main.py`, `me.py`, `dodopayments.py` 와 아래 3장의 문구 파일에서 충돌이 납니다.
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
4. **PR #46(요금제 개편, 8j0yye)을 합칠 때 겹치는 파일.** 두 브랜치가 같은 파일을 다르게 고쳤습니다. 원칙: **기능(코드 구조)은 8j0yye, 밖에 보이는 글은 이 브랜치.**
   - `frontend/lib/legal-data.ts`: 이 브랜치 판을 씁니다. 이 브랜치 약관은 새 요금제(여행 패스·Business)인데, 8j0yye 쪽은 아직 옛 Pro+ 약관입니다.
   - `frontend/app/layout.tsx`, `frontend/public/llms.txt`, `frontend/public/manifest.json`, `docs/store-listing.md`: 이 브랜치 글(확인 기준·새 요금제 숫자·바로가기 이름)을 쓰고, 8j0yye 가 넣은 기능 줄(언어 목록 등)이 있으면 살립니다.
   - `frontend/middleware.ts`: 8j0yye 의 구조(10개 언어 `?lang=`, hreflang, `HOME_META_EXTRA`, `V2_HOME` 전환 스위치)를 살리고, 그 안의 영어·한국어 소개 글과 메뉴 이름은 이 브랜치 글로.
   - `frontend/lib/seo/home-meta.ts`(8j0yye 에만 있음): 중국어·스페인어·아랍어·포르투갈어·프랑스어·일본어·러시아어·인도네시아어 8개 소개 글이 아직 옛 문구("긴장도 순위, AI 분석")입니다. 영어 새 소개 글("What changed in the world today, and who reported it. A change is marked verified when three independent outlets report it…", `layout.tsx` description)을 8개 언어로 옮겨 바꿔 주세요.
   - `frontend/lib/v2/bridge.ts`, `frontend/lib/i18n.ts`: 양쪽을 다 살립니다. i18n 은 이 브랜치에서 `ob_hero_footer_rank`("Play Store 뉴스 앱 1위")를 지웠으니 8j0yye 쪽에서 다시 살아나지 않게 해 주세요.
5. 2장 2번에서 정한 나머지 서버 PR 들.
6. 다 합친 뒤 `cd frontend && npx tsc --noEmit` 과 `npm run build`, `node design/prototype/check/run.js golive` 로 0건 확인.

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
- 요금제 숫자(12-16, 2장 1번 결정): 검색용 구조화 데이터의 잘못된 Pro $4.99 → $6.99, 여행 패스 $5.99 추가, FAQ "무료인가요" 답에 무료·Pro·여행 패스·Business 실제 한도와 가격, `llms.txt` 요금제 4줄, 스토어 설명의 Pro 한도(가격은 스토어가 나라별 통화로 보여 주고, 웹 전용 여행 패스는 애플 3.1.1 때문에 앱 설명에 쓰지 않음).

**남은 것**
1. **신혁님이 직접**: Play Console·App Store Connect 에 아이콘·그림·설명 올리기(파일과 칸은 README 에), 토스 콘솔 앱 아이콘.
2. **앱 다시 빌드**: Expo/EAS 로 새 아이콘·시작 화면·알림 아이콘 반영(`mobile/app.json`), iOS 는 `AppIcon-1024.png` 를 Xcode 프로젝트 에셋에 추가(저장소에 Xcode 프로젝트가 없음), TWA 를 아직 쓰면 TWA 도. [배포]
3. **공유 미리보기 캐시**: 배포 뒤 Facebook 공유 디버거와 X 에서 한 번 다시 불러오기(주소는 이미 `?v=6`).
4. **서버 메일 템플릿**: `backend/app/templates/newsletter/newsletter-v1-final-*.html`(TENSION INDEX, 195개국), `trial_expiring.html`("KScore 필터" 줄)이 옛 기능을 씁니다. 주간 메일 새 시안(디자인 기록 74번)과 새 요금제에 맞춰 고쳐 주세요. 메일 로고 주소 `logo-eye.png` 는 그대로 두면 새 마크가 나갑니다.
5. **옛 화면 속 문구**: `/api-docs` 예시의 `kscore` 필드(실제 API 필드라 남길지 결정), 옛 이슈 상세(`app/(main)/issues/[id]/client.tsx` 의 KScore 막대). 이슈·나라 페이지는 주소를 살리고 모양을 pages.html 디자인으로 바꾸는 대상입니다(12-14 지시문 5-1).
6. **사이트맵·옛 주소**: 7장에서 같이 처리.

## 7. 첫 화면을 캐빈으로 바꾸기 (최종 전환) [확인][배포]

1. **캐빈 주소**: 신혁님 결정이 없으면 캐빈을 `/` 로 올리는 것을 권합니다. 8j0yye 에 이미 전환 스위치가 있습니다(`frontend/lib/v2-home.ts`): 빌드할 때 `NEXT_PUBLIC_V2_HOME=1` 이면 미들웨어가 `/` 에서 주소를 그대로 둔 채 `/v2` 화면을 보여 주고 `/v2` 의 검색 제외도 풉니다. 이것을 쓰면 `page.tsx` 를 고칠 필요가 없습니다. Railway frontend 변수와 `infra/Dockerfile.frontend` ARG 를 확인하세요. [배포]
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

1. 2장의 남은 결정(PR 표, 커뮤니티·검색·토스, 쿠키, 메일 광고 표기)을 신혁님께 받기. 요금제는 (가)로 정해짐
2. PR #48 에 최신 `claude/redesign-v2` 합치기(3장 1), PR #46(요금제 개편) 합치기(3장 4, DB 마이그레이션은 확인 뒤 적용), #49 와 정한 서버 PR 합치기
3. 거짓 표시 막기 확인(4장)
4. bridge 연결(5장): SSE·푸시 토큰·알림 표시등·체험·영수증
5. 메일 템플릿과 옛 화면 문구(6장 남은 것 4·5)
6. 번역(9장)
7. 첫 화면 전환 준비(7장)와 앱 기기 확인(8장)
8. 검사(10장) → 신혁님 확인 → 배포 → 앱 빌드·스토어 교체

디자인을 바꿔야 하는 일이 나오면(요금제 창을 지금 요금제로 돌리기, 새 화면 등) 디자인 세션에 알려 주세요. 시안에서 먼저 고치고 검사한 뒤 넘겨 드립니다.
