# 스토어 등록 그림 (2026-12-16, #163)

지금 디자인(캐빈·지구·신문)으로 다시 만든 스토어용 그림입니다. 2026-12-17 에 앱 아이콘(`play-icon-512.png`, `appstore-icon-1024.png`)과 대표 그림(`feature-graphic-1024x500.png`)을 창 안에 지구가 온전히 담긴 새 그림으로 바꿨습니다 (`design/brand/README.md` 의 "앱 아이콘 교체"). 스토어 콘솔에 올리는 일은 신혁님이 직접 하셔야 합니다(콘솔 로그인이 필요해서 제가 할 수 없습니다).

스토어 설명 글(앱 이름·간단한 설명·자세한 설명·출시 노트, 한국어·영어)은 `docs/store-listing.md` 에 있습니다.

이 폴더 밖의 옛 파일(`docs/store-assets/*.html`, `screenshot-*.png`)은 옛 디자인이라 더 이상 쓰지 않습니다.

## 구글 플레이 (Play Console → 스토어 등록정보 → 기본 스토어 등록정보)

| 칸 | 파일 | 규격 |
|---|---|---|
| 앱 아이콘 | `play-icon-512.png` | 512×512 PNG |
| 그래픽 이미지(대표 그림) | `feature-graphic-1024x500.png` | 1024×500 |
| 휴대전화 스크린샷 | `play-phone-1.png` ~ `play-phone-6.png` (이 순서대로) | 1080×1920 |

## 애플 앱 스토어 (App Store Connect → 앱 → iOS 앱 → 버전 → 미리보기 및 스크린샷)

| 칸 | 파일 | 규격 |
|---|---|---|
| 앱 아이콘 | `appstore-icon-1024.png` (빌드 안 `AppIcon` 과 같은 그림) | 1024×1024, 투명 없음 |
| iPhone 6.9형 디스플레이 | `appstore-6.9-1.png` ~ `appstore-6.9-6.png` | 1290×2796 |

애플은 6.9형을 올리면 작은 아이폰 크기에는 자동으로 줄여 씁니다.

## 스크린샷 문구 (영어, 사실만)

1. Today's verified changes, each with the outlets that reported it (이슈 상세: 25곳이 보도, 매체 등급)
2. Turn the globe to any place with a verified change (창문 지구본)
3. Filter today's changes by getting worse, easing or unconfirmed (보드)
4. Read the same brief as a newspaper, without the globe (리스트 신문)
5. Get alerts for the places you follow, up to 5 a day on Free (콘솔 알림, 무료 하루 5건)
6. Add map layers such as night lights, damage and airspace (지구본 레이어, 야간 조명 켬)

## 주의

- 화면 속 데이터는 시안 표본(2026-12-11 판)입니다. 운영에 올린 뒤 실제 데이터로 다시 찍으려면 `design/brand/README.md` 의 만든 방법대로 같은 크기로 찍으면 됩니다.
- 공유 미리보기(1200×630)는 `frontend/public/og-image.png` 에 들어 있습니다.
