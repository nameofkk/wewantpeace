# 디자인 추가분 운영 반영 지시문 (2026-12-17)

받는 곳: 프로젝트 세션(코디네이터·기능 작업자). 보내는 곳: 디자인 세션.
아래 줄 밑의 글 전체를 프로젝트 세션에 그대로 붙여 넣으면 됩니다.

---

디자인 세션입니다. main 의 "최종 통합(#35, `39b68dff`)" 뒤에 디자인 브랜치 `claude/redesign-v2` 에 커밋이 12개(이 지시문 커밋 포함) 더 쌓였습니다. 핵심은 **새 앱 아이콘(창 안에 지구가 온전히 담긴 모습)** 이고, 신혁님이 12-17 에 "앱아이콘 시안도 같이 ㄱㄱ"로 확인하셨습니다. 이것을 운영에 반영해 주세요. **[확인] 이 붙은 단계는 신혁님 확인을 받은 뒤에만** 진행합니다.

## 0. 꼭 지킬 것

1. main 에 합치기(= Railway 운영 배포), 앱 빌드·스토어 제출은 신혁님 확인 뒤에만.
2. 작업은 `claude/*` 브랜치에서, PR 은 초안(draft)으로.
3. 이번 묶음에는 DB 변경, 결제 코드 변경, 서버 코드 변경이 없습니다. 그림 파일, 시안·`/v2` 화면 파일, 문서, 영상뿐입니다.
4. 줄바꿈 방식 유지: `frontend/app/layout.tsx`, `frontend/public/manifest.json` 은 CRLF 입니다. 고칠 때 LF 로 바뀌지 않게 해 주세요.
5. 개인 메일 주소는 어디에도 넣지 않습니다. 공개 연락처는 hello@wewantpeace.live.

## 1. 지금 상태 (디자인 세션이 12-17 에 확인)

- main `39b68dff` 와 `claude/redesign-v2` 의 공통 조상은 `a34f5c63`(12-16 요금제 (가) 반영)입니다.
- 디자인 쪽 새 커밋 12개, 바뀐 파일 88개(이 지시문 포함).
- `git merge-tree` 로 시험 합치기를 해 보니 **충돌 0건**입니다(지시문을 빼고 아이콘 커밋 `8a3f38ee` 기준으로 시험, 지시문은 새 파일이라 충돌할 곳이 없음).
- 두 쪽이 함께 고친 파일은 3개뿐이고 자동으로 합쳐집니다: `design/prototype/index.html`, `frontend/public/v2/app.css`, `frontend/public/v2/app.js`. 다만 `/v2` 두 파일은 시안에서 만들어지는 파일이라, 합친 뒤 `python3 scripts/sync_v2.py` 로 다시 만드는 것이 안전합니다.

## 2. 이번 묶음에 들어 있는 것

### 2-1. 앱 아이콘 교체 (파일 38개)

`python3 design/brand/make-icons.py` 한 번으로 원본 `design/brand/icon-1024.png` 에서 아래 파일을 모두 다시 뽑습니다. 파일 이름·크기·투명 여부는 예전 그대로라 코드에서 주소를 바꿀 필요는 없습니다.

| 자리 | 파일 |
|---|---|
| 웹·설치 앱 | `frontend/public/` 의 `apple-touch-icon.png`, `android-chrome-192x192.png`, `android-chrome-512x512.png`, `mstile-150x150.png`, `icons/icon-96·192·512.png`, `icons/icon-maskable-192·512.png`, `toss-logo.png` |
| Expo 앱 | `mobile/assets/` 의 `icon.png`, `adaptive-icon.png`, `android-icon-foreground.png`, `splash-icon.png` |
| iOS | `ios/WeWantPeace/Resources/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png` |
| 안드로이드 TWA(옛 방식) | `android-twa-legacy/app/src/main/res/` 의 `mipmap-*/ic_launcher.png`, `mipmap-*/ic_maskable.png`, `drawable-*/splash.png` (각 5가지) |
| 스토어 | `docs/store-assets/2026-12/` 의 `play-icon-512.png`, `appstore-icon-1024.png`, `feature-graphic-1024x500.png`(플레이 대표 그림) |
| 원본 보관 | `design/brand/` 같은 이름 파일들, 시안 `design/brand/proposal-1217/` |

**바꾸지 않은 것**(작은 자리는 선 마크가 더 잘 읽혀서): 브라우저 탭 아이콘 `favicon.ico`·`favicon-16/32`, Expo `favicon.png`, 단색 아이콘(`icon-monochrome-512.png`, `android-icon-monochrome.png`), 알림 아이콘·배지(`ic_notification_icon.png` 포함), 메일 로고, 링크 공유 그림 `og-image*`.

동그라미·둥근 네모·물방울 모양으로 잘라 봐도 지구와 명판이 잘리지 않는 것을 확인했습니다(안드로이드 마스커블 80% 안전 구역, 적응형 108칸 중 72칸).

### 2-2. 시안·`/v2` 기기 목업의 앱 아이콘

홈 5단계(PC 바탕화면·휴대폰 잠금화면)와 위젯 창(`#widgets`)의 PC 알림·PC 독·휴대폰 잠금화면 알림·아이폰 홈 화면 아이콘이 새 아이콘으로 바뀌었습니다. 192px 그림을 CSS 변수 `--appico` 에 넣었습니다. 안드로이드 테마 아이콘(바탕화면 색으로 물드는 단색), 위젯 머리 글자 옆, PC 메뉴 막대는 실제 기기에서도 단색이라 선 마크 그대로입니다.

