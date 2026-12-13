"""
GET /tension/rank           — 나라별 "확인된 보도" 순위 + 30일 변화 (점수 숫자는 내보내지 않음)
GET /tension/rank/{code}    — 한 나라의 순위 + 30일 변화

왜 바꿨나 (12/13 새 화면 vs 실제 기능 전수 검토 S5)
---------------------------------------------------
화면(/v2 "How we count and rank")은 "Places are ranked by verified reporting. We do not give countries
a score." 라고 약속한다. 예전 순위는 0~100 긴장도 점수의 7일 평균이라 약속과 달랐다.
지금은 점수를 쓰지 않고 "지난 7일 동안 그 나라 소식을 확인한 독립 매체 수"로 줄 세운다.

계산법 (화면의 '계산법' 페이지에 그대로 옮길 수 있게 적어 둔다)
------------------------------------------------------------------
1. 하루 값: 그 나라의 '확인됨' 이야기(독립 매체 3곳 이상)마다 독립 매체 수를, 이야기의 마지막 기사가
   나온 날에 더한다. 사건이 아닌 기사(services/cause_relevance 가 hide 로 보는 것)는 뺀다.
   지금 살아 있는 묶음(issue_clusters)과 지난 이야기 보관함(story_archive)을 같이 본다.
2. 순위: 최근 7일 하루 값의 합이 큰 나라가 위. 합이 0 인 나라는 순위에 넣지 않는다.
   합이 같으면 같은 순위 (1, 2, 2, 4 …).
3. 옆 선(week): 최근 7일 하루 값. range_30d 는 같은 나라의 최근 30일 하루 값 중 가장 작은 값과 큰 값.
4. 30일 변화: 30일 전 시점에서 같은 방법으로 낸 순위와 비교한다.
   rank_change = 30일 전 순위 − 지금 순위 (양수 = 위로 올라감).
5. 방향(direction): 이번 7일 합을 '평소 7일'(그 앞 30일 하루 평균 × 7)과 비교한다.
   평소의 1.5배 이상이고 3곳 이상 많으면 "worse"(빨강), 평소의 2/3 이하이고 3곳 이상 적으면 "ease"(초록),
   그 사이면 "flat". 앞 30일 기록이 7일치도 안 되면(보관함을 막 채우기 시작한 때) "flat".
   빨강·초록은 보도량을 말할 뿐, 누가 옳은지를 말하지 않는다.

데이터 범위
-----------
보관함은 배포한 날부터 쌓인다. 그래서 배포 뒤 처음 37일 동안은 30일 전 순위가 비어(null) 있을 수 있다.
coverage_days 가 기록이 있는 날 수다.

성능
----
'확인됨' 이야기는 하루 수백 개라 37일치를 한 번에 읽어 파이썬에서 더한다. 결과는 Redis 에 10분 캐시.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_db
from backend.app.core.limiter import limiter
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.story_archive import StoryArchive
from backend.app.routers.tension import DEFAULT_COUNTRIES
from backend.app.services.cause_relevance import HIDE, assess_cluster

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/tension", tags=["tension"])

# ── 튜닝 상수 ────────────────────────────────────────────────────────────────
WINDOW_DAYS = 7            # 순위를 낼 때 더하는 날 수
COMPARE_DAYS = 30          # "30일 변화"의 비교 거리, 옆 선의 범위
HISTORY_DAYS = COMPARE_DAYS + 1          # rank_history 길이 (30일 전 ~ 오늘)
SAMPLE_DAYS = COMPARE_DAYS + WINDOW_DAYS  # 하루 값을 모으는 날 수 (37)
RISE_RATIO = 1.5           # 평소의 1.5배 이상이면 worse, 1/1.5 이하면 ease
MIN_DIFF = 3               # 그리고 평소보다 3곳 이상 차이 날 때만
MIN_BASE_DAYS = 7          # '평소'를 내려면 앞 30일 중 기록이 이만큼은 있어야
CACHE_KEY = "tension:rank:v2"
CACHE_TTL = 600

Direction = Literal["worse", "ease", "flat"]


# ── 응답 스키마 ──────────────────────────────────────────────────────────────

class TensionRankItem(BaseModel):
    country_code: str
    rank: int
    outlets_7d: int                          # 지난 7일 확인된 이야기의 독립 매체 수 합
    week: list[int]                          # 6일 전 → 오늘, 하루 값 7개 (옆 선)
    range_30d: Optional[list[int]] = None    # [최근 30일 하루 값 최솟값, 최댓값]
    usual_7d: Optional[float] = None         # 평소 7일 (앞 30일 하루 평균 × 7). 기록이 모자라면 null
    change_vs_usual: Optional[int] = None    # outlets_7d − usual_7d (반올림)
    rank_30d_ago: Optional[int] = None
    rank_change: Optional[int] = None        # 양수 = 순위가 올라감
    direction: Direction
    rank_history: list[Optional[int]]        # 30일 전 → 오늘, 하루 1개 (31개). 순위 밖이거나 기록 없음이면 null


class TensionRankOut(BaseModel):
    updated_at: str                          # 계산 시각 (UTC ISO)
    total: int                               # 순위에 든 나라 수
    basis: str = "verified_independent_outlets"
    window_days: int = WINDOW_DAYS
    compare_days: int = COMPARE_DAYS
    coverage_days: int = 0                   # 오늘부터 거슬러 기록이 있는 날 수 (최대 37)
    items: list[TensionRankItem]


# ── 순수 계산 (DB 없이 테스트 가능) ───────────────────────────────────────────

def _ranks(totals: dict[str, int]) -> dict[str, int]:
    """합이 큰 순. 0 은 뺀다. 같은 합은 같은 순위 (1,2,2,4)."""
    order = sorted((cc for cc, n in totals.items() if n > 0), key=lambda cc: (-totals[cc], cc))
    out: dict[str, int] = {}
    for i, cc in enumerate(order):
        out[cc] = out[order[i - 1]] if i and totals[cc] == totals[order[i - 1]] else i + 1
    return out


def compute_ranking(daily: dict[str, dict[int, int]], coverage_days: int = SAMPLE_DAYS) -> list[TensionRankItem]:
    """
    daily: {나라: {며칠 전(0=오늘): 그날 확인된 이야기의 독립 매체 수 합}}
    coverage_days: 오늘부터 거슬러 기록이 있는 날 수. 그보다 오래된 날은 '모름'으로 본다.
    """
    def total(cc: str, end: int) -> int:
        d = daily.get(cc, {})
        return sum(d.get(x, 0) for x in range(end, end + WINDOW_DAYS))

    ranks_by_day: list[dict[str, int]] = []
    for end in range(HISTORY_DAYS):
        if end + WINDOW_DAYS > coverage_days and end > 0:
            ranks_by_day.append({})  # 7일 창이 기록 밖으로 나가면 그날 순위는 모름
        else:
            ranks_by_day.append(_ranks({cc: total(cc, end) for cc in daily}))

    now_ranks = ranks_by_day[0]
    past_ranks = ranks_by_day[COMPARE_DAYS]
    known = min(coverage_days, SAMPLE_DAYS)
    items: list[TensionRankItem] = []
    for cc in sorted(now_ranks, key=lambda c: (now_ranks[c], c)):
        d = daily.get(cc, {})
        n7 = total(cc, 0)
        last30 = [d.get(x, 0) for x in range(min(COMPARE_DAYS, max(known, 1)))]
        base_days = list(range(WINDOW_DAYS, known))
        usual: Optional[float] = None
        change: Optional[int] = None
        direction: Direction = "flat"
        if len(base_days) >= MIN_BASE_DAYS:
            usual = round(sum(d.get(x, 0) for x in base_days) / len(base_days) * WINDOW_DAYS, 1)
            change = round(n7 - usual)
            if n7 >= usual * RISE_RATIO and change >= MIN_DIFF:
                direction = "worse"
            elif n7 <= usual / RISE_RATIO and change <= -MIN_DIFF:
                direction = "ease"
        past = past_ranks.get(cc)
        items.append(TensionRankItem(
            country_code=cc,
            rank=now_ranks[cc],
            outlets_7d=n7,
            week=[d.get(x, 0) for x in range(WINDOW_DAYS - 1, -1, -1)],
            range_30d=[min(last30), max(last30)] if last30 else None,
            usual_7d=usual,
            change_vs_usual=change,
            rank_30d_ago=past,
            rank_change=(past - now_ranks[cc]) if past is not None else None,
            direction=direction,
            rank_history=[ranks_by_day[x].get(cc) for x in range(COMPARE_DAYS, -1, -1)],
        ))
    return items


# ── DB 조회 ──────────────────────────────────────────────────────────────────

def _aware(t: datetime) -> datetime:
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _day(now: datetime, t: datetime) -> int:
    """며칠 전인가 (0 = 지금부터 24시간 안). 경계 시각은 더 최근 날에 넣는다."""
    gap = now - _aware(t)
    day = int(gap / timedelta(days=1))
    if day > 0 and gap % timedelta(days=1) == timedelta(0):
        day -= 1
    return day


_COLS = ("id", "country_code", "last_event_at", "independent_sources",
         "title", "title_ko", "topic", "confidence", "is_verified")


async def load_daily(
    db: AsyncSession, codes: list[str], now: datetime,
) -> tuple[dict[str, dict[int, int]], int]:
    """(하루 값, coverage_days). 살아 있는 묶음을 먼저 보고, 보관함에서는 그 밖의 것만 더한다."""
    since = now - timedelta(days=SAMPLE_DAYS)
    daily: dict[str, dict[int, int]] = {}
    seen: set = set()
    earliest: Optional[datetime] = None
    for model in (IssueCluster, StoryArchive):
        rows = (await db.execute(
            select(*(getattr(model, c) for c in _COLS)).where(
                model.is_verified.is_(True),
                model.severity > 0,
                model.country_code.in_(codes),
                model.last_event_at > since,
                model.last_event_at <= now,
            )
        )).all()
        for r in rows:
            row = dict(zip(_COLS, r))
            if row["id"] in seen:
                continue
            seen.add(row["id"])
            if assess_cluster(row).status == HIDE:
                continue
            day = _day(now, row["last_event_at"])
            if 0 <= day < SAMPLE_DAYS:
                bucket = daily.setdefault(row["country_code"], {})
                bucket[day] = bucket.get(day, 0) + int(row["independent_sources"] or 0)
        first = (await db.execute(select(func.min(model.last_event_at)))).scalar()
        if first is not None:
            first = _aware(first)
            earliest = first if earliest is None or first < earliest else earliest
    coverage = 0 if earliest is None else min(SAMPLE_DAYS, _day(now, earliest) + 1)
    return daily, coverage


async def build_rank(db: AsyncSession, now: Optional[datetime] = None) -> TensionRankOut:
    now = now or datetime.now(timezone.utc)
    daily, coverage = await load_daily(db, list(DEFAULT_COUNTRIES), now)
    items = compute_ranking(daily, coverage)
    return TensionRankOut(updated_at=now.isoformat(), total=len(items), coverage_days=coverage, items=items)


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
    """나라별 확인된 보도 순위와 30일 변화. 점수 숫자는 넣지 않는다."""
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
