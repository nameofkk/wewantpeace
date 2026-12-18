"""
발사 지역(공격 경로 재료) 모으기 (2026-12-17).

왜 이렇게 하나
  바로 받아 쓸 수 있는 발사 지점 데이터는 없다 (ACLED 는 기업 유료 라이선스, 이스라엘 경보 서비스는 발사 지점이
  없음. 조사: /mnt/project-files/conflict/launch-origin-research-1217.md). 대신 우크라이나 공군과 이스라엘군은 매일
  발표에서 발사 지역 이름을 밝힌다. 예: "drones were launched from the directions of Oryol, Bryansk, Primorsko-Akhtarsk
  and Millerovo in Russia, as well as from occupied Donetsk and Hvardiiske in Crimea" (공군 발표를 옮긴 기사).
  그 발표에는 맞은 곳이 거의 없다 ("20곳에 타격"). 그래서 맞은 곳은 이미 있는 교전 점(GDELT·UCDP)을 쓰고,
  발사 지역만 붙인다.

순서 (15분마다)
  1. 새로 모인 기사(raw_events, RSS·텔레그램)에서 "launched from …", "з напрямків: …" 같은 문장을 찾고, 그 조각에서
     발사 지역 사전(launch_sites.SITES)의 이름을 고른다. 문장에 드론·미사일 낱말이 있어야 한다.
     "from" 뒤라도 at·on·toward·against 같은 낱말 뒤의 이름은 과녁이라 안 쓴다.
  2. 찾은 발표를 Redis 에 30시간 둔다 (맞은 곳 점은 기사보다 늦게 들어오므로 매번 다시 맞춰 본다).
  3. 발표 시각 16시간 전 ~ 8시간 뒤 사이, 그 발표가 겨냥한 나라의 교전 점 중 장거리 공격을 받는 도시
     (launch_sites.TARGET_CITIES) 40km 안의 점에, 발표에 나온 발사 지역 중 가장 가까운 곳을 '추정' 발사 지역으로 붙인다.
     이미 발사 지역이 있는 점은 건드리지 않는다.

화면에는 "발사 지역, 추정" 과 발표 출처(우크라이나 공군·이스라엘군·보도), 기사 링크를 같이 보인다.
좌표는 API 가 교전 점과 같은 규칙으로 흐린다 (routers/conflict.py, services/geo_safety).
DB 변경 없음: origin_lat·origin_lon·origin_estimated 는 이미 있던 칸이고, 이름·출처는 raw.origin 에 둔다.
"""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from sqlalchemy import or_, select

from backend.app.models.conflict_event import ConflictEvent
from backend.app.models.raw_event import RawEvent
from backend.app.models.source_channel import SourceChannel
from worker.collector import launch_sites as LS

logger = logging.getLogger(__name__)

_LAST_KEY = "launch:last_collected"
_REPORTS_KEY = "launch:reports"
FIRST_LOOKBACK_HOURS = 36        # 처음 돌 때(또는 Redis 가 비었을 때) 되짚는 범위
KEEP_HOURS = 30                  # 발표를 맞춰 보는 기간
WINDOW_BEFORE = timedelta(hours=16)   # 밤사이 공격(전날 18시부터)을 아침에 발표한다
WINDOW_AFTER = timedelta(hours=8)     # 맞은 곳 기사는 발표보다 늦게 나온다
ELIGIBLE_TYPES = ("air_strike", "bombing", "battle", "unconventional")
MAX_ROWS = 3000

# SQL 에서 먼저 거르는 낱말 (긴 본문 전체를 매번 다 읽지 않게)
_SQL_HINTS = ("%launched from%", "%fired from%", "%from the direction%", "%напрямк%", "%направлени%")

_WEAPON = re.compile(
    r"(?<![a-z])(?:drones?|uavs?|shaheds?|gerans?|gerberas?|missiles?|rockets?|projectiles?|iskanders?|kinzhals?|"
    r"kalibrs?|kh-\d+|ballistic|cruise)(?![a-z])"
    r"|бпла|дрон|ракет|шахед|shahed|ударн",
    re.IGNORECASE,
)
_EN_CLAUSE = (
    re.compile(r"(?<![a-z])(?:launched|launches|launching|fired|firing|lobbed|sent)(?![a-z])[^.;!?]{0,140}?"
               r"(?<![a-z])from(?![a-z])(?P<c>[^.;!?]*)", re.IGNORECASE),
    re.compile(r"(?<![a-z])from\s+the\s+directions?\s+of(?![a-z])(?P<c>[^.;!?]*)", re.IGNORECASE),
)
_UK_CLAUSE = (
    re.compile(r"(?<![а-яіїєґ])з\s+напрямк\w*\s*:?(?P<c>[^.;!?]*)", re.IGNORECASE),
    re.compile(r"(?<![а-яіїєґ])з\s+район\w*(?P<c>[^.;!?]*)", re.IGNORECASE),
    re.compile(r"(?<![а-яіїєґ])з\s+акваторі\w*(?P<c>[^.;!?]*)", re.IGNORECASE),
    re.compile(r"(?<![а-яё])с\s+направлени\w*\s*:?(?P<c>[^.;!?]*)", re.IGNORECASE),
    re.compile(r"(?<![а-яё])из\s+район\w*(?P<c>[^.;!?]*)", re.IGNORECASE),
    re.compile(r"(?<![а-яё])с\s+акватори\w*(?P<c>[^.;!?]*)", re.IGNORECASE),
)
# "from" 뒤라도 이 낱말 뒤는 과녁이다: "drones launched from Ukraine at Bryansk"
_EN_CUT = re.compile(r"(?<![a-z])(?:at|on|onto|toward|towards|against|targeting|targeted|into|over|hitting|striking|"
                     r"in\s+the\s+direction\s+of|aimed)(?![a-z])", re.IGNORECASE)
