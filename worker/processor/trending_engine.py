"""
TrendingEngine: KScore 기반 트렌딩 키워드 계산.

KScore (v6, 0-10 스케일):
  raw = 0.30*velocity_norm + 0.10*quality + 0.30*severity_norm + 0.30*spread
  KScore = raw × KSCORE_SCALE(10) × decay

  v6 변경: severity 지배력 완화(40→30%), velocity/spread 강화(25→30%, 20→30%)
  이벤트가 축적되고 다출처 확인된 사건이 정당한 점수를 받도록 재조정.
  시간감쇠: λ=0.025(반감기 28h), floor=0.30

  UI 임계값: 안정(<2) / 주의(2-4) / 경계(4-6) / 심각(6-8) / 극심(8+)

포함 조건: KScore >= calibration.KSCORE_MIN
결과를 trending_keywords 테이블에 UPSERT.
모든 튜닝 가능한 상수는 calibration.py에서 관리.
"""
import logging
import math
import re
import uuid as uuid_lib
from datetime import datetime, timezone, timedelta
from typing import Optional

from sqlalchemy import select, delete, func, text as sa_text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.trending_keyword import TrendingKeyword
from worker.processor.calibration import (
    VELOCITY_CAP,
    VELOCITY_EXPONENT,
    SPIKE_FACTOR,
    SPREAD_SATURATION,
    KSCORE_MIN,
    KSCORE_SCALE,
    TRENDING_LIMIT,
    KSCORE_VALID_MINUTES,
    DECAY_LAMBDA,
    DECAY_FLOOR,
)

logger = logging.getLogger(__name__)

# 모듈 수준 alias (하위 호환 및 가독성)
VALID_MINUTES = KSCORE_VALID_MINUTES


def _calc_kscore(
    event_count: int,
    is_spike: bool,
    confidence: float,
    severity: int,
    independent_sources: int,
    source_tiers: list[str],
    age_hours: float = 0.0,
) -> tuple[float, float]:
    """
    KScore 계산 (v6) — 0~10 스케일.

    모든 컴포넌트를 0~1 정규화 후 가중합산, × KSCORE_SCALE(10) × decay.
    KScore = (0.30*velocity + 0.10*quality + 0.30*severity + 0.30*spread) × 10 × decay

    v6 변경: severity 40→30%, velocity 25→30%, spread 20→30%, quality 15→10%
    - 이벤트 축적(velocity)과 독립출처(spread) 보상 강화
    - severity만으로 등급이 결정되는 지배 현상 해소

    시간감쇠: decay = max(0.30, exp(-0.025 × age_hours))
    - 반감기 28시간 (v5: 17시간)
    - 48시간 후에도 30% 유지 (v5: 15%)

    UI 임계값: 안정(<2) / 주의(2-4) / 경계(4-6) / 심각(6-8) / 극심(8+)

    Returns:
        (kscore, raw_score): kscore=decay 적용 후, raw_score=decay 전 (0-10)
    """
    k10 = max(1, event_count)

    # v7: SPIKE_FACTOR 비활성화 (1.0 고정, is_spike 파라미터는 호환성용 유지)
    sf = 1.0
    # v4: velocity를 0~1 정규화 (기존: 1.0~6.0 비정규화 → 63% 지배 버그)
    velocity_raw = min(VELOCITY_CAP, (k10 ** VELOCITY_EXPONENT) * sf)
    velocity_norm = velocity_raw / VELOCITY_CAP

    # quality: confidence + tier 보너스
    tier_bonus = sum(
        0.05 if t == "A" else 0.03 if t == "B" else 0.01
        for t in source_tiers
    )
    quality = min(1.0, confidence + tier_bonus)

    severity_norm = severity / 100.0

    # spread: 독립출처 수 기반 (최대 1.0, calibration.SPREAD_SATURATION 기준)
    spread = min(1.0, independent_sources / float(SPREAD_SATURATION))

    raw = (
        0.30 * velocity_norm
        + 0.10 * quality
        + 0.30 * severity_norm
        + 0.30 * spread
    )
    raw_score = round(raw * KSCORE_SCALE, 2)          # decay 전 (0-10)
    decay = max(DECAY_FLOOR, math.exp(-DECAY_LAMBDA * age_hours))
    return round(raw_score * decay, 2), raw_score      # (kscore, raw_score)


