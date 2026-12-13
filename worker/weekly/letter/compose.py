"""주간 편지("우주에서 온 편지") 한 호에 들어갈 사실을 모은다.

디자인 원본: mail-revamp/시안 (디자인 세션, 브랜치 claude/design-guide 커밋 023fabb), 규칙은 docs/DESIGN_GUIDE.md 9장.
시안은 한 호를 손으로 만든 것이고, 여기서는 그 칸들을 매주 운영 데이터로 채운다.

edition.build_edition 이 만든 data(기사·AI 문구·세 줄)에 더해 data["letter"] 에 다음을 넣는다:
  no          : 호수 (2026-W50 = 14호, 시안과 같은 번호에서 매주 1씩)
  asof        : 데이터 기준 시각 (UTC ISO)
  numbers     : reports/reports_prev(읽은 보도), events/events_prev(묶은 사건), verified/pool(확인됨, 상위 몇 개 중)
  lead        : 대표 기사 출처: outlets[{name,url}] 3곳, first{name,at}, heads[{outlet,at,title,title_ko,url}] 4곳,
                graph{dates[], counts[]} (날마다 들어온 보도 수, 센 값)
  postcard    : NASA 우주정거장 사진 {src, nasa_id, date, place_en, place_ko, url} 또는 None
  photos      : {cluster_id: {src, w?, title_en, title_ko, credit_en, credit_ko, url, hand_en, hand_ko}} 편집자가 고른 사진
                (기사 사진은 쓰지 않는다, 지침 9-4. 자동으로는 고르지 않고 data["letter_override"] 로만 들어온다)
  override 로 덮을 수 있는 것: photos, postcard, ps_en/ps_ko, slip/hand 문구, heads_note_en/ko

사진·숫자는 지어내지 않는다. 못 찾은 칸은 비워 두고, render 가 그 칸을 뺀다.
"""
from __future__ import annotations

import logging
import math
from datetime import datetime, timedelta, timezone

from sqlalchemy import text as sa_text
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

# 시안의 14호(2026-12-13, ISO 2026-W50)에서 이어 센다
_NO_BASE = (2026, 50, 14)
VERIFIED_POOL = 400
NASA_SEARCH = "https://images-api.nasa.gov/search"
NASA_ASSET = "https://images-api.nasa.gov/asset/{}"


def issue_no(week_key: str) -> int:
    """'2026-W50' → 14. ISO 주를 실제 날짜로 바꿔 주 수 차이를 센다 (해가 바뀌어도 맞게)."""
    y, w = week_key.split("-W")
    by, bw, bn = _NO_BASE
    d = datetime.fromisocalendar(int(y), int(w), 1)
    base = datetime.fromisocalendar(by, bw, 1)
    return bn + (d - base).days // 7


# ── 숫자 ────────────────────────────────────────────────────────────────────

async def week_counts(db: AsyncSession, now: datetime) -> dict:
    """공개 /public/weekly-summary 와 같은 셈: 읽은 보도(normalized_events), 새로 묶인 사건(issue_clusters)."""
    a, b = now - timedelta(days=7), now - timedelta(days=14)
    q_rep = "SELECT count(*) FROM normalized_events WHERE created_at >= :s AND created_at < :e"
    q_evt = "SELECT count(*) FROM issue_clusters WHERE first_event_at >= :s AND first_event_at < :e"
    out = {}
    for key, q in (("reports", q_rep), ("events", q_evt)):
        out[key] = int((await db.execute(sa_text(q), {"s": a, "e": now})).scalar() or 0)
        out[key + "_prev"] = int((await db.execute(sa_text(q), {"s": b, "e": a})).scalar() or 0)
    return out


async def verified_count(db: AsyncSession, now: datetime, pool: int = VERIFIED_POOL) -> dict:
    """중요도 상위 pool 개 사건 중 서로 다른 매체 3곳 이상(D등급 제외)이 보도한 사건 수.

    매체 세기는 worker/social/brief.gather_context 와 같다: 모음 채널(GDELT)은 기사마다 붙은 도메인을 센다.
    """
    since = now - timedelta(days=7)
    n = (await db.execute(sa_text(
        """
        WITH top AS (
            SELECT id FROM issue_clusters
            WHERE last_event_at >= :since AND severity > 0
            ORDER BY kscore DESC LIMIT :pool
        ), src AS (
            SELECT ce.cluster_id,
                   count(DISTINCT CASE WHEN re.raw_metadata->>'aggregator' IS NOT NULL
                                            AND re.raw_metadata->>'domain' IS NOT NULL
                                       THEN 'd:' || (re.raw_metadata->>'domain')
                                       ELSE 'c:' || re.source_channel_id::text END) AS n
            FROM top
            JOIN cluster_events ce ON ce.cluster_id = top.id
            JOIN normalized_events ne ON ne.id = ce.event_id
            JOIN raw_events re ON re.id = ne.raw_event_id
            WHERE ne.event_time >= :since AND COALESCE(ne.source_tier, 'D') <> 'D'
              AND re.source_channel_id IS NOT NULL
            GROUP BY ce.cluster_id
        )
        SELECT count(*) FROM src WHERE n >= 3
        """), {"since": since, "pool": pool})).scalar() or 0
    total = (await db.execute(sa_text(
        "SELECT count(*) FROM (SELECT 1 FROM issue_clusters WHERE last_event_at >= :since AND severity > 0 "
        "ORDER BY kscore DESC LIMIT :pool) t"), {"since": since, "pool": pool})).scalar() or 0
    return {"verified": int(n), "pool": int(total)}


