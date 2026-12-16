import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from backend.app.core.limiter import limiter
from backend.app.core.config import settings
from backend.app.core.redis import close_redis
from backend.app.core.sentry import init_sentry
from backend.app.core.firebase_init import init_firebase
from backend.app.routers import issues, trending, tension, me
from backend.app.routers import tension_rank as tension_rank_router
from backend.app.routers import history as history_router
from backend.app.routers import auth as auth_router, community, admin as admin_router, subscriptions, terms as terms_router
from backend.app.routers import store_subscriptions
from backend.app.routers import changes as changes_router
from backend.app.routers import dodopayments as dodopayments_router
from backend.app.routers import links as links_router
from backend.app.routers import layers as layers_router
from backend.app.routers import sources as sources_router
from backend.app.routers import public as public_router
from backend.app.routers import impact as impact_router
from backend.app.routers import signals as signals_router
from backend.app.routers import supporters as supporters_router
from backend.app.routers import newsletter as newsletter_router
from backend.app.routers import briefs as briefs_router
from backend.app.routers import status as status_router
from backend.app.routers import translations as translations_router
from backend.app.routers import live as live_router
from backend.app.routers import conflict as conflict_router
from backend.app.routers import billing_report as billing_report_router
from backend.app.routers import widget as widget_router
from backend.app.routers import verification as verification_router
from backend.app.routers import success_metrics as success_metrics_router
from backend.app.routers import daily_edition as daily_edition_router
from backend.app.routers import pricing as pricing_router
from backend.app.routers import safety as safety_router
from backend.app.routers import sharing as sharing_router
from backend.app.routers import business_tools as business_tools_router
import structlog

from backend.app.core.log_redaction import install as _install_log_redaction

# 로그에 토큰·시크릿이 평문으로 남지 않게 한다 (log_redaction.py 주석 참고)
_install_log_redaction()

logger = structlog.get_logger()

# Sentry 초기화 (앱 시작 전)
init_sentry()

# Rate limiter (IP 기반, 기본 200req/분 전체 적용) (H-1)
# limiter instance imported from backend.app.core.limiter


async def _bootstrap_admin():
    """어드민 자동 부트스트랩.

    1) ADMIN_EMAILS 환경변수가 있으면 해당 이메일을 admin 승격
    2) DB에 admin이 한 명도 없으면 가장 먼저 가입한 유저를 admin 승격
    """
    from backend.app.core.database import AsyncSessionLocal
    from sqlalchemy import select, func
    from backend.app.models.user import User

    try:
        async with AsyncSessionLocal() as db:
            async with db.begin():
                # 1) ADMIN_EMAILS 환경변수 처리
                admin_emails_str = os.environ.get("ADMIN_EMAILS", "")
                if admin_emails_str:
                    emails = [e.strip() for e in admin_emails_str.split(",") if e.strip()]
                    if emails:
                        result = await db.execute(
                            select(User).where(User.email.in_(emails), User.role != "admin")
                        )
                        for u in result.scalars().all():
                            u.role = "admin"
                            logger.info("admin 승격 (env): %s", u.email)

                # 2) admin이 아무도 없으면 첫 번째 유저 자동 승격
                admin_count = (await db.execute(
                    select(func.count()).select_from(User).where(User.role == "admin")
                )).scalar() or 0

                if admin_count == 0:
                    first_user = (await db.execute(
                        select(User).where(User.status == "active").order_by(User.created_at.asc()).limit(1)
                    )).scalar_one_or_none()
                    if first_user:
                        first_user.role = "admin"
                        logger.info("admin 자동 부트스트랩: %s (첫 번째 유저)", first_user.email)
    except Exception as e:
        logger.error("bootstrap_admin 실패: %s", e)