async def calculate_global_trending(db: AsyncSession) -> list[dict]:
    """
    최근 60분 IssueCluster에서 KScore 상위 20개 계산.
    trending_keywords 테이블에 저장 후 결과 반환.
    """
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=48)  # 48시간 윈도우 (KScore 계산 범위)

    # 최근 48시간 활성 클러스터 조회 (severity > 0: 비활성 노이즈 제외)
    result = await db.execute(
        select(IssueCluster)
        .where(
            IssueCluster.last_event_at >= cutoff,
            IssueCluster.severity > 0,
        )
        .order_by(IssueCluster.event_count.desc())
        .limit(200)
    )
    clusters = result.scalars().all()

    if not clusters:
        return []

    # ── 독립출처 수 정확히 계산 (source_channel 기반) ────────────────────
    await _sync_independent_sources(db, clusters)

    # ── 쓰레기 제목 자동 수정 ──────────────────────────────────────────────
    await _fix_junk_titles(db, clusters)

    # KScore 계산
    scored = []
    for c in clusters:
        age_hours = (now - c.last_event_at).total_seconds() / 3600 if c.last_event_at else 0.0
        kscore, raw_score = _calc_kscore(
            event_count=c.event_count,
            is_spike=c.is_spike,
            confidence=c.confidence,
            severity=c.severity,
            independent_sources=c.independent_sources,
            source_tiers=c.source_tiers or [],
            age_hours=age_hours,
        )
        # v7: 포함 조건 — KSCORE_MIN 이상만 (스파이크 무조건 포함 제거)
        if kscore < KSCORE_MIN:
            continue

        scored.append({
            "cluster_id": str(c.id),
            "keyword": c.title,
            "keyword_ko": c.title_ko,
            "kscore": kscore,
            "raw_score": raw_score,
            "topic": c.topic,
            "country_codes": [c.country_code] if c.country_code else [],
            "is_spike": False,
            "severity": c.severity,
            "event_count": c.event_count,
            "k10": c.event_count,
            "reason": _make_reason(c, kscore),
        })

    scored.sort(key=lambda x: x["kscore"], reverse=True)
    top = scored[:TRENDING_LIMIT]

    # trending_keywords 테이블: 상위 TRENDING_LIMIT(30)개만 저장하여 DB bloat 방지
    # issue_clusters.kscore는 전체 scored에서 갱신 (아래 별도 처리)
    valid_until = now + timedelta(minutes=VALID_MINUTES)

    for item in top:
        kw = TrendingKeyword(
            keyword=item["keyword"],
            keyword_ko=item.get("keyword_ko"),
            normalized_kw=item["keyword"].lower(),
            kscore=item["kscore"],
            raw_score=item.get("raw_score", 0.0),
            topic=item["topic"],
            country_codes=item["country_codes"],
            cluster_ids=[uuid_lib.UUID(item["cluster_id"])],
            event_count=item.get("event_count", 0),
            severity=item.get("severity", 0),
            is_spike=item.get("is_spike", False),
            scope="global",
            calculated_at=now,
            valid_until=valid_until,
        )
        db.add(kw)

    # 히스토리 보관: 90일 이전 레코드 삭제 + 시간별 중복 제거
    # Pro+ 사용자가 90일 KScore 히스토리를 조회할 수 있어야 함.
    history_cutoff = now - timedelta(days=91)
    await db.flush()
    # 1) 90일 이전 삭제
    await db.execute(
        delete(TrendingKeyword).where(
            TrendingKeyword.calculated_at < history_cutoff,
        )
    )
    # 2) 7일 이상 된 엔트리 중 시간별 1개만 남기고 정리 (bloat 방지)
    #    최근 7일은 원본 유지 (5분 간격, 긴장도 히스토리와 동일 해상도)
    seven_days_ago = now - timedelta(days=7)
    await db.execute(
        sa_text("""
            DELETE FROM trending_keywords
            WHERE id NOT IN (
                SELECT DISTINCT ON (normalized_kw, DATE_TRUNC('hour', calculated_at)) id
                FROM trending_keywords
                WHERE calculated_at < :cutoff
                ORDER BY normalized_kw, DATE_TRUNC('hour', calculated_at), calculated_at DESC
            )
            AND calculated_at < :cutoff
        """),
        {"cutoff": seven_days_ago},
    )

    # issue_clusters.kscore 업데이트:
    # 1) scored 클러스터: 계산된 kscore 반영
    # 2) 평가했지만 KSCORE_MIN 미달 클러스터: kscore=0 리셋
    #    (이전에 높았다가 떨어진 클러스터가 stale 값을 유지하는 버그 방지)
    from sqlalchemy import update as sql_update
    scored_ids = {uuid_lib.UUID(item["cluster_id"]) for item in scored}
    for item in scored:
        await db.execute(
            sql_update(IssueCluster)
            .where(IssueCluster.id == uuid_lib.UUID(item["cluster_id"]))
            .values(kscore=item["kscore"])
        )
    for c in clusters:
        if c.id not in scored_ids:
            await db.execute(
                sql_update(IssueCluster)
                .where(IssueCluster.id == c.id)
                .values(kscore=0.0)
            )

    # 소규모 클러스터 병합은 tasks.py calculate_trending에서 별도 실행 (여기서 중복 호출하지 않음)

    logger.info("트렌딩 계산 완료: 클러스터 %d개 → scored %d개 (top %d개)", len(clusters), len(scored), len(top))
    return top


