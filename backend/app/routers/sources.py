"""
뉴스 출처별 재사용 조건 API.

화면이 기사 제목·발췌를 보여 줄 때 "발췌" 표시, 번역 표시, 저자 표기, 사진 금지 같은
출처별 조건을 이 표로 확인한다. 표는 backend/app/services/source_terms.py 에 있다.
"""
from fastapi import APIRouter, Query, Request, Response

from backend.app.core.limiter import limiter
from backend.app.services.source_terms import all_terms, terms_for_url

router = APIRouter(prefix="/sources", tags=["sources"])


@router.get("/terms")
@limiter.limit("60/minute")
async def source_terms(request: Request, response: Response):
    """출처별 재사용 조건 전체. 기사 주소의 호스트가 hosts 와 같거나 그 하위 도메인이면 그 조건을 쓴다."""
    response.headers["Cache-Control"] = "public, max-age=3600"
    return all_terms()


@router.get("/terms/lookup")
@limiter.limit("120/minute")
async def source_terms_lookup(
    request: Request,
    response: Response,
    url: str = Query(..., max_length=2048, description="기사 또는 피드 주소"),
):
    """주소 하나의 재사용 조건. 표에 없으면 terms=null (기본 원칙: 제목·짧은 발췌·링크만)."""
    response.headers["Cache-Control"] = "public, max-age=3600"
    t = terms_for_url(url)
    return {"url": url, "terms": t.to_dict() if t else None}