async def _cleanup_stale_data():
    """기존 데이터 정리: kscore=0 재계산 + 오래된 데이터 삭제."""
    import traceback
    from datetime import datetime, timezone, timedelta
    from backend.app.core.database import AsyncSessionLocal
    from sqlalchemy import select, text

    logger.info("cleanup_stale_data 시작...")
    try:
        async with AsyncSessionLocal() as db:
            async with db.begin():
                from backend.app.models.issue_cluster import IssueCluster
                from worker.processor.trending_engine import _calc_kscore

                # 1. kscore=0.0인 클러스터 재계산
                result = await db.execute(
                    select(IssueCluster).where(IssueCluster.kscore == 0.0)
                )
                zero_clusters = result.scalars().all()
                for c in zero_clusters:
                    c.kscore, _ = _calc_kscore(
                        event_count=c.event_count,
                        is_spike=False,  # v7: spike 비활성화
                        confidence=c.confidence,
                        severity=c.severity,
                        independent_sources=c.independent_sources or 1,
                        source_tiers=c.source_tiers or [],
                    )
                logger.info("kscore=0 재계산: %d개", len(zero_clusters))

                # 2. 7일 초과 클러스터 + 연관 데이터 삭제
                old_cutoff = datetime.now(timezone.utc) - timedelta(days=7)
                r1 = await db.execute(text(
                    "DELETE FROM cluster_events WHERE cluster_id IN "
                    "(SELECT id FROM issue_clusters WHERE last_event_at < :cutoff)"
                ), {"cutoff": old_cutoff})
                r2 = await db.execute(text(
                    "DELETE FROM issue_clusters WHERE last_event_at < :cutoff"
                ), {"cutoff": old_cutoff})
                logger.info("오래된 데이터 삭제: cluster_events %d건, issue_clusters %d건",
                            r1.rowcount, r2.rowcount)
    except Exception as e:
        logger.error("cleanup_stale_data 실패: %s\n%s", e, traceback.format_exc())


async def _startup_tension_calculation():
    """백엔드 기동 시 긴장도·트렌딩 즉시 계산 (백그라운드).

    Celery beat 스케줄 대기 없이 배포 직후 데이터가 비어있는 구간을 방지.
    FastAPI 프로세스 안에서 실행되므로 이벤트 루프 문제가 없다.
    """
    import traceback

    from backend.app.core.database import AsyncSessionLocal

    # 데이터 정리 먼저 실행
    await _cleanup_stale_data()

    logger.info("startup_tension_calculation 시작...")
    try:
        async with AsyncSessionLocal() as db:
            async with db.begin():
                from worker.processor.tension_calculator import calculate_all_tensions
                results = await calculate_all_tensions(db)
                logger.info("startup_tension_calculation 완료: %d개국", len(results))
    except Exception as e:
        logger.error("startup_tension_calculation 실패: %s\n%s", e, traceback.format_exc())

    logger.info("startup_trending_calculation 시작...")
    try:
        async with AsyncSessionLocal() as db:
            async with db.begin():
                from worker.processor.trending_engine import calculate_global_trending
                results = await calculate_global_trending(db)
                logger.info("startup_trending_calculation 완료: %d개", len(results))
    except Exception as e:
        logger.error("startup_trending_calculation 실패: %s\n%s", e, traceback.format_exc())


@asynccontextmanager
async def lifespan(app: FastAPI):
    import asyncio
    os.makedirs(settings.upload_dir, exist_ok=True)
    init_firebase()
    logger.info("WeWantPeace API starting up", env=settings.debug)

    # 어드민 이메일 자동 승격 (ADMIN_EMAILS 환경변수)
    await _bootstrap_admin()

    # 누락 인덱스 자동 생성
    try:
        from backend.app.core.database import AsyncSessionLocal
        from sqlalchemy import text
        async with AsyncSessionLocal() as db:
            await db.execute(text(
                "CREATE INDEX IF NOT EXISTS ix_trending_kw_scope_nkw_calcat "
                "ON trending_keywords (scope, normalized_kw, calculated_at)"
            ))
            await db.commit()
            logger.info("인덱스 ix_trending_kw_scope_nkw_calcat 확인/생성 완료")
    except Exception as e:
        logger.warning("인덱스 생성 실패 (무시): %s", e)

    # 긴장도·트렌딩 계산을 백그라운드로 실행 (서버 즉시 시작, 완료 추적)
    # Disk IO 부하 감소: 환경변수로 시작 시 무거운 계산 비활성화 가능
    app.state.tension_ready = False

    if os.environ.get("SKIP_STARTUP_CALC"):
        app.state.tension_ready = True
        logger.info("SKIP_STARTUP_CALC 설정됨 — 시작 시 긴장도/트렌딩 계산 건너뜀")
    else:
        async def _bg_tension():
            try:
                await asyncio.wait_for(_startup_tension_calculation(), timeout=120)
            except asyncio.TimeoutError:
                logger.warning("startup_tension_calculation 타임아웃(120초)")
            finally:
                app.state.tension_ready = True
                logger.info("tension_ready = True")

        asyncio.create_task(_bg_tension())

    yield
    from backend.app.core.live import close_broker
    await close_broker()
    await close_redis()
    logger.info("WeWantPeace API shut down")


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="세계정세 알림·지도·긴장도 지수 API",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    openapi_url="/openapi.json" if settings.debug else None,
)

