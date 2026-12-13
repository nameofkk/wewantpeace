"""
위젯용 데이터 API — 홈 화면 위젯·잠금화면·Dynamic Island·데스크톱 위젯이 가져가는 작은 요약.

GET /widget/snapshot?countries=UA,IR&lang=en  — 로그인 없이. 앱이 기억하는 팔로우 나라를 넘긴다.
GET /widget/me?lang=en                         — 로그인한 사용자의 팔로우 나라(user_areas)로.
GET /widget/globe?countries=UA,IR&lang=en      — 지구본 위젯용: 지금 소식이 있는 나라마다 핀 하나.
POST/DELETE /widget/live-activity/token        — iOS 다이내믹 아일랜드(라이브 액티비티) 푸시 토큰.

PRD "데스크톱 위젯·Dynamic Island: 팔로우한 나라 변화와 갱신 시각".
- 나라마다: 최근 24시간 확인된 변화 수, 가장 최근 변화 한 건(제목·출처 수·확인 여부·시각·링크), 마지막 변화 시각.
- 나라를 안 넘기면 전 세계에서 확인된 변화 상위 3건.
- 0~100 점수, 사건 좌표는 내보내지 않는다(점수 숨김 결정, 군사 위치 흐리기 규칙).
  대신 심각도 4단계(level 1~4: 관심·주의·경계·심각 / Watch·Serious·Severe·Critical)를 준다.
  지구본 핀은 나라 대표 지점(anchor, 나라 한가운데 근처)에만 꽂는다. 사건이 난 자리가 아니다.
"""

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_current_user
from backend.app.core.database import get_db
from backend.app.core.limiter import limiter
from backend.app.models.issue_cluster import IssueCluster
from backend.app.models.live_activity import LiveActivityToken
from backend.app.models.tension_index import TensionIndex
from backend.app.models.user import User, UserArea
from backend.app.services.severity_level import level_of

router = APIRouter(prefix="/widget", tags=["widget"])

SITE_URL = "https://www.wewantpeace.live"
MAX_COUNTRIES = 5          # Pro 팔로우 상한과 같다
WINDOW_HOURS = 48          # 지도와 같은 창: 이보다 오래된 이슈는 위젯에도 안 띄운다
COUNT_HOURS = 24           # "오늘 확인된 변화 N건"
TOP_N = 3
REFRESH_SEC = 900          # iOS WidgetKit 은 어차피 15분보다 자주 새로 그리지 않는다
TITLE_MAX = 90
GLOBE_MAX_PINS = 60       # 지구본에 한 번에 꽂는 나라 수 상한
GLOBE_REFRESH_SEC = 300   # 바탕화면 지구본은 5분마다 다시 부른다(휴대폰 위젯은 운영체제가 15~30분)
_CC = re.compile(r"^[A-Z]{2}$")
_HEX = re.compile(r"^[0-9a-fA-F]{32,400}$")

# 나라 대표 지점: worker/processor/normalizer.py COUNTRY_MAP 의 나라 이름 항목(도시 아님)을 뽑아 둔 것.
# 197개국, 소수 둘째 자리. 사건 위치와 무관하다.
ANCHORS: dict[str, list[float]] = json.loads(
    (Path(__file__).resolve().parent.parent / "data" / "country_anchors.json").read_text()
)


_PREFIX = re.compile(r"^(BREAKING|UPDATE|WATCH|LIVE)\s*[:\-–]\s*", re.I)


