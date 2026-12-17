# 위젯·다이내믹 아일랜드 설명서 (2026-12-13)

휴대폰 위젯, PC 바탕화면 지구본, iPhone 다이내믹 아일랜드를 처음 보는 사람도 따라올 수 있게 정리했다.
기능은 전부 들어가 있고, 모양(디자인)은 일부러 최소로 두었다. 디자인 세션이 시안을 만들면 아래 "디자인을 얹는 자리"의 파일만 바꾸면 된다.

## 0. 한눈에 보기

| 어디에 | 무엇 | 코드 위치 | 클라우드에서 확인한 것 |
|---|---|---|---|
| 안드로이드 홈 화면 | 지구본 위젯(기본 2×2 칸), 소식 위젯(기본 4×2 칸, 줄이면 한 건만) | `mobile/modules/wwp-widgets/android/` | 지구본 그림 테스트 통과, 앱 전체 빌드 성공 |
| iPhone 홈 화면 | 지구본 위젯·소식 위젯 (작게·중간·크게) | `mobile/targets/widget/` | Swift 문법 전체 통과, 데이터 읽기·지구본 계산 실제 실행, Xcode 프로젝트 생성 |
| iPhone 잠금 화면 | 소식 위젯 3종 (네모·동그라미·한 줄) | 같은 곳 `BriefWidget.swift` | 위와 같음 |
| iPhone 다이내믹 아일랜드 | 지구 어딘가에 확인된 새 변화가 생기면 알림 | `mobile/targets/widget/IssueLiveActivity.swift`, 서버 `worker/push/live_activity.py` | 서버 테스트 통과, 앱 코드 문법 통과 |
| Windows·Mac 바탕화면 | 천천히 도는 지구본에 소식 핀, 새 소식이 오면 그 나라로 돌아가 보여 줌 | `desktop-widget/` | 실제 앱 실행, 테스트 8개 통과, Windows 압축 파일 빌드 |
| Mac 알림 센터·바탕화면 (macOS 기본 위젯) | iPhone 위젯과 같은 코드 | `desktop-mac/` | Swift 문법 통과 (빌드는 Mac 필요) |

공통 규칙
- 0~100 점수는 어디에도 없다. 심각도는 4단계만 쓴다: 관심·주의·경계·심각 (Watch·Serious·Severe·Critical).
- 빨강은 "나빠짐", 초록은 "누그러짐"에만 쓴다. 심각도 단계는 색이 아니라 글자 테두리로 보인다.
- 핀은 나라 단위 위치(나라 중심점)에만 꽂는다. 실제 사건 좌표는 서버가 내보내지 않는다.
- 확인 전(독립 매체 3곳 미만) 소식은 점선 고리, 확인된 소식은 막대 핀. 핀 높이는 보도한 매체 수에 따라 달라진다.
- 글자는 한국어·영어 두 가지. 기기 언어를 따르고, 앱에서 바꾼 언어가 있으면 그걸 따른다.

## 1. 어떻게 움직이나

```
서버 (/widget/globe, /widget/snapshot)
   │  30분마다(휴대폰), 5분마다(PC)
   ▼
위젯 ──누르면──▶ wewantpeace://open?path=/issues/<id> ──▶ 앱이 그 기사 화면을 연다
   ▲
   │  관심 국가·언어
앱(웹 화면) ── WIDGET_SYNC ──▶ 앱 껍데기 ──▶ 위젯 저장소
```

1. 앱 안의 웹 화면이 관심 국가(최대 5곳)와 언어를 앱 껍데기에 알려 준다 (`frontend/components/NativeWidgetSync.tsx`).
   웹 브라우저에서 열면 아무 일도 하지 않는다.
2. 앱 껍데기가 그 값을 위젯 저장소에 넣는다. 안드로이드는 SharedPreferences, iPhone은 App Group(`group.com.wewantpeace.app`).
3. 위젯은 스스로 서버에서 새 정보를 받는다. 휴대폰은 운영체제가 정한 간격(약 30분), PC 지구본은 5분마다.
   인터넷이 끊기면 마지막으로 받은 내용을 그대로 보여 준다. PC 지구본은 아래에 "오프라인"이라고 표시한다.
