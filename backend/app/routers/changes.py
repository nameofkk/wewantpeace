"""
재방문용 공개 API 두 가지 (PRD 10장 재방문 장치 3번, 8장 MVP 정정 기록)

GET /changes/since   — "마지막 방문 이후 바뀐 것"
GET /corrections     — 정정 기록 공개 목록

공통 원칙
- 로그인 없이 쓴다. 마지막 방문 시각은 화면(브라우저 저장소)이 갖고 있다가 since 로 넘긴다.
  서버의 users.last_active 는 요청이 올 때마다 갱신돼 "지난 방문"을 알 수 없어서 쓰지 않는다.
- 0~100 점수(severity, kscore, 긴장도 값)는 내보내지 않는다 (12/12 결정: 점수 숨김).
  순서를 정할 때만 안에서 쓴다. 긴장도 순위·30일 변화는 별도 API 가 맡는다.
- 정정 기록에서 누가 고쳤는지(updated_by)는 내보내지 않는다.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_db, get_optional_user
from backend.app.core.limiter import limiter
from backend.app.models.cluster_change_log import ClusterChangeLog
from backend.app.services.change_log import PUBLIC_CORRECTION_FIELDS, PUBLIC_REASONS, SHOW_VALUE_FIELDS
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.user import User, UserArea

router = APIRouter(tags=["changes"])

# 사건 묶음은 7일이 지나면 정리된다(main.py _cleanup_stale_data). 그보다 먼 since 는 7일로 줄인다.
MAX_LOOKBACK = timedelta(days=7)
DEFAULT_LOOKBACK = timedelta(hours=24)
MAX_ITEMS = 20
MAX_COUNTRIES = 30
MAX_SINCE_CORRECTIONS = 10

# 화면에 보여 줄 정정 칸. 영어 화면은 한국어 제목 수정을 뺀다(live.py 티커와 같은 기준)
# 12/13: 장소(country_code·location)·숫자(independent_sources)·확인 상태(is_verified)도 공개한다
CORRECTION_FIELDS = PUBLIC_CORRECTION_FIELDS
# 고치기 전·후 값을 보여 줄 칸. severity 는 0~100 점수라 값은 숨기고 "중요도 조정"으로만 알린다.
# location 은 좌표라 값은 숨기고 "위치를 고침"으로만 알린다
SHOW_VALUES_FIELDS = SHOW_VALUE_FIELDS

_CC_RE = re.compile(r"^[A-Z]{2,4}$")


# ── 헬퍼 ─────────────────────────────────────────────────────────────────────

def _aware(dt: datetime) -> datetime:
    # SQLite(테스트)는 시간대를 떼고 돌려준다
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _iso(dt: Optional[datetime]) -> Optional[str]:
    if dt is None:
        return None
    return _aware(dt).astimezone(timezone.utc).isoformat()


def _public_cluster():
    # 피드·티커와 같은 기준: 살아 있고, 비활성(severity 0) 처리되지 않았고, 신고로 보류되지 않은 것
    return (
        IssueCluster.is_active == True,  # noqa: E712
        IssueCluster.severity > 0,
        IssueCluster.is_flagged == False,  # noqa: E712
    )


def _title(c: IssueCluster, lang: str) -> str:
    return (c.title_ko or c.title) if lang == "ko" else c.title


def _parse_countries(raw: Optional[str]) -> list[str]:
    if not raw:
        return []
    out: list[str] = []
    for part in raw.split(","):
        cc = part.strip().upper()
        if not cc:
            continue
        if not _CC_RE.match(cc):
            raise HTTPException(status_code=422, detail=f"잘못된 나라 코드: {part.strip()[:8]}")
        if cc not in out:
            out.append(cc)
    if len(out) > MAX_COUNTRIES:
        raise HTTPException(status_code=422, detail=f"나라는 최대 {MAX_COUNTRIES}개까지")
    return out


def _parse_since(raw: Optional[str], now: datetime) -> tuple[datetime, bool, bool]:
    """(실제로 쓴 since, 기본값을 썼는지, 7일로 줄였는지)"""
    if not raw:
        return now - DEFAULT_LOOKBACK, True, False
    try:
        since = datetime.fromisoformat(raw.strip().replace("Z", "+00:00"))
    except ValueError:
        raise HTTPException(status_code=422, detail="since 는 ISO 8601 시각이어야 해요 (예: 2026-12-12T09:00:00Z)")
    since = _aware(since)
    if since > now:
        since = now
    if since < now - MAX_LOOKBACK:
        return now - MAX_LOOKBACK, False, True
    return since, False, False


def _correction_out(log: ClusterChangeLog, c: Optional[IssueCluster], lang: str) -> dict:
    field = "title" if log.field == "title_ko" else log.field
    show_values = log.field in SHOW_VALUES_FIELDS
    if c is not None:
        title, country_code = _title(c, lang), c.country_code
    else:
        # 묶음이 정리된 뒤: 기록할 때 적어 둔 스냅샷(0065)을 쓴다
        title = (log.cluster_title_ko or log.cluster_title) if lang == "ko" else log.cluster_title
        country_code = log.country_code
    return {
        "id": log.id,
        "at": _iso(log.created_at),
        # 묶음이 남아 있을 때만 상세 화면으로 갈 수 있다
        "issue_id": str(c.id) if c is not None else None,
        "country_code": country_code,
        "title": title,
        "field": field,
        "before": log.old_value if show_values else None,
        "after": log.new_value if show_values else None,
    }


def _correction_country():
    return func.coalesce(IssueCluster.country_code, ClusterChangeLog.country_code)


def _corrections_query(lang: str):
    return (
        select(ClusterChangeLog, IssueCluster)
        .outerjoin(IssueCluster, IssueCluster.id == ClusterChangeLog.cluster_id)
        .where(
            # 사람이 검토해서 고친 것 + 자동 판정으로 '확인됨'이 풀린 것(몰래 바꾸지 않는다)
            ClusterChangeLog.reason.in_(PUBLIC_REASONS),
            ClusterChangeLog.field.in_(CORRECTION_FIELDS[lang]),
            # 신고로 보류된 묶음의 정정은 공개하지 않는다
            or_(IssueCluster.id.is_(None), IssueCluster.is_flagged == False),  # noqa: E712
        )
    )


# ── 1) 마지막 방문 이후 바뀐 것 ──────────────────────────────────────────────

@router.get("/changes/since")
@limiter.limit("60/minute")
async def changes_since(
    request: Request,
    response: Response,  # slowapi 가 제한 헤더를 붙일 자리
    since: Optional[str] = Query(None, description="마지막 방문 시각(ISO 8601). 없으면 24시간 전"),
    countries: Optional[str] = Query(None, description="쉼표로 나눈 나라 코드(예: UA,RU). 없으면 로그인한 사람의 팔로우 나라, 그것도 없으면 전 세계"),
    lang: Literal["ko", "en"] = Query("en"),
    db: AsyncSession = Depends(get_db),
    user: Optional[User] = Depends(get_optional_user),
):
    now = datetime.now(timezone.utc)
    since_dt, since_defaulted, since_capped = _parse_since(since, now)

    country_list = _parse_countries(countries)
    scope = "countries" if country_list else "global"
    if not country_list and user is not None:
        rows = await db.execute(
            select(UserArea.country_code).where(
                UserArea.user_id == user.id,
                UserArea.is_active == True,  # noqa: E712
                UserArea.area_type == "country",
                UserArea.country_code.is_not(None),
            )
        )
        country_list = sorted({cc.upper() for (cc,) in rows.all() if cc})
        if country_list:
            scope = "followed"

    base = [IssueCluster.last_event_at >= since_dt, *_public_cluster()]
    if country_list:
        base.append(IssueCluster.country_code.in_(country_list))

    is_new = IssueCluster.first_event_at >= since_dt

    # 개수 (나라별, 새 이슈 / 이어진 이슈)
    count_rows = await db.execute(
        select(
            IssueCluster.country_code,
            func.count().label("total"),
            func.count().filter(is_new).label("new"),
            func.count().filter(IssueCluster.is_verified == True).label("verified"),  # noqa: E712
        )
        .where(*base)
        .group_by(IssueCluster.country_code)
    )
    per_country = []
    total_new = total_updated = total_verified = 0
    for cc, total, new, verified in count_rows.all():
        total_new += new
        total_updated += total - new
        total_verified += verified
        if cc:
            per_country.append({"country_code": cc, "new_issues": new, "updated_issues": total - new, "verified_issues": verified})
    per_country.sort(key=lambda x: (-(x["new_issues"] + x["updated_issues"]), x["country_code"]))

    # 대표 항목: 확인된 것 먼저, 독립 출처 많은 순, 그다음 내부 중요도(kscore — 값은 내보내지 않음)
    item_rows = await db.execute(
        select(IssueCluster)
        .where(*base)
        .order_by(
            IssueCluster.is_verified.desc(),
            IssueCluster.independent_sources.desc(),
            IssueCluster.kscore.desc(),
            IssueCluster.last_event_at.desc(),
        )
        .limit(MAX_ITEMS)
    )
    items = []
    for c in item_rows.scalars():
        first_at = _aware(c.first_event_at)
        items.append({
            "kind": "new" if first_at >= since_dt else "update",
            "id": str(c.id),
            "country_code": c.country_code,
            "topic": c.topic,
            "title": _title(c, lang),
            "sources": max(c.independent_sources or 0, 1),
            "verified": bool(c.is_verified),
            "first_event_at": _iso(c.first_event_at),
            "last_event_at": _iso(c.last_event_at),
        })

    # 그사이 정정된 것
    corr_q = _corrections_query(lang).where(ClusterChangeLog.created_at >= since_dt)
    if country_list:
        corr_q = corr_q.where(_correction_country().in_(country_list))
    corr_rows = await db.execute(
        corr_q.order_by(ClusterChangeLog.created_at.desc()).limit(MAX_SINCE_CORRECTIONS * 4)
    )
    corrections = []
    seen: set = set()
    for log, c in corr_rows.all():
        key = log.cluster_id or f"log:{log.id}"
        if key in seen:
            continue  # 한 이슈를 여러 칸 고쳐도 한 번만 (가장 최근 것)
        seen.add(key)
        corrections.append(_correction_out(log, c, lang))
        if len(corrections) >= MAX_SINCE_CORRECTIONS:
            break

    return {
        "since": _iso(since_dt),
        "now": _iso(now),
        "since_defaulted": since_defaulted,
        "since_capped": since_capped,
        "scope": scope,
        "countries": country_list,
        "counts": {
            "new_issues": total_new,
            "updated_issues": total_updated,
            "verified_issues": total_verified,
            "corrections": len(corrections),
        },
        "by_country": per_country,
        "items": items,
        "corrections": corrections,
        "caught_up": total_new + total_updated == 0 and not corrections,
    }


# ── 2) 정정 기록 공개 목록 ────────────────────────────────────────────────────

@router.get("/corrections")
@limiter.limit("60/minute")
async def corrections_list(
    request: Request,
    response: Response,  # slowapi 가 제한 헤더를 붙일 자리
    lang: Literal["ko", "en"] = Query("en"),
    country: Optional[str] = Query(None, description="나라 코드 하나로 거르기(예: UA)"),
    before_id: Optional[int] = Query(None, ge=1, description="다음 쪽: 앞 응답의 next_before_id"),
    limit: int = Query(30, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    q = _corrections_query(lang)
    if country:
        cc = _parse_countries(country)
        q = q.where(_correction_country().in_(cc))
    if before_id is not None:
        q = q.where(ClusterChangeLog.id < before_id)
    rows = await db.execute(q.order_by(ClusterChangeLog.id.desc()).limit(limit + 1))
    rows = rows.all()
    has_more = len(rows) > limit
    rows = rows[:limit]
    items = [_correction_out(log, c, lang) for log, c in rows]
    return {
        "items": items,
        "next_before_id": items[-1]["id"] if has_more and items else None,
    }
