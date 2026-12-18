# 점검 안내 화면·공지 띠·가입 중단 화면 지시문 (2026-12-18)

요청: 관리자 화면 이식(PR #65)에서 남긴 디자인 몫. 관리 콘솔의 점검 모드·공지 띠·새 가입 받기 설정이 서버에 저장되고, 공개 주소 `GET /public/site-config` 가 `maintenance_mode`, `allow_signup`, `notice_banner` 를 돌려줍니다.
시안 브랜치: **`claude/design-site-status-1218`** (main 에서 새로 딴 브랜치, PR 은 main 으로)

> **주의: `claude/redesign-v2` 의 `index.html` 은 합치지 마세요.** 그 브랜치는 main 과 오래 떨어져 있어서(main 쪽 292커밋), 그 파일을 가져오면 main 에 들어간 캐빈 시안 변경이 지워집니다.
> 같은 작업을 main 의 시안 위에 다시 얹은 것이 이 브랜치입니다. 이 브랜치의 PR 하나만 main 에 합치면 됩니다.

## 0. 이 브랜치에 든 것 (한눈에)

| 무엇 | 파일 | 운영에 옮기는 법 |
|---|---|---|
| 공지 띠·가입 중단 화면 | `design/prototype/index.html` | `python3 scripts/sync_v2.py` (2-1, 2-2) |
| 점검 중 덮개 | `design/prototype/wait.html` (main 에 이미 들어감) | 그림·CSS 는 `sync_v2.py` 가 `sync_v2_wait.py` 로 자동 생성, 설정 읽기·문구·다시 확인은 `V2App.tsx` 에 손으로 (2-3) |
| 태블릿 상태 화면 한 칸 정리 (불러오는 중·받지 못함·공지) | `design/prototype/index.html` | `sync_v2.py` (6장) |
| 작은 브랜드 마크 새 모양 | `index.html`, `pages.html`, `admin.html` | `sync_v2.py`·`sync_v2_pages.py` + 손으로 2곳 (7장) |
| 언어 사전 (9개 언어) | `design/prototype/i18n/*.js` | `sync_v2.py` 가 복사 (3장, **이미 넣음**) |
| 검사 도구 | `design/prototype/check/run.js`, `fitcheck.js` | 옮기지 않음 |

이름 하나 주의: main 의 시안에는 이미 `SITE` 라는 이름이 있습니다(`const SITE=!!window.WWP_API`, "운영 사이트에서 도는 중" 이라는 뜻). 그래서 사이트 설정 값은 **`SCFG`** 라는 이름으로 들고 있습니다. 운영 쪽에서 부르는 입구는 그대로 `window.__site({...})` 입니다.

| 상태 | 시안 파일 | 주소로 바로 보기 |
|---|---|---|
| 점검 중 | `design/prototype/wait.html` | `wait.html?mt=1`, 공지문이 있을 때 `?mt=1&note=...`, 다시 확인한 뒤 `?mt=1&chk=1`, 언어 `&lang=ar` |
| 공지 띠 | `design/prototype/index.html` | `index.html?notice=12월 21일 서버 작업#window` |
| 가입 중단 | `design/prototype/index.html` | `index.html?signup=closed#signup`, Google 로그인 뒤 거절 `?signup=closed-google#signup`, Apple `?signup=closed-apple#signup`, 로그인 화면 `?signup=closed#login` |

아티팩트 보기 화면은 주소의 `?...` 를 버리고 `#이름` 만 남기므로, 거기서는 `index.html#notice-demo`(영어 예시 공지가 붙은 창문 화면), `index.html#signup-paused`(가입 중단 태블릿)로 봅니다. 점검 화면은 `wait.html` 아래쪽 "시안 조작" 단추(점검, 점검 + 공지문, 다음 확인 때 점검 끝남)로 봅니다.

`?notice=`, `?signup=` 시험 주소와 `#notice-demo`, `#signup-paused` 는 시안에서만 먹습니다. 운영(`window.WWP_API` 가 있을 때)에서는 무시합니다. 주소만으로 공식 공지처럼 보이는 글을 띄울 수 있으면 안 되기 때문입니다.

## 1. 무엇이 보이나

### 1-1. 점검 중 (`maintenance_mode: true`)

12월 17일에 만든 첫 진입 덮개(셔터 닫힌 팔각 창)를 그대로 쓰고, 덮개가 걷히지 않습니다.

- 표시등 판은 네 칸 대신 **주황 불 한 칸 "점검 중"** 만 켭니다(10개 언어).
- 창틀 오른쪽 아래에 **셔터 손잡이(크랭크)** 가 있고, 그 옆에 화살표와 세로 글씨 "OPEN" 이 새겨져 있습니다.
- 손잡이에 끈으로 묶인 **노란 "WWP SERVICE" 정비 꼬리표** 가 무중력에서 천천히 흔들립니다(7초 주기, 움직임 줄이기 설정이면 멈춤).
  실제 우주정거장·항공 정비에서 "손대지 마시오" 꼬리표를 손잡이에 묶어 두는 방식을 따랐습니다.
- 문구: 제목 "점검 중입니다", 설명 "지금 WeWantPeace를 손보고 있습니다. 잠시 뒤에 다시 확인해 주세요."
- `notice_banner` 에 글이 있으면 설명 대신 **"운영팀 공지" 상자** 에 그 글을 보여 줍니다(관리자가 쓴 언어 그대로, `dir=auto`, `textContent` 로만 넣기).
- **"다시 확인"** 단추: 누르면 "확인하는 중…" 으로 바뀌고 주황 불이 한 번 깜빡입니다.
  - 아직 점검 중이면 "아직 점검 중입니다. 14:02에 확인했습니다." (그 언어의 시각 표기)
  - 끝났으면 덮개가 평소 불러오기(네 칸)로 넘어가고, 준비가 끝나면 지금처럼 셔터가 열립니다.

### 1-2. 공지 띠 (`notice_banner` 가 빈 글이 아닐 때)

- 위 막대 바로 밑에 **테이프로 붙인 종이 한 장**. 왼쪽에 빨간 라벨기 띠 "NOTICE"(언어별 번역), 가운데 공지 글(최대 120자), 오른쪽에 닫기 ×(44px).
- 종이 질감: 섬유결, 넓은 물결, 테이프가 당겨 생긴 대각선 주름(양 끝), 한 번 접었던 자국, 오른쪽 끝 손때, 들뜬 모서리 그림자. 빛은 왼쪽 위.
- 휴대폰·태블릿에서는 위 막대 밑에 LED 전광판(티커)이 있으므로 **전광판 아래로 내려 붙입니다**(`ntPos`). 이때 테이프 기울기를 줄여 전광판 유리를 덮지 않습니다.
- 휴대폰(600px 이하)은 1줄에 라벨과 ×, 2줄부터 글. 글은 3~4줄까지 됩니다.
- 알림 줄(ALERTS 밑)이 열려 있을 때와 가입·로그인 태블릿 화면에서는 숨깁니다.
- ×로 닫으면 그 글의 해시를 이 기기(`localStorage` 키 `wwp-ntc`)에 적고, 같은 글은 다시 띄우지 않습니다. 관리자가 글을 바꾸면 다시 뜹니다.
- 공지 글은 관리자가 쓴 그대로 보여 줍니다. `textContent` 로만 넣고, `translate="no"` 를 붙여 언어 사전이 건드리지 않게 했습니다.

### 1-3. 가입 중단 (`allow_signup: false`, 또는 서버 403 `signup_closed`)

- 가입 태블릿에 **주황 표시등 "SIGN-UPS PAUSED"**, 제목 "New sign-ups are paused", 설명 "We are not taking new accounts for now. If you already have one, you can log in."
- Google·Apple 로그인은 됐는데 서버가 계정 만들기를 거절한 경우 한 줄 더: "{Google} sign-in worked, but no account was made. You are signed out of {Google} here."
- 단추: "Back to the cabin"(글자 링크), "Log in"(꽉 찬 단추).
- 그 밑(PC는 왼쪽 칸)에 "Open without an account" 목록: 오늘의 브리핑과 모든 출처, 지구본·게시판·목록, 이 기기에서 장소 팔로우. 지금 `/v2` 는 로그인 없이도 이 기기에 팔로우를 저장하므로(app.js "Saved on this device") 사실과 맞습니다.
- 휴대폰에서는 단계 띠를 숨기고 내용을 세로 가운데에 둡니다.
- 로그인 화면 아래 "New here? Create an account" 자리에 "New sign-ups are paused for now." 를 씁니다.

## 2. 옮기는 방법

### 2-1. 공지 띠·가입 중단: `scripts/sync_v2.py` 한 번

두 화면은 모두 `design/prototype/index.html` 안에 있습니다. 이 브랜치의 PR 을 main 에 합친 뒤 `python3 scripts/sync_v2.py` 와 `python3 scripts/sync_v2_pages.py` 를 돌리면 `frontend/public/v2/` (app.css, app.js, i18n/, pages.html, pages.js)에 들어갑니다. 손으로 옮길 것이 없습니다.

시안은 시작할 때 이렇게 동작합니다.

```js
// index.html 끝 부분 (요약)
const a = window.WWP_API;
if (a && a.siteConfig) a.siteConfig().then(r => { if (r.ok) window.__site(r.data) });
```

- `window.__site({ maintenance_mode, allow_signup, notice_banner })` 를 부르면 공지 띠와 가입 화면이 바로 바뀝니다. 나중에 다시 읽은 값으로 또 불러도 됩니다(아래 2-3의 1분 확인).
- `_via` 키는 검사 도구 전용입니다. 운영에서 넘기지 마세요.

### 2-2. `frontend/lib/v2/bridge.ts`

1. **설정 읽기**를 더합니다.
   ```ts
   export type SiteConfig = { maintenance_mode: boolean; allow_signup: boolean; notice_banner: string };
   const siteConfig = () => call<SiteConfig>("/public/site-config", { auth: false });
   // WWP_API 에 siteConfig 를 넣는다
   ```
2. **403 `signup_closed` 를 "closed" 로**. 지금 `codeOf()` 는 한도·요금제 말고는 모든 403을 "auth" 로 바꿔서, 가입 중단이 "로그인이 필요합니다" 로 보입니다.
   ```ts
   // V2Code 에 "closed" 를 더하고, codeOf() 의 403 갈래에서
   if (c === "signup_closed") return "closed";
   ```
3. **Firebase 로그인 해제**. `signIn`(Google·Apple), `emailSignIn`, `emailSignUp` 이 `session()` 결과로 "closed" 를 받으면 Firebase 에서 로그아웃한 뒤 `{ ok: false, code: "closed" }` 를 돌려줍니다. 안 하면 Firebase 에는 로그인돼 있고 우리 계정은 없는, 어중간한 상태가 남습니다. 시안 문구도 "여기서 로그아웃했습니다" 라고 말합니다.
4. **이메일 가입은 Firebase 계정을 만들기 전에 확인**. `emailSignUp` 은 `createEmailUser` 로 Firebase 계정부터 만듭니다. 그 뒤에 403을 받으면 Firebase 쪽에 빈 계정이 남습니다. 그래서 먼저 설정을 읽습니다.
   ```ts
   const sc = await siteConfig();
   if (sc.ok && sc.data.allow_signup === false) return { ok: false, code: "closed" };
   // 그 다음 createEmailUser. 읽기 실패면 막지 말고 진행(서버가 403으로 한 번 더 막는다)
   ```

이미 계정이 있는 사람은 서버가 막지 않으므로(새로 만들 때만 403) Google·Apple 로그인은 그대로 됩니다.

### 2-3. 점검 덮개: `frontend/components/v2/V2App.tsx`

먼저 알아 둘 것: main 에 들어간 #78 이 `scripts/sync_v2_wait.py` 를 넣었습니다. `python3 scripts/sync_v2.py` 를 돌리면 이 스크립트가 같이 돌아서 `design/prototype/wait.html` 의 CSS 와 창 그림을 `frontend/components/v2/waitCover.ts`(`WAIT_CSS_BASE`, `WAIT_ART`)로 만들어 줍니다. 점검 때 쓰는 손잡이·꼬리표·다섯째 칸도 이미 그 안에 들어 있고 평소에는 CSS 로 숨어 있습니다. 그래서 **그림과 CSS 는 손으로 옮기지 않습니다.** 지금 `V2App.tsx`·`bridge.ts` 에는 점검·사이트 설정 처리가 없으므로, 아래 1~5 의 동작만 손으로 넣으면 됩니다.

1. **맨 먼저 설정을 읽습니다.** 데이터를 받기 전에 `siteConfig()` 를 부릅니다. 4초 안에 답이 없거나 실패하면 점검이 아닌 것으로 보고 평소대로 불러옵니다(설정 주소가 죽어서 사이트 전체가 막히면 안 됩니다).
2. **점검이면** 덮개에 `mt` 클래스를 붙이고, 문구를 `WAIT_MT[l]` 로 그리고, 다른 것은 불러오지 않습니다.
   - `WAIT_MT` 10개 언어 문구는 `wait.html` 의 `const WAIT_MT` 를 그대로 옮깁니다. 칸 순서: 제목, 설명, 단추, 확인 중, 아직 점검 중(`{t}` 자리에 시각), 공지 상자 제목.
   - 문구 그리는 순서는 `wait.html` 의 `drawMt()` 를 따릅니다: 언어마다 [제목 + 설명(`<span class="v2w-d">`, 두 줄이면 길이를 고르게)], 공지문이 있으면 공지 상자 하나, 언어마다 [단추 + 확인 결과].
   - 시각은 `new Intl.DateTimeFormat(l, { hour: "numeric", minute: "2-digit" })` (한국어 "오후 2:02", 영어 "2:02 PM") 로 씁니다.
3. **다시 확인**: 단추를 누를 때, 그리고 화면이 보이는 동안 1분마다(`document.visibilityState === "visible"`, 다시 보이게 될 때도 한 번), `siteConfig()` 를 다시 읽습니다.
   - 확인하는 동안 `chk` 클래스를 붙이고 단추를 잠급니다(주황 불이 한 번 깜빡이고 흐르는 선이 보입니다).
   - 끝났으면 `mt` 를 떼고 `stage("start")` 부터 평소 불러오기를 시작합니다.
   - 아직이면 확인한 시각을 적습니다.
4. **덮지 않는 곳**: `/admin`(점검을 끄러 들어가야 합니다), 약관·개인정보처리방침·환불·계정 삭제 페이지(스토어 정책상 언제나 열려야 합니다). 그 밖의 `/v2` 페이지(V2Pages)는 같은 덮개로 덮습니다.
5. **캐빈에 설정 넘기기**: 점검이 아니면 읽은 값을 캐빈에도 씁니다. 캐빈이 시작하면서 `siteConfig()` 를 한 번 더 부르므로, bridge 에서 처음 읽은 값을 30초쯤 들고 있다가 돌려주면 요청이 한 번으로 줄어듭니다. 1분 확인에서 공지나 가입 설정이 바뀐 것을 알면 `window.__site(cfg)` 를 불러 주세요.

`WAIT_MT` 문구는 `waitCover.ts` 에 생성되지 않습니다. `wait.html` 의 `const WAIT_MT` 를 `V2App.tsx` 에 옮기거나, `sync_v2_wait.py` 가 함께 내보내게 고쳐 주세요(뒤쪽이 시안과 어긋날 일이 없어 더 좋습니다).

참고로 `sync_v2_wait.py` 가 자동으로 넣는 마크업·CSS 의 12월 17일 지시문(`docs/handoff-design-loading-1217.md` 3장) 이후 바뀐 점:

- `WAIT_CSS_BASE`: `wait.html` 의 `<style id="v2w-css">` 전체입니다(`.mt`, `.chk`, `.v2w-crk`, `.v2w-tag`, `.v2w-h`, `.v2w-d`, `.v2w-n`, `.v2w-nt`, `.v2w-st`, `.v2w-l.l5` 가 늘었습니다).
- `WAIT_ART`: 창 묶음 안에 손잡이 그림(`<svg class="v2w-crk">`)과 꼬리표(`<div class="v2w-tag">`)가 늘었고, 표시등 판에 다섯째 칸(`.v2w-l.l5`, 점검 중)이 늘었습니다. 평소에는 CSS 로 숨겨져 있습니다.
- `.v2w-win{direction:ltr}`: 아랍어에서 창 그림 속 글씨가 밀리지 않게 합니다.
- 크기: CSS 15.5KB(gzip 5.3KB), 그림 21.7KB(gzip 5.3KB), 합계 gzip 약 10.6KB. 손잡이·꼬리표 그림이 약 2.5KB 늘렸습니다.

### 2-4. 다 옮긴 뒤

`backend/app/services/site_settings.py` 의 `PENDING_UI` 를 빈 목록으로 바꾸면 관리 콘솔의 "표시 화면 미완성" 안내가 사라집니다.

## 3. 언어 사전에 넣을 문장

**이 브랜치에서 이미 9개 언어 사전(`design/prototype/i18n/<언어>.js`)의 `text` 와 `patterns` 에 넣었습니다.** `sync_v2.py` 가 `frontend/public/v2/i18n/` 으로 복사합니다. 아래 표는 확인용입니다. 6장의 새 낱말 "Receiving", "Not received" 도 함께 넣었습니다. "NOTICE", "Notice", "Log in", "Today's brief and every source" 는 이미 사전에 있어서 뺐습니다.
낱말은 사전에 이미 쓰는 것에 맞췄습니다(캐빈, 게시판, 목록, 지구본, 팔로우).

### text

| 영어 원문 | ko | zh | ja |
|---|---|---|---|
| Hide this notice | 이 공지 숨기기 | 隐藏此通知 | このお知らせを閉じる |
| SIGN-UPS PAUSED | 가입 잠시 중단 | 暂停注册 | 新規登録停止中 |
| New sign-ups are paused | 새 가입을 잠시 받지 않습니다 | 暂停新用户注册 | 新規登録を一時停止しています |
| We are not taking new accounts for now. If you already have one, you can log in. | 지금은 새 계정을 만들 수 없습니다. 이미 계정이 있다면 로그인할 수 있습니다. | 目前暂不接受新账号注册。已有账号可以直接登录。 | 現在、新しいアカウントは作成できません。すでにアカウントをお持ちの方はログインできます。 |
| Back to the cabin | 캐빈으로 돌아가기 | 返回舱室 | キャビンに戻る |
| Open without an account | 계정 없이 쓸 수 있는 것 | 无需账号即可使用 | アカウントなしで使えるもの |
| The globe, the board and the list | 지구본, 게시판, 목록 | 地球仪、公告板和列表 | 地球儀、掲示板、リスト |
| Following places on this device | 이 기기에서 장소 팔로우 | 在此设备上关注地点 | この端末で場所をフォロー |
| New sign-ups are paused for now. | 지금은 새 가입을 받지 않습니다. | 目前暂停新用户注册。 | 現在、新規登録を停止しています。 |

| 영어 원문 | es | pt | fr |
|---|---|---|---|
| Hide this notice | Ocultar este aviso | Ocultar este aviso | Masquer cet avis |
| SIGN-UPS PAUSED | REGISTRO EN PAUSA | CADASTRO PAUSADO | INSCRIPTIONS EN PAUSE |
| New sign-ups are paused | Los registros nuevos están en pausa | Novos cadastros estão pausados | Les nouvelles inscriptions sont en pause |
| We are not taking new accounts for now. If you already have one, you can log in. | Por ahora no aceptamos cuentas nuevas. Si ya tienes una, puedes iniciar sesión. | No momento não estamos criando contas novas. Se você já tem uma, pode entrar. | Nous n’acceptons pas de nouveaux comptes pour le moment. Si vous en avez déjà un, vous pouvez vous connecter. |
| Back to the cabin | Volver a la cabina | Voltar à cabine | Retour à la cabine |
| Open without an account | Sin cuenta puedes usar | Sem conta você pode usar | Accessible sans compte |
| The globe, the board and the list | El globo, el tablón y la lista | O globo, o mural e a lista | Le globe, le tableau et la liste |
| Following places on this device | Seguir lugares en este dispositivo | Seguir lugares neste aparelho | Suivre des lieux sur cet appareil |
| New sign-ups are paused for now. | Por ahora no se aceptan registros nuevos. | No momento, novos cadastros estão pausados. | Les nouvelles inscriptions sont en pause pour le moment. |

| 영어 원문 | ru | ar | id |
|---|---|---|---|
| Hide this notice | Скрыть это объявление | إخفاء هذا الإشعار | Sembunyikan pemberitahuan ini |
| SIGN-UPS PAUSED | РЕГИСТРАЦИЯ ЗАКРЫТА | التسجيل متوقف | PENDAFTARAN DIJEDA |
| New sign-ups are paused | Регистрация новых аккаунтов приостановлена | التسجيلات الجديدة متوقفة مؤقتًا | Pendaftaran baru sedang dijeda |
| We are not taking new accounts for now. If you already have one, you can log in. | Сейчас мы не создаём новые аккаунты. Если у вас уже есть аккаунт, вы можете войти. | لا نقبل حسابات جديدة في الوقت الحالي. إذا كان لديك حساب بالفعل، يمكنك تسجيل الدخول. | Saat ini kami tidak menerima akun baru. Jika sudah punya akun, Anda bisa masuk. |
| Back to the cabin | Вернуться в каюту | العودة إلى المقصورة | Kembali ke kabin |
| Open without an account | Без аккаунта доступно | متاح من دون حساب | Bisa dipakai tanpa akun |
| The globe, the board and the list | Глобус, доска и список | الكرة الأرضية واللوحة والقائمة | Globe, papan, dan daftar |
| Following places on this device | Отслеживание мест на этом устройстве | متابعة الأماكن على هذا الجهاز | Mengikuti tempat di perangkat ini |
| New sign-ups are paused for now. | Регистрация новых аккаунтов пока приостановлена. | التسجيلات الجديدة متوقفة مؤقتًا في الوقت الحالي. | Pendaftaran baru sedang dijeda untuk saat ini. |

### patterns

원문: `^(Google|Apple) sign-in worked, but no account was made\. You are signed out of (?:Google|Apple) here\.$`

| 언어 | 번역 |
|---|---|
| ko | `$1 로그인은 됐지만 계정은 만들어지지 않았습니다. 이 화면에서 $1 로그인도 해제했습니다.` |
| zh | `$1 登录成功，但没有创建账号。已在此处退出 $1。` |
| ja | `$1 でのログインはできましたが、アカウントは作成されていません。ここでは $1 からログアウトしました。` |
| es | `El inicio de sesión con $1 funcionó, pero no se creó ninguna cuenta. Aquí se cerró tu sesión de $1.` |
| pt | `O login com $1 funcionou, mas nenhuma conta foi criada. Aqui a sua sessão do $1 foi encerrada.` |
| fr | `La connexion avec $1 a fonctionné, mais aucun compte n’a été créé. Ici, vous êtes déconnecté de $1.` |
| ru | `Вход через $1 прошёл, но аккаунт не создан. Здесь мы вышли из $1.` |
| ar | `نجح تسجيل الدخول عبر $1، لكن لم يُنشأ أي حساب. تم تسجيل خروجك من $1 هنا.` |
| id | `Masuk dengan $1 berhasil, tetapi akun tidak dibuat. Di sini Anda sudah dikeluarkan dari $1.` |

번역 빠진 문장은 `node design/prototype/check/i18n.js ko` 로 찾을 수 있습니다.
점검 덮개 문구(`WAIT_MT`)와 표시등 "점검 중"은 `wait.html` 에 이미 10개 언어로 들어 있습니다.

## 4. 검사

`node design/prototype/check/run.js <이름> "" story,site,signup,wait,window` 를 돌립니다. 12가지 크기(휴대폰 360·375×667·390·412, 태블릿 768·1024, 노트북 1280·1366·1440·1536, 데스크톱 1920·2560)에서:

- **story**: 이야기 태블릿(요약·출처·강조·정정)과 6장의 상태 화면(불러오는 중 `xstory-*`, 받지 못함 `xfail`, 공지 `notice`). 글자 잘림·겹침·화면 밖·짧은 라벨 줄바뀜.
- **site**: 공지 종이(영어 118자·한국어·아랍어)가 화면 밖으로 나가는지, 휴대폰·태블릿에서 LED 전광판을 가리는지, × 가 44px 이상인지, 글자 잘림·겹침. ×로 닫은 뒤 같은 공지가 다시 안 뜨는지. 가입 중단(그냥, Google 로그인 뒤 거절)과 그때의 로그인 화면.
- **signup·login**: 기존 가입·로그인 단계 전부(새 마크가 들어간 태블릿 머리 포함).
- **wait**: 10개 언어 × 기존 단계 6개 + 점검 중(mt)·점검 중+운영팀 공지(mtn)·다시 확인한 뒤(mtc). 숨긴 표시등 칸은 빼고 보고, 정비 꼬리표가 화면 밖으로 나가는지도 봅니다.
- **window**: 창문 화면(새 마크가 들어간 위 막대·명판 포함).

마크가 바뀐 페이지 모음·관리 콘솔은 `node design/prototype/check/run.js <이름> p390,t768,l1440 pages,admin` 으로 따로 봤습니다.

결과는 아래 5장에 적었습니다.

## 5. 검사 결과 (2026-12-18)

`node design/prototype/check/run.js s179 "" story,site,signup,wait,window` (12가지 크기 전부):

| 화면 | 조합 수 | 문제 |
|---|---|---|
| story (이야기 태블릿 + 불러오는 중·받지 못함·공지 상태) | 132 | 0 |
| site (공지 종이 3개 언어·닫은 뒤, 가입 중단 3가지) | 84 | 0 |
| signup·login (기존 가입·로그인 단계) | 96 | 0 |
| wait (10개 언어 × 단계 9개, 점검 중 3단계 포함) | 1080 | 0 |
| window (창문 화면) | 24 | 0 |
| 합계 | 1416 | **0** |

`node design/prototype/check/run.js s179pa p390,t768,l1440 pages,admin` (휴대폰 390·태블릿 768·노트북 1440):

| 화면 | 조합 수 | 문제 |
|---|---|---|
| pages (페이지 모음, 장마다) | 530 | 0 |
| admin (관리 콘솔, 탭·장·서랍·확인 창) | 361 | 0 |
| 합계 | 891 | **0** |

main 의 #74(요금제 관리)·#76(알림 개수)·#78(첫 진입 덮개)을 합친 뒤 같은 검사를 다시 돌렸습니다. 이번에는 계정(account) 화면도 넣었습니다.
`node design/prototype/check/run.js s180 "" story,site,signup,account,wait,window` (12가지 크기 전부):

| 화면 | 조합 수 | 문제 |
|---|---|---|
| story (이야기 태블릿 + 상태 화면) | 132 | 0 |
| site (공지 종이·가입 중단) | 84 | 0 |
| signup·login (가입 중단 단계와 main 의 "계정 확인 중" 단계가 함께 든 가입 태블릿) | 96 | 0 |
| account (계정 태블릿, main 의 요금제 관리 포함) | 72 | 0 |
| wait (10개 언어 × 단계 9개) | 1080 | 0 |
| window (창문 화면) | 24 | 0 |
| 합계 | 1488 | **0** |

그 뒤 main 에 #80(요금제 월간↔연간 바꾸기)·#81(약관 해지 경로 문구)이 들어와 한 번 더 합쳤습니다. 이때 바뀐 화면만 다시 봤습니다(`wait.html` 은 main 과 같아서 위 결과 그대로):

- `node design/prototype/check/run.js s181 "" story,site,signup,account,window` (12가지 크기): 408개 조합, 문제 0건
- `node design/prototype/check/run.js s181p p390,t768,l1440 pages`: 532개 조합, 문제 0건

그다음 main 에 #77(이 브랜치 내용)·#82(약관 문구)가 들어와 합친 뒤, 약관이 바뀐 화면을 다시 봤습니다:

- `node design/prototype/check/run.js s182 "" docs` (약관 바인더, 12가지 크기): 335개 조합, 문제 0건
- `node design/prototype/check/run.js s182p p390,t768,l1440 pages`: 532개 조합, 문제 0건

검사 도구도 하나 고쳤습니다(`design/prototype/check/run.js`, main 에도 있던 문제): 이야기(story) 단계가 시험용으로 만든 빈 `window.WWP_API` 를 지우지 않아서, 다음 가입(signup) 단계가 운영 사이트로 착각해 닉네임 칸이 안 나오고 검사가 멈췄습니다. 이제 단계 시작 전 값을 적어 두었다가 끝나면 되돌립니다.

검사 중 찾아서 고친 것 (12월 18일 첫 작업 때):

- 휴대폰 360 중국어 점검 설명이 두 줄로 나뉘어 "짧은 라벨 줄바뀜"으로 잡힘 → 설명을 `.v2w-d` 블록(줄 수 고르게 나눔)으로 감싸고, 그 칸은 원래 여러 줄 글이라 검사 예외에 넣음.
- PC 점검 설명이 "주세요." 한 단어만 둘째 줄에 남음 → `text-wrap:balance`.
- 시각이 "오후 02:02" 로 나옴 → `hour:"numeric"` 으로 "오후 2:02".
- 한국어 공지가 단어 중간("한국 시/간")에서 줄바뀜 → `.ntx` 에 `word-break:keep-all`.
- 주소의 `?notice=` 로 누구나 공식처럼 보이는 공지를 띄울 수 있었음 → 미리보기 주소는 시안에서만 동작(운영 `WWP_API` 가 있으면 무시).
- 언어 사전이 관리자가 쓴 공지 글을 바꿀 수 있었음 → 공지 글에 `translate="no"`.


## 6. 태블릿 상태 화면 한 칸 정리 (불러오는 중·받지 못함·공지)

12월 17일에 만든 태블릿 새 상태(지구본에 없는 이야기 `#issue-…` 를 서버에서 받는 동안, 못 받았을 때, 공지 `#notice-…`)는 이야기 파일과 같은 틀을 써서, PC 에서는 왼쪽 탭 칸이 빈 채로 선 하나만 남고, 휴대폰에서는 글이 위에 붙어 아래가 텅 비었습니다.

바꾼 것 (`design/prototype/index.html`, `sync_v2.py` 로 옮겨짐):

- 상태 화면일 때 태블릿에 `ist` 클래스를 붙입니다(`iWait()` 맨 앞에서 켜고 끔). 왼쪽 탭 칸을 숨기고 한 칸으로, 내용은 화면 가운데에 놓습니다(최대 너비 580px).
- 제목 위에 **표시등 칩**(어두운 렌즈 위 작은 불, 캐빈 경고등과 같은 빛 방향):
  - 불러오는 중: 흰 불이 천천히 숨 쉬듯 깜빡이고 "Receiving", 제목 밑에 가는 선이 흐릅니다(움직임 줄이기 설정이면 멈춘 선).
  - 받지 못함: 주황 불 "Not received", 설명과 "Try again" 단추는 그대로, 가운데 정렬.
  - 공지: 빨간 불 "Notice"(캐빈 공지 띠의 빨간 라벨과 같은 색). 본문은 읽기 쉽게 왼쪽 정렬, 덩어리만 가운데.
- 흐르는 선은 `transform` 만 움직입니다(휴대폰에서도 가볍게).
- 새 낱말 "Receiving", "Not received" 는 9개 언어 사전에 넣었습니다(ko 수신 중 / 수신 실패).

운영 `/v2` 는 시안 스크립트를 그대로 쓰므로 따로 고칠 코드가 없습니다.

## 7. 작은 브랜드 마크 새 모양

작은 크기(16~28px)에서 옛 마크(팔각 창 + 위로 굽은 선 + 점)가 **찡그린 얼굴**처럼 읽혔습니다. 굽은 선이 입, 점이 눈이 됩니다.

새 마크: 같은 팔각 창 안에 **오른쪽으로 살짝 올라가는 지구 수평선**. 아래쪽 지구 덩어리를 채우고(불투명도 .88), 그 위에 대기층 가는 선(.9px, 불투명도 .6). 점은 뺐습니다. 수평선을 기울여서 좌우 대칭(얼굴)으로 안 읽히게 했습니다. 앱 아이콘(창 안의 온전한 지구)과도 이어집니다.

```html
<svg viewBox="0 0 28 28" aria-hidden="true">
  <path d="M23.84 14.05L23.84 18.07L18.07 23.84L9.93 23.84L4.77 18.69A34 34 0 0 1 23.84 14.05Z" fill="currentColor" opacity=".88"/>
  <path d="M4.41 16.7A35.9 35.9 0 0 1 23.59 12.14" fill="none" stroke="currentColor" stroke-width=".9" opacity=".6" stroke-linecap="round"/>
  <path d="M9.41 2.91H18.59L25.09 9.41V18.59L18.59 25.09H9.41L2.91 18.59V9.41Z" fill="none" stroke="currentColor" stroke-width="1.6"/>
</svg>
```

팔각 선 굵기는 자리마다 예전 값 그대로입니다(위 막대·페이지 1.6, 태블릿 머리·`MARK` 1.8).

| 자리 | 파일 | 옮기는 법 |
|---|---|---|
| 캐빈 위 막대, 가입·이슈 태블릿 머리, `MARK`(알림·위젯 머리 등), 명판(캔버스) | `design/prototype/index.html` | `sync_v2.py` |
| 페이지 위 막대, 공유 카드 미리보기 | `design/prototype/pages.html` | `sync_v2.py`(pages.html), `sync_v2_pages.py`(pages.js) |
| 관리 콘솔 `MARK` | `design/prototype/admin.html` | **손으로**: `frontend/public/adm/admin.js` 24번째 줄의 `const MARK=` 를 시안의 `const MARK=` 줄로 바꿈 |
| 공유 이미지(OG) | (시안 없음, 서버 코드) | **손으로**: `frontend/lib/server/og-card.tsx` 의 팔각 `<path>` + `<circle>` 을 아래로 바꿈 |

```tsx
<svg viewBox="0 0 28 28" width="40" height="40" style={{ marginRight: 12 }}>
  <path d="M23.84 14.05L23.84 18.07L18.07 23.84L9.93 23.84L4.77 18.69A34 34 0 0 1 23.84 14.05Z" fill="#fff" opacity="0.9" />
  <path d="M4.41 16.7A35.9 35.9 0 0 1 23.59 12.14" fill="none" stroke="#fff" strokeWidth="0.9" opacity="0.6" strokeLinecap="round" />
  <path d="M9.41 2.91H18.59L25.09 9.41V18.59L18.59 25.09H9.41L2.91 18.59V9.41Z" fill="none" stroke="#fff" strokeWidth="1.6" />
</svg>
```

명판(캔버스)은 지구 덩어리를 같은 잉크로 채우고(`sea:.86`, 빛 번짐용 `sea:.9`), 대기층 선을 팔각 선의 절반 굵기로 그립니다. 점 그리기는 뺐습니다.
