"""AI 학습 금지 출처(RFE/RL 등) 기사는 무료 AI(Groq/Gemini)·비공식 구글 번역으로 보내지 않고 Claude 로만.

실제 API 는 부르지 않는다. 제공자 선택, 번역, 정규화, 묶음 분류, 수집 후 분배, SNS·메일 요약 입력을 본다.
"""
import asyncio
import uuid
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

import worker.ai_config as ai_config
import worker.claude_client as cc
import worker.processor.normalizer as nz
from backend.app.services.source_terms import ai_training_banned
from worker.ai_source_policy import is_restricted, restricted_raw_ids

FARDA = "https://www.radiofarda.com/a/iran-strike/33000001.html"
CURRENT_TIME_FEED = "https://www.currenttime.tv/api/zgbip_l-vomx-tpe-v_py"


def _boom(*_a, **_k):
    raise AssertionError("부르면 안 되는 함수가 불림")


def _providers(monkeypatch, claude_ready=True):
    """무료 제공자는 다 멀쩡한 상태. 제한 구간이 아니면 Groq/Gemini 가 먼저 골라진다."""
    for p, on in (("groq", True), ("gemini", True), ("claude", True), ("openai", False)):
        monkeypatch.setitem(ai_config._PROVIDER_CONFIGURED, p, lambda on=on: on)
        monkeypatch.setitem(ai_config._PROVIDER_BLOCKED, p, lambda: False)
    monkeypatch.setattr(ai_config, "USE_GEMINI", True)
    monkeypatch.setattr(ai_config, "is_gemini_rate_limited", lambda: False)
    monkeypatch.setattr(ai_config, "is_gemini_unavailable", lambda: False)
    monkeypatch.setattr(ai_config, "claude_ready", lambda: claude_ready)
    monkeypatch.setattr(cc, "claude_ready", lambda: claude_ready)


# ── 출처 판단 ────────────────────────────────────────────────────────────────

def test_ai_training_banned_by_article_or_feed_url():
    assert ai_training_banned(FARDA)
    assert ai_training_banned(None, CURRENT_TIME_FEED)
    assert ai_training_banned("https://www.svoboda.org/a/1.html")
    assert not ai_training_banned("https://eurasianet.org/some-story")  # CC BY-ND, AI 학습 금지 조항 없음
    assert not ai_training_banned("https://www.reuters.com/world/x")
    assert not ai_training_banned("https://notradiofarda.com/a/1")  # 비슷한 이름의 다른 사이트
    assert not ai_training_banned(None, "", None)


def test_is_restricted_reads_raw_metadata_link():
    assert is_restricted({"link": FARDA, "title": "x"})
    assert is_restricted({}, CURRENT_TIME_FEED)
    assert is_restricted({"link": "https://www.radiofarda.com/a/1.html"}, "https://news.google.com/rss")
    assert not is_restricted({"link": "https://apnews.com/x"}, "https://apnews.com/rss")
    assert not is_restricted(None)


# ── 제공자 선택 ──────────────────────────────────────────────────────────────

def test_paid_only_picks_claude_or_nothing(monkeypatch):
    _providers(monkeypatch)
    assert ai_config.get_current_provider() == "groq"
    assert ai_config.get_single_provider() == "groq"
    assert ai_config.get_batch_provider() == "gemini"
    with ai_config.paid_ai_only(True):
        assert ai_config.paid_ai_only_active()
        assert ai_config.get_current_provider() == "claude"
        assert ai_config.get_single_provider() == "claude"
        assert ai_config.get_batch_provider() == "claude"
        assert isinstance(ai_config.get_client(), cc.ClaudeChatAdapter)
        with pytest.raises(RuntimeError):
            ai_config.get_client_for("gemini")
    assert not ai_config.paid_ai_only_active()
    assert ai_config.get_current_provider() == "groq"

    _providers(monkeypatch, claude_ready=False)
    with ai_config.paid_ai_only(True):
        # Claude 를 못 쓰면 무료로 넘기지 않고 아예 부르지 않는다
        assert ai_config.get_current_provider() is None
        assert ai_config.get_single_provider() is None
        assert ai_config.get_batch_provider() is None
        assert not ai_config.is_available()
        with pytest.raises(RuntimeError):
            ai_config.get_client()


def test_paid_only_false_changes_nothing_and_cannot_be_switched_off_inside(monkeypatch):
    _providers(monkeypatch)
    with ai_config.paid_ai_only(False):
        assert ai_config.get_current_provider() == "groq"
    with ai_config.paid_ai_only(True):
        with ai_config.paid_ai_only(False):
            assert ai_config.get_current_provider() == "claude"
        assert ai_config.paid_ai_only_active()
    assert not ai_config.paid_ai_only_active()