# ── 대표 기사의 매체·제목 ───────────────────────────────────────────────────

async def lead_sources(db: AsyncSession, cluster_id: str, since: datetime) -> list[dict]:
    """대표 기사에 묶인 기사들 (D등급 빼고, 원문 링크가 있는 것만), 오래된 것부터."""
    rows = (await db.execute(sa_text(
        """
        SELECT ne.title, ne.title_ko, ne.event_time, ne.source_tier,
               re.source_type, re.raw_metadata->>'link' AS link,
               re.raw_metadata->>'aggregator' AS aggregator, re.raw_metadata->>'domain' AS domain,
               sc.id AS channel_id, sc.display_name
        FROM cluster_events ce
        JOIN normalized_events ne ON ne.id = ce.event_id
        LEFT JOIN raw_events re ON re.id = ne.raw_event_id
        LEFT JOIN source_channels sc ON sc.id = re.source_channel_id
        WHERE ce.cluster_id = CAST(:cid AS uuid) AND ne.event_time >= :since
        ORDER BY ne.event_time ASC
        LIMIT 400
        """), {"cid": cluster_id, "since": since})).mappings().all()
    out = []
    for r in rows:
        if (r["source_tier"] or "D") == "D" or r["channel_id"] is None:
            continue
        name = r["domain"] if (r["aggregator"] and r["domain"]) else r["display_name"]
        link = r["link"] or ""
        out.append({
            "outlet": name, "key": ("d:" + r["domain"]) if (r["aggregator"] and r["domain"]) else f"c:{r['channel_id']}",
            "tier": r["source_tier"], "at": r["event_time"].astimezone(timezone.utc).isoformat(),
            "title": (r["title"] or "").strip(), "title_ko": (r["title_ko"] or "").strip() or None,
            "url": link if link.startswith("http") else None,
        })
    return out


def pick_outlets(arts: list[dict], n: int = 3) -> list[dict]:
    """'원문으로 읽기' 링크: 믿을 만한 매체(A→B→C)부터, 매체마다 한 번, 링크 있는 것만."""
    rank = {"A": 0, "B": 1, "C": 2}
    seen, out = set(), []
    for a in sorted(arts, key=lambda a: (rank.get(a["tier"], 3), a["at"])):
        if not a["url"] or a["key"] in seen:
            continue
        seen.add(a["key"])
        out.append({"name": a["outlet"], "url": a["url"]})
        if len(out) == n:
            break
    return out


def pick_heads(arts: list[dict], n: int = 4) -> list[dict]:
    """같은 사건, 다른 제목: 서로 다른 매체의 제목을 시간 순서대로, 첫 보도부터 마지막까지 고르게 n 개."""
    seen, firsts = set(), []
    for a in arts:  # 이미 시간순
        if not a["url"] or not a["title"] or a["key"] in seen:
            continue
        seen.add(a["key"])
        firsts.append(a)
    if len(firsts) <= n:
        chosen = firsts
    else:
        idx = sorted({round(i * (len(firsts) - 1) / (n - 1)) for i in range(n)})
        chosen = [firsts[i] for i in idx]
    return [{k: a[k] for k in ("outlet", "at", "title", "title_ko", "url")} for a in chosen]


def graph_series(daily: list[dict] | None) -> dict | None:
    if not daily or sum(d["n"] for d in daily) == 0:
        return None
    return {"dates": [d["date"] for d in daily], "counts": [int(d["n"]) for d in daily]}


# ── 궤도 엽서: NASA 우주정거장 사진 ──────────────────────────────────────────

def _km(lat1, lon1, lat2, lon2) -> float:
    p = math.pi / 180
    a = (math.sin((lat2 - lat1) * p / 2) ** 2
         + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin((lon2 - lon1) * p / 2) ** 2)
    return 12742 * math.asin(math.sqrt(a))