def _aware(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _iso(dt: Optional[datetime]) -> Optional[str]:
    dt = _aware(dt)
    return dt.isoformat().replace("+00:00", "Z") if dt else None


def parse_countries(raw: Optional[str]) -> list[str]:
    """'ua, IR,,xx1' → ['UA', 'IR'] (중복 제거, 순서 유지, 최대 5개)."""
    out: list[str] = []
    for part in (raw or "").split(","):
        cc = part.strip().upper()
        if _CC.match(cc) and cc not in out:
            out.append(cc)
    return out[:MAX_COUNTRIES]


def _is_template(title: str) -> bool:
    # "Palestine Conflict" 같은 자동 제목(세 단어 이하) — 화면의 og-card 규칙과 같다
    return len((title or "").split()) <= 3


def clean_title(raw: str) -> str:
    s = _PREFIX.sub("", re.sub(r"\s+", " ", raw or "")).strip().rstrip(". ")
    if len(s) <= TITLE_MAX:
        return s
    cut = s[:TITLE_MAX]
    if " " in cut:
        cut = cut[: cut.rfind(" ")]
    return cut.rstrip(",;:") + "..."


def _title(c: IssueCluster, lang: str) -> str:
    if lang == "ko" and c.title_ko:
        return clean_title(c.title_ko)
    return clean_title(c.title)


def _item(c: IssueCluster, lang: str) -> dict:
    return {
        "id": str(c.id),
        "country_code": c.country_code,
        "title": _title(c, lang),
        "topic": c.topic,
        "sources": max(c.independent_sources or 0, 1),
        "verified": bool(c.is_verified),
        "level": level_of(c),
        "last_event_at": _iso(c.last_event_at),
        "url": f"{SITE_URL}/issues/{c.id}",
    }


def _pick_latest(rows: list[IssueCluster]) -> Optional[IssueCluster]:
    """확인된 것 > 자동 제목이 아닌 것 > 최신 순."""
    if not rows:
        return None
    return sorted(
        rows,
        key=lambda c: (bool(c.is_verified), not _is_template(c.title), _aware(c.last_event_at)),
        reverse=True,
    )[0]


def _public(now: datetime):
    return (
        IssueCluster.is_active == True,  # noqa: E712
        IssueCluster.is_flagged == False,  # noqa: E712
        IssueCluster.last_event_at >= now - timedelta(hours=WINDOW_HOURS),
    )


async def build_snapshot(db: AsyncSession, countries: list[str], lang: str) -> dict:
    now = datetime.now(timezone.utc)
    lang = "ko" if lang == "ko" else "en"
    base = {"generated_at": _iso(now), "next_refresh_sec": REFRESH_SEC, "lang": lang}

    if not countries:
        rows = (await db.execute(
            select(IssueCluster)
            .where(*_public(now), IssueCluster.is_verified == True,  # noqa: E712
                   IssueCluster.last_event_at >= now - timedelta(hours=COUNT_HOURS))
            .order_by(IssueCluster.independent_sources.desc(), IssueCluster.last_event_at.desc())
            .limit(30)
        )).scalars().all()
        # 같은 나라가 상위를 다 차지하지 않게 나라당 한 건
        top, seen = [], set()
        for c in sorted(rows, key=lambda c: (not _is_template(c.title), c.independent_sources or 0,
                                              _aware(c.last_event_at)), reverse=True):
            key = c.country_code or str(c.id)
            if key in seen:
                continue
            seen.add(key)
            top.append(c)
            if len(top) == TOP_N:
                break
        updated = max((_aware(c.last_event_at) for c in top), default=None)
        return {**base, "updated_at": _iso(updated), "countries": [], "top": [_item(c, lang) for c in top]}

    rows = (await db.execute(
        select(IssueCluster)
        .where(*_public(now), IssueCluster.country_code.in_(countries))
        .order_by(IssueCluster.last_event_at.desc())
        .limit(500)
    )).scalars().all()

    by_cc: dict[str, list[IssueCluster]] = {cc: [] for cc in countries}
    for c in rows:
        by_cc.setdefault(c.country_code, []).append(c)

    count_cutoff = now - timedelta(hours=COUNT_HOURS)
    out = []
    for cc in countries:
        items = by_cc.get(cc, [])
        latest = _pick_latest(items)
        out.append({
            "code": cc,
            "verified_24h": sum(1 for c in items if c.is_verified and _aware(c.last_event_at) >= count_cutoff),
            "last_change_at": _iso(max((_aware(c.last_event_at) for c in items), default=None)),
            "latest": _item(latest, lang) if latest else None,
        })
    updated = max((_aware(c.last_event_at) for c in rows), default=None)
    return {**base, "updated_at": _iso(updated), "countries": out, "top": []}


@router.get("/snapshot")
@limiter.limit("120/minute")
async def widget_snapshot(
    request: Request,
    response: Response,
    countries: Optional[str] = Query(None, description="쉼표로 구분한 ISO 2자리 나라 코드, 최대 5개 (예: UA,IR)"),
    lang: str = Query("en", pattern="^(en|ko)$"),
    db: AsyncSession = Depends(get_db),
):
    """로그인 없이 쓰는 위젯 요약.

    main.py 미들웨어가 모든 응답에 Cache-Control: private, no-store 를 붙이므로(CDN CORS 문제)
    서버 쪽 캐시는 없다. 앱이 next_refresh_sec 동안 마지막 응답을 들고 있다가 다시 부른다.
    """
    return await build_snapshot(db, parse_countries(countries), lang)


@router.get("/me")
@limiter.limit("60/minute")
async def widget_me(
    request: Request,
    response: Response,
    lang: str = Query("en", pattern="^(en|ko)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """로그인한 사용자의 팔로우 나라로 만든 위젯 요약. 팔로우가 없으면 전 세계 상위 3건."""
    codes = (await db.execute(
        select(UserArea.country_code)
        .where(UserArea.user_id == current_user.id, UserArea.is_active == True,  # noqa: E712
               UserArea.area_type == "country", UserArea.country_code.isnot(None))
        .order_by(UserArea.created_at)
    )).scalars().all()
    return await build_snapshot(db, parse_countries(",".join(codes)), lang)


# ── 지구본 위젯 ─────────────────────────────────────────────────────────────


async def _directions(db: AsyncSession, codes: list[str], now: datetime) -> dict[str, str]:
    """나라별 최근 긴장도 변화 방향. /v2 와 같이 anomaly_z ≥ 1.5 → worse, ≤ -1.5 → ease, 나머지 flat.

    빨강·초록은 '변화의 방향'에만 쓴다는 디자인 지침 때문에 핀 색은 이 값으로만 정한다.
    """
    if not codes:
        return {}
    rows = (await db.execute(
        select(TensionIndex.country_code, TensionIndex.anomaly_z)
        .where(TensionIndex.country_code.in_(codes), TensionIndex.time >= now - timedelta(days=3))
        .order_by(TensionIndex.time.desc())
    )).all()
    out: dict[str, str] = {}
    for cc, z in rows:
        if cc in out:
            continue
        z = z or 0.0
        out[cc] = "worse" if z >= 1.5 else "ease" if z <= -1.5 else "flat"
    return out


async def build_globe(db: AsyncSession, followed: list[str], lang: str) -> dict:
    now = datetime.now(timezone.utc)
    lang = "ko" if lang == "ko" else "en"
    rows = (await db.execute(
        select(IssueCluster)
        .where(*_public(now), IssueCluster.country_code.isnot(None))
        .order_by(IssueCluster.last_event_at.desc())
        .limit(1500)
    )).scalars().all()

    by_cc: dict[str, list[IssueCluster]] = {}
    for c in rows:
        if c.country_code in ANCHORS:
            by_cc.setdefault(c.country_code, []).append(c)

    count_cutoff = now - timedelta(hours=COUNT_HOURS)
    pins = []
    for cc, items in by_cc.items():
        latest = _pick_latest(items)
        verified = [c for c in items if c.is_verified]
        pins.append({
            "code": cc,
            "anchor": ANCHORS[cc],
            # 확인된 것이 있으면 확인된 것 중 가장 높은 단계, 없으면 전체 중 가장 높은 단계
            "level": max(level_of(c) for c in (verified or items)),
            "verified": bool(verified),
            "sources": max(max(c.independent_sources or 0, 1) for c in items),
            "changes_24h": sum(1 for c in verified if _aware(c.last_event_at) >= count_cutoff),
            "last_change_at": _iso(max(_aware(c.last_event_at) for c in items)),
            "followed": cc in followed,
            "latest": _item(latest, lang),
        })
    # 최근 변화 순. 팔로우한 나라는 상한에 걸려도 빠지지 않게 앞에서 먼저 자리를 잡는다.
    pins.sort(key=lambda p: p["last_change_at"] or "", reverse=True)
    keep = [p for p in pins if p["followed"]]
    keep += [p for p in pins if not p["followed"]][: max(0, GLOBE_MAX_PINS - len(keep))]
    keep.sort(key=lambda p: p["last_change_at"] or "", reverse=True)

    dirs = await _directions(db, [p["code"] for p in keep], now)
    for p in keep:
        p["dir"] = dirs.get(p["code"], "flat")

    recent_verified = [c for c in rows if c.is_verified and _aware(c.last_event_at) >= count_cutoff
                       and c.country_code in ANCHORS]
    headline = _pick_latest(recent_verified)
    return {
        "generated_at": _iso(now),
        "updated_at": keep[0]["last_change_at"] if keep else None,
        "next_refresh_sec": GLOBE_REFRESH_SEC,
        "lang": lang,
        "followed": followed,
        "pins": keep,
        "headline": _item(headline, lang) if headline else None,
    }


@router.get("/globe")
@limiter.limit("120/minute")
async def widget_globe(
    request: Request,
    response: Response,
    countries: Optional[str] = Query(None, description="팔로우 나라(핀에 followed 표시), 최대 5개"),
    lang: str = Query("en", pattern="^(en|ko)$"),
    db: AsyncSession = Depends(get_db),
):
    """지구본 위젯(휴대폰 지구본 위젯, PC 바탕화면 지구본)용. 최근 48시간 소식이 있는 나라마다 핀 하나."""
    return await build_globe(db, parse_countries(countries), lang)


# ── 다이내믹 아일랜드(iOS 라이브 액티비티) 푸시 토큰 ─────────────────────────


class LiveActivityTokenIn(BaseModel):
    kind: str = Field(..., pattern="^(start|update)$", description="start=푸시로 새로 띄우는 토큰, update=떠 있는 것을 바꾸는 토큰")
    token: str = Field(..., min_length=32, max_length=400)
    activity_id: Optional[str] = Field(None, max_length=64)
    lang: str = Field("en", pattern="^(en|ko)$")
    sandbox: bool = Field(False, description="Xcode 개발 빌드면 true (APNs 개발 서버로 보냄)")


class LiveActivityTokenOut(BaseModel):
    token: str = Field(..., min_length=32, max_length=400)


@router.post("/live-activity/token")
@limiter.limit("30/minute")
async def register_live_activity_token(
    request: Request,
    response: Response,
    body: LiveActivityTokenIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """앱이 ActivityKit 에서 받은 토큰을 맡긴다. 같은 종류의 예전 토큰은 끈다(기기 하나, 떠 있는 것 하나 기준)."""
    if not _HEX.match(body.token):
        raise HTTPException(status_code=422, detail="token must be hex")
    token = body.token.lower()
    now = datetime.now(timezone.utc)
    existing = (await db.execute(
        select(LiveActivityToken).where(LiveActivityToken.token == token)
    )).scalar_one_or_none()
    # 같은 사용자의 같은 종류 예전 토큰은 끈다
    await db.execute(
        update(LiveActivityToken)
        .where(LiveActivityToken.user_id == current_user.id, LiveActivityToken.kind == body.kind,
               LiveActivityToken.token != token, LiveActivityToken.status == "active")
        .values(status="replaced")
    )
    if existing:
        existing.user_id = current_user.id
        existing.kind = body.kind
        existing.activity_id = body.activity_id
        existing.lang = body.lang
        existing.sandbox = body.sandbox
        existing.status = "active"
        existing.last_seen_at = now
    else:
        db.add(LiveActivityToken(
            user_id=current_user.id, kind=body.kind, token=token, activity_id=body.activity_id,
            lang=body.lang, sandbox=body.sandbox, status="active", created_at=now, last_seen_at=now,
        ))
    await db.flush()
    return {"ok": True}


@router.delete("/live-activity/token")
@limiter.limit("30/minute")
async def remove_live_activity_token(
    request: Request,
    response: Response,
    body: LiveActivityTokenOut,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """사용자가 아일랜드를 닫았거나 앱에서 끄면 부른다."""
    await db.execute(
        update(LiveActivityToken)
        .where(LiveActivityToken.user_id == current_user.id, LiveActivityToken.token == body.token.lower())
        .values(status="ended")
    )
    await db.flush()
    return {"ok": True}
