# 서비스 개편 전후 영상 (2026-12-17, 3차 편집)

- `redesign-before-after.mp4`: 1920×1080, 30fps, 69.4초, 소리 포함 (H.264 + AAC, 약 −16 LUFS)
- `poster.jpg`: 대표 이미지 (캐빈 창문으로 보이는 지구, 63초 부근)
- `src/`: 녹화·편집·소리 스크립트 (다시 만들 때)

## 구성 (69.4초)

| 시간 | 장면 | 내용 |
|---|---|---|
| 0.0–4.4 | 첫 문장 | 별 배경에 "Until December 2026, / WeWantPeace looked like this." 홈 인트로와 같은 글꼴(Newsreader)과 같은 글자 등장 방식 |
| 4.4–14.3 | 옛 모습 | 옛 사이트 실제 화면 5장을 화면 가득 1.9초씩: /home → /tension → /feed → /map → 첫 화면. 색을 조금 빼고 천천히 밀어 들어감. 마지막 첫 화면의 점 지도 속으로 밀려 들어가며 별이 됨 |
| 14.3–17.3 | 두 번째 문장 | "Now it opens like this." |
| 17.3–38.4 | 새 홈 | 새 홈 인트로를 손대지 않고 그대로: 가가린 인용 → 창문 너머 지구 → 홈 첫 화면 → Enter the cabin → 천천히 캐빈 안으로 |
| 38.4–59.9 | 캐빈 벽 4개 | 벽마다 같은 방식: 흐리고 어두운 화면 위에 한 줄 → 다 나온 뒤 1.1초 이상 멈춤 → 초점이 맞으며 글자가 사라짐 → 천천히 밀어 들어감 |
| | Window | "Each report, placed where it happened." 새 제보가 들어오는 순간 |
| | Board | "Estimated until three outlets agree." 세 곳이 확인하면 VERIFIED 도장이 찍힘 |
| | Console | "Unconfirmed alerts stay under a cover." 빨간 보호 덮개를 열고 빠른 알림 스위치를 켜면 주황 불이 들어옴 |
| | List | "Today's brief, printed as a newspaper." 오늘 신문이 펼쳐짐 |
| 59.9–63.6 | 맞대기 | 옛 2D 지도 1.45초 → 같은 세계를 캐빈 창문의 지구로 (같은 구도로 바꾸는 매치 컷) |
| 63.6–69.4 | 끝 | 로고 마크, WeWantPeace, "What changed in the world today, and who reported it", wewantpeace.live, "The redesigned screens are shown with sample data." |

## 1차 편집이 싸 보였던 이유와 바꾼 것

| 1차 | 문제 | 3차 |
|---|---|---|
| 기울어진 가짜 브라우저 창 안에 옛 화면 | 템플릿 사이트에서 흔히 보는 장치. 화면이 작아져 옛 모습이 잘 안 보임 | 옛 화면을 화면 가득, 꾸밈 없이 |
| "Before / After" 글자, 좌우로 쓸어 넘기는 비교선 | 광고 템플릿 느낌 | 글자 표시 없이 같은 구도 매치 컷 한 번 |
| 캐빈을 액자처럼 줄이고 아래 띠에 설명 | 발표 자료처럼 보임 | 화면 가득. 설명은 흐린 화면 위에만 나오고 초점이 맞기 전에 사라짐 (앱 글자와 안 겹침) |
| 자막이 다 나오기 전에 사라짐, 48px | 읽을 수 없음, 휴대폰에서 작음 | 다 나온 뒤 1.1초 이상 멈춤, 초당 17자 이하, 60px |
| 콘솔 장면에서 스위치를 누르면 "Pro 기능" 안내만 뜸 | 동작이 없고 유료 권유처럼 보임 | 무료 기능인 빨간 덮개 열기 + 스위치 켜기로 다시 녹화 |
| 벽 5개 (신문 + 주간 리포트 프린터) | 둘 다 "종이로 출력"이라 반복 | 신문만 남기고 4개 |
| 합성 효과음(띵 소리, 쿵 소리, 휙 소리) | 게임 같은 소리 | 사이트에 들어 있는 실제 물건 소리만 (버튼, 덮개, 종이, 유리). 옛 화면 넘김은 테이프 데크 버튼 소리, 매번 다른 녹음으로 조금씩 작게 |

## 리서치

### 실제 회사들의 개편 영상

