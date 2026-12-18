# 스토어 등록정보 문구 (2026-12-16 새 디자인)

Play Console(스토어 등록정보)과 App Store Connect(앱 정보·버전)에 그대로 붙여 넣는 글입니다. 그림 파일은 `docs/store-assets/2026-12/README.md` 를 보세요.
사실만 적었습니다: 확인 기준(독립 매체 3곳), 수집 주기(`worker/celery_app.py`), 무료 한도(관심 장소 2곳 `backend/app/services/area_activation.py`, 알림 하루 5건 `worker/push/push_service.py`, 기록 7일 `backend/app/routers/trending.py`).
요금제는 12-16 신혁님 결정(새 요금제로 운영 변경)에 따라 Pro 한도를 적었습니다(서버 `backend/app/core/entitlements.py`, PR #46). 가격은 적지 않습니다: 스토어가 나라마다 자기 통화로 보여 주고, 여행 패스는 웹에서만 팔아서 앱 설명에 쓰면 애플 심사(3.1.1, 외부 결제 안내)에 걸릴 수 있습니다.

## 한국어

### 앱 이름 (30자 이내, 22자)
WeWantPeace - 세계 분쟁 뉴스

### 간단한 설명 (80자 이내, 54자)
오늘 세계에서 달라진 일과 보도한 매체. 서로 다른 매체 세 곳이 보도하면 확인됨으로 표시합니다.

### 자세한 설명 (4000자 이내, 940자)

오늘 세계에서 달라진 일과 그 일을 보도한 곳을 보여 줍니다.

◆ 확인 기준
• 서로 다른 매체 세 곳이 같은 일을 보도하면 '확인됨'으로 표시합니다.
• 여러 매체가 받아 쓴 통신사 기사는 한 곳으로 셉니다.
• 한두 곳만 보도한 일은 '미확인'으로, 지금까지 보도한 매체와 함께 보여 줍니다.

◆ 출처
• 이야기마다 보도한 매체, 보도 시각, 원문 링크를 적습니다.
• 기사 제목과 매체 이름, 링크만 보여 주고, 기사 본문은 해당 매체에서 읽습니다.

◆ 세 가지 화면
• 지구본: 확인된 변화가 있는 곳으로 돌려 봅니다.
• 상황판: 오늘의 변화를 나빠짐, 완화, 미확인으로 나눠 봅니다.
• 신문: 같은 내용을 신문 지면처럼 읽습니다.

◆ 나라별 순위
• 최근 7일 동안 확인된 보도 수로 순위를 매기고, 그 나라의 30일 범위와 비교한 선을 함께 보여 줍니다.
• 0~100 같은 점수는 쓰지 않습니다. 변화마다 무슨 일이 있었는지 글로 적습니다.

◆ 알림
• 내가 고른 곳에서 확인된 변화가 생기면 푸시 알림을 보냅니다.
• 같은 일로 두 번 보내지 않습니다.

◆ 수집
• 국제 뉴스 RSS와 텔레그램 채널을 10분마다, GDELT를 15분마다 읽습니다.
• ReliefWeb(유엔 OCHA)과 USGS 지진 정보(규모 5.0 이상)도 함께 읽습니다.
• 이야기와 나라별 순위는 15분마다 다시 계산합니다.

◆ 플랜
• 무료: 관심 장소 2곳, 알림 하루 5건, 최근 7일 기록
• Pro: 관심 장소 10곳, 알림 하루 50건(심각한 사건은 한도와 상관없이 바로), 최근 30일 기록, 여행 날짜와 공유 링크. 가격은 앱의 요금제 화면에 있습니다.

문의: hello@wewantpeace.live
개인정보처리방침: https://www.wewantpeace.live/privacy
이용약관: https://www.wewantpeace.live/terms

### 출시 노트

새 디자인
• 지구본, 상황판, 신문 세 가지 화면
• 서로 다른 매체 세 곳이 보도하면 확인됨으로 표시
• 이야기마다 보도한 매체와 시각, 원문 링크
• 확인된 변화만 알려 주는 알림
• 새 앱 아이콘

## English

### App name (30 max, 26)
WeWantPeace: Conflict News

### Short description (80 max, 76)
What changed in the world today, and who reported it. Verified at 3 outlets.

### Full description (4000 max, 1692)

See what changed in the world today, and who reported it.

◆ How a change is verified
• A change is marked verified when three independent outlets report the same event.
• Wire copy repeated by several outlets counts once.
• With one or two outlets, the change is shown as unconfirmed, with the outlets found so far.

◆ Sources
• Every story lists the outlets that reported it, with report times and links to the original articles.
• WeWantPeace shows headlines, outlet names and links only. You read the article on the outlet's site.

◆ Three views
• Globe: turn to any place with a verified change.
• Board: sort today's changes into getting worse, easing and unconfirmed.
• Newspaper: read the same brief as a newspaper page.

◆ Country ranking
• Places are ranked by verified reporting over the last 7 days, with a line comparing those 7 days to the country's own 30-day range.
• There is no 0-100 score. Each change is described in words.

◆ Alerts
• Get a push notification when a change is verified in a place you follow.
• The same event never sends two alerts.

◆ Collection
• News RSS feeds and Telegram channels every 10 minutes, GDELT every 15 minutes.
• ReliefWeb (UN OCHA) and USGS earthquake reports (M5.0 and above).
• Stories and the country ranking are recalculated every 15 minutes.

◆ Plans
• Free: 2 places, 5 alerts a day, the last 7 days of history.
• Pro: 10 places, up to 50 alerts a day (critical events arrive past the limit), the last 30 days of history, trip dates and share links. Prices are on the plans screen in the app.

Contact: hello@wewantpeace.live
Privacy policy: https://www.wewantpeace.live/privacy
Terms of service: https://www.wewantpeace.live/terms

### Release notes

New design
• Three views: globe, board and newspaper
• A change is marked verified when three independent outlets report it
• Every story lists its outlets, times and links
• Alerts only for verified changes
• New app icon

## App Store Connect

- 이름: 위 앱 이름
- 부제(30자 이내): `세 곳이 보도한 세계 뉴스` / `Verified by three outlets`
- 설명: 위 자세한 설명
- 키워드(100자 이내): `분쟁,전쟁,뉴스,국제,안보,지정학,알림,지구본,확인` / `conflict,war,news,world,security,verified,alerts,globe,geopolitics`
- 이번 버전의 새로운 기능: 위 출시 노트