async def test_paid_only_follows_to_thread_and_does_not_leak_between_tasks():
    seen = {}

    async def handle(name, restricted):
        with ai_config.paid_ai_only(restricted):
            await asyncio.sleep(0.01)  # 다른 기사 처리가 끼어들게
            seen[name] = await asyncio.to_thread(ai_config.paid_ai_only_active)

    await asyncio.gather(handle("farda", True), handle("reuters", False), handle("bbc", False))
    assert seen == {"farda": True, "reuters": False, "bbc": False}
    assert not ai_config.paid_ai_only_active()


# ── 번역 ─────────────────────────────────────────────────────────────────────

class _DictRedis:
    def __init__(self):
        self.d = {}

    def get(self, k):
        return self.d.get(k)

    def set(self, k, v, ex=None, nx=False):
        self.d[k] = v
        return True

    def exists(self, k):
        return k in self.d


def test_translation_skips_gtx_and_uses_claude_in_paid_only(monkeypatch):
    monkeypatch.setattr(nz, "_get_translate_redis", lambda: _DictRedis())
    monkeypatch.setattr(nz, "_is_translate_blocked", lambda: False)
    import httpx
    monkeypatch.setattr(httpx, "get", _boom)  # 비공식 구글 번역(gtx)
    monkeypatch.setattr(nz, "_claude_translate", lambda text, target: f"[{target}] translated")
    with ai_config.paid_ai_only(True):
        assert nz._google_translate("سلام", "auto", "en") is None
        assert nz._translate_to_english("حمله موشکی به تهران", "fa") == "[en] translated"
        assert nz._translate_to_korean("Missile strike on Tehran") == "[ko] translated"
        assert nz.translate_with_fallback("Удар по Харькову", "ru", "en") == "[en] translated"


def test_translation_without_claude_keeps_original_in_paid_only(monkeypatch):
    monkeypatch.setattr(nz, "_get_translate_redis", lambda: _DictRedis())
    monkeypatch.setattr(nz, "_is_translate_blocked", lambda: False)
    import httpx
    monkeypatch.setattr(httpx, "get", _boom)
    monkeypatch.setattr(cc, "USE_CLAUDE", False)
    with ai_config.paid_ai_only(True):
        assert nz._translate_to_english("حمله موشکی", "fa") == "حمله موشکی"
        assert nz._translate_to_korean("Missile strike") is None


# ── 정규화 ───────────────────────────────────────────────────────────────────

def test_normalize_runs_whole_article_in_paid_only(monkeypatch):
    seen = []

    def fake_prepare(raw_text, source_title):
        seen.append(("prepare", ai_config.paid_ai_only_active()))
        return "en", "skipped", "Missile strike hits Tehran military base, officials say", "Missile strike hits Tehran", False

    def fake_classify(title, body):
        seen.append(("classify", ai_config.paid_ai_only_active()))
        return ("conflict", "airstrike", 70, "IR", "테헤란 미사일 공격", "본문")

    monkeypatch.setattr(nz, "_prepare_ai_input", fake_prepare)
    monkeypatch.setattr(nz, "_classify_with_ai", fake_classify)
    now = datetime.now(timezone.utc)
    res = nz.normalize("raw", "A", now, source_title="t", ai_paid_only=True)
    assert res.topic == "conflict" and res.country_code == "IR"
    assert seen == [("prepare", True), ("classify", True)]
    assert not ai_config.paid_ai_only_active()

    seen.clear()
    nz.normalize("raw", "A", now, source_title="t")
    assert seen == [("prepare", False), ("classify", False)]


def test_prefetch_paid_only_uses_claude_batch(monkeypatch):
    _providers(monkeypatch)
    monkeypatch.setattr(ai_config, "_get_redis_sync", lambda: _DictRedis())
    monkeypatch.setattr(nz, "_ai_available", lambda: True)
    monkeypatch.setattr(nz, "_translate_to_english", lambda t, lang: t)
    calls = []

    def fake_batch(items):
        calls.append((len(items), ai_config.get_batch_provider()))
        return [("conflict", "airstrike", 70, "IR", "제목", "본문") for _ in items]

    monkeypatch.setattr(nz, "_classify_batch_with_ai", fake_batch)
    items = [(f"Missile strike hits Tehran base number {i}, several people killed", f"Strike in Tehran {i}")
             for i in range(3)]
    assert nz.prefetch_ai_classification(items, ai_paid_only=True) == 3
    assert calls == [(3, "claude")]
    assert not ai_config.paid_ai_only_active()


def test_prefetch_paid_only_without_claude_does_nothing(monkeypatch):
    _providers(monkeypatch, claude_ready=False)
    monkeypatch.setattr(nz, "_ai_available", lambda: True)
    monkeypatch.setattr(nz, "_classify_batch_with_ai", _boom)
    monkeypatch.setattr(nz, "_prepare_ai_input", _boom)
    assert nz.prefetch_ai_classification([("text " * 20, "title")], ai_paid_only=True) == 0


# ── 수집 후 분배: 제한 출처 기사는 따로 묶는다 ─────────────────────────────────