# Rate limit 설정 (SlowAPIMiddleware: 모든 라우트에 default_limits 자동 적용)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

logger.info("CORS allowed_origins: %s", settings.allowed_origins)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Dev-UID", "X-Requested-With"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    # CORS preflight(OPTIONS)에는 보안 헤더 추가하지 않음 (WebView 호환성)
    if request.method == "OPTIONS":
        return response
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    # Railway Edge CDN 캐싱 방지 — CDN이 CORS 헤더 없이 캐시 응답을 반환하는 문제 해결
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Vary"] = "Origin"

    # 뉴스레터 HTML(archive/sample)은 iframe 임베딩 허용
    path = request.url.path
    # 주간 브리핑 웹판·피드백·언어 바꾸기 화면도 메일과 같은 인라인 스타일 HTML 이다
    if (path.startswith("/newsletter/archive/") or path.startswith("/newsletter/sample")
            or path.startswith("/newsletter/weekly/") or path == "/newsletter/lang"):
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'none'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "frame-ancestors https://wewantpeace.live https://*.wewantpeace.live https://localhost:*"
        )
    else:
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self' data:; "
            "connect-src 'self'; "
            "font-src 'self'; "
            "frame-ancestors 'none'"
        )
    return response


import os as _os
if _os.path.isdir("media"):
    app.mount("/media", StaticFiles(directory="media"), name="media")

app.include_router(issues.router)
app.include_router(trending.router)
app.include_router(tension.router)
app.include_router(tension_rank_router.router)
app.include_router(me.router)
app.include_router(auth_router.router)
app.include_router(community.router)
app.include_router(admin_router.router)
app.include_router(subscriptions.router)
app.include_router(store_subscriptions.router)
app.include_router(changes_router.router)  # 재방문: /changes/since, /corrections
app.include_router(dodopayments_router.router)
app.include_router(terms_router.router)
app.include_router(layers_router.router)  # 지도 레이어 데이터: /layers/* (docs/layers-api.md)
app.include_router(sources_router.router)  # 뉴스 출처별 재사용 조건: /sources/terms
app.include_router(links_router.router)
app.include_router(public_router.router)
app.include_router(impact_router.router)
app.include_router(signals_router.router)
app.include_router(supporters_router.router)
app.include_router(newsletter_router.router)
app.include_router(briefs_router.router)
app.include_router(status_router.router)
app.include_router(translations_router.router)
app.include_router(live_router.router)
app.include_router(conflict_router.router)
app.include_router(billing_report_router.router)
app.include_router(widget_router.router)  # 위젯: /widget/snapshot, /widget/me
app.include_router(verification_router.router)  # 검증 커뮤니티: 출처 추가·오류 신고·검토
app.include_router(success_metrics_router.router)
app.include_router(daily_edition_router.router)
app.include_router(history_router.router)  # 지난 이야기 다시 보기 (요금제별 7/30/90일)
# 요금제 개편 (2026-12-14, DB 0078): 요금제 표·도시 검색·업무용 문의 / 안부 / 공유 링크·여행 카드 / 업무용 도구·일정
app.include_router(pricing_router.router)
app.include_router(safety_router.router)
app.include_router(sharing_router.router)
app.include_router(business_tools_router.router)


@app.get("/livez")
async def livez():
    # 라이브니스 전용: 프로세스가 살아서 요청을 받을 수 있는지만 확인.
    # DB/redis 의존성 없음 → 배포 부팅 중 외부 의존성이 잠깐 끊겨도 헬스체크가 컨테이너를 죽이지 않음.
    # (readiness/DB 상태가 필요하면 /health 사용)
    return {"status": "alive"}


