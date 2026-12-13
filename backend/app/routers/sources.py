"""
뉴스 출처별 재사용 조건 API.

화면이 기사 제목·발췌를 보여 줄 때 "발췌" 표시, 번역 표시, 저자 표기, 사진 금지 같은
출처별 조건을 이 표로 확인한다. 표는 backend/app/services/source_terms.py 에 있다.
"""
from fastapi import APIRouter, Depends, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_db
from backend.app.core.limiter import limiter
from backend.app.services.source_terms import all_terms, terms_for_url

router = APIRouter(prefix="/sources", tags=["sources"])


@router.get("/terms")
@limiter.limit("60/minute")
async def source_terms(request: Request, response: Response):
    """출처별 재사용 조건 전체. 기사 주소의 호스트가 hosts 와 같거나 그 하위 도메인이면 그 조건을 쓴다."""
    response.headers["Cache-Control"] = "public, max-age=3600"
    return all_terms()


@router.get("/terms/lookup")
@limiter.limit("120/minute")
async def source_terms_lookup(
    request: Request,
    response: Response,
    url: str = Query(..., max_length=2048, description="기사 또는 피드 주소"),
):
    """주소 하나의 재사용 조건. 표에 없으면 terms=null (기본 원칙: 제목·짧은 발췌·링크만)."""
    response.headers["Cache-Control"] = "public, max-age=3600"
    t = terms_for_url(url)
    return {"url": url, "terms": t.to_dict() if t else None}


# ── 출처별 마지막 새 글 시각 (요금제 개편 PRD R-4, 무료) ─────────────────────

FRESHNESS_CACHE_KEY = "sources:freshness:v1"
FRESHNESS_TTL = 300


async def compute_freshness(db) -> list[dict]:
    """최근 7일 안에 새 글이 들어온 출처마다 마지막으로 들어온 시각과 지난 24시간 글 수.
    raw_events 는 7일 보관이라(worker/retention.py) 7일보다 오래 조용한 출처는 목록에 없다."""
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import case, func, select
    from backend.app.models.raw_event import RawEvent
    from backend.app.models.source_channel import SourceChannel

    now = datetime.now(timezone.utc)
    day_ago = now - timedelta(hours=24)
    rows = (await db.execute(
        select(
            SourceChannel.id, SourceChannel.display_name, SourceChannel.source_type, SourceChannel.tier,
            SourceChannel.language,
            func.max(RawEvent.collected_at),
            func.sum(case((RawEvent.collected_at >= day_ago, 1), else_=0)),
        )
        .join(RawEvent, RawEvent.source_channel_id == SourceChannel.id)
        .where(RawEvent.collected_at >= now - timedelta(days=7))
        .group_by(SourceChannel.id, SourceChannel.display_name, SourceChannel.source_type,
                  SourceChannel.tier, SourceChannel.language)
    )).all()
    out = []
    for sid, name, stype, tier, lang, last, n24 in rows:
        if last is not None and last.tzinfo is None:
            last = last.replace(tzinfo=timezone.utc)
        out.append({
            "id": sid, "name": name, "type": stype, "tier": tier, "language": lang,
            "last_item_at": last.isoformat() if last else None,
            "items_24h": int(n24 or 0),
        })
    out.sort(key=lambda x: x["last_item_at"] or "", reverse=True)
    return out


@router.get("/freshness")
@limiter.limit("60/minute")
async def source_freshness(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    """출처마다 마지막 새 글 시각과 지난 24시간 글 수. 5분 캐시. 로그인 없이."""
    import json
    from datetime import datetime, timezone
    from backend.app.core.redis import get_redis

    response.headers["Cache-Control"] = "public, max-age=300"
    redis = get_redis()
    if redis is not None:
        try:
            cached = await redis.get(FRESHNESS_CACHE_KEY)
            if cached:
                return json.loads(cached)
        except Exception:
            pass
    items = await compute_freshness(db)
    data = {"generated_at": datetime.now(timezone.utc).isoformat(), "items": items}
    if redis is not None:
        try:
            await redis.set(FRESHNESS_CACHE_KEY, json.dumps(data), ex=FRESHNESS_TTL)
        except Exception:
            pass
    return data
