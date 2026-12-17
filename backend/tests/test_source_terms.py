"""뉴스 출처별 재사용 조건 표(backend/app/services/source_terms.py)와 그걸 쓰는 곳들.

- 수집기: 발췌 길이 상한, 한 줄 요약 피드(Eurasianet)는 제목을 붙여 품질 필터를 통과
- 독립 출처 수: 같은 회사(RFE/RL) 채널은 한 곳으로
- 0073 마이그레이션: 새 피드 3개가 표에 있는 출처이고, 비상업 전용 피드가 없음
"""
import importlib.util
from pathlib import Path

import feedparser
from httpx import ASGITransport, AsyncClient

from backend.app.main import app
from backend.app.services import source_terms as st
from worker.collector import rss_collector as rc
from worker.processor.trending_engine import _count_independent_by_owner

ROOT = Path(__file__).resolve().parents[2]


def test_terms_for_url_matches_hosts_and_subdomains():
    assert st.terms_for_url("https://www.radiofarda.com/a/33918047.html").id == "rferl"
    assert st.terms_for_url("https://www.currenttime.tv/api/zgbip_l-vomx-tpe-v_py").id == "rferl"
    assert st.terms_for_url("https://rus.azattyq.org/a/1.html").id == "rferl"
    assert st.terms_for_url("https://gandhara.rferl.org/a/x.html").id == "rferl"
    assert st.terms_for_url("https://eurasianet.org/azerbaijan-sparks-new-feud-with-russia").id == "eurasianet"
    # 비슷하게 생긴 다른 사이트는 아님
    assert st.terms_for_url("https://notrferl.org/a") is None
    assert st.terms_for_url("https://rferl.org.example.com/a") is None
    assert st.terms_for_url("https://www.bbc.com/persian") is None
    assert st.terms_for_url("") is None
    assert st.terms_for_url(None) is None


def test_rferl_and_eurasianet_rules():
    r = st.terms_for_url("https://www.radiofarda.com/")
    assert r.label_excerpt and r.label_translation and r.link_required
    assert not r.photos_allowed and not r.ads_allowed and not r.ai_training_allowed
    assert r.free_text_required and not r.edit_allowed
    e = st.terms_for_url("https://eurasianet.org/")
    assert e.license == "CC BY-ND 4.0"
    assert e.credit_author and not e.photos_allowed and e.free_text_required and not e.edit_allowed


def test_apply_collect_rules():
    # Eurasianet: 한 줄 요약에 제목을 붙인다
    out = st.apply_collect_rules("https://eurasianet.org/rss", "Azerbaijan sparks new feud with Russia", "Baku seeking “historical justice.”")
    assert out == "Azerbaijan sparks new feud with Russia. Baku seeking “historical justice.”"
    # 제목이 이미 본문에 있으면 두 번 붙이지 않는다
    assert st.apply_collect_rules("https://eurasianet.org/rss", "Title here", "Title here and more") == "Title here and more"
    # 발췌 상한
    long = "가" * 5000
    assert len(st.apply_collect_rules("https://www.currenttime.tv/api/x", "t", long)) == 1200
    assert len(st.apply_collect_rules("https://eurasianet.org/rss", "", long)) == 600
    # 표에 없는 출처는 그대로
    assert st.apply_collect_rules("https://www.aljazeera.com/xml/rss/all.xml", "t", long) == long


EURASIANET_RSS = """<?xml version="1.0" encoding="utf-8"?>
<rss xmlns:dc="http://purl.org/dc/elements/1.1/" version="2.0" xml:base="https://eurasianet.org/">
<channel><title/><link>https://eurasianet.org/</link><description/><language>en</language>
<item><title>Azerbaijan sparks new feud with Russia</title>
<link>https://eurasianet.org/azerbaijan-sparks-new-feud-with-russia</link>
<description>Baku seeking “historical justice.”</description><pubDate>Dec 10, 2026</pubDate><dc:creator/>
<guid isPermaLink="true">https://eurasianet.org/92840</guid></item>
<item><title>Examining Kazakhstan’s anti-nuclear literary legacy</title>
<link>https://eurasianet.org/examining-kazakhstans-anti-nuclear-literary-legacy</link>
<description>When writers were keepers of “most taboo information.”</description><pubDate>Dec 11, 2026</pubDate>
<dc:creator>Azima Aidarov, Sofia Iris Gibson</dc:creator><guid isPermaLink="true">https://eurasianet.org/92841</guid></item>
</channel></rss>"""


def test_eurasianet_items_pass_quality_filter_only_with_title():
    entries = feedparser.parse(EURASIANET_RSS).entries
    assert len(entries) == 2
    for e in entries:
        raw = rc._extract_text(e)
        assert not rc._is_quality_content(raw)  # 요약만으로는 너무 짧아 버려졌다
        text = st.apply_collect_rules("https://eurasianet.org/rss", e.get("title", ""), raw)
        assert rc._is_quality_content(text)


def test_owner_key_and_independent_count():
    assert st.owner_key("https://www.radiofarda.com/api/x") == "rferl"
    assert st.owner_key("https://www.svoboda.org/api/x") == "rferl"
    assert st.owner_key("https://eurasianet.org/rss") is None
    rows = [
        (1, 10, "https://www.currenttime.tv/api/a"),
        (1, 11, "https://www.svoboda.org/api/b"),
        (1, 12, "https://www.radiofarda.com/api/c"),
        (1, 13, "https://eurasianet.org/rss"),
        (1, 14, None),                      # 피드 주소가 없는 채널(텔레그램 등)
        (2, None, None),                    # 채널 없는 이벤트만 있는 클러스터
        (3, 20, "https://www.aljazeera.com/xml/rss/all.xml"),
        (3, 21, "https://www.aljazeera.net/xml/rss/all.xml"),
    ]
    counts = _count_independent_by_owner(rows)
    assert counts == {1: 3, 2: 0, 3: 2}  # RFE/RL 셋은 한 곳, Eurasianet, 채널 14


def _load_0073():
    path = ROOT / "backend/alembic/versions/0073_seed_farda_currenttime_eurasianet.py"
    spec = importlib.util.spec_from_file_location("m0073", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_migration_0073_feeds_follow_terms_table():
    mod = _load_0073()
    assert mod.revision == "0073" and mod.down_revision == "0072"
    urls = [f["feed_url"] for f in mod.FEEDS]
    assert len(urls) == 3
    for f in mod.FEEDS:
        t = st.terms_for_url(f["feed_url"])
        assert t is not None, f["feed_url"]
        assert f["feed_url"].split("/")[2].endswith(f["host"])
        assert f["tier"] in ("A", "B", "C", "D")
        assert "rfa.org" not in f["feed_url"]
    assert {st.terms_for_url(u).id for u in urls} == {"rferl", "eurasianet"}


async def test_source_terms_routes():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        res = await c.get("/sources/terms")
        assert res.status_code == 200
        body = res.json()
        assert {s["id"] for s in body["sources"]} == {"rferl", "eurasianet"}
        assert body["labels"]["excerpt"]["ko"] == "발췌"
        res = await c.get("/sources/terms/lookup", params={"url": "https://www.radiofarda.com/a/1.html"})
        assert res.json()["terms"]["id"] == "rferl"
        res = await c.get("/sources/terms/lookup", params={"url": "https://www.reuters.com/x"})
        assert res.json()["terms"] is None