| 회사 | 옛 모습을 어떻게 보여 줬나 | 출처 |
|---|---|---|
| Instagram 2016 (Buck 제작, 55초) | 옛 갈색 카메라 아이콘에서 시작해 디자인 과정을 거쳐 새 아이콘으로 변해 감. 실제 스케치와 작업 파일로 만듦 | https://vimeo.com/166304309 |
| Google 2015 로고 | 손이 옛 로고를 지우고 새 로고를 그림 | https://design.google/library/evolving-google-identity/ |
| Slack 2019 (Pentagram) | 옛 로고가 바뀌는 움직이는 그림. 옛 로고가 들쭉날쭉했던 것이 바꾼 이유라서 보여 줌 | https://slack.com/blog/news/say-hello-new-logo |
| Microsoft Teams 2023 | 옛것과 새것을 나란히 놓고 속도 비교 (2배 빠름 같은 숫자와 함께) | windowscentral.com 기사 |
| Linear 2024, Figma UI3 2024 | 영상 없이 전후 정지 화면만. 공개 발표는 실제 화면 시연 | https://linear.app/now/how-we-redesigned-the-linear-ui , https://www.figma.com/blog/behind-our-redesign-ui3/ |
| Apple iOS 7, Liquid Glass 2025 / Airbnb / Toss / Raycast | 옛 모습을 아예 안 보여 줌. 새 모습만 이야기처럼 | apple.com newsroom, toss.im/tossfeed 등 |

정리하면 옛 모습은 세 경우에 보여 줍니다: 옛것의 문제가 바꾼 이유일 때(Slack), 알아보게 하는 다리가 필요할 때(Instagram), 숫자로 비교할 수 있을 때(Teams). 우리 영상은 "얼마나 달라졌는지"가 목적이라 옛 모습을 보여 주되, 짧게(약 11초), 색을 조금 빼서 보여 주고 새 모습에 시간을 훨씬 많이(약 45초) 줬습니다. 숫자 비교는 근거 있는 숫자가 없어서 넣지 않았습니다.

### 싸 보이지 않게 하는 기준 (실제로 적용한 것)

- 움직임은 등속 금지, 들어올 때 감속. 기준값: Material 3, IBM Carbon 모션 가이드
- 중요한 순간에만 크게 움직이기 (Carbon "Reserve expressive motion for occasional, important moments"). 이 영상의 큰 움직임은 옛 점 지도 → 별, 옛 지도 → 지구 두 번뿐
- 장면 전환은 카메라 움직임 안에 숨기기 (Apple 키노트 영상 편집 방식, 9to5mac 2023). 벽 사이는 초점이 풀렸다 맞는 것으로, 첫 벽은 다음 벽으로 움직이기 시작하는 순간에 넘어감
- 글자는 한 서체, 한 크기 체계 (Linear, Instagram 사례). 홈과 같은 Newsreader 하나
- 자막 읽는 속도: 영어 초당 17~20자 (Netflix 자막 기준 참고). 휴대폰에서 읽히려면 1080 기준 56~60px 이상 (video-shotcraft Q11)
- 정보가 다 나온 뒤 최소 1초 멈춤, 처음 편집은 거의 항상 너무 빠름 (video-shotcraft R1, R3)
- 효과음은 실제 물건 소리, 게임 같은 합성음 금지, 휙 소리 대신 그 물건 소리 (video-shotcraft S1, S4, Sono Sanctus 인터뷰: "더하기보다 빼기")
- 끝 로고는 나타난 뒤 3초 이상 (여러 브랜드 가이드)
- 실제 화면을 쓰고 손으로 다시 그린 가짜 화면은 쓰지 않기 (video-shotcraft Q1)

### 깃허브 영상 스킬 조사

| 저장소 | 무엇인가 | 이번 작업에 |
|---|---|---|
| remotion-dev/skills | Remotion(React로 영상 만드는 도구)용 공식 에이전트 스킬 | 도구 사용법이라 "고급스럽게" 기준은 없음. 지금 방식(웹 페이지를 한 장씩 찍기)과 원리가 같아서 쓰지 않음 |
| Vincentwei1021/video-shotcraft (Apache-2.0) | 실제 스크린숏으로 제품 홍보 영상을 만드는 스킬. 숫자로 된 규칙 목록이 있음 | 가장 유용. 규칙(R1 멈춤, R3 느리게, Q1 실제 화면, Q11 글자 크기, S1·S4 소리)을 점검표로 씀 |
| Yassiinee/product-launch-motion-design-skill (MIT) | 화면을 코드로 새로 그려 출시 영상을 만드는 플러그인 | 실제 녹화 화면을 쓰지 않는 방식이라 맞지 않음 |
| wilwaldon/Claude-Code-Video-Toolkit | 다른 도구 링크 모음 | 규칙 없음 |
| memex-lab/product-launch-video | Remotion 출시 영상 작업 순서 | "AI 티 나는 것" 목록(보라색 그라데이션, 똑같은 박자, 이모지 등)만 참고 |

