from celery import Celery
from celery.schedules import crontab
from celery.signals import (
    worker_ready,
    worker_process_init,
    after_setup_logger,
    after_setup_task_logger,
)
import os

# 로그에 비밀값이 남지 않도록 리댁션 필터를 건다.
# 텔레그램 봇 토큰이 httpx의 요청 URL 로그에 평문으로 찍혀 실제로 탈취당한 적이 있다.
# Celery가 로깅 설정을 덮어쓰므로 import 시점 + 설정 완료 시점 양쪽에 건다.
from backend.app.core.log_redaction import install as _install_log_redaction

_install_log_redaction()


@after_setup_logger.connect
@after_setup_task_logger.connect
def _reinstall_log_redaction(**_kwargs):
    _install_log_redaction()

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

app = Celery(
    "wewantpeace",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["worker.tasks", "worker.translate_tasks"],
)

app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    result_expires=1800,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    # 재시도 설정
    task_max_retries=3,
    task_default_retry_delay=60,
    task_retry_backoff=True,      # exponential backoff 활성화
    task_retry_backoff_max=600,   # 최대 10분
    task_retry_jitter=True,       # jitter 추가
    # Celery 6.0 deprecation warning 제거
    broker_connection_retry_on_startup=True,
    # 이벤트 루프/asyncpg 풀 누적 상태 정리를 위한 프로세스 재생성
    worker_max_tasks_per_child=500,
    # 폭주 태스크가 워커 슬롯을 독식하지 못하게 하는 상한.
    # collect_firms가 105분씩 잡아 정규화가 굶어죽은 사고(2026-08-02) 재발 방지.
    # 정상 최장 태스크는 collect_rss(실측 최대 1,398초)이므로 그 위에 여유를 두되,
    # 폭주한 collect_firms(실측 최대 6,568초)는 확실히 잘리는 위치로 잡는다.
    task_soft_time_limit=2400,  # 40분 — 태스크 내부에서 예외로 잡힘
    task_time_limit=3000,       # 50분 — 강제 종료
    # Redis 소켓 타임아웃 설정
    broker_transport_options={"socket_timeout": 10, "socket_connect_timeout": 5},
)