async def test_dispatch_splits_restricted_articles(monkeypatch):
    from unittest.mock import patch
    from worker import tasks

    calls = []

    def fake_prefetch(items, ai_paid_only=False):
        calls.append((sorted(t for t, _ in items), ai_paid_only))
        return len(items)

    def ev(name, link):
        return SimpleNamespace(id=uuid.uuid4(), raw_text=name, source_type="rss",
                               raw_metadata={"title": name, "link": link})

    evs = [ev("reuters", "https://www.reuters.com/a"), ev("farda", FARDA),
           ev("bbc", "https://www.bbc.co.uk/news/a"), ev("svoboda", "https://www.svoboda.org/a/1.html")]
    monkeypatch.setattr(nz, "prefetch_ai_classification", fake_prefetch)
    with patch.object(tasks.process_raw_event, "delay") as delay:
        n = await tasks._dispatch_with_ai_prefetch(evs)
    assert n == 4 and delay.call_count == 4
    assert calls == [(["bbc", "reuters"], False), (["farda", "svoboda"], True)]


# ── DB 에서 다시 처리하는 작업용 ───────────────────────────────────────────────

async def test_restricted_raw_ids(db):
    from backend.app.models.raw_event import RawEvent
    from backend.app.models.source_channel import SourceChannel

    ct = SourceChannel(display_name="Current Time (RFE/RL)", tier="A", source_type="rss", feed_url=CURRENT_TIME_FEED)
    ap = SourceChannel(display_name="AP", tier="A", source_type="rss", feed_url="https://apnews.com/rss")
    db.add_all([ct, ap])
    await db.flush()
    r1 = RawEvent(source_channel_id=ct.id, source_type="rss", external_id="1", raw_text="x", raw_metadata={})
    r2 = RawEvent(source_channel_id=ap.id, source_type="rss", external_id="2", raw_text="x",
                  raw_metadata={"link": "https://apnews.com/a"})
    r3 = RawEvent(source_channel_id=None, source_type="api", external_id="3", raw_text="x",
                  raw_metadata={"link": FARDA, "aggregator": "gdelt"})  # GDELT 로 들어온 파르다 기사
    db.add_all([r1, r2, r3])
    await db.flush()
    assert await restricted_raw_ids(db, [r1.id, r2.id, r3.id, None]) == {r1.id, r3.id}
    assert await restricted_raw_ids(db, []) == set()


async def test_brief_reports_leave_out_restricted_articles(db):
    from backend.app.models.issue_cluster import IssueCluster, ClusterEvent
    from backend.app.models.normalized_event import NormalizedEvent
    from backend.app.models.raw_event import RawEvent
    from backend.app.models.source_channel import SourceChannel
    from worker.social.brief import gather_context

    now = datetime.now(timezone.utc)
    cl = IssueCluster(
        cluster_key="IR:conflict:test", geohash5="tw000", topic="conflict", country_code="IR",
        title="Strike in Tehran", event_count=2, severity=60, confidence=0.8, kscore=1.0, source_tiers=["A"],
        independent_sources=2, first_event_at=now, last_event_at=now, window_start=now, window_end=now,
        is_active=True,
    )
    farda = SourceChannel(display_name="Radio Farda (RFE/RL Persian)", tier="A", source_type="rss",
                          feed_url="https://www.radiofarda.com/api/zrttpol-vomx-tpeoogpi")
    ap = SourceChannel(display_name="AP", tier="A", source_type="rss", feed_url="https://apnews.com/rss")
    db.add_all([cl, farda, ap])
    await db.flush()
    for i, (ch, title, link) in enumerate([(farda, "Farda report on strike", FARDA),
                                          (ap, "AP report on strike", "https://apnews.com/a")]):
        raw = RawEvent(source_channel_id=ch.id, source_type="rss", external_id=f"b{i}", raw_text=title,
                       raw_metadata={"link": link})
        db.add(raw)
        await db.flush()
        ne = NormalizedEvent(raw_event_id=raw.id, title=title, body="body text", topic="conflict",
                             source_tier="A", dedup_key=f"d{i}", event_time=now, severity=60, confidence=0.8)
        db.add(ne)
        await db.flush()
        db.add(ClusterEvent(cluster_id=cl.id, event_id=ne.id))
    await db.flush()

    # 실제 SQL 은 PostgreSQL 용이라 UUID 를 그대로 넘긴다. SQLite 는 UUID 를 32자리 hex 로 저장해서 그 값으로 넘긴다
    ctx = await gather_context(db, SimpleNamespace(id=cl.id.hex, title=cl.title, image_url=None))
    assert any("AP report" in r for r in ctx["reports"])
    assert not any("Farda" in r for r in ctx["reports"])  # 무료 Gemini 로 가는 보도 목록에서 빠짐
    assert "Radio Farda (RFE/RL Persian)" in ctx["source_names"]  # 출처 이름은 남는다
    assert ctx["n_sources"] == 2
