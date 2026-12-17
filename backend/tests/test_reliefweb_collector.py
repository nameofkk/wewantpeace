"""
ReliefWeb 수집기: v2 만 쓴다. appname 은 기본 "wewantpeace"(2026-12-12 확정), 환경변수가 있으면 그 값.
2026-12 운영 로그: v1 은 410, v2 는 승인 전 appname 이라 403 → 403 뒤에는 6시간 쉰다.
"""
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

import worker.collector.reliefweb_collector as RW
from worker.collector.reliefweb_collector import ReliefWebCollector


@pytest.fixture(autouse=True)
def _reset_backoff(monkeypatch):
    monkeypatch.setattr(RW, "_denied_until", 0.0)


def _source():
    return SimpleNamespace(
        id=9, display_name="ReliefWeb",
        api_endpoint="https://api.reliefweb.int/v1/reports",
        api_params={"appname": "wewantpeace", "limit": "50", "preset": "latest"},
    )


async def test_uses_decided_appname_by_default(monkeypatch):
    monkeypatch.delenv("RELIEFWEB_APPNAME", raising=False)
    c = ReliefWebCollector()
    c._get_json = AsyncMock(return_value=(200, {"data": []}))
    r = await c.collect(_source(), MagicMock())
    ep, params = c._get_json.await_args.args
    assert ep == "https://api.reliefweb.int/v2/reports"
    assert params["appname"] == "wewantpeace"
    assert r.errors == []


async def test_off_turns_collection_off(monkeypatch):
    monkeypatch.setenv("RELIEFWEB_APPNAME", "off")
    c = ReliefWebCollector()
    c._get_json = AsyncMock()
    r = await c.collect(_source(), MagicMock())
    c._get_json.assert_not_awaited()
    assert "off" in r.errors[0]


async def test_calls_v2_with_approved_appname(monkeypatch):
    monkeypatch.setenv("RELIEFWEB_APPNAME", "wwp-approved-x1")
    c = ReliefWebCollector()
    c._get_json = AsyncMock(return_value=(200, {"data": []}))
    r = await c.collect(_source(), MagicMock())
    ep, params = c._get_json.await_args.args
    assert ep == "https://api.reliefweb.int/v2/reports"
    assert params["appname"] == "wwp-approved-x1"
    assert params["limit"] == "50"
    assert r.errors == []


async def test_403_reports_appname_hint(monkeypatch):
    monkeypatch.setenv("RELIEFWEB_APPNAME", "wwp-approved-x1")
    c = ReliefWebCollector()
    c._get_json = AsyncMock(return_value=(403, None))
    r = await c.collect(_source(), MagicMock())
    assert r.errors == ["HTTP 403 (appname 승인 여부 확인)"]


async def test_403_backs_off_for_six_hours(monkeypatch):
    monkeypatch.delenv("RELIEFWEB_APPNAME", raising=False)
    clock = [1000.0]
    monkeypatch.setattr(RW.time, "monotonic", lambda: clock[0])
    c = ReliefWebCollector()
    c._get_json = AsyncMock(return_value=(403, None))
    await c.collect(_source(), MagicMock())
    clock[0] += 30 * 60  # 다음 회차(30분 뒤): 부르지 않는다
    r = await c.collect(_source(), MagicMock())
    assert c._get_json.await_count == 1
    assert "6시간" in r.errors[0]
    clock[0] += 6 * 3600  # 6시간 뒤: 다시 부른다 (승인이 났으면 그대로 받아진다)
    c._get_json = AsyncMock(return_value=(200, {"data": []}))
    r = await c.collect(_source(), MagicMock())
    assert c._get_json.await_count == 1 and r.errors == []