app.conf.beat_schedule = {
    # 이슈 제목 다국어 번역 — Claude 묶음(50% 할인). TRANSLATION_TARGET_LANGS·ANTHROPIC_API_KEY 없으면 바로 끝남
    "translate-cluster-titles": {
        "task": "worker.translate_tasks.translate_cluster_titles",
        "schedule": crontab(minute="7,37"),
        "options": {"queue": "process"},
    },
    "collect-telegram": {
        "task": "worker.tasks.collect_telegram",
        "schedule": crontab(minute="*/10"),  # 10분마다 (채널 5개, 8초 소요)
        "options": {"queue": "collect"},
    },
    "collect-rss": {
        "task": "worker.tasks.collect_rss",
        "schedule": crontab(minute="*/10"),  # 10분마다 (64피드 순회 ~10분 소요)
        "options": {"queue": "collect"},
    },
    # ── API 소스 수집 (소스 확장 Phase 3) ──
    "collect-gdelt": {
        "task": "worker.tasks.collect_gdelt",
        "schedule": crontab(minute="3,18,33,48"),  # GKG 15분 파일이 올라온 3분 뒤 (2026-10-02 DOC API → 파일)
        "options": {"queue": "collect"},
    },
    "collect-gdelt-events": {
        "task": "worker.tasks.collect_gdelt_events",
        "schedule": crontab(minute="5,20,35,50"),  # 같은 15분 묶음의 이벤트 파일 (conflict_events, 2026-12)
        "options": {"queue": "collect"},
    },
    "collect-launch-origins": {
        "task": "worker.tasks.collect_launch_origins",
        "schedule": crontab(minute="9,24,39,54"),  # 교전 점이 들어온 4분 뒤, 발표 속 발사 지역을 붙인다 (2026-12-17)
        "options": {"queue": "collect"},
    },
    "collect-reliefweb": {
        "task": "worker.tasks.collect_reliefweb",
        "schedule": crontab(minute="*/30"),  # 30분마다
        "options": {"queue": "collect"},
    },
    "collect-usgs": {
        "task": "worker.tasks.collect_usgs",
        "schedule": crontab(minute="*/15"),  # 15분마다 (M5.0+ 지진)
        "options": {"queue": "collect"},
    },
    "collect-travel-advisory": {
        "task": "worker.tasks.collect_travel_advisory",
        "schedule": crontab(minute=0, hour="*/6"),  # 6시간마다
        "options": {"queue": "collect"},
    },
    "calc-tension": {
        "task": "worker.tasks.calculate_tension",
        "schedule": crontab(minute="1,16,31,46"),  # 15분마다 (+1분 오프셋, 워커 부하 분산)
        "options": {"queue": "process"},
    },
    "calc-trending": {
        "task": "worker.tasks.calculate_trending",
        "schedule": crontab(minute="6,21,36,51"),  # 15분마다 (+6분 오프셋)
        "options": {"queue": "process"},
    },
    "retry-unprocessed": {
        "task": "worker.tasks.retry_unprocessed",
        "schedule": crontab(minute="*/10"),  # 10분마다 — 미처리 raw_events 복구
        "options": {"queue": "process"},
    },
    "reprocess-orphans": {
        "task": "worker.tasks.reprocess_orphans",
        "schedule": crontab(minute=0, hour="*/1"),  # 1시간마다
        "options": {"queue": "process"},
    },
    "expire-subscriptions": {
        "task": "worker.tasks.expire_subscriptions",
        "schedule": crontab(minute=0, hour=2),  # 매일 새벽 2시 UTC
        "options": {"queue": "process"},
    },
    "sync-store-subscriptions": {
        "task": "worker.tasks.sync_store_subscriptions",
        "schedule": crontab(minute=0, hour="*/4"),  # 4시간마다
        "options": {"queue": "process"},
    },
    "sync-google-refunds": {
        "task": "worker.tasks.sync_google_refunds",
        "schedule": crontab(minute=20, hour=3),  # 매일 03:20 UTC (구글 환불 목록과 결제 기록 맞추기)
        "options": {"queue": "process"},
    },
    "cleanup-stale-tokens": {
        "task": "worker.tasks.cleanup_stale_tokens",
        "schedule": crontab(minute=0, hour=3),  # 매일 새벽 3시 UTC
        "options": {"queue": "process"},
    },
    "archive-stories": {
        "task": "worker.tasks.archive_stories",
        "schedule": crontab(minute="7,22,37,52"),  # 15분마다: 지난 이야기 보관함(story_archive)
        "options": {"queue": "process"},
    },
    "cleanup-old-data": {
        "task": "worker.tasks.cleanup_old_data",
        "schedule": crontab(minute=30, hour=3),  # 매일 새벽 3시 30분 UTC
        "options": {"queue": "process"},
    },
    # ── Sprint 2: Delivery Integrity 배치 ──
    "timeout-pending-deliveries": {
        "task": "worker.tasks.timeout_pending_deliveries",
        "schedule": crontab(minute="*/10"),  # 매 10분
        "options": {"queue": "process"},
    },
    "build-missed-alert-summary": {
        "task": "worker.tasks.build_missed_alert_summary",
        "schedule": crontab(minute="*/30"),  # 매 30분
        "options": {"queue": "process"},
    },
    "flush-alert-digests": {
        "task": "worker.tasks.flush_alert_digests",
        "schedule": crontab(minute="*/15"),  # 매 15분: 다이제스트 버퍼 플러시
        "options": {"queue": "process"},
    },
    "send-quiet-summaries": {
        "task": "worker.tasks.send_quiet_summaries",
        "schedule": crontab(minute="2,17,32,47"),  # 15분마다: 조용한 시간이 끝난 사람에게 요약 1건
        "options": {"queue": "process"},
    },
    "release-alert-summaries": {
        "task": "worker.tasks.release_alert_summaries",
        "schedule": crontab(minute=5),  # 매시 5분: 그 사람 시간 8시가 된 하루·주간 요약을 다이제스트로 (요금제 개편 R-2)
        "options": {"queue": "process"},
    },
    "sync-calendar-feeds": {
        "task": "worker.tasks.sync_calendar_feeds",
        "schedule": crontab(minute=40, hour="*/6"),  # 6시간마다: 일정 구독 주소(ICS) 다시 읽기 (요금제 개편 H-4)
        "options": {"queue": "process"},
    },
    "push-live-activities": {
        "task": "worker.tasks.push_live_activities",
        "schedule": crontab(minute="2-59/5"),  # 5분마다(+2분): 다이내믹 아일랜드. APNS_* 없으면 바로 끝남
        "options": {"queue": "process"},
    },
    "reconcile-delivery-logs": {
        "task": "worker.tasks.reconcile_delivery_logs",
        "schedule": crontab(minute=0, hour=4),  # 매일 04:00 UTC
        "options": {"queue": "process"},
    },
    # ── Sprint 3: Trial 넛지 ──
    "send-trial-nudges": {
        "task": "worker.tasks.send_trial_nudges",
        "schedule": crontab(minute=0, hour=9),  # 매일 09:00 UTC = KST 18:00
        "options": {"queue": "process"},
    },
    # ── 만료 후 전환 오퍼 ──
    "send-expired-trial-offers": {
        "task": "worker.tasks.send_expired_trial_offers",
        "schedule": crontab(minute=0, hour=10),  # 매일 10:00 UTC = KST 19:00
        "options": {"queue": "process"},
    },
    # ── Admin Ops v0.9 ──
    "snapshot-weekly-kpi": {
        "task": "worker.tasks.snapshot_weekly_kpi",
        "schedule": crontab(minute=5, hour=15, day_of_week=0),  # Sun 15:05 UTC = Mon 00:05 KST
        "options": {"queue": "process"},
    },
    "aggregate-link-clicks": {
        "task": "worker.tasks.aggregate_link_clicks",
        "schedule": crontab(minute=0, hour="*/1"),  # 매 1시간
        "options": {"queue": "process"},
    },
    # ── SNS 자동 포스팅 ──
    "generate-daily-social": {
        "task": "worker.tasks.generate_daily_social",
        "schedule": crontab(minute=0, hour=0),  # 매일 00:00 UTC = KST 09:00
        "options": {"queue": "process"},
    },
    "generate-kscore-social": {
        "task": "worker.tasks.generate_kscore_social",
        "schedule": crontab(minute="*/30"),  # 30분마다 (부하 분산)
        "options": {"queue": "process"},
    },
    "generate-weekly-social": {
        "task": "worker.tasks.generate_weekly_social",
        "schedule": crontab(minute=0, hour=0, day_of_week=1),  # 매주 월요일
        "options": {"queue": "process"},
    },
    "publish-approved-social": {
        "task": "worker.tasks.publish_approved_social",
        "schedule": crontab(minute="*/15"),  # 15분마다 approved 상태 게시물 발행
        "options": {"queue": "process"},
    },
    # ── SNS 운영 리포트 ──
    "send-daily-social-report": {
        "task": "worker.tasks.send_daily_social_report",
        "schedule": crontab(minute=0, hour=23),  # 매일 23:00 UTC = KST 08:00
        "options": {"queue": "process"},
    },
    "send-weekly-social-report": {
        "task": "worker.tasks.send_weekly_social_report",
        "schedule": crontab(minute=0, hour=23, day_of_week=0),  # 매주 일요일 23:00 UTC
        "options": {"queue": "process"},
    },
    "send-daily-metrics-to-bosskit": {
        "task": "worker.tasks.send_daily_metrics_to_bosskit",
        "schedule": crontab(minute=30, hour=23),  # 매일 23:30 UTC = KST 08:30 (월매출 집계와 같은 날)
        "options": {"queue": "process"},
    },
    # ── 서비스 모니터링 ──
    "monitor-service-health": {
        "task": "worker.tasks.monitor_service_health",
        "schedule": crontab(minute="3,18,33,48"),  # 15분마다 (+3분 오프셋)
        "options": {"queue": "process"},
    },
    # ── P1 파이프라인 품질 ──
    "evaluate-source-reliability": {
        "task": "worker.tasks.evaluate_source_reliability",
        "schedule": crontab(minute=30, hour=15, day_of_week=0),  # Sun 15:30 UTC = Mon 00:30 KST
        "options": {"queue": "process"},
    },
    "detect-severity-outliers": {
        "task": "worker.tasks.detect_severity_outliers",
        "schedule": crontab(minute=0, hour=5),  # 매일 05:00 UTC = KST 14:00
        "options": {"queue": "process"},
    },
    "cleanup-brief-subscribers": {
        "task": "worker.tasks.cleanup_brief_subscribers",
        "schedule": crontab(minute=20, hour=6),  # 매일 06:20 UTC — 개인정보처리방침 13조 보유기간
        "options": {"queue": "process"},
    },
    "deactivate-stale-clusters": {
        "task": "worker.tasks.deactivate_stale_clusters",
        "schedule": crontab(minute=0, hour=6),  # 매일 06:00 UTC = KST 15:00
        "options": {"queue": "process"},
    },
    "split-oversized-clusters": {
        "task": "worker.tasks.split_oversized_clusters",
        "schedule": crontab(minute=30, hour="*/6"),  # 6시간마다
        "options": {"queue": "process"},
    },
    # ── SNS 토큰 자동 갱신 ──
    "refresh-social-tokens": {
        "task": "worker.tasks.refresh_social_tokens",
        "schedule": crontab(minute=0, hour=12, day_of_week=3),  # 매주 수요일 12:00 UTC = KST 21:00
        "options": {"queue": "process"},
    },
    # ── 일일 접속 유도 푸시 ──
    "send-daily-engagement": {
        "task": "worker.tasks.send_daily_engagement",
        "schedule": crontab(minute=5, hour=0),  # 00:05 UTC = 09:05 KST (시간 분산)
        "options": {"queue": "process"},
    },
    # ── 비활성 RSS 피드 자동 복구 ──
    "recheck-inactive-feeds": {
        "task": "worker.tasks.recheck_inactive_feeds",
        "schedule": crontab(minute=0, hour=6),  # 매일 06:00 UTC
        "options": {"queue": "collect"},
    },
    # ── 시스템 헬스체크 + 자동수정 ──
    "health-check": {
        "task": "worker.tasks.health_check",
        "schedule": crontab(minute=0, hour="*/6"),  # 6시간마다
        "options": {"queue": "process"},
    },
    # ── Intelligence Layers: 시그널 수집 + 교차검증 ──
    "collect-firms": {
        "task": "worker.tasks.collect_firms",
        "schedule": crontab(minute="*/60"),  # 1시간마다 (실행 30분 소요, 15분은 워커 영구점유)
        "options": {"queue": "collect"},
    },
    "collect-outage": {
        "task": "worker.tasks.collect_outage",
        "schedule": crontab(minute="*/30"),  # 30분마다 (IODA)
        "options": {"queue": "collect"},
    },
    # Cloudflare Radar(트래픽 이상)·OpenSky(GPS 교란) 수집은 2026-12-13 중지.
    # 둘 다 약관상 비상업 전용(Cloudflare Radar API 데이터 CC BY-NC 4.0, OpenSky 비영리 연구·교육만)이라
    # Pro 구독을 파는 이 서비스에선 쓸 수 없다. 상업 이용 계약 없이 다시 넣지 말 것.
    "collect-ucdp": {
        "task": "worker.tasks.collect_ucdp",
        "schedule": crontab(minute=0, hour=6),  # 매일 06:00 UTC
        "options": {"queue": "collect"},
    },
    "correlate-signals": {
        "task": "worker.tasks.correlate_signals",
        "schedule": crontab(minute="4,19,34,49"),  # 15분마다 (+4분 오프셋)
        "options": {"queue": "process"},
    },
    "cleanup-expired-signals": {
        "task": "worker.tasks.cleanup_expired_signals",
        "schedule": crontab(minute=0, hour="*/6"),  # 6시간마다
        "options": {"queue": "process"},
    },
    # "process-health-approvals" 제거됨 (2026-03-10)
    # telegram_bot.py의 _poll_updates()가 이미 hfix:/hskip: 콜백을 처리하므로
    # 독립 getUpdates polling은 409 Conflict만 유발함
    # ── Tier 2: 경제 데이터 수집 ──
    "collect-economic-data": {
        "task": "worker.tasks.collect_economic_data",
        "schedule": crontab(minute=0, hour=4),  # 매일 04:00 UTC = KST 13:00
        "options": {"queue": "collect"},
    },
    "collect-market-data": {
        "task": "worker.tasks.collect_market_data",
        "schedule": crontab(minute=0, hour="*/6"),  # 6시간마다
        "options": {"queue": "collect"},
    },
    # ── Tier 3: Impact Brief 사전 생성 (비용 최적화) ──
    "pregenerate-impact-briefs": {
        "task": "worker.tasks.pregenerate_impact_briefs",
        "schedule": crontab(minute=30, hour="*/12"),  # 12시간마다 (캐시 TTL 맞춤)
        "options": {"queue": "process"},
    },
    # ── Impact Summary 캐시 워밍 (25분마다) ──
    "prewarm-impact-summaries": {
        "task": "worker.tasks.prewarm_impact_summaries",
        "schedule": 25 * 60,  # 25분마다 (캐시 TTL 30분보다 빠르게)
        "options": {"queue": "process"},
    },
    # ── 주간 브리핑 (2026-09-30 통합: 옛 뉴스레터 초안·시간대별 발송·주간 리포트·PDF 대체) ──
    "weekly-edition-build": {
        "task": "worker.tasks.build_weekly_edition",
        "schedule": crontab(minute=0, hour=20, day_of_week=0),  # 일 20:00 UTC = 월 05:00 KST
        "options": {"queue": "process"},
    },
    "weekly-edition-send-ko": {
        "task": "worker.tasks.send_weekly_edition",
        "schedule": crontab(minute=0, hour=22, day_of_week=0),  # 일 22:00 UTC = 월 07:00 KST
        "args": ["ko"],
        "options": {"queue": "process"},
    },
    "weekly-edition-send-en": {
        "task": "worker.tasks.send_weekly_edition",
        "schedule": crontab(minute=0, hour=11, day_of_week=1),  # 월 11:00 UTC (영국 정오·미 동부 07시)
        "args": ["en"],
        "options": {"queue": "process"},
    },
    # ── 매일판 (Pro, 본인이 켠 사람만 · worker/daily) — 매시 정각에 돌며 그 사람 시간으로 아침 7시인 사람에게만 보낸다 ──
    #   시간대를 모르는 사람은 11:00 UTC. 주간판이 같은 날 나가는 주간판 독자는 그날 빠진다 (worker/daily/send.py)
    "daily-edition-send-due": {
        "task": "worker.tasks.send_daily_edition_due",
        "schedule": crontab(minute=0),
        "options": {"queue": "process"},
    },
    # ── Beat heartbeat ──
    "beat-heartbeat": {
        "task": "beat_heartbeat",
        "schedule": 300.0,  # 5분마다
        "options": {"queue": "process"},
    },
}

