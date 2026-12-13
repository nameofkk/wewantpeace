"""
GET /tension/rank           — 나라별 긴장도 순위 + 30일 변화 (점수 숫자는 내보내지 않음)
GET /tension/rank/{code}    — 한 나라의 순위 + 30일 변화

왜 따로 만들었나
----------------
0~100 긴장도 점수는 주요 분쟁국이 전부 100 에 붙어 있어 어디가 더 심한지 구분이 안 되고,
조용한 나라는 하루에 ±50 씩 출렁여 소음처럼 보였다. 그래서 화면에서는 점수를 숨기고
"상대 순위"와 "30일 전과 비교한 방향"만 보여 주기로 했다 (피벗 PRD, 결정 2).

계산법 (화면의 '계산법' 페이지에 그대로 옮길 수 있게 적어 둔다)
------------------------------------------------------------------
1. 하루 대표값: 지금 시각에서 하루씩 거슬러 올라가며, 각 24시간 구간의 마지막
   tension_index 값 1개를 그날 대표값으로 쓴다 (최근 37일치).
2. 7일 평균: 순위는 하루 값이 아니라 최근 7일 대표값의 평균으로 정한다.
   하루짜리 출렁임(소음)이 순위를 흔들지 않게 하려는 것. 7일 중 3일 이상 값이 있어야 순위에 든다.
3. 동점 깨기: 7일 평균이 같으면(대표적으로 여러 나라가 100 에 붙은 경우) 같은 7일 동안
   그 나라 이슈 묶음의 무게 합 Σ severity×confidence×log2(1+event_count) 가 큰 쪽이 위다.
   이 값은 100 상한이 없어서 100 에 몰린 나라들 사이의 차이를 드러낸다.
   둘 다 같으면 같은 순위를 준다 (1, 2, 2, 4 …).
4. 30일 변화: 30일 전 시점에서 같은 방법으로 낸 순위와 비교한다.
   rank_change = 30일 전 순위 − 지금 순위 (양수 = 위로 올라감 = 상대적으로 더 긴장).
5. 방향(direction): 7일 평균이 30일 전 7일 평균보다 DIRECTION_THRESHOLD 이상 오르면
   "worse", 그만큼 내리면 "ease", 그 사이면 "flat". 순위만으로 방향을 정하면 아래쪽 조용한
   나라들이 몇 계단씩 오르내리는 것도 '악화'로 보이므로 점수 차이 기준을 쓴다.

점수(raw_score, percentile 등)는 응답에 넣지 않는다. 기존 /tension/* API 는 그대로 둔다.

성능
----
tension_index 는 140만 행이라 범위 집계를 하면 느리다 (tension.py 주석 참고).
나라 × 37일마다 (country_code, time DESC) 인덱스로 1행씩만 집어오는 LATERAL 조회를 쓰고,
결과 전체를 Redis 에 10분 캐시한다 (긴장도 계산 주기는 15분).
"""
from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel
from sqlalchemy import String, bindparam, select, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_db
from backend.app.core.limiter import limiter
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.tension_index import TensionIndex
from backend.app.routers.tension import DEFAULT_COUNTRIES

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/tension", tags=["tension"])

# ── 튜닝 상수 ────────────────────────────────────────────────────────────────
WINDOW_DAYS = 7            # 순위를 낼 때 평균하는 날 수
MIN_SAMPLES = 3            # 7일 중 이만큼 값이 있어야 순위에 든다
COMPARE_DAYS = 30          # "30일 변화"의 비교 거리
HISTORY_DAYS = COMPARE_DAYS + 1          # rank_history 길이 (30일 전 ~ 오늘)
SAMPLE_DAYS = COMPARE_DAYS + WINDOW_DAYS  # 하루 대표값을 모으는 날 수 (37)
DIRECTION_THRESHOLD = 10.0  # 7일 평균이 이만큼 움직여야 worse/ease (하루 +50 출렁임은 7일 평균 +7 이라 안 걸림)
CACHE_KEY = "tension:rank:v1"
CACHE_TTL = 600