_SEA_OVER = re.compile(r"(?<![a-z])over\s+(?=the\s+(?:caspian|black|azov)|caspian|the\s+sea\s+of\s+azov)", re.IGNORECASE)
_UK_CUT = re.compile(r"(?<![а-яіїєґё])(?:в|у|на|по|проти|против)\s", re.IGNORECASE)  # "з напрямку Курська на Суми"
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")


def _clauses(sentence: str) -> list[str]:
    out = []
    for rx in _EN_CLAUSE:
        for m in rx.finditer(sentence):
            c = _SEA_OVER.sub("", m.group("c"))
            out.append(_EN_CUT.split(c, 1)[0])
    for rx in _UK_CLAUSE:
        for m in rx.finditer(sentence):
            out.append(_UK_CUT.split(m.group("c"), 1)[0])
    return out


def extract_sites(text: str) -> list[LS.Site]:
    """기사 글에서 발사 지역을 찾는다. 드론·미사일 낱말이 그 문장이나 앞뒤 문장에 있을 때 'from …' 조각만 본다."""
    seen: dict[str, LS.Site] = {}
    sents = [x for x in _SENT_SPLIT.split(text or "") if x.strip()]
    for i, sentence in enumerate(sents):
        # 드론·미사일 낱말은 그 문장이나 바로 앞뒤 문장에 ("Launches were carried out from Kursk … . Russia attacked with 86 drones.")
        if not _WEAPON.search(" ".join(sents[max(0, i - 1):i + 2])):
            continue
        for clause in _clauses(sentence):
            for s in LS.find_sites(clause):
                seen.setdefault(s.id, s)
    sites = list(seen.values())
    if any(s.cc == "UA" and not s.general and s.id not in ("donetsk", "luhansk") for s in sites):
        sites = [s for s in sites if s.id != "crimea"]
    return sites


_BASIS = (
    ("ua_af", re.compile(r"\bair\s+force\b|повітрян\w*\s+сил|воздушн\w*\s+сил", re.IGNORECASE)),
    ("idf", re.compile(r"\bIDF\b|Israel\s+Defen[cs]e\s+Forces|Israeli\s+(?:military|army)|ЦАХАЛ", re.IGNORECASE)),
)


def basis_of(text: str) -> str:
    """발사 지역을 밝힌 쪽: ua_af(우크라이나 공군), idf(이스라엘군), news(그 밖 보도)."""
    for key, rx in _BASIS:
        if rx.search(text or ""):
            return key
    return "news"


@dataclass
class Report:
    rid: str
    at: datetime
    sites: list[str]
    basis: str
    outlet: str
    url: str

    def to_json(self) -> str:
        return json.dumps({"at": self.at.isoformat(), "sites": self.sites, "basis": self.basis,
                           "outlet": self.outlet, "url": self.url})

    @classmethod
    def from_json(cls, rid: str, s: str) -> "Report | None":
        try:
            d = json.loads(s)
            return cls(rid, datetime.fromisoformat(d["at"]), [x for x in d["sites"] if x in LS.SITE_BY_ID],
                       d.get("basis", "news"), d.get("outlet", ""), d.get("url", ""))
        except (ValueError, KeyError, TypeError):
            return None

    def targets(self) -> set[str]:
        return {cc for sid in self.sites for cc in LS.SITE_BY_ID[sid].targets}


@dataclass
class LaunchResult:
    scanned: int = 0
    reports: int = 0
    attached: int = 0
    errors: list[str] = field(default_factory=list)


def _published(meta: dict | None, fallback: datetime) -> datetime:
    try:
        t = datetime.fromisoformat((meta or {}).get("published", ""))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except (ValueError, TypeError):
        return fallback


