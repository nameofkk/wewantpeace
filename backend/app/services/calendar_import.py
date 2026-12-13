"""
일정(ICS 달력 파일) 가져오기 (요금제 개편 PRD H-4).

- 파일 올리기(최대 1MB) 또는 달력 구독 주소. 구독 주소는 Google 캘린더 비공개 iCal, Outlook, iCloud, TripIt 만 받는다
  (서버가 아무 주소나 부르지 않게). webcal:// 은 https:// 로 바꿔 읽는다.
- 일정의 장소(LOCATION) 글자를 도시 자료(GeoNames)로 찾아, 그 도시 반경 50km 장소를 일정 날짜와 함께 만든다.
  못 찾은 일정은 돌려준다(저장하지 않음). 일정 제목은 저장하지 않는다(사적인 글일 수 있어서).
- 같은 주소를 다시 읽으면 그 주소에서 만든 장소를 새 일정에 맞춘다(새로 생긴 건 만들고, 없어진 건 지움).
- 장소 개수는 요금제 한도 안에서만 만든다. 넘치는 일정은 못 찾은 일정 목록에 reason=limit 로.
- Google·Microsoft 계정으로 달력을 직접 읽는 방식(OAuth)은 쓰지 않는다(PRD 9장).
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import Optional
from urllib.parse import urlsplit, urlunsplit

import httpx
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.entitlements import limits_for
from backend.app.models.pricing import CalendarFeed
from backend.app.models.user import User, UserArea
from backend.app.services.places import DEFAULT_RADIUS_KM, match_location

logger = logging.getLogger(__name__)

MAX_BYTES = 1_000_000
MAX_EVENTS = 500
FETCH_TIMEOUT_S = 15.0
MAX_REDIRECTS = 3
PAST_GRACE_DAYS = 1  # 끝난 지 하루 넘은 일정은 가져오지 않는다

_FEED_HOSTS = {"calendar.google.com", "outlook.office365.com", "outlook.live.com", "tripit.com", "www.tripit.com"}
_FEED_SUFFIXES = (".icloud.com",)


class FeedUrlError(ValueError):
    pass


def normalize_feed_url(url: str) -> str:
    """허용된 달력 구독 주소면 https 주소로 돌려준다. 아니면 FeedUrlError."""
    if not url or len(url) > 1000:
        raise FeedUrlError("bad_url")
    url = url.strip()
    if url.lower().startswith("webcal://"):
        url = "https://" + url[len("webcal://"):]
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        raise FeedUrlError("bad_url")
    if parts.scheme != "https":
        raise FeedUrlError("https_only")
    if parts.username or parts.password or "@" in parts.netloc:
        raise FeedUrlError("bad_url")
    if port not in (None, 443):
        raise FeedUrlError("bad_port")
    host = (parts.hostname or "").lower().rstrip(".")
    if not (host in _FEED_HOSTS or any(host.endswith(s) and len(host) > len(s) for s in _FEED_SUFFIXES)):
        raise FeedUrlError("host_not_allowed")
    return urlunsplit(("https", host, parts.path or "/", parts.query, ""))


@dataclass
class IcsEvent:
    uid: str
    summary: str
    location: str
    start: Optional[date]
    end: Optional[date]


def _unfold(text: str) -> list[str]:
    """RFC 5545 3.1: 줄 첫 글자가 공백·탭이면 앞 줄에 붙인다."""
    out: list[str] = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if raw[:1] in (" ", "\t") and out:
            out[-1] += raw[1:]
        else:
            out.append(raw)
    return out


def _unescape(v: str) -> str:
    return (v.replace("\\n", "\n").replace("\\N", "\n").replace("\\,", ",")
             .replace("\\;", ";").replace("\\\\", "\\"))


def _parse_date(value: str) -> Optional[date]:
    m = re.match(r"(\d{4})(\d{2})(\d{2})", value.strip())
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def parse_ics(text: str) -> list[IcsEvent]:
    """VEVENT 의 UID, SUMMARY, LOCATION, DTSTART, DTEND 만 읽는 작은 파서.
    날짜만 쓰므로 시간대(TZID)는 무시한다. 종일 일정의 DTEND 는 다음 날이라(RFC 5545) 하루 뺀다."""
    events: list[IcsEvent] = []
    cur: Optional[dict] = None
    for line in _unfold(text):
        if not line:
            continue
        upper = line.upper()
        if upper.startswith("BEGIN:VEVENT"):
            cur = {}
            continue
        if upper.startswith("END:VEVENT"):
            if cur is not None:
                start = _parse_date(cur.get("DTSTART", ""))
                end = _parse_date(cur.get("DTEND", "")) if cur.get("DTEND") else None
                if end and cur.get("_DTEND_DATE") and start and end > start:
                    end = end - timedelta(days=1)
                events.append(IcsEvent(
                    uid=cur.get("UID", "")[:200], summary=_unescape(cur.get("SUMMARY", ""))[:200],
                    location=_unescape(cur.get("LOCATION", ""))[:300], start=start, end=end or start,
                ))
                if len(events) >= MAX_EVENTS:
                    break
            cur = None
            continue
        if cur is None or ":" not in line:
            continue
        head, value = line.split(":", 1)
        name, *params = head.split(";")
        name = name.upper()
        if name in ("UID", "SUMMARY", "LOCATION", "DTSTART", "DTEND"):
            cur[name] = value
            if name == "DTEND" and any(p.upper() == "VALUE=DATE" for p in params):
                cur["_DTEND_DATE"] = True
            if name == "DTEND" and re.fullmatch(r"\d{8}", value.strip()):
                cur["_DTEND_DATE"] = True
    return events


def fetch_feed(url: str) -> str:
    """구독 주소를 읽는다. 넘겨주기(redirect)는 허용된 주소로만 3번까지. 1MB 넘으면 FeedUrlError('too_large')."""
    current = normalize_feed_url(url)
    with httpx.Client(timeout=FETCH_TIMEOUT_S, follow_redirects=False,
                      headers={"User-Agent": "WeWantPeace/1.0 (calendar import)"}) as client:
        for _ in range(MAX_REDIRECTS + 1):
            with client.stream("GET", current) as r:
                if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("location"):
                    current = normalize_feed_url(str(httpx.URL(current).join(r.headers["location"])))
                    continue
                if r.status_code != 200:
                    raise FeedUrlError(f"http_{r.status_code}")
                chunks: list[bytes] = []
                size = 0
                for chunk in r.iter_bytes():
                    size += len(chunk)
                    if size > MAX_BYTES:
                        raise FeedUrlError("too_large")
                    chunks.append(chunk)
                return b"".join(chunks).decode("utf-8", errors="replace")
    raise FeedUrlError("too_many_redirects")


async def import_events(db: AsyncSession, user: User, feed: CalendarFeed, events: list[IcsEvent],
                        today: Optional[date] = None) -> dict:
    """일정으로 장소를 만들거나 맞춘다. 돌려주는 값: created, kept, removed, unmatched(목록)."""
    today = today or datetime.now(timezone.utc).date()
    lim = limits_for(user.plan)
    unmatched: list[dict] = []
    wanted: dict[tuple, dict] = {}
    for ev in events:
        if ev.start is None:
            unmatched.append({"summary": ev.summary, "location": ev.location, "reason": "no_date"})
            continue
        if (ev.end or ev.start) < today - timedelta(days=PAST_GRACE_DAYS):
            continue  # 이미 지난 일정은 조용히 건너뜀
        if not ev.location.strip():
            unmatched.append({"summary": ev.summary, "location": "", "reason": "no_location"})
            continue
        city = match_location(ev.location)
        if not city:
            unmatched.append({"summary": ev.summary, "location": ev.location, "reason": "not_found"})
            continue
        key = (city.geonameid, ev.start, ev.end or ev.start)
        wanted.setdefault(key, {"city": city, "summary": ev.summary, "location": ev.location})

    existing = (await db.execute(
        select(UserArea).where(UserArea.user_id == user.id, UserArea.feed_id == feed.id)
    )).scalars().all()
    by_key = {(a.geonameid, a.starts_on, a.ends_on): a for a in existing}

    removed = 0
    for key, area in by_key.items():
        if key not in wanted:
            await db.delete(area)
            removed += 1
    await db.flush()

    active_count = (await db.execute(
        select(func.count()).select_from(UserArea)
        .where(UserArea.user_id == user.id, UserArea.is_active == True)
    )).scalar() or 0

    created = 0
    kept = 0
    for key, w in sorted(wanted.items(), key=lambda kv: kv[0][1]):
        if key in by_key:
            kept += 1
            continue
        if active_count >= lim.places:
            unmatched.append({"summary": w["summary"], "location": w["location"], "reason": "limit"})
            continue
        city = w["city"]
        db.add(UserArea(
            user_id=user.id, area_type="radius", country_code=city.country, label=city.name,
            lat=city.lat, lon=city.lon, radius_km=DEFAULT_RADIUS_KM, geonameid=city.geonameid,
            starts_on=key[1], ends_on=key[2], source="ics", feed_id=feed.id,
            notify_verified=True, notify_fast=False,
        ))
        active_count += 1
        created += 1
    await db.flush()
    return {"created": created, "kept": kept, "removed": removed, "unmatched": unmatched[:100]}


async def sync_feed(db: AsyncSession, feed: CalendarFeed, text: Optional[str] = None) -> dict:
    """한 구독을 다시 읽어 맞춘다. text 를 주면(파일 올리기) 주소를 읽지 않는다."""
    user = await db.get(User, feed.user_id)
    if not user or limits_for(user.plan).calendar_feeds <= 0:
        feed.last_status = "plan"
        return {"status": "plan"}
    try:
        if text is None:
            if not feed.url:
                return {"status": "no_url"}
            import asyncio
            text = await asyncio.to_thread(fetch_feed, feed.url)
        events = parse_ics(text)
        result = await import_events(db, user, feed, events)
        feed.last_status = "ok"
        feed.event_count = min(len(events), 32767)
        result["status"] = "ok"
        result["events"] = len(events)
    except FeedUrlError as e:
        feed.last_status = str(e)[:32]
        result = {"status": str(e)}
    except Exception as e:
        logger.warning("일정 가져오기 실패: feed=%s err=%s", feed.id, type(e).__name__)
        feed.last_status = "error"
        result = {"status": "error"}
    feed.last_synced_at = datetime.now(timezone.utc)
    await db.flush()
    return result


async def sync_all_feeds(db: AsyncSession) -> dict:
    feeds = (await db.execute(
        select(CalendarFeed).where(CalendarFeed.url.is_not(None), CalendarFeed.is_active == True)
    )).scalars().all()
    ok = 0
    for f in feeds:
        r = await sync_feed(db, f)
        ok += 1 if r.get("status") == "ok" else 0
    return {"feeds": len(feeds), "ok": ok}


async def remove_feed(db: AsyncSession, feed: CalendarFeed) -> int:
    """구독을 지우면 그 구독에서 만든 장소도 같이 지운다 (FK CASCADE 가 없는 SQLite 테스트에서도 같게)."""
    res = await db.execute(delete(UserArea).where(UserArea.feed_id == feed.id))
    await db.delete(feed)
    await db.flush()
    return res.rowcount or 0
