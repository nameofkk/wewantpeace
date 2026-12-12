# 위젯 데이터 API와 공유 카드 점검 (2026-12-12)

## 1. 위젯 데이터 API (이번 PR에서 추가)

PRD "데스크톱 위젯·Dynamic Island: 팔로우한 나라 변화와 갱신 시각"용 서버 API.
앱 위젯(iOS WidgetKit, Android 홈 위젯, 데스크톱 위젯)이 이 주소 하나만 부르면 된다.

| 주소 | 로그인 | 쓰는 곳 |
|---|---|---|
| `GET /widget/snapshot?countries=UA,IR&lang=en` | 필요 없음 | 앱이 기억하는 팔로우 나라를 넘긴다. 최대 5개 |
| `GET /widget/me?lang=en` | 필요 (Bearer) | 로그인한 사용자의 팔로우 나라(user_areas)를 서버가 읽는다 |

응답 예시:

```json
{
  "generated_at": "2026-12-12T20:40:00Z",
  "updated_at": "2026-12-12T20:31:12Z",
  "next_refresh_sec": 900,
  "lang": "en",
  "countries": [
    {
      "code": "UA",
      "verified_24h": 2,
      "last_change_at": "2026-12-12T20:31:12Z",
      "latest": {
        "id": "…", "country_code": "UA",
        "title": "Car explosion in central Kyiv, deaths reported",
        "topic": "conflict", "sources": 17, "verified": true,
        "last_event_at": "2026-12-12T20:31:12Z",
        "url": "https://www.wewantpeace.live/issues/…"
      }
    }
  ],
  "top": []
}
```

규칙
- 지도와 같은 48시간 창, 숨김(flagged)·비활성 이슈 제외.
- `latest`는 확인된 것 > 자동 제목("Ukraine Conflict" 같은 세 단어 이하)이 아닌 것 > 최신 순으로 한 건.
- `verified_24h`: 최근 24시간 확인된 변화 수.
- 나라를 안 넘기거나 팔로우가 없으면 `top`에 전 세계 확인된 변화 3건(나라당 1건).
- 0~100 점수(kscore·severity)와 좌표(lat·lon)는 내보내지 않는다.
- 서버 캐시는 없다. main.py 미들웨어가 모든 응답에 `Cache-Control: private, no-store`를 붙인다.
  앱이 `next_refresh_sec`(15분) 동안 마지막 응답을 들고 있다가 다시 부르면 된다.

## 2. 위젯 앱 자체 (아직 없음)

- 저장소에 위젯 코드는 없다. `mobile/`은 Expo + WebView 껍데기, `ios/WeWantPeace`는 Swift WebView 껍데기.
- 필요한 작업: iOS는 WidgetKit 확장(Swift, Xcode에서 빌드), Dynamic Island는 ActivityKit(라이브 액티비티),
  Android는 AppWidget(Kotlin 또는 Glance). 둘 다 스토어 심사를 다시 받아야 한다.
- 이 작업은 Mac과 Xcode, 실제 기기 빌드가 필요해서 클라우드 세션에서는 만들고 확인할 수 없다.
- 로그인 토큰을 위젯과 나누려면 iOS는 App Group, Android는 SharedPreferences가 필요하다.
  처음에는 로그인 없이 `/widget/snapshot`에 앱이 저장한 팔로우 나라를 넘기는 쪽이 단순하다.

## 3. 공유 카드 이미지: PRD와의 차이 (화면 쪽이라 고치지 않음, 원래 세션용)

이미 있는 것
- 이슈별 카드 `frontend/app/(main)/issues/[id]/og/route.tsx`, 나라별 카드 `frontend/app/(main)/issues/country/[code]/og/route.tsx`,
  공통 `frontend/lib/server/og-card.tsx`. 1200×630이라 X·Reddit·Telegram·WhatsApp 미리보기에 그대로 맞다.
- 0~100 점수는 이미 안 보인다(2026-09-30에 나라 카드의 점수·그래프를 뺐다). 고칠 것 없음.
- 기본 이미지 `frontend/public/og-image.png`도 점수·근거 없는 문구가 없다.

PRD와 다른 점
1. 디자인: 지금 카드는 예전 검정·노랑 스타일. 새 디자인(캐빈·신문)에 맞춰 다시 꾸밀 것(원래 세션 담당으로 정해짐).
2. 컴퓨터에서 공유: `components/issue/ShareButton.tsx`는 휴대폰 기본 공유 창과 링크 복사만 있다.
   PRD·시안은 컴퓨터에서 X, Reddit, Telegram, WhatsApp 글쓰기 주소를 여는 버튼까지 요구한다.
3. 카카오톡 전용 버튼은 붙이지 않기로 결정(휴대폰 기본 공유 창에 카카오톡이 이미 나온다).
4. `scripts/generate_og_image.py`는 오래된 스크립트로, 다시 돌리면 "195 Countries", "Spike Alert"가 들어간
   예전 이미지로 덮어쓴다. 돌리지 말 것(지우거나 새 디자인으로 바꾸는 것도 원래 세션 판단).
5. 추천 보상: 서버(`backend/app/routers/auth.py`)는 추천 1명마다 추천인에게 Pro 7일(최대 30일).
   PRD는 "3명 추천 시 Pro 1개월". 규칙을 바꿀지 따로 정해야 한다.
