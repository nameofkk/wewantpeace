"""
검증 커뮤니티 API (PRD 8장 "다음" 단계, 시안 3차 보고서 결정 4 권장안)

결정 4 "커뮤니티를 앱 안에 둘지, 앱 밖(Discord·텔레그램)에서 시작할지"는 보고서 권장안대로
"앱 안에서, 출처 추가와 오류 신고만" 으로 만든다. 자유 댓글이 아니라 사건 카드마다
  - Add a source       : 다른 매체 기사 링크 보태기
  - Report a mistake   : 분류·나라·장소·내용이 틀렸다고 알리기
두 가지만 받고, 사람이 검토한 것만 화면에 반영한다("Report sent. A person reviews it.").

엔드포인트
  POST  /verification/clusters/{id}/sources    출처 링크 제안 (로그인)
  POST  /verification/clusters/{id}/reports    오류 신고 (로그인)
  GET   /verification/clusters/{id}            사건 카드용 공개 요약 (받아들인 출처, 검토 중인 신고 수)
  GET   /verification/me                       내 기여 목록·배지 (로그인)
  GET   /verification/review                   검토 대기열 (운영자·관리자)
  PATCH /verification/review/{submission_id}   받아들이기·거절 (운영자·관리자)

원칙
- 0~100 점수(severity, kscore)는 내보내지 않는다 (12/13 결정: 점수 숨김).
- 공개 화면에는 제출한 사람이 누구인지 내보내지 않는다. 검토자 정보도 내보내지 않는다.
- 링크는 서버가 열어 보지 않는다(주소 모양만 확인). 검토하는 사람이 직접 연다.
- "확인됨(is_verified)" 판정은 수집기(clusterer) 몫이라 여기서 바꾸지 않는다.
  대신 community_outlets(받아들인 서로 다른 매체 수)를 내보내 화면·수집기가 쓸 수 있게 한다.
- 신고를 받아들여 실제로 고쳤다면 관리자 사건 수정(PATCH /admin/clusters/{id})으로 고치고,
  그때 생긴 정정 기록 id 를 change_log_id 로 이어 둔다. 정정 기록을 따로 만들지 않는다(PR #22 와 중복 방지).
"""

import ipaddress
import uuid
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_current_user, get_db
from backend.app.core.limiter import limiter
from backend.app.models.cluster_change_log import ClusterChangeLog
from backend.app.models.community import AdminLog
from backend.app.models.community_submission import CommunitySubmission
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.user import User

router = APIRouter(prefix="/verification", tags=["verification"])

DAILY_LIMIT = 20          # 한 사람이 24시간에 보낼 수 있는 제출 수
NOTE_MAX = 500
URL_MAX = 1024
PUBLIC_SOURCES_MAX = 20

# 기여 배지: 받아들여진 제출 수 기준. 화면은 key 로 문구를 고른다(i18n 은 화면 몫)
BADGES = (
    (1, "contributor"),
    (5, "fact_checker"),
    (20, "verifier"),
)

MistakeType = Literal["wrong_topic", "wrong_country", "wrong_place", "wrong_facts", "duplicate", "other"]  # = MISTAKE_TYPES


# ── 요청 본문 ────────────────────────────────────────────────────────────────

class SourceIn(BaseModel):
    url: str = Field(..., max_length=URL_MAX)
    note: Optional[str] = Field(None, max_length=NOTE_MAX)


class MistakeIn(BaseModel):
    mistake_type: MistakeType
    note: Optional[str] = Field(None, max_length=NOTE_MAX)
    url: Optional[str] = Field(None, max_length=URL_MAX)  # 근거 링크(선택)


class ReviewIn(BaseModel):
    status: Literal["accepted", "rejected"]
    review_note: Optional[str] = Field(None, max_length=300)
    change_log_id: Optional[int] = None


# ── 헬퍼 ─────────────────────────────────────────────────────────────────────

def _iso(dt: Optional[datetime]) -> Optional[str]:
    if dt is None:
        return None
    if dt.tzinfo is None:  # SQLite(테스트)는 시간대를 떼고 돌려준다
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()


