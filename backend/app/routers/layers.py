"""
지도 레이어 데이터 API: 야간 조명, 피해 지도, 난민 통계·경로, 분쟁 공역 경고, 큰 불, 인터넷 끊김.

명세·표시 요구사항: docs/layers-api.md
데이터는 원본 공개 API 를 Redis 에 캐시해서 준다(backend/app/services/map_layers.py).
대부분 로그인 없이 열려 있다. 큰 불·인터넷 끊김은 기존 /signals/firms·/signals/outage 와 같이 Pro 전용.
"""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_db, plan_required
from backend.app.core.limiter import limiter
from backend.app.models.user import User
from backend.app.services import map_layers
from backend.app.services.map_layers import BadLayerRequest, LayerNotPermitted, LayerUnavailable

router = APIRouter(prefix="/layers", tags=["layers"])

# 응답 헤더 캐시는 쓰지 않는다. main.py 의 security_headers 가 모든 응답을 "private, no-store" 로 덮는다
# (Railway CDN 이 CORS 헤더 없이 캐시하던 문제). 원본 API 부담은 map_layers 의 Redis 캐시가 막는다.
# response 인자는 slowapi 가 요청 한도 헤더를 넣는 데 필요해서 남겨 둔다.


async def _run(response: Response, coro):
    try:
        result = await coro
    except BadLayerRequest as e:
        raise HTTPException(status_code=400, detail=str(e))
    except LayerUnavailable:
        raise HTTPException(status_code=503, detail="원본 데이터를 지금 받을 수 없어요. 잠시 후 다시 시도해 주세요.")
    except LayerNotPermitted as e:
        raise HTTPException(status_code=503, detail={
            "code": "SOURCE_PERMISSION_PENDING",
            "source": str(e),
            "message": "데이터 제공처의 이용 허락을 받는 중이라 아직 열지 않았어요.",
        })
    return result


@router.get("")
@limiter.limit("60/minute")
async def list_layers(request: Request, response: Response):
    """레이어 목록과 출처 표기."""
    return map_layers.catalog()


@router.get("/night-lights")
@limiter.limit("60/minute")
async def night_lights(
    request: Request,
    response: Response,
    date_: date | None = Query(None, alias="date", description="YYYY-MM-DD, 기본 최신"),
    compare: date | None = Query(None, description="비교 날짜, 기본 date 30일 전"),
    width: int = Query(2048, ge=1024, le=4096, description="지구본 텍스처 가로 픽셀"),
):
    """NASA Black Marble 야간 조명 (지구본 텍스처·타일 주소)."""
    return await _run(response, map_layers.night_lights(date_, compare, width))


@router.get("/damage-maps")
@limiter.limit("60/minute")
async def damage_maps(
    request: Request,
    response: Response,
    days: int = Query(90, ge=1, le=730),
    limit: int = Query(100, ge=1, le=200),
    category: str | None = Query(None, max_length=40),
    include_closed: bool = Query(True),
):
    """Copernicus EMS 긴급 지도 활성화 목록 (점)."""
    return await _run(response, map_layers.damage_maps(days, limit, category, include_closed))


@router.get("/damage-maps/{code}")
@limiter.limit("60/minute")
async def damage_map_detail(request: Request, response: Response, code: str):
    """활성화 한 건의 구역 경계(GeoJSON)와 피해 데이터 GeoJSON 주소."""
    result = await _run(response, map_layers.damage_map_detail(code))
    if result is None:
        raise HTTPException(status_code=404, detail="공개된 활성화가 아니에요")
    return result


@router.get("/damage-maps/{code}/features")
@limiter.limit("30/minute")
async def damage_map_features(
    request: Request,
    response: Response,
    code: str,
    aoi: int = Query(..., ge=1, le=999),
    product: str = Query(..., pattern="^(FEP|DEL|GRA|fep|del|gra)$"),
    name: str = Query(..., pattern="^[A-Za-z]{2,40}$"),
):
    """피해 데이터 GeoJSON 하나(같은 도메인으로 받기 위한 통로, 속성은 화면용만 남김)."""
    result = await _run(response, map_layers.damage_map_features(code, aoi, product, name))
    if result is None:
        raise HTTPException(status_code=404, detail="해당 피해 데이터가 없어요")
    return result


@router.get("/displacement")
@limiter.limit("60/minute")
async def displacement(
    request: Request,
    response: Response,
    year: int | None = Query(None),
    view: str = Query("origin", pattern="^(origin|asylum)$"),
):
    """UNHCR 나라별 난민·피란민 수."""
    return await _run(response, map_layers.displacement(year, view))


@router.get("/displacement/flows")
@limiter.limit("60/minute")
async def displacement_flows(
    request: Request,
    response: Response,
    year: int | None = Query(None),
    country: str | None = Query(None, min_length=2, max_length=3, description="ISO 두 글자 또는 세 글자"),
    direction: str = Query("both", pattern="^(out|in|both)$", description="country 기준 떠난(out)·받은(in)·둘 다"),
    limit: int = Query(100, ge=1, le=500),
    min_people: int = Query(1000, ge=100),
):
    """UNHCR 난민 경로: 출신국 → 머무는 나라, 인원 큰 순."""
    return await _run(response, map_layers.displacement_flows(year, country, direction, limit, min_people))


@router.get("/airspace-warnings")
@limiter.limit("60/minute")
async def airspace_warnings(
    request: Request,
    response: Response,
    include_withdrawn: bool = Query(False),
):
    """EASA 분쟁 공역 경고(CZIB)."""
    return await _run(response, map_layers.airspace_warnings(include_withdrawn))


@router.get("/fires")
@limiter.limit("60/minute")
async def fires(
    request: Request,
    response: Response,
    user: User = Depends(plan_required("pro")),
    db: AsyncSession = Depends(get_db),
    hours: int = Query(24, ge=1, le=24),
    limit: int = Query(100, ge=1, le=500),
    min_frp: float = Query(0, ge=0, description="불 하나의 FRP 합(MW) 최솟값"),
):
    """NASA FIRMS 열점을 불 단위로 묶어 큰 불부터 (Pro 전용)."""
    return await _run(response, map_layers.fires(db, hours, limit, min_frp))


@router.get("/outages")
@limiter.limit("60/minute")
async def outages(
    request: Request,
    response: Response,
    user: User = Depends(plan_required("pro")),
    hours: int = Query(24, description="6, 24, 72, 168 중 하나"),
    min_level: int = Query(1, ge=1, le=3),
):
    """IODA 나라별 인터넷 끊김 심각도 (Pro 전용, 운영은 IODA 허락 뒤 켬)."""
    return await _run(response, map_layers.outages(hours, min_level))