Direction = Literal["worse", "ease", "flat"]


# ── 응답 스키마 ──────────────────────────────────────────────────────────────

class TensionRankItem(BaseModel):
    country_code: str
    rank: int
    rank_30d_ago: Optional[int] = None
    rank_change: Optional[int] = None        # 양수 = 순위가 올라감(더 긴장)
    direction: Direction
    rank_history: list[Optional[int]]        # 30일 전 → 오늘, 하루 1개 (31개). 순위 밖이면 null


class TensionRankOut(BaseModel):
    updated_at: str                          # 가장 최근 긴장도 계산 시각 (UTC ISO)
    total: int                               # 순위에 든 나라 수
    window_days: int = WINDOW_DAYS
    compare_days: int = COMPARE_DAYS
    items: list[TensionRankItem]


# ── 순수 계산 (DB 없이 테스트 가능) ───────────────────────────────────────────

@dataclass
class _Window:
    mean: float
    weight: float


def _window(
    samples: dict[int, float], weights: dict[int, float], end_day: int,
) -> Optional[_Window]:
    """end_day 일 전에 끝나는 7일 창의 평균·무게. 값이 모자라면 None."""
    days = range(end_day, end_day + WINDOW_DAYS)
    vals = [samples[d] for d in days if d in samples]
    if len(vals) < MIN_SAMPLES:
        return None
    return _Window(
        mean=round(sum(vals) / len(vals), 1),
        weight=sum(weights.get(d, 0.0) for d in days),
    )


def _rank_on(
    samples: dict[str, dict[int, float]],
    weights: dict[str, dict[int, float]],
    end_day: int,
) -> tuple[dict[str, int], dict[str, _Window]]:
    """end_day 일 전 기준 순위. 완전 동점이면 같은 순위 (1,2,2,4)."""
    wins: dict[str, _Window] = {}
    for cc, s in samples.items():
        w = _window(s, weights.get(cc, {}), end_day)
        if w is not None:
            wins[cc] = w
    order = sorted(wins, key=lambda cc: (-wins[cc].mean, -round(wins[cc].weight, 3), cc))
    ranks: dict[str, int] = {}
    prev_key = None
    for i, cc in enumerate(order):
        key = (wins[cc].mean, round(wins[cc].weight, 3))
        ranks[cc] = ranks[order[i - 1]] if key == prev_key else i + 1
        prev_key = key
    return ranks, wins


def compute_ranking(
    samples: dict[str, dict[int, float]],
    weights: dict[str, dict[int, float]],
) -> list[TensionRankItem]:
    """
    samples: {나라: {며칠 전(0=오늘): 그날 대표 긴장도}}
    weights: {나라: {며칠 전: 그날 이슈 묶음 무게 합}}
    """
    ranks_by_day: list[dict[str, int]] = []
    wins_now: dict[str, _Window] = {}
    wins_past: dict[str, _Window] = {}
    for d in range(HISTORY_DAYS):
        ranks, wins = _rank_on(samples, weights, d)
        ranks_by_day.append(ranks)
        if d == 0:
            wins_now = wins
        elif d == COMPARE_DAYS:
            wins_past = wins

    now_ranks = ranks_by_day[0]
    past_ranks = ranks_by_day[COMPARE_DAYS]
    items: list[TensionRankItem] = []
    for cc in sorted(now_ranks, key=lambda c: (now_ranks[c], c)):
        past = past_ranks.get(cc)
        direction: Direction = "flat"
        if cc in wins_past:
            delta = wins_now[cc].mean - wins_past[cc].mean
            if delta >= DIRECTION_THRESHOLD:
                direction = "worse"
            elif delta <= -DIRECTION_THRESHOLD:
                direction = "ease"
        items.append(TensionRankItem(
            country_code=cc,
            rank=now_ranks[cc],
            rank_30d_ago=past,
            rank_change=(past - now_ranks[cc]) if past is not None else None,
            direction=direction,
            rank_history=[ranks_by_day[d].get(cc) for d in range(COMPARE_DAYS, -1, -1)],
        ))
    return items