def normalize_url(raw: str) -> tuple[str, str]:
    """http(s) 기사 주소만 받는다. (정리한 주소, 매체 도메인)을 돌려준다.

    서버가 주소를 열지 않으므로 SSRF 걱정은 없지만, 검토자가 누를 링크라서
    javascript:, 사설 IP, localhost 같은 것은 처음부터 막는다.
    """
    url = (raw or "").strip()
    if not url or len(url) > URL_MAX or any(c.isspace() for c in url):
        raise HTTPException(422, detail="invalid_url")
    parts = urlsplit(url)
    if parts.scheme.lower() not in ("http", "https") or not parts.hostname:
        raise HTTPException(422, detail="invalid_url")
    if parts.username or parts.password:
        raise HTTPException(422, detail="invalid_url")
    host = parts.hostname.lower().rstrip(".")
    try:
        ipaddress.ip_address(host)
        raise HTTPException(422, detail="invalid_url")  # IP 주소는 매체로 보지 않는다
    except ValueError:
        pass
    if "." not in host or host == "localhost" or host.endswith((".local", ".localhost", ".internal")):
        raise HTTPException(422, detail="invalid_url")
    domain = host[4:] if host.startswith("www.") else host
    # 조각(#...)은 같은 기사이므로 뗀다
    clean = parts._replace(scheme=parts.scheme.lower(), netloc=parts.netloc.lower(), fragment="").geturl()
    return clean, domain


def badge_for(accepted: int) -> dict:
    current = None
    nxt = None
    for need, key in BADGES:
        if accepted >= need:
            current = key
        elif nxt is None:
            nxt = {"badge": key, "needs": need, "remaining": need - accepted}
    return {"badge": current, "next": nxt}


async def _get_cluster(db: AsyncSession, cluster_id: uuid.UUID) -> IssueCluster:
    c = (await db.execute(select(IssueCluster).where(IssueCluster.id == cluster_id))).scalar_one_or_none()
    if c is None or not c.is_active:
        raise HTTPException(404, detail="cluster_not_found")
    return c


async def _check_daily_limit(db: AsyncSession, user: User) -> None:
    since = datetime.now(timezone.utc) - timedelta(hours=24)
    n = (await db.execute(
        select(func.count(CommunitySubmission.id)).where(
            CommunitySubmission.user_id == user.id,
            CommunitySubmission.created_at >= since,
        )
    )).scalar_one()
    if n >= DAILY_LIMIT:
        raise HTTPException(429, detail="daily_limit")


def _require_reviewer(user: User = Depends(get_current_user)) -> User:
    if user.role not in ("moderator", "admin"):
        raise HTTPException(403, detail="reviewer_only")
    return user


def _created(s: CommunitySubmission) -> dict:
    return {"id": s.id, "kind": s.kind, "status": s.status, "message": "Report sent. A person reviews it."}


# ── 제출 ─────────────────────────────────────────────────────────────────────

