"""메일(주간·매일판)에 싣는 정정 기록과 긴장도 순위 변화 — 다른 PR 의 API 코드를 그대로 다시 쓴다.

- 정정 기록: backend/app/routers/changes.py (PR #22) 의 _corrections_query / _correction_out.
  화면의 /corrections 와 같은 기준(관리자 수정만, 신고로 보류된 묶음 제외, 점수 값은 숨김)을 메일도 따른다.
- 순위 변화: backend/app/routers/tension_rank.py (PR #21) 의 build_rank.
  0~100 점수는 숨김 확정(12/13)이라 순위·30일 변화·방향(worse/ease/flat)만 쓴다.

두 PR 이 아직 main 에 없을 수 있다. 모듈을 못 불러오면 빈 값을 돌려주고 메일은 그 칸 없이 나간다
(어느 순서로 합쳐도 깨지지 않게).
"""
from __future__ import annotations

import logging
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

MAX_CORRECTIONS = 5
MAX_MOVES = 3


async def corrections_since(db: AsyncSession, since: datetime, lang: str,
                            countries: list[str] | None = None, limit: int = MAX_CORRECTIONS) -> list[dict]:
    """since 이후 공개 정정 기록 (한 이슈는 가장 최근 것 한 번). 모양은 /corrections 항목과 같다."""
    try:
        from backend.app.models.cluster_change_log import ClusterChangeLog
        from backend.app.routers.changes import _correction_country, _correction_out, _corrections_query
    except ImportError:
        logger.info("정정 기록 API(PR #22)가 아직 없어 메일의 정정 칸을 뺀다")
        return []
    q = _corrections_query(lang).where(ClusterChangeLog.created_at >= since)
    if countries:
        q = q.where(_correction_country().in_([c.upper() for c in countries]))
    rows = (await db.execute(q.order_by(ClusterChangeLog.created_at.desc()).limit(limit * 4))).all()
    out: list[dict] = []
    seen: set = set()
    for log, cluster in rows:
        key = log.cluster_id or f"log:{log.id}"
        if key in seen:
            continue
        seen.add(key)
        out.append(_correction_out(log, cluster, lang))
        if len(out) >= limit:
            break
    return out


async def rank_table(db: AsyncSession, now: datetime | None = None) -> dict[str, dict]:
    """{나라: {rank, rank_30d_ago, rank_change, direction}} — 점수 숫자는 없다. 못 구하면 {}."""
    try:
        from backend.app.routers.tension_rank import build_rank
    except ImportError:
        logger.info("긴장도 순위 API(PR #21)가 아직 없어 메일의 순위 칸을 뺀다")
        return {}
    try:
        out = await build_rank(db, now)
    except Exception:
        logger.exception("긴장도 순위 계산 실패 — 메일의 순위 칸을 뺀다")
        return {}
    return {
        it.country_code: {"rank": it.rank, "rank_30d_ago": it.rank_30d_ago,
                          "rank_change": it.rank_change, "direction": it.direction}
        for it in out.items
    }


def biggest_moves(ranks: dict[str, dict], n: int = MAX_MOVES) -> dict[str, list[dict]]:
    """악화(worse)·완화(ease) 나라를 순위가 많이 움직인 순으로 n 개씩.

    방향은 지난 7일 확인 보도가 평소 7일보다 크게 늘거나 줄었을 때만 붙는다(tension_rank.RISE_RATIO·MIN_DIFF).
    같은 방향 안에서는 순위 변화 폭이 큰 순, 같으면 지금 순위가 높은(숫자가 작은) 순.
    """
    def pick(direction: str) -> list[dict]:
        rows = [{"cc": cc, **v} for cc, v in ranks.items() if v.get("direction") == direction]
        rows.sort(key=lambda r: (-abs(r.get("rank_change") or 0), r["rank"], r["cc"]))
        return rows[:n]
    return {"worse": pick("worse"), "ease": pick("ease")}
