# WeWantPeace

세계 분쟁·위기 실시간 모니터링 — 오늘 무엇이 바뀌었는지, 어느 나라가 뜨거워지는지, 각 소식을 독립 출처 몇 곳이 확인했는지 보여 줍니다.
웹(PWA) + Android(Expo, 옛 TWA) + 토스 앱인토스

> 0~100 같은 내부 점수(긴장도 점수, KScore)는 순위를 매기고 거르는 데만 쓰고, 화면 앞에 내세우지 않습니다. 순위·변화·출처 수가 중심입니다.

## 주요 기능

- **실시간 이슈 지도** — MapLibre GL 기반, 클러스터 마커 + 펄스 애니메이션
- **출처 수·확인 표시** — 이슈마다 독립 출처 수와 확인 여부
- **긴장도 지수** — 나라별 긴장 순위와 30일 변화, 급상승 감지
- **트렌딩 키워드** — 글로벌/개인화 트렌딩, 급상승 감지
- **커뮤니티** — 토론·분석·질문 게시판 (게시글·댓글·리액션)
- **푸시 알림** — FCM 기반, 관심국가·토픽·심각도 필터링, 하루 상한·묶음 알림
- **구독 결제** — Google Play Billing + Apple StoreKit + DodoPayments(웹) + 토스 앱인토스
- **다국어** — 한국어/영어
- **어드민 대시보드** — 이벤트·클러스터·긴장도·사용자·소스 관리

## 기술 스택

| 레이어 | 기술 |
|--------|------|
| **Frontend** | Next.js 14 · React 18 · Tailwind CSS · MapLibre GL · Zustand · TanStack Query · Firebase Auth |
| **Backend** | FastAPI · SQLAlchemy 2.0 (async) · Celery · Redis |
| **Database** | PostgreSQL · Railway (프로덕션) · 로컬은 TimescaleDB 이미지 |
| **Worker** | Celery Beat + Worker (collect/process 큐 분리) |
| **Mobile** | Expo 55 · React Native 0.83 · react-native-iap · FCM + Notifee |
| **수집** | RSS/feedparser · Telegram (Telethon) · 공개 데이터 API (USGS, GDELT, UCDP, ReliefWeb 등) |
| **AI** | Groq → Gemini → OpenAI 순서로 대체 (분류·제목·번역) |
| **배포** | Railway.app · GitHub Actions CI/CD · Docker multi-stage |

## 프로젝트 구조

```
wewantpeace/
├── backend/
│   ├── app/
│   │   ├── routers/      # API (issues, trending, tension, community, auth, admin, me, subscriptions)
│   │   ├── models/       # SQLAlchemy 모델
│   │   ├── services/     # Google Play / Apple StoreKit / DodoPayments 결제 처리 등
│   │   └── core/         # config, database, auth, redis, firebase
│   ├── alembic/          # DB 마이그레이션
│   └── tests/            # pytest 테스트
├── worker/
│   ├── collector/        # RSS·Telegram·공개 데이터 수집기
│   ├── processor/        # normalizer, clusterer, deduplicator, alert engine, tension calculator, trending engine
│   └── push/             # FCM 푸시 서비스
├── frontend/
│   ├── app/(main)/       # 사용자 페이지 (홈, 지도, 긴장도, 커뮤니티, 설정)
│   ├── app/admin/        # 어드민 대시보드
│   ├── components/       # UI 컴포넌트
│   └── lib/              # api, auth, i18n, store, fcm, play-billing
├── mobile/               # React Native Expo 앱
│   └── src/services/     # push, iap, bridge (네이티브 브릿지)
├── scripts/              # reprocess_topics, seed_channels, ai_retitle 등
├── infra/                # Dockerfile.backend, .frontend, .worker, docker-compose.yml
└── .github/workflows/    # CI 테스트 + Railway 배포
```

## 빠른 시작

```bash
# 1. 환경변수
cp .env.example .env
# DATABASE_URL, REDIS_URL, TELEGRAM_BOT_TOKEN, SECRET_KEY 등 설정

# 2. Docker로 인프라 실행
cd infra && docker-compose up -d

# 3. DB 마이그레이션 (backend 컨테이너 시작 시 자동 실행됨)
# 수동:
DATABASE_URL=postgresql+asyncpg://wwp:wwplocal@localhost/wewantpeace \
  python -m alembic -c backend/alembic.ini upgrade head

# 4. 프론트엔드
cd frontend && npm install && npm run dev

# 5. Worker (별도 터미널)
celery -A worker.celery_app worker --beat --loglevel=info -Q collect,process -c 2
```

## API

- Swagger UI: http://localhost:8000/docs (DEBUG=true 시)
- Health check: `GET /health` (DB까지 확인) · `GET /livez` (프로세스 생존만)
- OpenAPI spec: `GET /openapi.json`

## 테스트

```bash
bash scripts/run_tests.sh           # 전체
bash scripts/run_tests.sh -u        # 단위 테스트만
bash scripts/run_tests.sh -c        # 커버리지 포함
```

## 배포

- **Railway.app**: backend · worker · frontend + 같은 프로젝트 안의 Postgres · Redis
- **CI/CD**: `main` 브랜치 push → GitHub Actions(`deploy.yml`) → Railway API 호출
- **DB**: Railway PostgreSQL (내부망 전용, 외부 주소 없음)
- **도메인**: `www.wewantpeace.live` (프론트) · 백엔드 `backend-production-3af7.up.railway.app`

## 모바일 앱

- **버전**: 3.1.0 (Android versionCode 16, `mobile/app.json` 기준)
- **패키지**: `com.wewantpeace.app`
- **빌드**: `cd mobile && npx expo prebuild && cd android && ./gradlew assembleRelease`
- **기능**: 푸시 알림, 인앱 결제, WebView 네이티브 브릿지 (mailto/tel 처리)

## 데이터 처리 파이프라인

```
RSS/Telegram 수집 → 정규화(topic/severity/geo) → 중복제거 → 클러스터링
    → 급상승 알림 → 트렌딩 계산 → 긴장도 지수 → 푸시 알림
```

## 환경변수

| 변수 | 설명 |
|------|------|
| `DATABASE_URL` | PostgreSQL asyncpg URL |
| `REDIS_URL` | Redis 연결 URL |
| `SECRET_KEY` | JWT/세션 시크릿 (프로덕션 필수) |
| `TELEGRAM_BOT_TOKEN` | Telegram 수집용 봇 토큰 |
| `TELEGRAM_API_ID` / `API_HASH` | Telegram MTProto API |
| `FIREBASE_SERVICE_ACCOUNT_JSON` | Firebase Admin SDK (푸시) |
| `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON` | Play Billing 서버 검증 |
| `ALLOWED_ORIGINS` | CORS 허용 도메인 (JSON 배열) |
| `NEXT_PUBLIC_API_URL` | 프론트→백엔드 API URL |
| `NEXT_PUBLIC_MAPBOX_TOKEN` | MapLibre 지도 토큰 |

## 방법론

알고리즘 설명: [METHODOLOGY.md](./METHODOLOGY.md)

| 항목 | 현재 |
|------|------|
| 데이터 소스 | `sources` 표에서 관리 (실제 개수는 관리자 화면에서 확인) |
| 수집 주기 | 5분 |
| KScore | 속도·심각도·확산을 합친 내부 지표. 순위·필터용이며 화면에 숫자로 내세우지 않음 |

## 라이선스

Private — All rights reserved. 사전 서면 허락 없는 사용·복제·수정·배포 금지(무단 사용 금지). 자세한 내용은 [LICENSE](./LICENSE).
