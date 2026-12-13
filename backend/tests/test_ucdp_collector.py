"""
UCDP 수집기: 버전 자동 찾기, 최근 6개월 창, 하루 상한을 넘으면 다음 날 이어 받기.
예전 코드는 gedevents/25.1(2024년까지)에 2025-10-01 이후를 요청해 매일 0건이었다.
"""
import json
from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from worker.collector import ucdp_collector as uc
from worker.collector.ucdp_collector import UCDPCollector


def _event(i: int) -> dict:
    return {
        "id": i, "type_of_violence": 1, "country": "Ukraine",
        "date_start": "2026-09-01", "best": 3, "low": 2, "high": 5,
        "latitude": 48.5, "longitude": 37.9,
        "side_a": "Government of Ukraine", "side_b": "Government of Russia",
        "where_description": "Donetsk",
    }


class _FakeApi:
    """버전별 페이지를 돌려주는 가짜 UCDP API. 없는 버전은 404."""

    def __init__(self, versions: dict[str, int], per_page: int = 2):
        self.versions = versions  # version -> 총 페이지 수
        self.per_page = per_page
        self.calls: list[tuple[str, dict]] = []

    async def __call__(self, session, url, headers, params):
        version = url.rsplit("/", 1)[-1]
        self.calls.append((version, dict(params)))
        if version not in self.versions:
            return 404, "Not Found"
        total = self.versions[version]
        page = params["page"]
        if params.get("pagesize") == 1:
            return 200, {"TotalCount": total, "TotalPages": total, "Result": [_event(0)]}
        if page > total:
            return 200, {"TotalCount": 0, "TotalPages": total, "Result": []}
        base = page * 100
        return 200, {"TotalPages": total, "Result": [_event(base + k) for k in range(self.per_page)]}


def _db():
    db = MagicMock()
    db.execute = AsyncMock(return_value=MagicMock(fetchall=lambda: []))
    db.add_all = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    return db


class TestVersion:
    async def test_finds_latest_monthly_candidate(self, redis_mock):
        api = _FakeApi({"26.0.9": 1, "26.0.10": 1})
        c = UCDPCollector()
        c._get_json = api
        with patch.object(uc, "UCDP_GED_VERSION", ""):
            v = await c._resolve_version(None, {}, redis_mock, today=date(2026, 12, 12))
        assert v == "26.0.10"
        assert await redis_mock.get("ucdp:version") == "26.0.10"

    async def test_falls_back_to_previous_year_in_january(self, redis_mock):
        api = _FakeApi({"26.0.12": 1})
        c = UCDPCollector()
        c._get_json = api
        with patch.object(uc, "UCDP_GED_VERSION", ""):
            v = await c._resolve_version(None, {}, redis_mock, today=date(2027, 1, 5))
        assert v == "26.0.12"

    async def test_env_override_wins(self, redis_mock):
        with patch.object(uc, "UCDP_GED_VERSION", "26.1"):
            v = await UCDPCollector()._resolve_version(None, {}, redis_mock)
        assert v == "26.1"


class TestCollect:
    async def test_collects_and_resumes_next_day(self, redis_mock):
        api = _FakeApi({"26.0.10": 7})
        c = UCDPCollector()
        c._get_json = api
        with patch.object(uc, "UCDP_ACCESS_TOKEN", "t"), patch.object(uc, "UCDP_GED_VERSION", "26.0.10"), \
             patch.object(uc, "MAX_PAGES", 5):
            r1 = await c.collect(_db(), redis=redis_mock)
            await UCDPCollector.save_progress(redis_mock, [r1])
            r2 = await c.collect(_db(), redis=redis_mock)
            await UCDPCollector.save_progress(redis_mock, [r2])
            r3 = await c.collect(_db(), redis=redis_mock)

        assert r1.errors == [] and r1.collected == 10      # 1~5페이지
        assert r2.collected == 4                           # 6~7페이지
        assert r3.collected == 0 and r3.errors == []       # 다 받음 → 요청하지 않음
        pages = [p["page"] for v, p in api.calls]
        assert pages == [1, 2, 3, 4, 5, 6, 7]
        start = api.calls[0][1]["StartDate"]
        assert start >= "2026-06-01"                       # 최근 6개월 창 (예전엔 2025-10-01 고정)

    async def test_progress_not_saved_until_commit(self, redis_mock):
        api = _FakeApi({"26.0.10": 3})
        c = UCDPCollector()
        c._get_json = api
        with patch.object(uc, "UCDP_ACCESS_TOKEN", "t"), patch.object(uc, "UCDP_GED_VERSION", "26.0.10"):
            r = await c.collect(_db(), redis=redis_mock)
        assert r.state["page"] == 4
        assert await redis_mock.get("ucdp:state:26.0.10") is None  # 커밋 전에는 저장하지 않는다

    async def test_http_error_retries_same_page_tomorrow(self, redis_mock):
        api = _FakeApi({"26.0.10": 4})
        calls = {"n": 0}

        async def flaky(session, url, headers, params):
            calls["n"] += 1
            if params["page"] == 3:
                return 500, "server error"
            return await api(session, url, headers, params)

        c = UCDPCollector()
        c._get_json = flaky
        with patch.object(uc, "UCDP_ACCESS_TOKEN", "t"), patch.object(uc, "UCDP_GED_VERSION", "26.0.10"):
            r = await c.collect(_db(), redis=redis_mock)
            await UCDPCollector.save_progress(redis_mock, [r])
        assert r.collected == 4 and r.errors and "HTTP 500" in r.errors[0]
        assert json.loads(await redis_mock.get("ucdp:state:26.0.10"))["page"] == 3

    async def test_events_seen_in_earlier_version_are_skipped(self, redis_mock):
        await UCDPCollector.remember_external_ids(redis_mock, ["ucdp:100", "ucdp:101"])
        api = _FakeApi({"26.0.10": 1})
        c = UCDPCollector()
        c._get_json = api
        with patch.object(uc, "UCDP_ACCESS_TOKEN", "t"), patch.object(uc, "UCDP_GED_VERSION", "26.0.10"):
            r = await c.collect(_db(), redis=redis_mock)
        assert r.collected == 0 and r.skipped == 2

    async def test_missing_version_reports_error(self, redis_mock):
        c = UCDPCollector()
        c._get_json = _FakeApi({})
        with patch.object(uc, "UCDP_ACCESS_TOKEN", "t"), patch.object(uc, "UCDP_GED_VERSION", ""):
            r = await c.collect(_db(), redis=redis_mock)
        assert r.errors == ["UCDP 후보판 버전을 찾지 못함"]