# ── DB 조회 ──────────────────────────────────────────────────────────────────

def _is_pg(db: AsyncSession) -> bool:
    try:
        return db.get_bind().dialect.name == "postgresql"
    except Exception:
        return False


def _cluster_weight(severity: float, confidence: float, event_count: int) -> float:
    # worker/processor/tension_calculator.py::_calc_raw_total 과 같은 식
    return severity * confidence * math.log2(1.0 + (event_count or 0))


async def _load_samples(
    db: AsyncSession, codes: list[str], now: datetime,
) -> dict[str, dict[int, float]]:
    out: dict[str, dict[int, float]] = {}
    if _is_pg(db):
        stmt = text(
            """
            SELECT c.country_code, g.n AS day, s.raw_score
            FROM unnest(CAST(:codes AS text[])) AS c(country_code)
            CROSS JOIN generate_series(0, :last_day) AS g(n)
            CROSS JOIN LATERAL (
                SELECT t.raw_score
                FROM tension_index t
                WHERE t.country_code = c.country_code
                  AND t."time" <= CAST(:now AS timestamptz) - g.n * INTERVAL '1 day'
                  AND t."time" >  CAST(:now AS timestamptz) - (g.n + 1) * INTERVAL '1 day'
                ORDER BY t."time" DESC
                LIMIT 1
            ) s
            """
        ).bindparams(bindparam("codes", type_=ARRAY(String)))
        rows = (await db.execute(
            stmt, {"codes": list(codes), "last_day": SAMPLE_DAYS - 1, "now": now},
        )).all()
        for cc, day, score in rows:
            out.setdefault(cc, {})[int(day)] = float(score or 0.0)
        return out

    # SQLite(테스트): 데이터가 작으니 범위를 통째로 읽어 파이썬에서 고른다
    since = now - timedelta(days=SAMPLE_DAYS)
    rows = (await db.execute(
        select(TensionIndex.country_code, TensionIndex.time, TensionIndex.raw_score)
        .where(
            TensionIndex.country_code.in_(codes),
            TensionIndex.time > since,
            TensionIndex.time <= now,
        )
        .order_by(TensionIndex.time.asc())
    )).all()
    for cc, t, score in rows:
        if t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
        day = int((now - t) / timedelta(days=1))
        if (now - t) % timedelta(days=1) == timedelta(0) and day > 0:
            day -= 1  # 경계 시각은 앞 구간(더 최근 날)에 넣는다: PG 쿼리의 '<=' 와 맞춤
        if 0 <= day < SAMPLE_DAYS:
            out.setdefault(cc, {})[day] = float(score or 0.0)  # 시간순이라 마지막 값이 남는다
    return out


async def _load_weights(
    db: AsyncSession, codes: list[str], now: datetime,
) -> dict[str, dict[int, float]]:
    since = now - timedelta(days=SAMPLE_DAYS)
    out: dict[str, dict[int, float]] = {}
    if _is_pg(db):
        stmt = text(
            """
            SELECT country_code,
                   LEAST(:last_day, FLOOR(EXTRACT(EPOCH FROM (CAST(:now AS timestamptz) - last_event_at)) / 86400))::int AS day,
                   SUM(severity * confidence * LN(1 + COALESCE(event_count, 0)) / LN(2)) AS w
            FROM issue_clusters
            WHERE country_code = ANY(CAST(:codes AS text[]))
              AND last_event_at >  CAST(:since AS timestamptz)
              AND last_event_at <= CAST(:now AS timestamptz)
            GROUP BY 1, 2
            """
        ).bindparams(bindparam("codes", type_=ARRAY(String)))
        rows = (await db.execute(
            stmt, {"codes": list(codes), "since": since, "now": now, "last_day": SAMPLE_DAYS - 1},
        )).all()
        for cc, day, w in rows:
            out.setdefault(cc, {})[int(day)] = float(w or 0.0)
        return out

    rows = (await db.execute(
        select(
            IssueCluster.country_code, IssueCluster.last_event_at,
            IssueCluster.severity, IssueCluster.confidence, IssueCluster.event_count,
        ).where(
            IssueCluster.country_code.in_(codes),
            IssueCluster.last_event_at > since,
            IssueCluster.last_event_at <= now,
        )
    )).all()
    for cc, t, sev, conf, cnt in rows:
        if t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
        day = min(SAMPLE_DAYS - 1, int((now - t) / timedelta(days=1)))
        bucket = out.setdefault(cc, {})
        bucket[day] = bucket.get(day, 0.0) + _cluster_weight(sev, conf, cnt)
    return out


