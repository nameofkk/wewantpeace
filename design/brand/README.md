# 브랜드 이미지 (#104 초안 → #163 적용, 2026-12-16)

2026-12-16 신혁님 지시("브라우저 아이콘, og 이미지, 앱스토어 로고 등 노출되는 것들 다 변경")에 따라 이 폴더의 그림을 실제로 쓰는 자리(웹·앱·스토어)에 모두 넣었습니다. 이 폴더는 원본 보관용입니다.

## 로고 두 가지

- **앱 아이콘**: 3D 캐빈 창문(팔각 창 아래로 지구가 떠오르는 모습). `icon-1024.png` 가 원본입니다.
- **줄 마크**: 시안 상단 바의 로고와 같은 모양(팔각 창, 떠오르는 지구 가장자리, 오른쪽 위 작은 불빛)을 선으로 그린 것. 16·32px 탭 아이콘, 알림 아이콘, 메일·토스 로고처럼 작은 자리에 씁니다.
- 옛 초록 눈 로고는 더 이상 쓰지 않습니다. 옛 파일 이름(`logo-eye.png`, `logo.png`)은 메일·옛 화면이 주소로 부르고 있어서 이름은 그대로 두고 그림만 새 마크로 바꿨습니다.

## 이 폴더의 파일

| 파일 | 크기 | 쓰는 곳 |
|---|---|---|
| `icon-1024.png` | 1024×1024 | 앱 스토어 원본 아이콘 |
| `android-chrome-512x512.png`, `android-chrome-192x192.png` | 512, 192 | 웹 앱 설치 아이콘 |
| `icon-maskable-512.png` | 512 | 안드로이드가 동그라미·둥근 네모로 자르는 아이콘 (창을 안전 구역 80% 안으로) |
| `apple-touch-icon.png` | 180 | 아이폰 홈 화면 |
| `mstile-150x150.png` | 150 | 윈도우 시작 화면 타일 |
| `favicon.ico`, `favicon-32x32.png`, `favicon-16x16.png` | 48·32·16 | 브라우저 탭 (줄 마크) |
| `og-image.png` | 1200×630 | 링크 공유 미리보기. 2026-12-16 에 지금 시안의 캐빈 창문으로 다시 찍었습니다 |
| `og-image-alt.png` | 1200×630 | 예전 다른 안 (보관) |
| `store/1.png` ~ `store/6.png` | 1080×1920 | 구글 플레이 휴대폰 스크린샷 (`docs/store-assets/2026-12/play-phone-*.png` 와 같은 파일) |

## 실제로 넣은 자리 (2026-12-16)

| 자리 | 파일 |
|---|---|
| 웹 탭 아이콘·설치 아이콘 | `frontend/public/favicon.ico`, `favicon-16x16.png`, `favicon-32x32.png`, `apple-touch-icon.png`, `android-chrome-192x192.png`, `android-chrome-512x512.png`, `mstile-150x150.png` |
| 웹 앱(PWA) 아이콘 | `frontend/public/icons/icon-96/192/512.png`, `icon-maskable-192/512.png`, `icon-monochrome-512.png`, 알림 배지 `badge-96.png`. `manifest.json` 에 any·maskable·monochrome 으로 나눠 적음 |
| 링크 공유 미리보기 | `frontend/public/og-image.png`, `og-image-twitter.png`, `icons/og-image.png` (주소 뒤 `?v=6` 으로 캐시 새로 고침) |
| 이슈·나라 공유 그림 | `lib/server/og-card.tsx` 가 이미 줄 마크를 그림 (바꿀 것 없음) |
| 메일·옛 화면 로고 | `frontend/public/logo-eye.png/.webp`, `logo.png/.webp` (이름 그대로, 그림만 새 마크). 옛 화면 머리줄 `LogoIcon` 은 정사각 `logo-mark.png`(510×510, logo-eye 에서 마크만 잘라 냄)를 씀 |
| 토스 | `frontend/public/toss-logo.png` (600×600). 토스 콘솔의 앱 아이콘은 신혁님이 직접 올려야 함 |
| Expo 앱 | `mobile/assets/icon.png`, `adaptive-icon.png`, `android-icon-foreground/background/monochrome.png`, `notification-icon.png`, `splash-icon.png`, `favicon.png`. `mobile/app.json` 시작 화면 배경 #04070C |
| iOS | `ios/WeWantPeace/Resources/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png` (저장소에 Xcode 프로젝트가 없어서 프로젝트에 추가하는 일이 남음) |
| 안드로이드 TWA (옛 방식) | `android-twa-legacy/app/src/main/res/` 런처·마스커블·알림·시작 화면 5가지 해상도, `twa-manifest.json`·`bubblewrap-config.json` 색 #04070C |
| 스토어 | `docs/store-assets/2026-12/` (설명은 그 폴더 README) |
| 저장소 첫 화면 | `README.md` 위 로고 → `docs/images/logo-mark.png` |

## 만든 방법

- 앱 아이콘: 시안(`design/prototype/index.html`)의 3D 창문을 정사각형으로 찍었습니다. 빛은 시안과 같이 왼쪽 위입니다.
- 줄 마크: 32칸 격자 위에 팔각형·지구 타원·불빛 점을 벡터로 그려 크기마다 따로 뽑았습니다. 어두운 판 위 버전과 흰 실루엣(안드로이드 알림·모노크롬) 버전이 있습니다.
- 공유 이미지와 스토어 화면: 지금 시안을 1200×630, 휴대폰(390×694 ×2.2), 아이폰(430×820 ×2.8)으로 찍어 합성했습니다. 문구는 비유·구호 없이 사실 문장만 썼습니다.

## 출처

- 지구 사진: NASA Blue Marble (퍼블릭 도메인)
- 야간 조명 층: NASA GIBS / NASA Black Marble (VIIRS, NOAA-21)
