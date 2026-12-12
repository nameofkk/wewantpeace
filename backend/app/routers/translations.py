"""/translations — 저장된 기계 번역 읽기 (화면 다국어용).

GET /translations/clusters?ids=<uuid>,<uuid>&lang=zh
→ {"lang": "zh", "machine_translated": true, "items": {"<id>": {"title": "...", "provider": "claude", "model": "..."}}}

번역이 없는 id 는 items 에 빠진다. 화면은 그때 영어 title 로 대체하고,
번역이 있으면 "기계 번역" 표시와 원문 링크를 같이 보여 줘야 한다(EU AI법 50조).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.core.languages import normalize_lang
from backend.app.models.content_translation import ContentTranslation

router = APIRouter(prefix="/translations", tags=["translations"])

_MAX_IDS = 100


@router.get("/clusters")
async def cluster_translations(
    ids: str = Query(..., description="쉼표로 구분한 이슈 id (최대 100개)"),
    lang: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    code = normalize_lang(lang)
    if code is None:
        raise HTTPException(status_code=422, detail="지원하지 않는 언어입니다.")
    id_list = [i.strip() for i in ids.split(",") if i.strip()][:_MAX_IDS]
    if not id_list:
        return {"lang": code, "machine_translated": True, "items": {}}
    rows = (await db.execute(
        select(ContentTranslation).where(
            ContentTranslation.entity_type == "cluster",
            ContentTranslation.field == "title",
            ContentTranslation.lang == code,
            ContentTranslation.entity_id.in_(id_list),
        )
    )).scalars().all()
    return {
        "lang": code,
        "machine_translated": True,
        "items": {r.entity_id: {"title": r.text, "provider": r.provider, "model": r.model} for r in rows},
    }
