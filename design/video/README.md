# 서비스 개편 전후 영상 (2026-12-17, 4차 편집)

- `redesign-before-after.mp4`: 1920×1080, 30fps, 42초, 소리 포함 (H.264 + AAC, 약 −16 LUFS)
- `poster.jpg`: 대표 이미지 (지도 위 공개 자료 6칸)
- `storyboard-v4.jpg`: 4차 구성안 (편집 전에 보고한 그림)
- `src/`: 녹화·편집·소리 스크립트 (다시 만들 때). 3차 파일(`edit.html`, `timeline.js`, `audio.html` 등)도 그대로 남겨 둠

## 4차에서 바꾼 이유

3차(69초)에 대한 지적: "처음 들어온 사람은 바로 나갈 것 같다", "화면 전환마다 흐려져서 기능과 디테일이 안 보인다", "좋은 기능이 많은데 다 못 보여 줬다", "템포를 더 빠르게", "그래픽과 화면 전환 요소".

| 3차 | 4차 |
|---|---|
| 옛 모습부터 11초 보여 준 뒤 새 모습 | 첫 프레임부터 새 모습(지구 위 교전 표시). 2초 만에 옛 지도 → 새 화면을 선 하나로 쓸어 넘겨 비교 |
| 장면 사이를 흐리게(초점 풀림) 넘김 | 흐림 전환 0개. 확대해 들어가기, 옆으로 밀기, 위로 밀기만 사용. 화면은 늘 선명 |
| 기능 4개(창문·보드·콘솔·신문) | 기능 17개: 새 제보, 교전 표시, 공개 자료 5종, 타임머신, 티커, 3곳 확인 도장, 콘솔 덮개, 신문, 주간 리포트 프린터, 태블릿 가입, 새 홈, 선반, 요금제, 위젯, 설정, 계정, 약관 |
| 한 장면 5초 안팎 | 2초마다 한 장면(120BPM 음악의 한 마디), 끝부분 몽타주는 0.5초마다 |
| 앱 화면 위에 자막만 | 앱 화면 조각을 떼어 내 크게 띄우기(알림, 티커, 확인 도장 카드, "누가 먼저 보도했나" 목록), 지도 6칸 화면, 출처 알약(NASA + Copernicus + UNHCR + EASA), 제목이 박자에 맞춰 쾅 |
| 끝에 비교 한 번 | 끝 직전에 옛/새 비교 3쌍(홈, 기사 목록 → 신문, 긴장도 → 보드) |
| 조용한 공기 소리 | 120BPM 음악(브라우저에서 직접 합성, 외부 음원 없음) + 실제 화면 소리(덮개, 스위치, 종이, 유리, 페이더) |

## 구성 (42초)

| 시간 | 장면 | 화면에 보이는 것 |
|---|---|---|
| 0–2 | 첫 장면 | 지구 위 교전 표시(발사 궤적, 섬광, 발사 지점 이름). 자막 "The news, on a globe." |
| 2–4 | 옛/새 | 옛 2D 지도 위로 선이 지나가며 새 캐빈 창문으로 바뀜. 왼쪽 위 "After", 오른쪽 위 "Before" |
| 4–6 | 제목 | "WeWantPeace," → "redesigned." 박자마다 한 줄씩, 번쩍임 한 번과 짧은 흔들림 |
| 6–8 | 새 제보 | "New reports appear where they happen." 창문 위 알림이 떨어져 나와 크게 |
| 8–10 | 교전 | "Strikes, confirmed or estimated." |
| 10–12 | 공개 자료 | 지도 6칸(야간 조명 NASA, 피해 지도 Copernicus, 피난민 UNHCR, 항공 경보 EASA, 산불 NASA FIRMS, 교전) + 출처 알약. 산불 칸이 화면 가득 커지며 다음 장면 |
| 12–13 | 산불 | 아프리카 위 산불 점을 가까이 |
| 13–15 | 타임머신 | "Go back 7, 30 or 90 days." "30일로 넓혔더니 지난 이야기 2건이 돌아왔다"는 알림을 크게 |
| 15–17 | 티커 | "Changes and corrections, on a ticker." LED 전광판을 2.5배로 |
| 17–19 | 확인 도장 | "Verified once 3 outlets agree." VERIFIED 도장이 찍힌 카드를 떼어 크게 |
| 19–21 | 콘솔 | "Unconfirmed alerts stay under a cover." 빨간 덮개 열기 → 스위치 → 주황 불 |
| 21–23 | 신문 | "Today's brief, printed as a newspaper." "Who reported it, in order" 목록을 크게 |
| 23–25 | 주간 리포트 | "A weekly report, printed." 프린터에서 종이가 나옴 |
| 25–27 | 태블릿 가입 | "Sign up on a tablet in the cabin." 손이 태블릿을 들어 올림 |
| 27–29 | 새 홈 | "A new home page." |
| 29–32 | 몽타주 | 0.5초마다 Shelf, Plans, Widgets, Settings, Account, Terms (각 화면의 핵심 부분만 크게 잘라서 글자가 읽히게) |
| 32–38 | 옛/새 3쌍 | 옛 홈 → 새 홈, 옛 기사 목록 → 신문, 옛 긴장도 → 보드 |
| 38–42 | 끝 | 로고 마크, WeWantPeace, "What changed in the world today, and who reported it", wewantpeace.live, "The redesigned screens are shown with sample data." |