### 2-3. 개편 전후 영상 (서비스 코드와 무관)

- `design/video/redesign-before-after.mp4`: 1920×1080, 30fps, 52초, 음악만(효과음 없음), 약 −15 LUFS. 표지 그림 `design/video/poster.jpg`.
- 음악은 브라우저에서 직접 합성한 것이라 외부 음원이 없습니다. 화면은 모두 실제 사이트 녹화입니다.
- 만든 파일은 `design/video/src/`, 설명은 `design/video/README.md`.

## 3. 할 일 순서

1. **새 브랜치에서 합치기**
   ```bash
   git fetch origin main claude/redesign-v2
   git switch -c claude/design-1217-icon origin/main
   git merge --no-ff origin/claude/redesign-v2 -m "디자인 추가분: 새 앱 아이콘·기기 목업 아이콘·개편 영상"
   python3 scripts/sync_v2.py          # /v2 파일을 합친 시안에서 다시 만들기
   git status                          # sync 뒤 바뀐 것이 있으면 같이 커밋
   ```
2. **아이콘 캐시 번호 올리기.** 그림 이름이 같아서, 번호를 안 올리면 브라우저·휴대폰이 옛 아이콘을 계속 보여 줄 수 있습니다.
   - `frontend/app/layout.tsx`: `apple-touch-icon.png?v=6`, `mstile-150x150.png?v=6` 을 `?v=7` 로. (탭 아이콘 `favicon*` 과 `og-image.png` 는 그림이 그대로라 `?v=6` 유지)
   - `frontend/public/manifest.json`: `icons` 의 `src` 5곳(`/icons/icon-192.png`, `icon-512`, `icon-maskable-192`, `icon-maskable-512`, `icon-monochrome-512`)과 `shortcuts` 아이콘 3곳 끝에 `?v=7` 를 붙이기. 설치된 안드로이드 앱이 아이콘을 새로 받아 갑니다.
   - `frontend/public/firebase-messaging-sw.js` 의 알림 `icon: "/icons/icon-192.png"` 는 바꾸지 않아도 됩니다(알림 큰 그림이 새 아이콘으로 나갈 뿐).
3. **검사**
   - `cd frontend && npx tsc --noEmit` 오류 0, `npm run build` 성공.
   - `node design/prototype/check/run.js design1217` 로 12가지 화면 크기 × 모든 화면 문제 0건.
   - 로컬 `npm run start` 로 `/`, `/v2` 홈 5단계(기기 목업), `/v2#widgets` 를 휴대폰·PC 크기에서 열어 새 아이콘 확인.
4. **초안 PR → 신혁님 확인 → main 에 합치기(운영 배포)** [확인]
   - 보고에 넣을 것: 바뀐 파일 수, DB·결제·서버 변경 없음, 되돌리는 방법(합친 커밋 하나를 `git revert -m 1 <합친 커밋>`).
5. **앱 다시 빌드** [확인]
   - Expo/EAS: 아이콘·적응형 아이콘·시작 화면이 바뀌었으니 새 빌드가 필요합니다(`mobile/app.json` 이 이미 이 파일들을 가리킴). 버전 올리기(지금 `version` 3.1.0, 안드로이드 `versionCode` 17).
   - iOS: 저장소의 `Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png` 가 이미 바뀌어 있습니다. 빌드하는 쪽 Xcode 프로젝트가 이 에셋을 쓰는지 확인.
   - 안드로이드 TWA 를 아직 쓰면 TWA 도 새로 빌드.
6. **신혁님이 직접 하실 것** (프로젝트 세션은 안내만)
   - Play Console: 앱 아이콘 `docs/store-assets/2026-12/play-icon-512.png`, 대표 그림 `feature-graphic-1024x500.png` 교체.
   - App Store Connect: 아이콘은 새 빌드에 들어감(`appstore-icon-1024.png` 는 확인용).
   - 토스 콘솔: 앱 아이콘을 `frontend/public/toss-logo.png` 로 교체.
   - 개편 영상(선택): 플레이 홍보 영상 칸은 유튜브 주소만 받으므로, 쓰시려면 유튜브에 올린 뒤 주소를 넣기.
7. **배포 뒤 확인**
   - `railway logs -s frontend` 오류 없음.
   - 아이폰 홈 화면에 이미 추가한 바로가기는 iOS 가 아이콘을 바꾸지 않습니다. 지우고 다시 추가해야 새 아이콘이 보이는 것이 정상입니다. 안드로이드 설치 앱은 크롬이 며칠 안에 바꿉니다.

## 4. 참고

- GitHub 에 아직 열려 있는 PR(#17, #18, #23, #30, #32, #36, #38, #39, #40, #44, #46, #48)은 #35 커밋 설명에 "열린 PR 32개 전부" 합쳤다고 되어 있습니다. 정말 다 들어갔는지 확인한 뒤 닫을지 신혁님께 표로 확인받아 주세요.
- 이번 PR 이 main 에 들어가면 디자인 세션에 알려 주세요. 디자인 세션이 main 을 `claude/redesign-v2` 에 받아서, 앞으로는 운영 시안(10개 언어 반영본)을 기준으로 이어서 고칩니다.
- 자세한 기록: 아이콘 `design/brand/README.md`("앱 아이콘 교체 (2026-12-17)"), 스토어 그림 `docs/store-assets/2026-12/README.md`, 영상 `design/video/README.md`. 앞 지시문은 `docs/handoff-golive-1216.md`.
