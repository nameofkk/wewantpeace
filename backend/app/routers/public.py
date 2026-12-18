"""
/public/* 인증 불필요 공개 API
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Request, Response
from sqlalchemy import select, func, distinct, text, bindparam, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from backend.app.core.auth import get_db
from backend.app.core.limiter import limiter
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.normalized_event import NormalizedEvent
from backend.app.models.tension_index import TensionIndex
from backend.app.services.geo_safety import blur_point

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/site-config")
async def site_config(response: Response):
    """앱·웹이 읽는 운영 스위치 (관리 콘솔 > 설정). 인증 불필요.

    maintenance_mode: 켜지면 관리자 말고는 점검 안내만 보이게 할 것
    allow_signup: 꺼지면 새 가입 화면을 닫을 것 (서버도 새 계정 만들기를 막는다)
    notice_banner: 비어 있지 않으면 화면 맨 위 공지 띠로 보일 것
    """
    from backend.app.services.site_settings import read_site_settings

    response.headers["Cache-Control"] = "public, max-age=30"
    return await read_site_settings()


@router.get("/weekly-summary")
async def weekly_summary(
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """최근 7일 주간 요약 — 인증 불필요."""
    response.headers["Cache-Control"] = "public, max-age=1800, stale-while-revalidate=3600"

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=7)

    # TOP 10 이슈 클러스터
    top_clusters_q = await db.execute(
        select(
            IssueCluster.id,
            IssueCluster.title,
            IssueCluster.title_ko,
            IssueCluster.severity,
            IssueCluster.kscore,
            IssueCluster.event_count,
            IssueCluster.country_code,
            IssueCluster.topic,
        )
        .where(IssueCluster.severity > 0, IssueCluster.last_event_at >= cutoff)
        .order_by(IssueCluster.severity.desc(), IssueCluster.kscore.desc())
        .limit(10)
    )
    top_issues = [
        {
            "id": str(row.id),
            "title": row.title,
            "title_ko": row.title_ko,
            "severity": row.severity,
            "kscore": round(row.kscore, 2),
            "event_count": row.event_count,
            "country_code": row.country_code,
            "topic": row.topic,
        }
        for row in top_clusters_q.all()
    ]

    # 국가별 최신 긴장도 1건.
    #
    # 예전에는 row_number() OVER (PARTITION BY country_code ORDER BY time DESC)로
    # tension_index(140만 행) 전체에 윈도우 함수를 돌렸고, 그걸 top_tension과
    # crisis_countries에서 각각 한 번씩 — 즉 전수 스캔 2회 — 실행했다. 실측 50초.
    # /tension/all과 같은 방식으로 국가마다 (country_code, time DESC) 인덱스에서
    # 1행씩만 집어오고, 결과 하나를 두 용도로 재사용한다.
    from backend.app.routers.tension import DEFAULT_COUNTRIES

    latest_rows = (await db.execute(
        text(
            """
            SELECT ti.country_code, ti.raw_score, ti.tension_level
            FROM unnest(CAST(:codes AS text[])) AS c(country_code)
            CROSS JOIN LATERAL (
                SELECT t.country_code, t.raw_score, t.tension_level
                FROM tension_index t
                WHERE t.country_code = c.country_code
                ORDER BY t."time" DESC
                LIMIT 1
            ) ti
            ORDER BY ti.raw_score DESC
            """
        ).bindparams(bindparam("codes", type_=ARRAY(String))),
        {"codes": list(DEFAULT_COUNTRIES)},
    )).mappings().all()

    top_tension = [
        {
            "country_code": row["country_code"],
            "raw_score": round(row["raw_score"], 1),
            "tension_level": row["tension_level"],
        }
        for row in latest_rows[:10]
    ]

    # 통계 — 이번 주
    total_events = (await db.execute(
        select(func.count()).select_from(NormalizedEvent)
        .where(NormalizedEvent.created_at >= cutoff)
    )).scalar() or 0

    new_clusters = (await db.execute(
        select(func.count()).select_from(IssueCluster)
        .where(IssueCluster.first_event_at >= cutoff)
    )).scalar() or 0

    # 위와 같은 결과를 재사용 — 전수 스캔을 한 번 더 돌리지 않는다.
    crisis_countries = sum(1 for row in latest_rows if (row["raw_score"] or 0) >= 70)

    # 통계 — 전주 (WoW 비교용)
    prev_cutoff = cutoff - timedelta(days=7)
    prev_total_events = (await db.execute(
        select(func.count()).select_from(NormalizedEvent)
        .where(NormalizedEvent.created_at >= prev_cutoff, NormalizedEvent.created_at < cutoff)
    )).scalar() or 0

    prev_new_clusters = (await db.execute(
        select(func.count()).select_from(IssueCluster)
        .where(IssueCluster.first_event_at >= prev_cutoff, IssueCluster.first_event_at < cutoff)
    )).scalar() or 0

    return {
        "period": {"start": cutoff.isoformat(), "end": now.isoformat()},
        "top_issues": top_issues,
        "top_tension": top_tension,
        "stats": {
            "total_events": total_events,
            "new_clusters": new_clusters,
            "crisis_countries": crisis_countries,
        },
        "prev_stats": {
            "total_events": prev_total_events,
            "new_clusters": prev_new_clusters,
        },
    }


# ---------------------------------------------------------------------------
# 1) GET /public/tension/all — 전체 국가 긴장도 (최신 값)
# ---------------------------------------------------------------------------
@router.get("/tension/all")
@limiter.limit("60/minute")
async def tension_all(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """전체 국가별 최신 긴장도 — 인증 불필요."""
    response.headers["Cache-Control"] = "public, max-age=300, stale-while-revalidate=600"

    # 각 국가별 최신 레코드 1건.
    # row_number() 윈도우는 tension_index(140만 행)를 전수 스캔한다 —
    # 국가마다 (country_code, time DESC) 인덱스에서 1행씩만 집는 LATERAL로 대체.
    from backend.app.routers.tension import DEFAULT_COUNTRIES

    rows = (await db.execute(
        text(
            """
            SELECT ti.country_code, ti.raw_score, ti.tension_level,
                   ti.event_score, ti.accel_score, ti.spillover_score,
                   ti.percentile_30d, ti."time"
            FROM unnest(CAST(:codes AS text[])) AS c(country_code)
            CROSS JOIN LATERAL (
                SELECT t.country_code, t.raw_score, t.tension_level,
                       t.event_score, t.accel_score, t.spillover_score,
                       t.percentile_30d, t."time"
                FROM tension_index t
                WHERE t.country_code = c.country_code
                ORDER BY t."time" DESC
                LIMIT 1
            ) ti
            ORDER BY ti.raw_score DESC
            """
        ).bindparams(bindparam("codes", type_=ARRAY(String))),
        {"codes": list(DEFAULT_COUNTRIES)},
    )).mappings().all()

    return {
        "count": len(rows),
        "data": [
            {
                "country_code": r["country_code"],
                "raw_score": round(r["raw_score"], 2),
                "tension_level": r["tension_level"],
                "event_score": round(r["event_score"], 2) if r["event_score"] else 0,
                "accel_score": round(r["accel_score"], 2) if r["accel_score"] else 0,
                "spillover_score": round(r["spillover_score"], 2) if r["spillover_score"] else 0,
                "percentile_30d": round(r["percentile_30d"], 2) if r["percentile_30d"] else 0,
                "updated_at": r["time"].isoformat(),
            }
            for r in rows
        ],
    }


# ---------------------------------------------------------------------------
# 2) GET /public/tension/{country_code} — 개별 국가 긴장도 + 히스토리
# ---------------------------------------------------------------------------
@router.get("/tension/{country_code}")
@limiter.limit("60/minute")
async def tension_by_country(
    country_code: str,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """개별 국가 긴장도 최신 값 + 최근 30일 히스토리 — 인증 불필요."""
    response.headers["Cache-Control"] = "public, max-age=300, stale-while-revalidate=600"

    cc = country_code.upper()
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)

    # 최근 30일 히스토리 (시간순)
    history_q = await db.execute(
        select(
            TensionIndex.time,
            TensionIndex.raw_score,
            TensionIndex.tension_level,
            TensionIndex.event_score,
            TensionIndex.accel_score,
            TensionIndex.spillover_score,
            TensionIndex.percentile_30d,
        )
        .where(TensionIndex.country_code == cc, TensionIndex.time >= cutoff)
        .order_by(TensionIndex.time.asc())
    )
    history_rows = history_q.all()

    if not history_rows:
        return {"country_code": cc, "latest": None, "history": []}

    latest = history_rows[-1]

    return {
        "country_code": cc,
        "latest": {
            "raw_score": round(latest.raw_score, 2),
            "tension_level": latest.tension_level,
            "event_score": round(latest.event_score, 2) if latest.event_score else 0,
            "accel_score": round(latest.accel_score, 2) if latest.accel_score else 0,
            "spillover_score": round(latest.spillover_score, 2) if latest.spillover_score else 0,
            "percentile_30d": round(latest.percentile_30d, 2) if latest.percentile_30d else 0,
            "updated_at": latest.time.isoformat(),
        },
        "history": [
            {
                "time": r.time.isoformat(),
                "raw_score": round(r.raw_score, 2),
                "tension_level": r.tension_level,
            }
            for r in history_rows
        ],
    }


# ---------------------------------------------------------------------------
# 3) GET /public/trending/top — 상위 20개 트렌딩 이슈
# ---------------------------------------------------------------------------
@router.get("/trending/top")
@limiter.limit("60/minute")
async def trending_top(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """상위 20개 트렌딩 이슈 (kscore 내림차순) — 인증 불필요."""
    response.headers["Cache-Control"] = "public, max-age=300, stale-while-revalidate=600"

    # 48시간 이상 업데이트 없는 클러스터 제외 (stale 이슈 필터)
    cutoff_48h = datetime.now(timezone.utc) - timedelta(hours=48)
    rows_q = await db.execute(
        select(
            IssueCluster.id,
            IssueCluster.title,
            IssueCluster.title_ko,
            IssueCluster.severity,
            IssueCluster.kscore,
            IssueCluster.event_count,
            IssueCluster.country_code,
            IssueCluster.topic,
            IssueCluster.lat,
            IssueCluster.lon,
            IssueCluster.last_event_at,
            IssueCluster.image_url,
        )
        .where(
            IssueCluster.is_active.is_(True),
            IssueCluster.severity > 0,
            IssueCluster.last_event_at >= cutoff_48h,
        )
        .order_by(IssueCluster.kscore.desc())
        .limit(20)
    )
    rows = rows_q.all()

    return {
        "count": len(rows),
        "data": [
            {
                "id": str(r.id),
                "title": r.title,
                "title_ko": r.title_ko,
                "severity": r.severity,
                "kscore": round(r.kscore, 2),
                "event_count": r.event_count,
                "country_code": r.country_code,
                "topic": r.topic,
                "lat": p.lat,
                "lon": p.lon,
                "location_precision_km": p.precision_km,
                "is_spike": False,  # v7: deprecated
                "last_event_at": r.last_event_at.isoformat() if r.last_event_at else None,
                "image_url": r.image_url,
            }
            for r, p in (
                (r, blur_point(r.lat, r.lon, r.topic, r.last_event_at)) for r in rows
            )
        ],
    }


# ---------------------------------------------------------------------------
# 4) GET /public/countries — 데이터가 존재하는 국가 목록
# ---------------------------------------------------------------------------
@router.get("/countries")
@limiter.limit("60/minute")
async def countries_list(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """데이터가 존재하는 국가 코드 목록 — 인증 불필요."""
    response.headers["Cache-Control"] = "public, max-age=3600, stale-while-revalidate=7200"

    # tension_index와 issue_clusters에서 고유 국가 코드 수집
    tension_cc = (await db.execute(
        select(distinct(TensionIndex.country_code))
    )).scalars().all()

    cluster_cc = (await db.execute(
        select(distinct(IssueCluster.country_code))
        .where(IssueCluster.is_active.is_(True))
    )).scalars().all()

    # country_code 가 NULL 인 클러스터가 섞여 정렬에서 TypeError → 매 요청 500 이었다
    all_codes = sorted(c for c in set(tension_cc) | set(cluster_cc) if c)

    return {
        "count": len(all_codes),
        "data": all_codes,
    }


# ---------------------------------------------------------------------------
# 5) GET /public/stats — 플랫폼 통계
# ---------------------------------------------------------------------------
@router.get("/stats")
@limiter.limit("60/minute")
async def platform_stats(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """플랫폼 전체 통계 — 인증 불필요."""
    response.headers["Cache-Control"] = "public, max-age=600, stale-while-revalidate=1200"

    now = datetime.now(timezone.utc)
    cutoff_24h = now - timedelta(hours=24)
    cutoff_7d = now - timedelta(days=7)

    # 전체 이벤트 수 — pg_class 통계 추정치 사용 (풀스캔 금지: Disk IO 과다 소비 원인)
    # reltuples는 ANALYZE 기준 근사치이므로 ±수% 오차 허용
    _reltuples = (await db.execute(
        text("SELECT reltuples::bigint FROM pg_class WHERE relname = 'normalized_events'")
    )).scalar()
    total_events = max(0, int(_reltuples or 0))

    # 최근 24시간 이벤트 수 — created_at 인덱스 활용 범위 스캔
    events_24h = (await db.execute(
        select(func.count()).select_from(NormalizedEvent)
        .where(NormalizedEvent.created_at >= cutoff_24h)
    )).scalar() or 0

    # 활성 클러스터 수
    active_clusters = (await db.execute(
        select(func.count()).select_from(IssueCluster)
        .where(IssueCluster.is_active.is_(True), IssueCluster.severity > 0)
    )).scalar() or 0

    # 모니터링 국가 수
    monitored_countries = (await db.execute(
        select(func.count(distinct(TensionIndex.country_code)))
    )).scalar() or 0

    # 최근 7일 새 클러스터 수
    new_clusters_7d = (await db.execute(
        select(func.count()).select_from(IssueCluster)
        .where(IssueCluster.first_event_at >= cutoff_7d)
    )).scalar() or 0

    return {
        "total_events": total_events,
        "events_24h": events_24h,
        "active_clusters": active_clusters,
        "monitored_countries": monitored_countries,
        "new_clusters_7d": new_clusters_7d,
        "updated_at": now.isoformat(),
    }