## 만든 방법 (초보자용 설명)

1. 새 사이트의 3D 지구는 클라우드 컴퓨터에서 그래픽 카드 없이 그려서 1초에 몇 장밖에 안 나옵니다. 그대로 화면 녹화를 하면 뚝뚝 끊깁니다.
2. 그래서 브라우저 안의 시계를 가짜로 바꿨습니다 (`src/vt-init.js`). 시계를 1/30초씩 직접 넘기고, 넘길 때마다 화면을 한 장씩 찍습니다. 아무리 느려도 결과는 매끄러운 30fps가 됩니다.
3. 천천히 밀어 들어가도 글자가 흐려지지 않게 캐빈과 옛 화면은 1.5배 해상도(2880×1620)로 찍었습니다.
4. 옛 사이트(www.wewantpeace.live)는 실제 운영 화면을 보기만 하며 녹화했습니다. 가입·양식 제출은 하지 않았고, 첫 방문 안내 창은 녹화용 브라우저에만 "본 적 있음" 표시를 넣어 건너뛰었습니다.
5. 새 사이트는 `design/prototype` 시안을 표본 데이터로 녹화했습니다. 영상 끝에 표본 데이터라고 적었습니다.
6. 편집은 1920×1080 웹 페이지(`src/edit.html`, `src/timeline.js`)에서 시간마다 장면을 그려 한 장씩 찍고, ffmpeg로 영상으로 묶었습니다.
7. 소리는 사이트의 소리 엔진(`frontend/public/v2/sound/sound.js`)으로 만들었습니다(`src/audio.html`). 녹화 중 실제로 난 버튼·덮개·종이 소리가 그 시점에 맞춰 들어가고, 캐빈 공기와 음악 톤은 홈과 같습니다.

## 소리 출처

- 쓴 것은 CC0 녹음과 사이트 엔진이 만드는 공기·톤 소리뿐입니다. 크레딧 표기가 필요 없습니다.
- 사이트에서 CC BY 표기가 필요한 소리(스위치·회전 스위치·기계 걸림·페이더)는 이 영상에서 CC0 소리로 바꿔 넣었습니다. 목록은 `frontend/public/v2/sound/CREDITS.md`.

## 확인한 것

- 화면에 개인 메일 주소 없음 (옛 사이트 각 화면, 새 시안 화면 모두)
- 자막이 앱 화면 글자와 겹치지 않음 (자막은 흐린 화면 위에서만, 초점이 맞기 전에 사라짐)
- "Pro 기능입니다" 같은 알림 창(토스트)이 안 나옴 (콘솔 장면은 알림 창을 숨기고 녹화. 콘솔 판 안에 원래 있는 "Try 7 days free" 단추는 화면 일부로 보임)
- 옛 사이트 화면에 실제 기사 제목이 작게 보임 (옛 사이트에 실제로 있던 내용, 각 1.9초)
- 신문 장면의 위성 사진(망점 인쇄 사진) 두 장이 실제로 보임. 첫 최종본은 녹화용 시안 복사본에 사진 파일(`tex/ph-*.png`, 아티팩트에만 있음)이 빠져 대체 글자가 보였고, 사진을 넣고 신문 장면만 다시 녹화함

## 다시 만들 때

`src/` 스크립트는 작업 폴더 구조(`site/` = 시안 복사본, `frames/<장면>/`, `clips/`)를 전제로 합니다.

```bash
node home.js                                                   # 새 홈 인트로 → 캐빈 도착
DSF=1.5 PFX=old2- node oldrec.js                               # 옛 사이트 5화면
NAME=cab2 node cabin.js                                        # 캐빈: 창문, 보드
NAME=cab3 PLAN='[[0.3,"toastoff"],[0.5,"key:console"],[3.8,"cover"],[4.8,"fast"],[8.5,"end"]]' node cabin.js   # 콘솔 덮개
NAME=cab4 PLAN='[[0.3,"toastoff"],[0.5,"key:list"],[5.6,"end"]]' node cabin.js   # 신문 (site/tex/ph-*.png 위성 사진 9장 필요)
(cd site && python3 -m http.server 8765 --bind 127.0.0.1)      # 소리 파일을 읽으려면 http 필요
node audio-run.js                                              # audio.wav
PAGE=edit.html OUT=edit node edit-run.js                       # edit-frames/ 2082장
ffmpeg -framerate 30 -i edit-frames/%05d.jpg -i audio.wav -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p \
  -profile:v high -af "volume=7dB,alimiter=limit=0.84:level=disabled" -c:a aac -b:a 192k -shortest -movflags +faststart out.mp4
```