@router.post("/clusters/{cluster_id}/sources", status_code=201)
@limiter.limit("10/minute")
async def add_source(
    request: Request,
    response: Response,
    cluster_id: uuid.UUID,
    body: SourceIn,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    cluster = await _get_cluster(db, cluster_id)
    url, domain = normalize_url(body.url)

    # 같은 매체가 이미 받아들여졌거나, 내가 같은 매체를 이미 보냈으면 다시 받지 않는다
    dup = (await db.execute(
        select(CommunitySubmission.id).where(
            CommunitySubmission.cluster_id == cluster.id,
            CommunitySubmission.kind == "source",
            CommunitySubmission.domain == domain,
            (CommunitySubmission.status == "accepted")
            | ((CommunitySubmission.user_id == user.id) & (CommunitySubmission.status == "pending")),
        ).limit(1)
    )).scalar_one_or_none()
    if dup is not None:
        raise HTTPException(409, detail="already_added")

    await _check_daily_limit(db, user)
    s = CommunitySubmission(
        kind="source", cluster_id=cluster.id, cluster_title=cluster.title, country_code=cluster.country_code,
        user_id=user.id, url=url, domain=domain, note=(body.note or "").strip() or None,
    )
    db.add(s)
    await db.flush()
    return _created(s)


@router.post("/clusters/{cluster_id}/reports", status_code=201)
@limiter.limit("10/minute")
async def report_mistake(
    request: Request,
    response: Response,
    cluster_id: uuid.UUID,
    body: MistakeIn,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    cluster = await _get_cluster(db, cluster_id)
    url = domain = None
    if body.url:
        url, domain = normalize_url(body.url)

    # 같은 사람이 같은 묶음에 같은 종류 신고를 검토 전에 또 보내면 하나로 본다
    dup = (await db.execute(
        select(CommunitySubmission.id).where(
            CommunitySubmission.cluster_id == cluster.id,
            CommunitySubmission.kind == "mistake",
            CommunitySubmission.user_id == user.id,
            CommunitySubmission.mistake_type == body.mistake_type,
            CommunitySubmission.status == "pending",
        ).limit(1)
    )).scalar_one_or_none()
    if dup is not None:
        raise HTTPException(409, detail="already_reported")

    await _check_daily_limit(db, user)
    s = CommunitySubmission(
        kind="mistake", cluster_id=cluster.id, cluster_title=cluster.title, country_code=cluster.country_code,
        user_id=user.id, url=url, domain=domain, mistake_type=body.mistake_type,
        note=(body.note or "").strip() or None,
    )
    db.add(s)
    await db.flush()
    return _created(s)


# ── 공개 요약 ────────────────────────────────────────────────────────────────

@router.get("/clusters/{cluster_id}")
@limiter.limit("60/minute")
async def cluster_summary(
    request: Request,
    response: Response,
    cluster_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """사건 카드에 붙일 검증 커뮤니티 요약. 누가 보냈는지는 내보내지 않는다."""
    cluster = await _get_cluster(db, cluster_id)
    accepted = (await db.execute(
        select(CommunitySubmission)
        .where(
            CommunitySubmission.cluster_id == cluster.id,
            CommunitySubmission.kind == "source",
            CommunitySubmission.status == "accepted",
        )
        .order_by(CommunitySubmission.reviewed_at.asc(), CommunitySubmission.id.asc())
    )).scalars().all()

    seen: set[str] = set()
    sources = []
    for s in accepted:
        if s.domain in seen:
            continue
        seen.add(s.domain)
        sources.append({"outlet": s.domain, "url": s.url, "added_at": _iso(s.reviewed_at)})

    pending_reports = (await db.execute(
        select(func.count(CommunitySubmission.id)).where(
            CommunitySubmission.cluster_id == cluster.id,
            CommunitySubmission.kind == "mistake",
            CommunitySubmission.status == "pending",
        )
    )).scalar_one()

    return {
        "cluster_id": str(cluster.id),
        "independent_sources": cluster.independent_sources or 0,
        "is_verified": bool(cluster.is_verified),
        "community_outlets": len(seen),
        "community_sources": sources[:PUBLIC_SOURCES_MAX],
        "reports_under_review": pending_reports,
    }


# ── 내 기여 ──────────────────────────────────────────────────────────────────

@router.get("/me")
@limiter.limit("30/minute")
async def my_contributions(
    request: Request,
    response: Response,
    limit: int = Query(50, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    counts = dict((await db.execute(
        select(CommunitySubmission.status, func.count(CommunitySubmission.id))
        .where(CommunitySubmission.user_id == user.id)
        .group_by(CommunitySubmission.status)
    )).all())
    rows = (await db.execute(
        select(CommunitySubmission)
        .where(CommunitySubmission.user_id == user.id)
        .order_by(CommunitySubmission.created_at.desc(), CommunitySubmission.id.desc())
        .limit(limit)
    )).scalars().all()

    accepted = counts.get("accepted", 0)
    return {
        "accepted": accepted,
        "pending": counts.get("pending", 0),
        "rejected": counts.get("rejected", 0),
        **badge_for(accepted),
        "items": [
            {
                "id": s.id,
                "kind": s.kind,
                "status": s.status,
                "cluster_id": str(s.cluster_id) if s.cluster_id else None,
                "cluster_title": s.cluster_title,
                "country_code": s.country_code,
                "url": s.url,
                "mistake_type": s.mistake_type,
                "review_note": s.review_note,
                "corrected": s.change_log_id is not None,
                "created_at": _iso(s.created_at),
                "reviewed_at": _iso(s.reviewed_at),
            }
            for s in rows
        ],
    }


# ── 검토 (운영자·관리자) ─────────────────────────────────────────────────────

@router.get("/review")
async def review_queue(
    status: Literal["pending", "accepted", "rejected"] = Query("pending"),
    kind: Optional[Literal["source", "mistake"]] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    reviewer: User = Depends(_require_reviewer),
    db: AsyncSession = Depends(get_db),
):
    q = select(CommunitySubmission).where(CommunitySubmission.status == status)
    if kind:
        q = q.where(CommunitySubmission.kind == kind)
    order = CommunitySubmission.created_at.asc() if status == "pending" else CommunitySubmission.reviewed_at.desc()
    rows = (await db.execute(q.order_by(order, CommunitySubmission.id.asc()).offset(offset).limit(limit))).scalars().all()

    # 같은 묶음에 검토 대기 신고가 몇 개 쌓였는지 (여러 사람이 같은 걸 짚으면 먼저 본다)
    cluster_ids = {s.cluster_id for s in rows if s.cluster_id}
    pile: dict = {}
    if cluster_ids:
        pile = dict((await db.execute(
            select(CommunitySubmission.cluster_id, func.count(CommunitySubmission.id))
            .where(CommunitySubmission.cluster_id.in_(cluster_ids), CommunitySubmission.status == "pending")
            .group_by(CommunitySubmission.cluster_id)
        )).all())
    user_ids = {s.user_id for s in rows if s.user_id}
    nick: dict = {}
    if user_ids:
        nick = dict((await db.execute(select(User.id, User.nickname).where(User.id.in_(user_ids)))).all())

    return {
        "items": [
            {
                "id": s.id,
                "kind": s.kind,
                "status": s.status,
                "cluster_id": str(s.cluster_id) if s.cluster_id else None,
                "cluster_title": s.cluster_title,
                "country_code": s.country_code,
                "url": s.url,
                "domain": s.domain,
                "mistake_type": s.mistake_type,
                "note": s.note,
                "submitter_nickname": nick.get(s.user_id),
                "pending_on_cluster": pile.get(s.cluster_id, 0) if s.cluster_id else 0,
                "review_note": s.review_note,
                "change_log_id": s.change_log_id,
                "created_at": _iso(s.created_at),
                "reviewed_at": _iso(s.reviewed_at),
            }
            for s in rows
        ],
    }


@router.patch("/review/{submission_id}")
async def review_submission(
    submission_id: int,
    body: ReviewIn,
    reviewer: User = Depends(_require_reviewer),
    db: AsyncSession = Depends(get_db),
):
    s = (await db.execute(
        select(CommunitySubmission).where(CommunitySubmission.id == submission_id)
    )).scalar_one_or_none()
    if s is None:
        raise HTTPException(404, detail="submission_not_found")
    if s.status != "pending":
        raise HTTPException(409, detail="already_reviewed")

    if body.change_log_id is not None:
        if s.kind != "mistake" or body.status != "accepted":
            raise HTTPException(422, detail="change_log_only_for_accepted_mistake")
        log = (await db.execute(
            select(ClusterChangeLog).where(ClusterChangeLog.id == body.change_log_id)
        )).scalar_one_or_none()
        if log is None or (s.cluster_id is not None and log.cluster_id != s.cluster_id):
            raise HTTPException(422, detail="change_log_mismatch")

    if body.status == "accepted" and s.kind == "source" and s.cluster_id is not None:
        # 같은 매체가 그사이 먼저 받아들여졌으면 중복이라 거절로 처리해 달라고 알린다
        taken = (await db.execute(
            select(CommunitySubmission.id).where(
                CommunitySubmission.cluster_id == s.cluster_id,
                CommunitySubmission.kind == "source",
                CommunitySubmission.domain == s.domain,
                CommunitySubmission.status == "accepted",
            ).limit(1)
        )).scalar_one_or_none()
        if taken is not None:
            raise HTTPException(409, detail="outlet_already_accepted")

    s.status = body.status
    s.review_note = (body.review_note or "").strip() or None
    s.change_log_id = body.change_log_id
    s.reviewed_by = reviewer.id
    s.reviewed_at = datetime.now(timezone.utc)

    db.add(AdminLog(
        admin_id=reviewer.id, action="review_community_submission", target_type="community_submission",
        target_id=str(s.id), detail={"status": s.status, "kind": s.kind, "change_log_id": s.change_log_id},
    ))
    await db.flush()
    return {"id": s.id, "status": s.status, "change_log_id": s.change_log_id}