@app.get("/health")
@limiter.limit("60/minute")
async def health_check(request: Request):
    from backend.app.core.database import AsyncSessionLocal
    from backend.app.core.redis import get_redis
    from sqlalchemy import text

    status = {"app": app.title, "version": app.version, "api": "ok"}
    db_ok = True
    try:
        async with AsyncSessionLocal() as s:
            await s.execute(text("SELECT 1"))
        status["db"] = "ok"
    except Exception as e:
        # 원인 없이 "error"만 남기면 운영에서 추적이 불가능하다 — 로그에 예외를 남기고
        # 응답에는 자격증명이 섞이지 않는 예외 타입만 노출한다.
        logger.error("health: DB 연결 실패 (%s): %s", type(e).__name__, e, exc_info=True)
        status["db"] = "error"
        status["db_error_type"] = type(e).__name__
        db_ok = False
    try:
        r = get_redis()
        await r.ping()
        status["redis"] = "ok"
    except Exception:
        status["redis"] = "error"  # 캐시 장애는 degraded일 뿐 — API는 서빙 가능

    # 최근 24시간 이벤트 수집량 (수집 중단 감지용)
    try:
        async with AsyncSessionLocal() as s:
            row = await s.execute(text(
                # raw_events의 수집 시각 컬럼은 collected_at이다 (created_at은 존재하지 않음).
                "SELECT COUNT(*) FROM raw_events WHERE collected_at >= NOW() - INTERVAL '24 hours'"
            ))
            status["events_24h"] = row.scalar() or 0
    except Exception as e:
        logger.error("health: events_24h 집계 실패 (%s): %s", type(e).__name__, e)
        status["events_24h"] = -1

    # 화면 "수집 상태" 칸에 고정 숫자 대신 실제 값을 주려고 넣는다.
    # stories_24h: 지난 24시간 안에 새 기사가 붙은 묶음(이야기) 수. last_story_at: 가장 최근 묶음의 마지막 기사 시각.
    try:
        from datetime import datetime as _dt, timedelta as _td, timezone as _tz
        cutoff = _dt.now(_tz.utc) - _td(hours=24)
        async with AsyncSessionLocal() as s:
            row = (await s.execute(text(
                "SELECT COUNT(*) FILTER (WHERE last_event_at >= :cut), MAX(last_event_at) "
                "FROM issue_clusters WHERE is_active"
            ), {"cut": cutoff})).first()
        status["stories_24h"] = int(row[0] or 0) if row else 0
        last = row[1] if row else None
        if isinstance(last, str):  # SQLite 는 문자열로 돌려준다
            last = _dt.fromisoformat(last)
        if last is not None and last.tzinfo is None:
            last = last.replace(tzinfo=_tz.utc)
        status["last_story_at"] = last.isoformat() if last else None
    except Exception as e:
        logger.error("health: 묶음 집계 실패 (%s): %s", type(e).__name__, e)
        status["stories_24h"] = -1
        status["last_story_at"] = None

    # RSS 한 바퀴 기록 (worker.tasks._record_rss_pass 가 회차마다 남김). 없으면 null.
    try:
        import json as _json
        raw = await get_redis().get("health:rss_pass")
        p = _json.loads(raw) if raw else None
        status["collection"] = {
            "feeds": int(p["feeds"]),
            "feeds_ok": int(p.get("feeds_ok", p["feeds"])),
            "last_pass_at": p.get("finished_at"),
            "last_pass_seconds": int(p.get("seconds", 0)),
            "interval_seconds": p.get("interval_seconds"),
        } if p else None
    except Exception as e:
        logger.warning("health: RSS 회차 기록 읽기 실패 (%s)", type(e).__name__)
        status["collection"] = None

    # Celery beat/worker 생존 확인 (beat_heartbeat 태스크가 5분마다 TTL 600s로 갱신)
    try:
        r = get_redis()
        hb = await r.exists("beat:heartbeat")
        status["worker_heartbeat"] = "ok" if hb else "dead"
    except Exception:
        status["worker_heartbeat"] = "error"

    # readiness는 DB만 치명적
    status["status"] = "ok" if db_ok else "error"
    status["degraded"] = (status.get("redis") != "ok")
    code = 200 if db_ok else 503
    return JSONResponse(status, status_code=code)


@app.get("/")
async def root():
    return {"message": "WeWantPeace API", "docs": "/docs"}
