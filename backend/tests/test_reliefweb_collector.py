"""
ReliefWeb 수집기: v2 만 쓰고, 승인받은 appname(RELIEFWEB_APPNAME)이 없으면 요청하지 않는다.
2026-12 운영 로그: v1 은 410, v2 는 승인 안 된 appname('wewantpeace')이라 403 → 매번 0건.
"""
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from worker.collector.reliefweb_collector import ReliefWebCollector


def _source():
    return SimpleNamespace(
        id=9, display_name="ReliefWeb",
        api_endpoint="https://api.reliefweb.int/v1/reports",
        api_params={"appname": "wewantpeace", "limit": "50", "preset": "latest"},
    )


async def test_no_request_without_approved_appname(monkeypatch):
    monkeypatch.delenv("RELIEFWEB_APPNAME", raising=False)
    c = ReliefWebCollector()
    c._get_json = AsyncMock()
    r = await c.collect(_source(), MagicMock())
    c._get_json.assert_not_awaited()
    assert r.collected == 0
    assert "RELIEFWEB_APPNAME" in r.errors[0]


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