# ACLED: 2026-12 기준 데이터 요청이 매일 403(토큰은 정상)이라 0건, 유료 라이선스는 쓰지 않기로 결정 → 기본 중지.
# 접근 권한이 생겨 다시 켤 때만 ACLED_ENABLED=1 (ACLED 약관상 상업 이용 제한도 함께 확인할 것).
if os.environ.get("ACLED_ENABLED") == "1":
    app.conf.beat_schedule["collect-acled"] = {
        "task": "worker.tasks.collect_acled",
        "schedule": crontab(minute=30, hour=6),  # 매일 06:30 UTC
        "options": {"queue": "collect"},
    }


@worker_process_init.connect
def on_worker_process_init(**kwargs):
    """각 ForkPoolWorker 프로세스 시작 시 실행.

    prefork 모드에서 worker_ready는 MainProcess에서만 실행되고
    fork된 자식 프로세스(ForkPoolWorker)에는 Firebase SDK가 전달되지 않음.
    worker_process_init은 각 자식 프로세스마다 호출됨.

    # fork 안전성: 부모 프로세스의 asyncpg 연결 풀 정리
    # -------------------------------
    # ForkPoolWorker는 부모 프로세스를 fork하므로, 부모의 SQLAlchemy 비동기 엔진
    # (asyncpg 연결 포함)이 자식 프로세스에 상속됨. 자식은 새 이벤트 루프를 생성하므로
    # 부모의 연결은 이벤트 루프 불일치로 사용 불가 상태.
    # dispose()로 풀을 비워 자식이 첫 DB 요청 시 새 연결을 생성하게 함.
    # → DuplicatePreparedStatementError (pgbouncer transaction mode) 방지
    """
    import logging
    _log = logging.getLogger(__name__)

    # DB 엔진 풀 정리 (fork 안전성)
    try:
        from backend.app.core.database import engine
        engine.sync_engine.dispose()
        _log.info("worker_process_init: asyncpg 연결 풀 dispose 완료")
    except Exception as e:
        _log.warning("worker_process_init: 엔진 dispose 실패 (무시): %s", e)

    # Firebase 초기화
    from backend.app.core.firebase_init import init_firebase
    ok = init_firebase()
    if not ok:
        _log.critical(
            "Firebase 초기화 실패! FCM 알림 발송 불가. "
            "FIREBASE_SERVICE_ACCOUNT_JSON 환경변수를 확인하세요."
        )