async def _latest_time(db: AsyncSession) -> Optional[datetime]:
    if _is_pg(db):
        # 나라별 최신 1행을 인덱스로 집어 그중 최댓값 (전체 MAX(time) 은 하이퍼테이블 전체를 볼 수 있음)
        stmt = text(
            """
            SELECT MAX(ti."time")
            FROM unnest(CAST(:codes AS text[])) AS c(country_code)
            CROSS JOIN LATERAL (
                SELECT t."time" FROM tension_index t
                WHERE t.country_code = c.country_code
                ORDER BY t."time" DESC LIMIT 1
            ) ti
            """
        ).bindparams(bindparam("codes", type_=ARRAY(String)))
        return (await db.execute(stmt, {"codes": list(DEFAULT_COUNTRIES)})).scalar()
    q = select(TensionIndex.time).order_by(TensionIndex.time.desc()).limit(1)
    return (await db.execute(q)).scalar()


async def build_rank(db: AsyncSession, now: Optional[datetime] = None) -> TensionRankOut:
    now = now or datetime.now(timezone.utc)
    codes = list(DEFAULT_COUNTRIES)
    samples = await _load_samples(db, codes, now)
    weights = await _load_weights(db, codes, now)
    items = compute_ranking(samples, weights)
    latest = await _latest_time(db)
    if latest is not None and latest.tzinfo is None:
        latest = latest.replace(tzinfo=timezone.utc)
    return TensionRankOut(
        updated_at=(latest or now).isoformat(),
        total=len(items),
        items=items,
    )


async def _cached_rank(db: AsyncSession) -> TensionRankOut:
    redis = None
    try:
        from backend.app.core.redis import get_redis
        redis = get_redis()
        cached = await redis.get(CACHE_KEY)
        if cached:
            return TensionRankOut.model_validate(json.loads(cached))
    except Exception:
        redis = None

    out = await build_rank(db)

    if redis is not None:
        try:
            await redis.set(CACHE_KEY, out.model_dump_json(), ex=CACHE_TTL)
        except Exception:
            pass
    return out


# ── 엔드포인트 ────────────────────────────────────────────────────────────────

@router.get("/rank", response_model=TensionRankOut)
@limiter.limit("60/minute")
async def tension_rank(
    request: Request,
    response: Response,
    limit: int = Query(20, ge=1, le=len(DEFAULT_COUNTRIES), description="위에서부터 몇 나라"),
    db: AsyncSession = Depends(get_db),
):
    """나라별 긴장도 순위와 30일 변화. 점수 숫자는 넣지 않는다."""
    response.headers["Cache-Control"] = "public, max-age=300"
    out = await _cached_rank(db)
    return out.model_copy(update={"items": out.items[:limit]})


@router.get("/rank/{country_code}", response_model=TensionRankItem)
@limiter.limit("60/minute")
async def tension_rank_country(
    request: Request,
    response: Response,
    country_code: str,
    db: AsyncSession = Depends(get_db),
):
    """한 나라의 순위와 30일 변화. 순위에 없으면 404."""
    response.headers["Cache-Control"] = "public, max-age=300"
    code = country_code.upper()
    out = await _cached_rank(db)
    for item in out.items:
        if item.country_code == code:
            return item
    raise HTTPException(status_code=404, detail=f"순위 데이터 없음: {code}")
