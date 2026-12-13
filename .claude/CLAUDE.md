# WeWantPeace 프로젝트 규칙

## 자동 Git Push
**이 프로젝트에서 파일을 수정할 때마다 작업 완료 후 반드시 자동으로 실행:**
```bash
cd /home/krshin7/Projects/wewantpeace
git add .
git commit -m "작업 내용 한 줄 요약"
git push
```
- remote: `https://github.com/nameofkk/wewantpeace`
- branch: `main`
- 인증: remote URL에 토큰 포함되어 있음 (별도 설정 불필요)
- 커밋 메시지: 한국어 OK, 작업 내용 한 줄 요약

## 배포 정보
- Domain: `https://www.wewantpeace.live`
- Backend: `https://backend-production-3af7.up.railway.app`
- Frontend: `https://frontend-production-f0dd.up.railway.app` (커스텀 도메인: `www.wewantpeace.live`)
- Railway project: `proud-purpose` (ID: `8c67cb03-6ad1-40ef-8cfc-47bf2954a1ed`)
- DB: **Railway Postgres** (같은 Railway 프로젝트의 `Postgres` 서비스, 내부망 `postgres.railway.internal` 전용 — 외부 공개 주소 없음). Redis 도 Railway.
  - Supabase `smxitufpgfuzepldglfo` 는 이관 전 옛 DB (INACTIVE) — 조회하지 말 것
  - 운영 데이터 확인: `railway logs -s worker` / `railway logs -s backend`, 또는 `railway ssh -s Postgres` (22번 포트가 열린 환경에서만)
- Google Play 업로드 키: 저장소 밖에 보관 (빌드 시 ~/.gradle/gradle.properties 의 WWP_UPLOAD_*). 옛 키(wewantpeace-release.keystore, signing-key.jks)는 공개 저장소 기록에 노출돼 2026-11 재설정 요청

## railway.json 주의사항
- `railway.json`은 **backend** 서비스용으로 유지 (`Dockerfile.backend`)
- worker 배포 시: 임시로 `Dockerfile.worker`로 변경 후 배포, 즉시 복원
- frontend 배포 시: 임시로 `Dockerfile.frontend`로 변경 후 배포, 즉시 복원

## worker 레플리카 주의사항 (railway-worker.json)
- `railway-worker.json`의 `deploy.numReplicas`는 반드시 `1`로 고정
- 이유: `startCommand`가 `celery worker --beat`로 beat 스케줄러를 워커에 붙여서 돌림. 레플리카를 2 이상으로 올리면 beat가 복제돼 예약 태스크(`sync_dodo_subscriptions` 등)가 중복 실행됨
- beat를 별도 서비스로 분리하기 전까지는 절대 증설 금지 (로컬 `infra/docker-compose.yml`은 `worker-beat`로 이미 분리돼 있음, 프로덕션도 동일하게 분리하면 그때 해제 가능)

## i18n 규칙
- UI 텍스트 수정 시 한국어(ko) + 영어(en) 동시 수정
- `frontend/lib/i18n.ts` — ko/en 블록 모두 업데이트

## normalizer.py 수정 시
- 수정 후 반드시 `python3 scripts/reprocess_topics.py` 실행

## 디자인 기본 규칙 (모든 화면, 앞으로 만들 화면 전부)
신혁님 지시(2026-12-12): "변태 같은 디테일, 리서치 후 실제와 비슷하게" 가 모든 디자인의 기본값.
- 디자인 수정은 개편 시안(`design/prototype/index.html`)에서 먼저 하고, 확인 뒤 `/v2` 로 옮긴다.
- 만들기 전에 실물 자료부터 찾는다: NASA 사진(images-api.nasa.gov), 규격 문서(예: MIL-DTL-7788 조종석 패널), 게임 배경 아트 자료(80.lv 등). 근거 없이 상상으로 그리지 않는다.
- 평면 네모를 모아 둔 화면은 실패. 모든 물건에 재질·빛·세월을 넣는다.
  - 재질: 칠한 금속의 도장 입자, 헤어라인 알루미늄, 크롬, 아노다이징, 천(노멕스) 직조, 벨크로 보풀, 코팅 종이.
  - 빛: 화면마다 광원 하나(기본은 왼쪽 위 천장 조명)를 정하고, 밝은 면·그림자 면·하이라이트 모서리·바닥 그림자·구석 어둠(AO)을 그 방향에 맞춘다. 유리·코팅·크롬은 반사가 움직인다.
  - 세월: 손이 닿는 곳(스위치 끝, 손잡이, 카드 모서리)은 닳아 반들반들하거나 지문이 있고, 모서리는 칠이 까져 금속이 보이고, 나사 둘레엔 공구 자국, 홈·구석·통풍구엔 먼지와 보풀이 낀다. 기스는 원인이 있는 방향으로만 낸다.
  - 절제: 낡음 정도는 "정기적으로 청소하는 우주선" 수준(25% 정도). 글자 가독성(대비 4.5:1 이상)이 언제나 우선.