@worker_ready.connect
def on_worker_ready(**kwargs):
    """워커 시작 시 stale lock 정리 + 긴장도·트렌딩 즉시 계산 + Telegram 봇 시작."""
    import logging as _logging
    _logger = _logging.getLogger(__name__)

    # 이전 배포에서 남은 stale lock 정리 (배포 시 프로세스 종료로 lock 해제 안 됨)
    try:
        import redis as _redis_lib
        import os
        _r = _redis_lib.from_url(
            os.getenv("REDIS_URL", os.getenv("REDIS_PRIVATE_URL", "redis://localhost:6379")),
            decode_responses=True, socket_timeout=2,
        )
        _stale_keys = ["lock:collect_rss", "lock:collect_gdelt", "lock:collect_telegram"]
        for _k in _stale_keys:
            if _r.exists(_k):
                _r.delete(_k)
                _logger.info("배포 시 stale lock 삭제: %s", _k)

        # process 큐 과부하 시 stale 태스크 퍼지 (이전 장애에서 쌓인 미처리 태스크)
        _q_len = _r.llen("process")
        if _q_len > 3000:
            _r.delete("process")
            _logger.warning(
                "배포 시 process 큐 퍼지: %d개 stale 태스크 삭제 "
                "(retry_unprocessed가 DB에서 재큐잉)",
                _q_len,
            )
    except Exception as _e:
        _logger.warning("stale lock/큐 정리 실패 (무시): %s", _e)

    app.send_task("worker.tasks.calculate_tension", queue="process")
    app.send_task("worker.tasks.calculate_trending", queue="process")

    # SNS Telegram 봇 polling 시작
    try:
        from worker.social.telegram_bot import start_polling_loop
        start_polling_loop()
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning("Telegram 봇 시작 실패 (무시): %s", e)
