"""
업무용 CSV 내보내기와 상업용 API 가 같이 쓰는 줄 모양 (요금제 개편 PRD H-3).

넣는 것: 이야기 id, 우리 제목(여러 기사로 새로 쓴 요약 제목), 나라, 분야, 피해 단계(1~4), 확인된 독립 매체 수,
처음·마지막 기사 시각, 흐린 좌표, 출처 이름과 링크.
넣지 않는 것: 원문 기사 제목·본문, IMF 교역 숫자(허락 전), 비상업 데이터(UCDP·GDELT 이벤트, IODA 등), 0~100 점수.

묶음 제목은 보통 AI 가 새로 쓴 우리 글이지만, AI 제목이 실패하면 첫 기사 제목을 그대로 쓴다(worker/daily/edition.py).
그런 묶음은 제목을 비우고 title_withheld=true 로 둔다. 출처 링크로 원문을 볼 수 있다.
"""
from __future__ import annotations

import csv
import io
from datetime import datetime, timezone
from typing import Iterable, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.story_archive import StoryArchive
from backend.app.services.cause_relevance import HIDE, assess_cluster
from backend.app.services.geo_safety import blur_point
from backend.app.services.severity_level import level_of

TERMS_URL = "https://www.wewantpeace.live/terms"
ATTRIBUTION = ("Summaries and verification by WeWantPeace. Each story links to the original reporting; "
               "headlines and article text belong to their publishers and are not included.")

CSV_COLUMNS = (
    "id", "title", "title_withheld", "country_code", "topic", "level", "independent_sources",
    "first_seen", "last_seen", "lat", "lon", "location_precision_km", "outlets", "outlet_urls",
)


def _aware(t: Optional[datetime]) -> Optional[datetime]:
    if t is None:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _norm(t: Optional[str]) -> str:
    return " ".join((t or "").split()).strip().lower()


async def verbatim_titles(db: AsyncSession, titles: Iterable[str]) -> set[str]:
    """기사 제목과 글자가 똑같은 묶음 제목(정규화 후). normalized_events 는 심각도 0 만 지워지므로 대부분 남아 있다."""
    from backend.app.models.normalized_event import NormalizedEvent
    wanted = {t for t in titles if t}
    found: set[str] = set()
    items = list(wanted)
    for i in range(0, len(items), 500):
        chunk = items[i:i + 500]
        rows = (await db.execute(select(NormalizedEvent.title).where(NormalizedEvent.title.in_(chunk)))).scalars()
        found.update(_norm(t) for t in rows)
    return found


def row_of(a: StoryArchive, withheld: bool) -> dict:
    last = _aware(a.last_event_at)
    point = blur_point(a.lat, a.lon, a.topic, last)
    outlets = [o for o in (a.outlets or []) if isinstance(o, dict) and o.get("name")]
    return {
        "id": str(a.id),
        "title": None if withheld else a.title,
        "title_withheld": withheld,
        "country_code": a.country_code,
        "topic": a.topic,
        "level": level_of(a),
        "independent_sources": a.independent_sources or 0,
        "first_seen": _aware(a.first_event_at).isoformat() if a.first_event_at else None,
        "last_seen": last.isoformat() if last else None,
        "lat": point.lat,
        "lon": point.lon,
        "location_precision_km": point.precision_km,
        "outlets": [{"name": o["name"], "url": o.get("url")} for o in outlets],
    }


async def export_rows(db: AsyncSession, since: datetime, until: datetime, *, country: Optional[str] = None,
                      limit: int = 5000, verified_only: bool = True, story_id: Optional[str] = None) -> list[dict]:
    q = select(StoryArchive).where(StoryArchive.severity > 0)
    if story_id:
        q = q.where(StoryArchive.id == story_id)
    else:
        q = q.where(StoryArchive.last_event_at >= since, StoryArchive.last_event_at <= until)
    if verified_only:
        q = q.where(StoryArchive.is_verified.is_(True))
    if country:
        q = q.where(StoryArchive.country_code == country.strip().upper()[:4])
    rows = (await db.execute(q.order_by(StoryArchive.last_event_at.desc()).limit(limit * 2 + 20))).scalars().all()
    kept = [a for a in rows if assess_cluster(a).status != HIDE][:limit]
    verbatim = await verbatim_titles(db, [a.title for a in kept])
    return [row_of(a, _norm(a.title) in verbatim) for a in kept]


def _cell(v) -> str:
    """스프레드시트 수식 주입 막기: =, +, -, @, 탭, CR 로 시작하는 글자 앞에 작은따옴표 (OWASP CSV Injection)."""
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") else s


def to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(CSV_COLUMNS)
    for r in rows:
        w.writerow([
            r["id"], _cell(r["title"]), "true" if r["title_withheld"] else "false", r["country_code"] or "",
            r["topic"], r["level"], r["independent_sources"], r["first_seen"] or "", r["last_seen"] or "",
            "" if r["lat"] is None else r["lat"], "" if r["lon"] is None else r["lon"],
            "" if r["location_precision_km"] is None else r["location_precision_km"],
            _cell(" | ".join(o["name"] for o in r["outlets"])),
            _cell(" | ".join(o.get("url") or "" for o in r["outlets"])),
        ])
    return buf.getvalue()
