"""공개 미리보기 /newsletter/sample: 실제 주간 메일의 최근 호를 보여 준다 (2026-12-17 운영 반영 지시문 6장 4번).

옛 v1 틀(TENSION INDEX, 195개국)은 지금 서비스와 맞지 않아, 호가 있으면 쓰지 않는다.
"""
import pytest

from backend.app.models.weekly_edition import WeeklyEdition
from backend.app.routers.newsletter import newsletter_sample
from backend.tests.test_weekly_edition import _edition


@pytest.mark.asyncio
async def test_sample_uses_latest_weekly_edition(db):
    db.add(WeeklyEdition(week_key="2026-W40", status="sent", data=_edition()))
    await db.flush()
    for lang in ("kr", "us"):
        r = await newsletter_sample(lang=lang, refresh=0, db=db)
        html = r.body.decode()
        assert "TENSION INDEX" not in html
        assert "195" not in html
        assert "{{" not in html and "{%" not in html