## 리서치 (조회수 1천만 이상 출시 영상은 어떻게 만들었나)

조회수는 제3자 블로그 집계라 정확하지 않을 수 있습니다. 따라 한 것은 편집 구조와 기법뿐이고, 그 영상의 그림·음악·문구는 쓰지 않았습니다.

| 영상 | 조회수(집계) | 가져온 기법 |
|---|---|---|
| Google AI Studio "Vibe Coding with Gemini 3" (1분 7초) | 약 1억 7천만 | 실제 화면이 움직이는 모습으로 시작, 쓰임새 여러 개를 몇 초씩 휙휙 넘김 → 17개 기능을 2초씩, 끝에 0.5초 몽타주 |
| Perplexity Computer | 약 3,830만 | 진짜 입력이 그대로 보이는 실제 화면 → 녹화한 실제 화면만 사용, 다시 그린 가짜 화면 없음 |
| Cursor Origin (31초) | 약 2,630만 | 제품 화면을 바짝 당겨서 시작, 한 장면에 생각 하나 → 첫 프레임이 지구 위 교전 표시 확대, 자막은 한 장면 한 줄 |
| Dolphin AI | 약 2,300만 | 큰 단어 두 개, 도구 이름을 알약 모양으로 "+"로 연결 → "WeWantPeace, redesigned." 제목, NASA + Copernicus + UNHCR + EASA 알약 |
| 1X NEO | 약 6,920만 | "제품 영화처럼 찍기" → 화면을 꽉 채우고 실제 물건 소리 |

분석 자료:

- Infinite, 출시 영상 194개 분석: 첫 2초가 전부(첫 장면이 강한 영상 조회수 중앙값 32,119 vs 약한 영상 196), 박자가 변하는 편집이 일정한 편집보다 약 20배, "놀라움 밀도" 차이가 큼, 가로 16:9가 세로 9:16보다 약 11배, 길이 중앙값 52초. https://hub.infinite.fast/research/launch-videos
- Hound Studio, 출시 영상 22개: 3~7초 안에 첫 장면(전후 비교를 한 화면에), 박자에 맞춰 자르기, 몇 초마다 대비, 기능과 증거를 번갈아, 출시 영상은 30~60초(45초 정도가 좋음), 10초 안에 실제 화면. https://hound-studio.com/blog/22-best-product-launch-videos-2026-examples-formulas/
- 출시 영상 모음: https://launcharchive.ai/blog/launch-video-examples

4차에 적용한 규칙:

- 0~2초에 새 모습, 2~4초에 전후 비교 (첫 2초, 3~7초 규칙)
- 2초마다 한 장면, 끝에 0.5초 몽타주 (박자 변화)
- 기능 장면마다 그 기능이 실제로 동작하는 화면 조각을 떼어 크게 (기능과 증거 번갈아)
- 흐림 전환 없음, 확대·밀기만 (기능과 디테일이 보이게)
- 42초 (30~60초)

## 만든 방법 (초보자용 설명)

1. 새 사이트의 3D 지구는 클라우드 컴퓨터에서 그래픽 카드 없이 그려서 1초에 몇 장밖에 안 나옵니다. 그대로 화면 녹화를 하면 뚝뚝 끊깁니다.
2. 그래서 브라우저 안의 시계를 가짜로 바꿨습니다(`src/vt-init.js`). 시계를 1/30초씩 직접 넘기고, 넘길 때마다 화면을 한 장씩 찍습니다. 아무리 느려도 결과는 매끄러운 30fps가 됩니다.
3. 크게 확대해도 글자가 깨지지 않게 1.5배 해상도(2880×1620)로 찍었습니다.
4. 4차 새 장면(교전, 공개 자료, 타임머신, 태블릿, 기능 둘러보기)은 `src/cab5.js` 하나로 찍었습니다. "몇 초에 무엇을 누른다"는 계획표(PLAN)만 바꿔 가며 씁니다. 전체 명령은 `src/rec5.sh`.
5. 옛 사이트(www.wewantpeace.live)는 3차 때 보기만 하며 녹화한 화면을 다시 썼습니다. 가입·양식 제출은 하지 않았습니다.
6. 새 사이트는 `design/prototype` 시안을 표본 데이터로 녹화했습니다. 영상 끝에 표본 데이터라고 적었습니다.
7. 편집은 1920×1080 웹 페이지(`src/edit4.html`, `src/timeline4.js`)에서 시간마다 장면을 그려 한 장씩 찍고(`src/edit-run2.js`), ffmpeg로 영상으로 묶었습니다. 카메라는 "녹화 화면의 어느 네모를 화면 가득 보여 줄지"를 시작·끝 두 개로 적고 그 사이를 부드럽게 옮깁니다.
8. 음악은 `src/audio4.html`이 브라우저 안에서 직접 합성합니다(A단조, 120BPM, 2초 한 마디). 화면 소리는 사이트 소리 엔진(`frontend/public/v2/sound/sound.js`)이 녹화 중 실제로 낸 소리를 그 시점에 맞춰 넣었습니다(`src/audio4-run.js`).