4. 서버 주소
   - `GET /widget/globe?countries=UA,IR&lang=ko`: 지구본 핀 목록(최대 60개 나라)과 맨 위에 보여 줄 소식 한 건.
     핀마다 심각도 단계(level 1~4), 변화 방향(dir: worse·ease·flat), 확인 여부, 매체 수, 최신 소식이 들어 있다.
   - `GET /widget/snapshot`, `GET /widget/me`: 소식 위젯용 (PR #25에서 추가, `docs/widget-and-share-card.md` 1장).

### 다이내믹 아일랜드는 이렇게 뜬다
1. iPhone 앱이 "이 기기에 알림을 띄워도 된다"는 토큰을 받아 서버에 맡긴다 (`POST /widget/live-activity/token`).
   로그인한 사용자만 맡길 수 있다. 토큰은 앱이 받는 즉시 저장해 두었다가 웹 화면이 로그인 토큰을 넘겨줄 때 보낸다.
2. 서버(worker)가 5분마다 최근 20분 안에 새 보도가 붙은 확인된 변화를 찾는다.
3. 보낼 대상
   - 팔로우한 나라의 확인된 변화만 (화면 약속 "When a country you follow changes", 12/13)
   - 한 사람에게 하루 8건까지, 같은 소식은 한 번만
   - 같은 소식을 푸시로 이미 받았으면 띄우지 않고, 아일랜드로 띄운 소식은 푸시에서 뺀다 (Apple 지침)
   - 떠 있는 아일랜드를 바꿀 때 펼쳐서 알리는 것은 경계·심각 단계만 (Apple 지침: 꼭 필요한 소식만 알릴 것)
4. 이미 떠 있는 알림이 있으면 내용을 새 소식으로 바꾸고, 없으면 새로 띄운다(iOS 17.2 이상).
5. 사용자가 끄고 싶으면 iPhone 설정 > WeWantPeace > 실시간 현황(Live Activities)을 끄면 된다.
   앱 안 설정 화면에 켜고 끄는 스위치는 아직 없다 (웹 화면에서 `liveActivity: false`를 보내면 꺼지도록 앱 쪽은 준비해 둠).

## 2. 디자인을 얹는 자리 (디자인 세션용)

지금 모양은 `docs/DESIGN_GUIDE.md`의 색 이름만 맞춘 최소 배치다. 바꿀 때 아래 파일만 건드리면 된다.

### 안드로이드
- 색·여백·글자 크기: `mobile/modules/wwp-widgets/android/src/main/res/values/wwp_widget_theme.xml`
- 지구본 그림 값(핀 크기, 점선 모양, 기울기, 빛 번짐): `.../widget/WidgetTheme.kt`
- 배치: `res/layout/wwp_widget_*.xml` (지구본, 소식 목록, 소식 한 건, 오류 화면)
- 위젯 고를 때 보이는 미리보기 그림: `res/drawable-nodpi/wwp_widget_preview_globe.png`, `wwp_widget_preview_brief.png` (지금은 임시 그림)
- 글자: `res/values/wwp_widget_strings.xml`(영어), `res/values-ko/wwp_widget_strings.xml`(한국어)

### iPhone·Mac 기본 위젯·다이내믹 아일랜드
- 색·글꼴·핀 값·글자(한국어·영어): `mobile/targets/widget/WwpTheme.swift`
- 배경색·강조색: `mobile/targets/widget/expo-target.config.js`의 `$widgetBackground`, `$accent`
- 화면 배치
  - 지구본 위젯: `GlobeWidget.swift`
  - 소식 위젯·잠금 화면: `BriefWidget.swift`
  - 다이내믹 아일랜드·잠금 화면 알림: `IssueLiveActivity.swift` (작게 접힌 모양, 펼친 모양, 가장 작은 모양, 잠금 화면)
- 지구 사진: `mobile/targets/widget/assets/wwp_globe_day_1k.jpg`, `wwp_globe_night_1k.jpg`

### PC 바탕화면 지구본
- 색·글꼴·카드 크기 같은 디자인 값: `desktop-widget/renderer/theme.css`
- 지구본 움직임 값(도는 속도, 기울기, 핀 모양, 새 소식 물결, 몇 초마다 다음 나라로 넘어갈지): `desktop-widget/renderer/theme.js`
- 배치: `desktop-widget/renderer/app.css`
- 앱 아이콘·트레이(작업 표시줄) 아이콘: `desktop-widget/assets/` (지금은 임시 그림. 아이콘은 옛 눈 로고 복사본)
- 지구 사진·구름: `desktop-widget/renderer/tex/` (/v2 화면과 같은 사진)

## 3. 디자인 세션에 필요한 시안 목록

1. 안드로이드 지구본 위젯: 2×2, 4×2, 4×4 칸
2. 안드로이드 소식 위젯: 2×2(한 건), 4×2(목록), 4×4(목록)
3. iPhone 지구본 위젯: 작게·중간·크게
4. iPhone 소식 위젯: 작게·중간·크게
5. iPhone 잠금 화면 위젯: 네모(소식 한 건), 동그라미(나라 코드와 단계), 한 줄
6. 다이내믹 아일랜드: 접힌 모양(왼쪽·오른쪽), 펼친 모양, 가장 작은 모양, 잠금 화면 알림
7. PC 지구본: 기본(세로), 넓은 창(카드가 오른쪽), 작은 창, 설정 화면, 오프라인 표시, "새 소식" 표시
8. 아이콘: PC 앱 아이콘, 트레이 아이콘(Windows 32px, Mac 메뉴 막대용 흑백 16px·32px), 위젯 고르기 미리보기 그림 2장
9. 글꼴: Inter·Newsreader는 위젯에 아직 넣지 않았다(기기 기본 글꼴 사용). 넣을지 정해야 한다.
10. 빈 상태·오류 상태: 관심 국가가 없을 때, 서버에 닿지 않을 때

## 4. Mac에서 해야 하는 일 (iPhone 위젯, 다이내믹 아일랜드, Mac 위젯)

iPhone 앱과 위젯은 Apple 규칙상 Mac의 Xcode로만 빌드할 수 있다. 순서대로 하면 된다.

1. 준비물 설치
   - App Store에서 Xcode 16 이상 설치
   - 터미널에서 `sudo gem install cocoapods` (또는 `brew install cocoapods`)
2. Apple 개발자 사이트(developer.apple.com > Certificates, Identifiers & Profiles)에서
   - App ID 두 개 확인·생성: `com.wewantpeace.app`(앱), `com.wewantpeace.app.widget`(위젯)
   - 두 App ID 모두 App Groups 켜고 `group.com.wewantpeace.app` 선택
   - 앱 App ID에 Push Notifications 켜기
3. 다이내믹 아일랜드용 푸시 키 만들기
   - 같은 사이트 > Keys > 새 키 > "Apple Push Notifications service (APNs)" 체크 > .p8 파일 다운로드 (한 번만 받을 수 있으니 안전한 곳에 보관)
   - 서버(Railway의 worker 서비스)에 환경 변수 4개를 넣는다. 배포할 때 한꺼번에 넣으면 된다.
     - `LIVE_ACTIVITY_ENABLED=true`
     - `APNS_TEAM_ID=` 팀 ID 10자리 (개발자 사이트 오른쪽 위 Membership에 있음)
     - `APNS_KEY_ID=` 방금 만든 키의 ID 10자리
     - `APNS_KEY_P8=` .p8 파일 내용 전체
   - 하나라도 비어 있으면 서버는 아무것도 보내지 않는다. 그래서 먼저 배포해도 안전하다.
4. iOS용 Firebase 설정 파일 넣기 (원래 빠져 있던 것)
   - 지금 앱 설정(`mobile/app.json`)에 iOS용 Firebase 파일이 없어서, 위젯과 상관없이 iOS 빌드 준비 단계가 실패한다.
   - Firebase 콘솔 > 프로젝트 설정 > iOS 앱 추가(번들 ID `com.wewantpeace.app`) > `GoogleService-Info.plist` 다운로드
   - `mobile/GoogleService-Info.plist`에 두고 `app.json`의 `ios`에 `"googleServicesFile": "./GoogleService-Info.plist"` 추가
   - `app.json`의 `ios`에 `"appleTeamId": "팀 ID"`도 넣는다
5. iPhone 앱 빌드
   ```
   cd mobile
   npm install
   npx expo prebuild -p ios --clean
   open ios/*.xcworkspace
   ```
   Xcode에서 앱과 WwpWidgetExtension 둘 다 Signing & Capabilities의 Team을 고르고, 실제 iPhone을 연결해 실행한다.
   다이내믹 아일랜드는 그 기능이 있는 iPhone에서만 보인다. 없는 기종은 같은 소식이 잠금 화면에만 뜬다.
6. Mac 기본 위젯(선택)
   ```
   brew install xcodegen
   cd desktop-mac
   xcodegen
   open WWPGlobeMac.xcodeproj
   ```
7. Mac용 PC 지구본(Electron)
   ```
   cd desktop-widget
   npm install
   npm run dist:mac
   ```
   `desktop-widget/release/`에 .dmg가 생긴다. Apple 서명·공증을 안 하면 처음 열 때 "확인되지 않은 개발자" 경고가 뜬다(오른쪽 클릭 > 열기로 열 수 있음).

## 5. Windows에서 PC 지구본 쓰기

- 클라우드에서 만든 미리보기 압축 파일: 프로젝트 파일 `widgets/WeWantPeace-Globe-Windows-미리보기.zip`
  1. 압축을 풀고 `WeWantPeace Globe.exe`를 더블클릭
  2. "Windows의 PC 보호" 파란 창이 뜨면 "추가 정보" > "실행". 코드 서명(유료 인증서)을 안 해서 뜨는 경고다.
  3. 화면 오른쪽 아래에 지구본이 뜬다. 위쪽에 마우스를 올리면 끌어서 옮길 수 있는 막대와 설정 버튼이 나온다.
  4. 작업 표시줄 오른쪽 트레이 아이콘을 오른쪽 클릭하면 항상 위에 두기, 컴퓨터 켤 때 자동 실행, 언어, 종료 메뉴가 있다.
- 서버에 `/widget/globe`가 아직 배포되지 않았으므로 지금은 오른쪽 위에 "예시 데이터"라고 표시하고 저장해 둔 실제 공개 데이터(60개 나라)를 보여 준다. 배포 후에는 자동으로 실시간 데이터로 바뀐다.
- 직접 다시 만들 때: `cd desktop-widget && npm install && npm run dist:win`

## 6. 안드로이드

- 따로 할 설정은 없다. 앱을 새로 빌드하면 위젯이 함께 들어간다 (`npx expo prebuild -p android` 후 기존 방식대로 빌드).
- 실제 기기에서 홈 화면 길게 누르기 > 위젯 > WeWantPeace에서 두 위젯을 고를 수 있다.
- 클라우드에는 안드로이드 에뮬레이터가 없어서 실제 화면 위 모양은 기기에서 처음 확인하게 된다.

## 7. 합치는 순서와 배포

1. PR #25(위젯 데이터 API, 친구 추천 보상)를 먼저 합친다. 이 PR은 그 위에 쌓았다.
2. DB 변경 0074(`live_activity_tokens` 표)는 0073 다음 순서다.
3. 배포는 디자인 작업이 끝난 뒤 한 번에 (프로젝트 원칙). 서버를 배포해야 위젯이 실제 데이터를 받는다.
4. 앱은 새로 빌드해서 스토어 심사를 다시 받아야 한다 (iPhone은 위젯·라이브 액티비티 추가, 안드로이드는 위젯 추가).

## 8. 알아 둘 점

- 저장소에 옛 iPhone 앱 껍데기 `ios/WeWantPeace`(Swift)가 따로 있다. 이번 위젯은 Expo 앱(`mobile/`)에 붙였다.
  만약 스토어에 올리는 iPhone 앱이 옛 껍데기 쪽이라면, Xcode에서 Widget Extension 대상을 새로 만들고 `mobile/targets/widget`의 파일을 그대로 넣으면 된다.
- iPhone 앱 설정에 `aps-environment: development`를 넣었다. 스토어용으로 내보낼 때 Xcode가 자동으로 production으로 바꾼다.
- 다이내믹 아일랜드 화면 구조(`IssueAlertAttributes.swift`)는 두 곳(`mobile/targets/widget`, `mobile/modules/wwp-widgets/ios`)에 똑같이 있고, 서버 `worker/push/live_activity.py`의 필드 이름과 같아야 한다. 하나를 바꾸면 셋 다 바꾼다.
- PC 지구본은 지구본을 그릴 수 없는 오래된 컴퓨터에서는 지구본 없이 소식 카드만 보여 준다.
- 위젯 글자는 지금 한국어·영어 두 가지다. 다른 언어 기기에서는 영어로 보인다(프로젝트 원칙 "없으면 영어"와 같음).
  10개 언어 작업이 끝나면 늘릴 곳: 안드로이드 `res/values-xx/wwp_widget_strings.xml`, iPhone·Mac `WwpTheme.swift`의 `WText`,
  PC `desktop-widget/renderer/i18n.js`와 트레이 메뉴(`src/main.js`), 웹이 넘기는 언어(`frontend/components/NativeWidgetSync.tsx`).
