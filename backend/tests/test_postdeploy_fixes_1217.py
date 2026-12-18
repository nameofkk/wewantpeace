"""2026-12-17 배포 뒤 운영 로그에서 찾은 문제 두 가지의 회귀 테스트.

1. 놓친 알림 요약: alert_cluster_id 외래 키가 옛 spike_events 를 가리켜 저장이 늘 실패 → 0079.
2. 영향 분석: 공용 AI 를 Gemini 까지 몰아 부르고 429 를 표시하지 않음, 답이 800토큰에서 잘림.
"""
import importlib.util
import pathlib
from types import SimpleNamespace
from unittest.mock import patch

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]


def test_missed_alert_fk_points_to_issue_clusters():
    from backend.app.models.user_missed_spike import UserMissedAlertSummary
    col = UserMissedAlertSummary.__table__.c.alert_cluster_id
    targets = {fk.target_fullname for fk in col.foreign_keys}
    assert targets == {"issue_clusters.id"}
    assert all(fk.ondelete == "SET NULL" for fk in col.foreign_keys)


def test_migration_0079_follows_0078():
    path = ROOT / "backend" / "alembic" / "versions" / "0079_missed_alert_fk_issue_clusters.py"
    spec = importlib.util.spec_from_file_location("m0079", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.revision == "0079"
    assert mod.down_revision == "0078"


def test_reconcile_writes_cluster_id_like_build():
    # 두 작업이 같은 값(묶음 id)으로 중복을 보고 같은 값을 넣어야 0079 외래 키와 맞는다
    src = (ROOT / "worker" / "tasks.py").read_text(encoding="utf-8")
    assert "alert_cluster_id=log.spike_event_id" not in src
    assert "UserMissedAlertSummary.alert_cluster_id == log.spike_event_id" not in src


def test_impact_ai_never_uses_gemini():
    from backend.app.routers import impact
    # get_single_provider 는 Groq → Claude → OpenAI 만 고른다
    with patch("worker.ai_config.get_single_provider", return_value=None):
        assert impact._impact_ai_provider() is None
    with patch("worker.ai_config.get_single_provider", return_value="claude"):
        assert impact._impact_ai_provider() == "claude"


class _RateLimited(Exception):
    status_code = 429


def test_impact_ai_marks_groq_on_429():
    from backend.app.routers import impact

    def boom(**_kw):
        raise _RateLimited("Error code: 429")

    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=boom)))
    with patch.object(impact, "_impact_ai_provider", return_value="groq"), \
         patch("worker.ai_config.get_client_for", return_value=fake_client), \
         patch("worker.ai_config.mark_rate_limited") as marked:
        with pytest.raises(_RateLimited):
            impact._shared_ai_json("sys", "user")
    marked.assert_called_once()


def test_impact_ai_asks_for_enough_tokens():
    from backend.app.routers import impact
    seen = {}

    def create(**kw):
        seen.update(kw)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='{"summary": "ok"}'))])

    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    with patch.object(impact, "_impact_ai_provider", return_value="claude"), \
         patch("worker.ai_config.get_client_for", return_value=fake_client):
        out = impact._shared_ai_json("sys", "user")
    assert out == {"summary": "ok"}
    assert seen["max_tokens"] >= 1500


def test_impact_ai_no_provider_raises_before_calling():
    from backend.app.routers import impact
    with patch.object(impact, "_impact_ai_provider", return_value=None), \
         patch("worker.ai_config.get_client_for") as get_client:
        with pytest.raises(RuntimeError):
            impact._shared_ai_json("sys", "user")
    get_client.assert_not_called()


@pytest.mark.asyncio
async def test_generate_brief_without_ai_skips_ai(db):
    import uuid
    from datetime import datetime, timezone
    from backend.app.models.issue_cluster import IssueCluster
    from backend.app.routers import impact

    now = datetime.now(timezone.utc)
    c = IssueCluster(
        cluster_key=f"k-{uuid.uuid4().hex[:6]}", geohash5="00000", topic="conflict", country_code="UA",
        title="Event", title_ko="사건", event_count=1, severity=60, confidence=0.7, kscore=2.0,
        source_tiers=["B"], independent_sources=1, first_event_at=now, last_event_at=now,
        window_start=now, window_end=now, is_active=True)
    db.add(c)
    await db.flush()
    with patch.object(impact, "_shared_ai_available", return_value=True), \
         patch.object(impact, "_impact_ai_provider", return_value="claude"), \
         patch.object(impact, "_shared_ai_json") as called:
        brief = await impact._generate_impact_brief(c, "KR", "ko", db, use_ai=False)
    called.assert_not_called()
    assert brief.get("summary")


def test_pregenerate_does_not_call_ai():
    src = (ROOT / "worker" / "tasks.py").read_text(encoding="utf-8")
    assert '_generate_impact_brief(cluster, home, "ko", db, use_ai=False)' in src