- 재질별 디테일 체크리스트. 신혁님이 따로 말하지 않아도 매번 전부 넣는다. 만들기 전에 이 목록을 먼저 보고, 보고 전에 확대 캡처로 항목마다 확인한다. (2026-12-13 지적: "종이 질감인데 살짝 구겨진 부분도 없다. 왜 매번 말해야 하나")
  - 종이·카드: 섬유결과 입자, 살짝 구겨진 주름(빛 방향대로 등선은 밝게, 골은 어둡게), 습기로 생긴 잔물결, 들뜬 모서리와 그 밑의 더 넓고 흐린 그림자, 늘 잡는 곳의 손때·지문·눌림·부드러운 접힘, 한 번 접었다 편 자국, 구멍 둘레 눌림과 작은 찢김, 테이프가 당겨서 생긴 대각선 주름, 테이프 가장자리 들뜸과 먼지, 코팅면의 움직이는 반사, 뒷면도 같은 질감.
  - 칠한 금속: 도장 입자, 모서리 칠 까짐과 드러난 금속, 나사 둘레 공구 자국, 손 닿는 곳 광택, 홈의 먼지.
  - 천·벨크로·니트: 직조 방향, 보풀, 솔기와 박음질, 눌린 주름, 가장자리 올 풀림, 패치의 머로우 테두리.
  - 플라스틱·고무: 사출 결과 파팅 라인, 무광과 손 닿아 생긴 광택, 고무의 미세 균열과 먼지.
  - 유리·크롬·코팅: 움직이는 반사, 지문과 닦은 자국, 모서리 굴절, 비친 주변 색.
  - 사람 손·피부: 잔주름 격자, 모공, 관절 주름, 손톱 반달과 거스러미, 부위별 색 차이, 물체에 지는 그림자.
- 휴대폰과 PC 둘 다 확대 캡처로 디테일을 확인한 뒤에 보고한다.
- 사람 손·몸이 움직이는 연출(종이 넘기기, 집기, 누르기 등)은 있는 그림을 끌어다 쓰지 않는다. 먼저 실제 영상·사진을 찾아 동작을 핵심 자세 여러 개로 나누고(다가옴 → 잡음 → 들어 올림 → 밀어 넘김 → 놓음 → 빠짐처럼), 손가락이 종이 앞·뒤 어디에 닿는지까지 정한 뒤 만든다. 만든 뒤엔 프레임마다 캡처해 겹쳐 보이거나 손이 화면 밖에 있거나 종이와 어긋나는 순간이 없는지 본다. (2026-12-13 지적: 태블릿 든 손 그림 하나로 종이를 밀어 올리고 사라지게 만들었음. "왜 매번 대충하나")
- 같은 물건이 여러 개 나오면(종이 여러 장, 카드 여러 개) 구김·손때·기스가 전부 똑같으면 안 된다. 무늬를 여러 벌 만들어 장마다 다르게 고르고, 위치·방향·세기도 바꾼다. (2026-12-13 지적: "매 종이가 똑같이 찌그러질 수는 없다")
- 보고 전에 모든 폼팩터 검사를 돌려 0건을 확인한다: `node design/prototype/check/run.js <이름>`. 휴대폰 360·390·412, 태블릿 768·1024, 노트북 1280·1366·1440·1536, 데스크톱 1920·2560 × 모든 화면에서 글자 잘림·짧은 라벨 줄바뀜·한 줄에 단어 한두 개씩 쌓임·옆 스크롤·화면 밖·겹침을 찾는다. 새 화면을 만들면 검사 목록(`check/run.js` 의 화면들)에도 넣는다. (2026-12-12 지적: PC 콘솔 Scope 칸이 안 맞았음)