def _count_independent_by_owner(rows) -> dict:
    """(cluster_id, source_channel_id, feed_url) 행들 → cluster_id 별 독립 출처 수.

    같은 회사가 운영하는 여러 채널(예: RFE/RL 의 Radio Svoboda·Current Time·라디오 파르다)은
    한 곳으로 센다. 회사 묶음은 backend/app/services/source_terms.py owner_key 가 정한다.
    source_channel_id 가 없는 행은 세지 않지만, 클러스터는 0 으로 남긴다(예전 COUNT DISTINCT 와 같은 동작).
    """
    from backend.app.services.source_terms import owner_key

    owners: dict = {}
    for cluster_id, channel_id, feed_url in rows:
        bucket = owners.setdefault(cluster_id, set())
        if channel_id is None:
            continue
        bucket.add(owner_key(feed_url) or f"channel:{channel_id}")
    return {cid: len(b) for cid, b in owners.items()}


async def _sync_independent_sources(db: AsyncSession, clusters: list[IssueCluster]) -> None:
    """각 클러스터의 실제 독립출처 수(distinct source_channel, 같은 회사 채널은 하나로)를 계산하여 동기화."""
    cluster_ids = [c.id for c in clusters]
    if not cluster_ids:
        return

    # 배치로 조회: cluster_id별 source_channel 과 피드 주소
    result = await db.execute(
        sa_text("""
            SELECT DISTINCT ce.cluster_id, re.source_channel_id, sc.feed_url
            FROM cluster_events ce
            JOIN normalized_events ne ON ne.id = ce.event_id
            JOIN raw_events re ON re.id = ne.raw_event_id
            LEFT JOIN source_channels sc ON sc.id = re.source_channel_id
            WHERE ce.cluster_id = ANY(:ids)
        """),
        {"ids": cluster_ids},
    )
    src_map = _count_independent_by_owner(result.fetchall())

    updated = 0
    for c in clusters:
        actual = src_map.get(c.id, 1)
        if c.independent_sources != actual:
            c.independent_sources = actual
            updated += 1

    if updated:
        logger.info("독립출처 수 동기화: %d개 클러스터 업데이트", updated)


def _is_junk_title(title: str) -> bool:
    """Lazy wrapper — 순환 import 방지."""
    from worker.processor.clusterer import _is_junk_title as _junk
    return _junk(title)


def _translate_cached(title: str) -> str | None:
    """Google Translate 직접 호출을 없애고 normalizer.py의 Redis 서킷브레이커·
    페이싱·캐시가 적용된 _translate_to_korean으로 통일 — 예전엔 여기가
    독립적으로 Google에 호출을 쏴서 normalizer.py의 차단 상태를 몰랐다."""
    from worker.processor.normalizer import _translate_to_korean
    result = _translate_to_korean(title)
    return result[:70] if result else None


async def _fix_junk_titles(db: AsyncSession, clusters: list[IssueCluster]) -> None:
    """트렌딩 계산 시 쓰레기 제목 클러스터를 이벤트에서 좋은 제목으로 교체."""
    fixed = 0
    for c in clusters:
        if not _is_junk_title(c.title):
            continue

        # 같은 토픽+국가+시간범위의 이벤트에서 좋은 제목 찾기
        if c.country_code:
            ev_result = await db.execute(
                sa_text("""
                    SELECT title FROM normalized_events
                    WHERE topic = :topic AND country_code = :cc
                      AND event_time BETWEEN :ws AND :we
                    ORDER BY severity DESC, confidence DESC
                    LIMIT 20
                """),
                {"topic": c.topic, "cc": c.country_code,
                 "ws": c.window_start, "we": c.window_end},
            )
        else:
            ev_result = await db.execute(
                sa_text("""
                    SELECT title FROM normalized_events
                    WHERE topic = :topic
                      AND event_time BETWEEN :ws AND :we
                    ORDER BY severity DESC, confidence DESC
                    LIMIT 20
                """),
                {"topic": c.topic,
                 "ws": c.window_start, "we": c.window_end},
            )
        events = ev_result.fetchall()

        best = None
        for ev in events:
            if not _is_junk_title(ev[0]) and len(ev[0]) > len(best or ""):
                best = ev[0]

        if not best:
            continue

        c.title = best
        c.title_ko = _translate_cached(best)
        fixed += 1

    if fixed:
        logger.info("쓰레기 제목 %d개 자동 수정", fixed)


def _make_reason(cluster: IssueCluster, kscore: float) -> str:
    """'왜 뜸?' 설명 문자열 생성."""
    if cluster.independent_sources >= 3:
        return f"{cluster.independent_sources}개 독립출처 동시 보도 (KScore {kscore:.1f})"
    return f"60분간 {cluster.event_count}개 이벤트 (KScore {kscore:.1f})"