def pick_origin(ev: ConflictEvent, reports: list[Report]) -> tuple[Report, LS.Site] | None:
    """이 교전 점에 붙일 발표와 발사 지역. 시간 창 안 발표 중 가장 가까운 시각, 그 발표의 발사 지역 중 가장 가까운 곳."""
    if ev.event_type not in ELIGIBLE_TYPES or ev.origin_lat is not None:
        return None
    if LS.near_target_city(ev.country_code, ev.lat, ev.lon) is None:
        return None
    t = ev.occurred_at if ev.occurred_at.tzinfo else ev.occurred_at.replace(tzinfo=timezone.utc)
    best: tuple[float, Report] | None = None
    for r in reports:
        if ev.country_code not in r.targets() or not (r.at - WINDOW_BEFORE <= t <= r.at + WINDOW_AFTER):
            continue
        gap = abs((t - r.at).total_seconds())
        if best is None or gap < best[0]:
            best = (gap, r)
    if best is None:
        return None
    r = best[1]
    sites = [LS.SITE_BY_ID[s] for s in r.sites if ev.country_code in LS.SITE_BY_ID[s].targets]
    site = min(sites, key=lambda s: LS.km_between(ev.lat, ev.lon, s.lat, s.lon))
    return r, site


class LaunchOriginCollector:

    async def scan_articles(self, db, redis, now: datetime) -> tuple[int, int]:
        """새 기사에서 발사 지역 발표를 찾아 Redis 에 둔다. (훑은 기사 수, 찾은 발표 수)"""
        floor = now - timedelta(hours=FIRST_LOOKBACK_HOURS)
        since = floor
        last = await redis.get(_LAST_KEY)
        if last:
            try:
                since = max(floor, datetime.fromisoformat(last))
            except ValueError:
                pass
        rows = (await db.execute(
            select(RawEvent.id, RawEvent.raw_text, RawEvent.raw_metadata, RawEvent.collected_at, SourceChannel.display_name)
            .outerjoin(SourceChannel, RawEvent.source_channel_id == SourceChannel.id)
            .where(
                RawEvent.source_type.in_(("rss", "telegram")),
                RawEvent.collected_at > since,
                or_(*[RawEvent.raw_text.ilike(h) for h in _SQL_HINTS]),
            )
            .order_by(RawEvent.collected_at)
            .limit(MAX_ROWS)
        )).all()
        found = 0
        newest = since
        for rid, text, meta, collected_at, outlet in rows:
            collected_at = collected_at if collected_at.tzinfo else collected_at.replace(tzinfo=timezone.utc)
            newest = max(newest, collected_at)
            full = f"{(meta or {}).get('title', '')}\n{text or ''}"
            sites = extract_sites(full)
            if not sites:
                continue
            rep = Report(str(rid), _published(meta, collected_at), [s.id for s in sites], basis_of(full),
                         (outlet or "")[:80], str((meta or {}).get("link", ""))[:512])
            await redis.hset(_REPORTS_KEY, rep.rid, rep.to_json())
            found += 1
        if rows:
            await redis.set(_LAST_KEY, newest.isoformat(), ex=7 * 24 * 3600)
        await redis.expire(_REPORTS_KEY, 3 * 24 * 3600)
        return len(rows), found

    async def load_reports(self, redis, now: datetime) -> list[Report]:
        raw = await redis.hgetall(_REPORTS_KEY)
        keep, drop = [], []
        for rid, s in (raw or {}).items():
            r = Report.from_json(rid, s)
            if r is None or not r.sites or r.at < now - timedelta(hours=KEEP_HOURS):
                drop.append(rid)
            else:
                keep.append(r)
        if drop:
            await redis.hdel(_REPORTS_KEY, *drop)
        return keep

    async def attach(self, db, reports: list[Report], now: datetime) -> int:
        if not reports:
            return 0
        targets = set().union(*(r.targets() for r in reports))
        since = min(r.at for r in reports) - WINDOW_BEFORE
        events = (await db.execute(
            select(ConflictEvent).where(
                ConflictEvent.country_code.in_(sorted(targets)),
                ConflictEvent.occurred_at >= since,
                ConflictEvent.origin_lat.is_(None),
                ConflictEvent.event_type.in_(ELIGIBLE_TYPES),
            )
        )).scalars().all()
        n = 0
        for ev in events:
            got = pick_origin(ev, reports)
            if got is None:
                continue
            r, site = got
            ev.origin_lat, ev.origin_lon, ev.origin_estimated = site.lat, site.lon, True
            ev.raw = {**(ev.raw or {}), "origin": {
                "site": site.id, "name": site.label, "cc": site.cc, "km": site.km, "basis": r.basis,
                "outlet": r.outlet, "url": r.url, "report_at": r.at.isoformat(),
            }}
            ev.updated_at = now
            n += 1
        if n:
            await db.flush()
        return n

    async def collect(self, db, redis) -> LaunchResult:
        res = LaunchResult()
        now = datetime.now(timezone.utc)
        try:
            res.scanned, res.reports = await self.scan_articles(db, redis, now)
        except Exception as e:  # noqa: BLE001 — 기사 훑기가 실패해도 이미 찾은 발표로 붙이기는 한다
            res.errors.append(f"scan: {e}")
        res.attached = await self.attach(db, await self.load_reports(redis, now), now)
        return res
