# 개편 영상: 설명 상자 대신 "그려지는" 연출 시안 (2026-12-17, 제작 전)

신혁님 지시: "효과음 짜치는 거 넣지 마라", "설명 박스 말고 새로 그려지는 연출로 가능한가". 이 폴더는 고르시기 전에 보여 드리는 시안입니다. 5차 본편에는 아직 넣지 않았습니다.

| 파일 | 내용 |
|---|---|
| `draw-sample.mp4` | 이슈 상세 장면 하나로 만든 11.8초 시안. 소리 없음 |
| `compare.jpg` | 지금(5차)의 설명 상자와 A안 비교, B안 네 단계 |
| `src/sample-draw.html` | 시안을 그린 페이지 (작업 폴더의 `frames/`, `edges/` 를 읽음) |

## A안: 선이 그려지며 가리킴

- 흰 선(2.5px)이 바뀐 곳 둘레를 왼쪽 위 모서리부터 0.6초 동안 따라 그립니다. 나머지 화면은 86%까지 어두워집니다.
- 선 아래나 위로 짧은 선이 뻗고, 그 끝에서 글자가 왼쪽부터 쓰이듯 나타납니다.
- 글자 뒤에는 상자 대신 테두리 없는 부드러운 그늘만 깔립니다.

## B안: 설계도로 다시 그리기

- 가로선이 위에서 아래로 내려가며, 지나간 곳의 옛 화면을 설계도(짙은 파랑 바탕, 옅은 하늘색 선, 48px 격자)로 바꿉니다.
- 옛 선이 사라지고, 새 화면의 선이 가운데부터 퍼지며 그려집니다.
- 다시 선이 내려가며 실제 새 화면을 채웁니다.
- 선 그림은 녹화 화면에서 윤곽을 뽑아 만들었습니다: ffmpeg `gblur=1.2, edgedetect=low .02 high .07`.

## 효과음

5차 소리에서 빼는 것:
- 장면이 바뀔 때마다 나던 바람 소리
- 바뀐 곳이 나올 때마다 반복되던 "올라가는 소리 → 쿵"
- 타일이 뒤집힐 때 나던 딸깍 소리
- 끝 장면의 종소리
- 화면 속 버튼 소리

남기는 것과 맞추는 방법:
- 음악 하나만 남깁니다.
- 장면 전환과 After가 나오는 순간은 음악 마디의 첫 박에 맞춥니다.

## 참고한 자료

- 소리: https://sonilo.com/blog/guides/transition-effect-sound-video-edits , https://sfxengine.com/blog/common-sound-design-mistakes-in-video-editing , https://krotos.studio/blog/formula-armani-krotos-studi , https://xo3d.co.uk/guides/sound-design-product-films/
- 그려지는 연출: https://www.ui-skills.com/skills/moguzbulbul/blueprint-animation , https://www.framer.com/marketplace/components/autoscan-reveal/