def nearest_place(cc: str | None, lat: float | None, lon: float | None, max_km: float = 80) -> str | None:
    """사건 좌표에서 가장 가까운 도시 이름 (worker/processor/normalizer.COUNTRY_MAP 의 도시 항목).

    나라 이름 항목(같은 좌표를 여러 이름이 나눠 씀: ukraine/ukrainian)은 빼고, max_km 안에서만 고른다.
    """
    if not cc or lat is None or lon is None:
        return None
    from worker.processor import normalizer as N
    same = [(name, la, lo) for name, (c, la, lo) in N.COUNTRY_MAP.items() if c == cc.upper()]
    # 나라 가운데 좌표(나라 이름·형용사 항목, 또는 나라 코드 표)는 도시가 아니다. 같은 도시의 다른 표기(kyiv/kiev)는 먼저 나온 것
    centers = {(la, lo) for name, la, lo in same if name in (cc.lower(),)}
    if N._COUNTRY_CODE_TO_COORDS.get(cc.upper()):
        centers.add(tuple(N._COUNTRY_CODE_TO_COORDS[cc.upper()]))
    from collections import Counter
    many = Counter((la, lo) for _, la, lo in same)
    # 형용사·나라 이름처럼 같은 좌표를 셋 이상이 나눠 쓰면 나라 가운데로 본다
    centers |= {k for k, v in many.items() if v >= 3}
    best = None
    for name, la, lo in same:
        if (la, lo) in centers or not name.isascii() or " " in name and len(name) > 24:
            continue
        d = _km(lat, lon, la, lo)
        if d <= max_km and (best is None or d < best[0]):
            best = (d, name)
    return best[1].title() if best else None


def nasa_iss_photo(queries: list[str], timeout: float = 15.0) -> dict | None:
    """NASA 이미지 라이브러리에서 우주정거장 사진(번호 iss…) 1장. 공공 저작물."""
    import httpx

    for q in [x for x in queries if x]:
        try:
            r = httpx.get(NASA_SEARCH, params={"q": q, "media_type": "image"}, timeout=timeout)
            r.raise_for_status()
            items = r.json().get("collection", {}).get("items", [])
        except Exception:
            logger.warning("NASA 사진 검색 실패: %s", q, exc_info=True)
            continue
        for it in items:
            meta = (it.get("data") or [{}])[0]
            nid = (meta.get("nasa_id") or "").strip()
            if not nid.lower().startswith("iss"):
                continue
            src = _nasa_medium(nid, timeout)
            if not src:
                continue
            return {"src": src, "nasa_id": nid, "date": (meta.get("date_created") or "")[:10], "query": q,
                    "url": f"https://images.nasa.gov/details/{nid}"}
    return None


def _nasa_medium(nid: str, timeout: float) -> str | None:
    import httpx

    try:
        r = httpx.get(NASA_ASSET.format(nid), timeout=timeout)
        r.raise_for_status()
        hrefs = [i.get("href", "") for i in r.json().get("collection", {}).get("items", [])]
    except Exception:
        return None
    for suffix in ("~medium.jpg", "~large.jpg", "~orig.jpg"):
        for h in hrefs:
            if h.endswith(suffix):
                return h.replace("http://", "https://", 1)
    return None


# ── 한 호 ───────────────────────────────────────────────────────────────────

async def compose(db: AsyncSession, data: dict, now: datetime | None = None, *, fetch_photos: bool = True) -> dict:
    """data["letter"] 를 만든다. data["letter_override"] 가 있으면 그 값이 이긴다."""
    from worker.processor.clusterer import _COUNTRY_NAMES_KO
    from worker.social.brief import country_name

    now = now or datetime.now(timezone.utc)
    letter: dict = {"no": issue_no(data["week_key"]), "asof": now.astimezone(timezone.utc).isoformat()}
    numbers = await week_counts(db, now)
    numbers.update(await verified_count(db, now))
    letter["numbers"] = numbers

    stories = data.get("stories") or []
    lead = stories[0] if stories else None
    letter["lead"] = None
    letter["postcard"] = None
    if lead:
        arts = await lead_sources(db, lead["cluster_id"], now - timedelta(days=7))
        first = arts[0] if arts else None
        letter["lead"] = {
            "outlets": pick_outlets(arts),
            "first": {"name": first["outlet"], "at": first["at"]} if first else None,
            "heads": pick_heads(arts),
            "graph": graph_series(lead.get("daily")),
        }
        place = nearest_place(lead.get("cc"), lead.get("lat"), lead.get("lon"))
        cname = country_name(lead.get("cc"))
        if fetch_photos:
            pc = nasa_iss_photo([place, cname])
            if pc:
                same_place = pc["query"] == place and place
                pc["place_en"] = f"{place}, {cname}" if same_place else cname
                pc["place_ko"] = (f"{_COUNTRY_NAMES_KO.get((lead.get('cc') or '').upper(), cname)} {place}"
                                  if same_place else _COUNTRY_NAMES_KO.get((lead.get("cc") or "").upper(), cname))
                pc["city"] = place if same_place else None
                letter["postcard"] = pc
    letter["photos"] = {}

    ov = data.get("letter_override") or {}
    for k, v in ov.items():
        if k == "photos" and isinstance(v, dict):
            letter["photos"].update(v)
        else:
            letter[k] = v
    return letter