## 확인한 것

- 흐림 전환 0개 (모든 전환은 확대·밀기·선 쓸어 넘기기)
- 화면에 개인 메일 주소 없음. 보이는 메일은 표본 계정 you@example.com 과 공개 문의 주소 hello@wewantpeace.live 뿐
- 3번째 비교 쌍에서 보드 오른쪽 아래 "Collector heartbeat Missing"(녹화 당시 수집기 상태 칸)이 보이지 않게 화면을 잘랐음
- 약관 장면에서 "date needed"(시행일 미정 표시)가 보이지 않게 그 아래부터 보여 줌
- 영상 자막에 "Live" 같은 실시간 표현을 쓰지 않았고, 표본 데이터 안내를 끝 화면에 넣음
- 자막은 흰 글자 + 아래쪽을 어둡게 깔아(스크림) 대비 4.5:1 이상

## 다시 만들 때

`src/` 스크립트는 작업 폴더 구조(`site/` = 시안 복사본, `frames/<장면>/`, `clips/`)를 전제로 합니다.

```bash
bash rec5.sh                                                 # 4차 새 녹화 5개: war, tm, tab, lay, tour (두 줄로 나눠 동시에)
cp audio4.html site/ && (cd site && python3 -m http.server 8765 --bind 127.0.0.1)   # 소리 파일을 읽으려면 http 필요
node audio4-run.js                                           # audio4.wav (42초)
PAGE=edit4.html OUT=edit4 node edit-run2.js                  # edit4-frames/ 1260장
PAGE=edit4.html OUT=p node edit-run2.js 25 42 5              # 빠른 미리보기 (25~42초, 5장마다 1장)
python3 grid.py cab2 8.6 60 360 900 720 g.jpg                # 화면 위치 재기: 1920×1080 기준 좌표 격자
ffmpeg -framerate 30 -i edit4-frames/%05d.jpg -i audio4.wav -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p \
  -profile:v high -af loudnorm=I=-16:TP=-1.5:LRA=7 -c:a aac -b:a 192k -shortest -movflags +faststart out.mp4
```

3차 때 찍어 4차에도 쓰는 녹화:

```bash
node home.js                                                   # 새 홈 인트로 → 캐빈 도착
DSF=1.5 PFX=old2- node oldrec.js                               # 옛 사이트 5화면
NAME=cab2 node cabin.js                                        # 캐빈: 창문, 보드, 주간 프린터
NAME=cab3 PLAN='[[0.3,"toastoff"],[0.5,"key:console"],[3.8,"cover"],[4.8,"fast"],[8.5,"end"]]' node cabin.js   # 콘솔 덮개
NAME=cab4 PLAN='[[0.3,"toastoff"],[0.5,"key:list"],[5.6,"end"]]' node cabin.js   # 신문 (site/tex/ph-*.png 위성 사진 9장 필요)
```

## 소리 출처

- 음악은 브라우저 합성(외부 음원 없음). 화면 소리는 CC0 녹음과 사이트 엔진이 만드는 소리뿐이라 크레딧 표기가 필요 없습니다.
- 사이트에서 CC BY 표기가 필요한 소리(스위치·회전 스위치·기계 걸림·페이더)는 이 영상에서 CC0 소리로 바꿔 넣었습니다. 목록은 `frontend/public/v2/sound/CREDITS.md`.

## 지난 편집

- 1차: 기울어진 가짜 브라우저 창, "Before/After" 글자, 액자처럼 줄인 캐빈 → 템플릿 같아 폐기
- 3차(69.4초): 옛 모습 11초 → 새 홈 인트로 → 벽 4개(흐림 전환) → 끝. 커밋 aa8cb4b7 에 영상과 설명이 있음
