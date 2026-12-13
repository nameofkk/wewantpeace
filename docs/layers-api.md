# 지도 레이어 데이터 API (야간 조명 · 피해 지도 · 난민 통계·경로 · 분쟁 공역 경고 · 큰 불 · 인터넷 끊김)

화면(지구본·2D 지도)에 새 레이어를 얹을 때 쓰는 서버 API 명세다.
서버는 데이터와 출처 표기만 준다. 어떻게 그릴지는 디자인 세션이 정하고, 화면에 넣기 전에 사용자에게 시안을 먼저 보여 준다.

- 대부분 로그인 없이 열려 있다. **큰 불(`/layers/fires`)과 인터넷 끊김(`/layers/outages`)만 Pro 전용**이다. 기존 `/signals/firms`·`/signals/outage` 가 이미 Pro 전용이라 같은 데이터를 무료로 풀지 않으려고 맞췄다. 로그인 안 하면 `401`, Free 플랜이면 `403` 과 `{"detail": {"code": "PLAN_REQUIRED", ...}}`. 레이어 목록의 `plan` 값으로 미리 알 수 있다.
- 좌표는 전부 WGS84 경위도. 점은 `lat`/`lon`, 면은 GeoJSON(`[경도, 위도]` 순서), 위성 사진은 이미지 주소 또는 타일 주소 템플릿.
- 서버는 원본 사이트 응답을 Redis에 캐시한다. 원본이 잠깐 죽으면 마지막으로 받은 값을 `stale: true` 로 돌려준다.
- 약관 원문은 2026-12-13에 직접 읽고 확인했다(맨 아래 "확인한 원문").

## 공통 응답 모양

```json
{
  "layer": "night-lights",
  "fetched_at": "2026-12-13T01:00:00+00:00",
  "stale": false,
  "attribution": {
    "text": "Imagery: NASA GIBS / NASA Black Marble (VIIRS, NOAA-21)",
    "text_ko": "영상: NASA GIBS / NASA Black Marble (VIIRS, NOAA-21)",
    "url": "https://www.earthdata.nasa.gov/data/projects/black-marble",
    "license": "NASA data: no restrictions (CC0)",
    "terms_url": "https://www.earthdata.nasa.gov/learn/use-data/data-use-policy"
  },
  "data": { }
}
```

| 필드 | 뜻 |
|---|---|
| `fetched_at` | 서버가 원본에서 마지막으로 받아 온 시각(UTC) |
| `stale` | `true` 면 원본을 못 받아서 예전 값을 준 것. 화면에 "업데이트 지연" 정도로 표시 가능 |
| `attribution.text` / `text_ko` | **레이어가 켜져 있는 동안 화면에 항상 보여야 하는 출처 문구** (아래 표시 요구사항) |
| `attribution.url` | 출처 문구를 누르면 갈 주소 |

원본을 처음부터 못 받으면(캐시도 없음) `503` 과 `{"detail": "..."}` 를 준다.

제공처 허락을 받기 전이라 운영에서 꺼 둔 레이어(지금은 인터넷 끊김)는 `503` 과 아래를 준다. 레이어 목록에서도 `available: false` 로 나오니 켜기 버튼을 숨기면 된다.

```json
{"detail": {"code": "SOURCE_PERMISSION_PENDING", "source": "IODA", "message": "데이터 제공처의 이용 허락을 받는 중이라 아직 열지 않았어요."}}
```

## GET /layers

레이어 목록. 레이어 켜기/끄기 패널을 만들 때 쓴다.

```json
{
  "layers": [
    {
      "id": "night-lights",
      "kind": "raster",
      "title": {"ko": "야간 조명", "en": "Night lights"},
      "summary": {"ko": "밤 위성 사진. 불빛이 사라진 곳은 정전일 수 있어요.", "en": "Night satellite imagery. Lights that vanish can mean a blackout."},
      "update": "daily",
      "plan": "free",
      "available": true,
      "endpoint": "/layers/night-lights",
      "attribution": { }
    },
    {"id": "damage-maps", "kind": "polygon", "update": "hourly", "plan": "free", "endpoint": "/layers/damage-maps"},
    {"id": "displacement", "kind": "country-value", "update": "twice-yearly", "plan": "free", "endpoint": "/layers/displacement"},
    {"id": "displacement-flows", "kind": "flow", "update": "twice-yearly", "plan": "free", "endpoint": "/layers/displacement/flows"},
    {"id": "airspace-warnings", "kind": "country-value", "update": "as-issued", "plan": "free", "endpoint": "/layers/airspace-warnings"},
    {"id": "fires", "kind": "point", "update": "30min", "plan": "pro", "endpoint": "/layers/fires"},
    {"id": "outages", "kind": "country-value", "update": "15min", "plan": "pro", "available": false,
     "unavailable_reason": "source_permission_pending", "endpoint": "/layers/outages"}
  ],
  "existing": [
    {"id": "firms", "endpoint": "/signals/firms", "note": "위성 열점 점 하나하나(산불·화재), Pro 전용, 이미 있음"},
    {"id": "outage", "endpoint": "/signals/outage", "note": "인터넷 단절 알림(IODA, 16개 나라), Pro 전용, 이미 있음"}
  ]
}
```

- `kind` 값: `raster`(위성 사진을 덮음), `polygon`(구역 경계선·점·선), `country-value`(나라마다 숫자 하나), `flow`(나라에서 나라로 잇는 선), `point`(점 하나에 크기 값).
- `plan`: `free` 또는 `pro`. `available: false` 면 서버가 아직 열지 않은 레이어다(`unavailable_reason` 참고). 개발 PC에서는 인터넷 끊김도 `true` 로 나온다.

---

## 1. 야간 조명 (정전 확인용)

### GET /layers/night-lights

| 파라미터 | 기본값 | 뜻 |
|---|---|---|
| `date` | 최신 날짜 | 보고 싶은 날짜 `YYYY-MM-DD` |
| `compare` | `date` 30일 전 | 비교할 날짜. 같은 곳을 두 날짜로 비교해야 정전이 보인다 |
| `width` | 2048 | 지구본 텍스처 가로 픽셀(1024~4096). 세로는 가로의 절반 |

```json
{
  "layer": "night-lights",
  "data": {
    "product": "VIIRS_NOAA21_GapFilled_BRDF_Corrected_DayNightBand_Radiance",
    "product_name": "NASA Black Marble daily (gap-filled, BRDF-corrected), VIIRS NOAA-21",
    "latest_date": "2026-12-11",
    "available_from": "2023-02-10",
    "date": "2026-12-11",
    "compare_date": "2026-11-11",
    "globe_texture": {
      "projection": "equirectangular",
      "bbox": [-180, -90, 180, 90],
      "width": 2048,
      "height": 1024,
      "url": "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS=VIIRS_NOAA21_GapFilled_BRDF_Corrected_DayNightBand_Radiance&STYLES=&CRS=EPSG:4326&BBOX=-90,-180,90,180&WIDTH=2048&HEIGHT=1024&FORMAT=image/png&TIME=2026-12-11",
      "compare_url": "(같은 주소, TIME=2026-11-11)"
    },
    "tiles": {
      "projection": "web-mercator",
      "url_template": "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_NOAA21_GapFilled_BRDF_Corrected_DayNightBand_Radiance/default/{date}/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png",
      "tile_size": 256,
      "max_zoom": 8
    },
    "region_image": {
      "url_template": "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?...&BBOX={south},{west},{north},{east}&WIDTH={width}&HEIGHT={height}&TIME={date}",
      "note": "나라·지역 확대용. BBOX 순서가 남,서,북,동(위도 먼저)인 것에 주의"
    },
    "baseline": {
      "name": "NASA Black Marble 2016 annual composite",
      "year": 2016,
      "globe_url": "...LAYERS=VIIRS_Black_Marble...TIME=2016-01-01"
    },
    "caveats": {
      "ko": "구름, 달빛, 눈 때문에 하루 영상은 흔들려요. 같은 곳을 며칠 비교해서 보세요.",
      "en": "Clouds, moonlight and snow make single nights noisy. Compare the same place across several nights."
    }
  }
}
```

지구본에 얹는 법
- `globe_texture.url` 은 지구 전체를 경위도 격자(가로 360도, 세로 180도)로 편 PNG 한 장이다. three.js `SphereGeometry` 기본 UV와 그대로 맞는다(왼쪽 끝 경도 -180, 위쪽 끝 위도 90).
- NASA 서버가 `Access-Control-Allow-Origin: *` 를 보내므로 `TextureLoader` 로 바로 불러도 된다(`crossOrigin = "anonymous"`).
- 4096 폭은 약 3MB, 2048 폭은 약 0.8MB(2026-12-11 실측). 휴대폰은 2048 권장.
- NASA 원본이 `Cache-Control: no-store` 를 보낸다. 사용자가 많아져서 서버에서 하루 한 장 받아 두는 방식이 필요하면 말해 달라(서버 작업만 추가하면 됨).
- 2D 지도는 `tiles.url_template` 의 `{date}`, `{z}`, `{y}`, `{x}` 를 채워 XYZ 타일로 쓴다.

---

## 2. 피해 지도 (Copernicus 긴급 지도)

EU Copernicus 긴급관리서비스(EMS)가 재난·분쟁 때 요청을 받아 위성 사진으로 그린 피해 구역 지도다. 요청이 있을 때만 생기므로 나라마다 항상 있지는 않다. 2026-12-13 기준 공개 활성화 272건, 최근 40건은 산불 27·홍수 7·지진 2·폭풍 2·산사태 1·화산 1.

### GET /layers/damage-maps

| 파라미터 | 기본값 | 뜻 |
|---|---|---|
| `days` | 90 | 최근 며칠 안에 시작된 것만(1~730) |
| `limit` | 100 | 최대 개수(1~200) |
| `category` | 없음 | `Flood`, `Wildfire`, `Earthquake`, `Storm`, `Mass movement`, `Volcanic activity`, `Humanitarian` 등. 대소문자 무시 |
| `include_closed` | true | 끝난 활성화도 포함할지 |

```json
{
  "layer": "damage-maps",
  "data": {
    "count": 1,
    "activations": [
      {
        "code": "EMSR939",
        "name": "Flood in Manabi, Ecuador",
        "category": "Flood",
        "countries": ["Ecuador"],
        "event_time": "2026-12-04T22:00:00+00:00",
        "activation_time": "2026-12-07T14:15:00+00:00",
        "last_update": "2026-12-12T09:33:06+00:00",
        "closed": false,
        "lat": -0.585691,
        "lon": -80.408174,
        "n_aois": 1,
        "n_products": 2,
        "page_url": "https://rapidmapping.emergency.copernicus.eu/EMSR939",
        "credit": "Copernicus Emergency Management Service (© 2026 European Union), EMSR939"
      }
    ]
  }
}
```

지구본 전체 보기에서는 `lat`/`lon` 에 점 하나씩 찍는 용도.

### GET /layers/damage-maps/{code}

한 건의 구역 경계와 피해 데이터 주소.

```json
{
  "layer": "damage-maps",
  "data": {
    "code": "EMSR939",
    "name": "Flood in Manabi, Ecuador",
    "category": "Flood",
    "sub_category": "Flash flood",
    "reason": "On the 4 December 2026 at 22:00 UTC, a heavy rainfall ...",
    "countries": ["Ecuador"],
    "event_time": "2026-12-04T22:00:00+00:00",
    "activation_time": "2026-12-07T14:15:00+00:00",
    "closed": false,
    "lat": -0.585691,
    "lon": -80.408174,
    "extent": {"type": "Polygon", "coordinates": [[[-80.421786, -0.618019], [-80.421786, -0.558683], [-80.331843, -0.558683], [-80.331843, -0.618019], [-80.421786, -0.618019]]]},
    "stats": {"Population [No.]": 6300, "Identified buildings [No.]": 78, "Roads [km]": 40},
    "page_url": "https://rapidmapping.emergency.copernicus.eu/EMSR939",
    "report_url": "https://storymaps.arcgis.com/stories/...",
    "credit": "Copernicus Emergency Management Service (© 2026 European Union), EMSR939",
    "aois": [
      {
        "number": 1,
        "name": "San Vicente",
        "extent": {"type": "Polygon", "coordinates": [[[-80.40803, -0.603642], "..."]]},
        "products": [
          {
            "type": "GRA",
            "type_name": {"ko": "피해 등급", "en": "Damage grading"},
            "version": 1,
            "delivered_at": "2026-12-12T08:00:00+00:00",
            "image_time": "2026-12-11T16:06:00+00:00",
            "features": [
              {
                "name": "builtUp",
                "geometry": "point",
                "url": "https://rapidmapping-viewer.s3.eu-west-1.amazonaws.com/EMSR939/AOI01/GRA_PRODUCT/EMSR939_AOI01_GRA_PRODUCT_builtUpP_v1.json",
                "api": "/layers/damage-maps/EMSR939/features?aoi=1&product=GRA&name=builtUp"
              },
              {"name": "transportation", "geometry": "line", "url": "..._transportationL_v1.json"},
              {"name": "observedEvent", "geometry": "polygon", "url": "..._observedEventA_v1.json"},
              {"name": "notAnalysed", "geometry": "polygon", "url": "..._notAnalysedA_v1.json"}
            ],
            "download_url": "https://rapidmapping.emergency.copernicus.eu/backend/EMSR939/AOI01/GRA_PRODUCT/EMSR939_AOI01_GRA_PRODUCT_v1.zip"
          }
        ]
      }
    ]
  }
}
```

- `extent` 는 구역 경계(GeoJSON). 확대했을 때 테두리를 그리는 용도.
- `products[].type`: `FEP` 첫 추정(빠른 대략), `DEL` 피해 범위(물에 잠긴 곳·불탄 곳 등), `GRA` 피해 등급(건물·도로마다 파괴/손상/손상 가능).
- `features[].url` 은 Copernicus 저장소의 원본 GeoJSON 파일(경위도, CRS84)이다. **화면에서는 `features[].api` 를 쓴다.** 우리 사이트의 보안 설정(`frontend/next.config.js` 의 CSP `connect-src`)이 Copernicus 주소로 직접 요청하는 걸 막기 때문이다. `api` 는 우리 서버가 대신 받아서 가볍게 줄여 주는 주소다(아래).
- 파일이 클 수 있다(예: 홍수 범위 383개 면, 원본 약 0.8MB). 확대했을 때만 받는 걸 권장.
- 피해 등급 값은 각 Feature의 `properties.damage_gra`: `Destroyed`, `Damaged`, `Possibly damaged`, `No visible damage`, `Not Analysed`.
- 위성 사진 원본(상용 위성 WorldView, PlanetScope 등)은 넣지 않았다. 벤더 사진이라 Copernicus 약관 밖일 수 있어서다. 벡터 데이터만 준다.
- 보안상 공개 제한된 활성화(`sensitive`)는 서버에서 뺀다.

### GET /layers/damage-maps/{code}/features

피해 데이터 GeoJSON 하나를 우리 서버가 대신 받아서 준다. 주소는 위 상세 응답의 `features[].api` 를 그대로 쓰면 된다.

| 파라미터 | 뜻 |
|---|---|
| `aoi` | 구역 번호(`aois[].number`) |
| `product` | `FEP`, `DEL`, `GRA` |
| `name` | `features[].name` (예: `builtUp`, `observedEvent`) |

```json
{
  "layer": "damage-maps",
  "fetched_at": "2026-12-13T02:40:00+00:00",
  "stale": false,
  "attribution": { },
  "data": {
    "code": "EMSR939",
    "aoi": 1,
    "product": "GRA",
    "name": "builtUp",
    "geometry": "point",
    "source_url": "https://rapidmapping-viewer.s3.eu-west-1.amazonaws.com/EMSR939/AOI01/GRA_PRODUCT/EMSR939_AOI01_GRA_PRODUCT_builtUpP_v1.json",
    "credit": "Copernicus Emergency Management Service (© 2026 European Union), EMSR939",
    "geojson": {
      "type": "FeatureCollection",
      "features": [
        {
          "type": "Feature",
          "geometry": {"type": "Point", "coordinates": [-80.40803, -0.60364]},
          "properties": {"damage_gra": "Damaged", "obj_type": "Residential Buildings"}
        }
      ]
    }
  }
}
```

- 상세 응답에 있는 조합만 받는다(아무 주소나 대신 받아 주는 통로가 되지 않게). 없는 조합이면 `404`.
- 좌표는 소수 5자리(약 1m)로 줄이고, 속성은 `damage_gra`, `obj_type`, `info`, `event_type`, `obj_desc`, `notation`, `area` 만 남긴다. EMSR939 건물 78개 기준 약 19KB.
- 원본이 8MB를 넘으면 받지 않는다. 6시간 캐시. 1분에 30번까지.

---

## 3. 난민·피란민 통계 (UNHCR)

### GET /layers/displacement

| 파라미터 | 기본값 | 뜻 |
|---|---|---|
| `year` | 데이터가 있는 가장 최근 해 | 연도 |
| `view` | `origin` | `origin` = 그 나라에서 **떠난** 사람(출신국 기준), `asylum` = 그 나라가 **받아 준** 사람(체류국 기준) |

```json
{
  "layer": "displacement",
  "data": {
    "year": 2026,
    "view": "origin",
    "max_total": 10450000,
    "fields": {
      "refugees": {"ko": "난민", "en": "Refugees"},
      "asylum_seekers": {"ko": "망명 신청자", "en": "Asylum-seekers"},
      "idps": {"ko": "국내 피란민", "en": "Internally displaced"},
      "other_protection": {"ko": "기타 국제 보호 필요", "en": "Other people in need of international protection"},
      "total": {"ko": "합계", "en": "Total"}
    },
    "countries": [
      {
        "iso2": "AF",
        "iso3": "AFG",
        "name": "Afghanistan",
        "lat": 33.9,
        "lon": 67.7,
        "refugees": 2671560,
        "asylum_seekers": 270007,
        "idps": 3199023,
        "other_protection": 1030958,
        "returned_refugees": 1947183,
        "stateless": 0,
        "total": 7171548
      }
    ]
  }
}
```

- `total` = 난민 + 망명 신청자 + 국내 피란민 + 기타 국제 보호 필요. 귀환자·무국적자는 합계에 넣지 않았다.
- `lat`/`lon` 은 나라 대표 좌표(우리 서버 표, 없으면 `null`). 지구본에 나라 경계 데이터가 없으면 이 좌표에 크기가 다른 원을 그리면 된다. 나라 경계로 색칠하려면 `iso2`/`iso3` 로 맞춘다.
- UNHCR이 1년에 두 번(연말 기준, 연중 기준) 갱신한다. 그해 숫자는 갱신 때마다 바뀐다.
- `view=asylum` 일 때 `idps` 는 그 나라 안의 국내 피란민이다.
- 출신 미상(`UNK`)·무국적(`XXA`) 묶음은 나라가 아니라서 목록에서 뺀다.

---

## 3-2. 난민 경로: 어디서 어디로 (UNHCR)

디자인 요청: "난민은 어디서 어디로 경로 데이터". UNHCR 원본은 **출신국 x 지금 머무는 나라** 짝마다 연말 기준 인원을 준다. 실제로 지나간 길(경유지·날짜)은 없다. 그래서 선은 "출신국 대표 좌표 → 머무는 나라 대표 좌표" 직선(또는 지구본 위 호)으로 그리면 된다.

### GET /layers/displacement/flows

| 파라미터 | 기본값 | 뜻 |
|---|---|---|
| `year` | 데이터가 있는 가장 최근 해 | 연도 |
| `country` | 없음(전 세계) | ISO 두 글자(`SD`) 또는 세 글자(`SDN`). 이 나라와 관련된 선만 |
| `direction` | `both` | `country` 가 있을 때만 씀. `out` = 그 나라를 **떠난** 사람의 선, `in` = 그 나라가 **받아 준** 사람의 선 |
| `limit` | 100 | 큰 순으로 몇 개까지(1~500) |
| `min_people` | 1000 | 이보다 적은 짝은 뺌(100 이상) |

```json
{
  "layer": "displacement-flows",
  "attribution": {"text": "UNHCR Refugee Population Statistics Database", "terms_url": "..."},
  "data": {
    "year": 2026,
    "country": null,
    "direction": "all",
    "min_people": 1000,
    "total_flows": 875,
    "shown": 100,
    "people_in_shown": 34702458,
    "max_total": 2844488,
    "fields": {
      "refugees": {"ko": "난민", "en": "Refugees"},
      "asylum_seekers": {"ko": "망명 신청자", "en": "Asylum-seekers"},
      "other_protection": {"ko": "기타 국제 보호 필요", "en": "Other people in need of international protection"},
      "total": {"ko": "합계(국경을 넘은 사람)", "en": "Total (crossed a border)"}
    },
    "flows": [
      {
        "rank": 1,
        "from": {"iso2": "VE", "iso3": "VEN", "name": "Venezuela (Bolivarian Republic of)", "lat": 8.0, "lon": -66.0},
        "to": {"iso2": "CO", "iso3": "COL", "name": "Colombia", "lat": 4.57, "lon": -74.3},
        "refugees": 1172,
        "asylum_seekers": 18586,
        "other_protection": 2824730,
        "total": 2844488
      }
    ]
  }
}
```

- 2026년 실제 값으로 확인한 상위 경로: 베네수엘라→콜롬비아 284만, 시리아→튀르키예 225만, 베네수엘라→페루 163만, 아프가니스탄→이란 155만, 수단→차드 137만, 우크라이나→독일 121만, 미얀마→방글라데시 120만, 아프가니스탄→파키스탄 107만.
- `total` = 난민 + 망명 신청자 + 기타 국제 보호 필요. **국내 피란민은 넣지 않는다**(국경을 넘지 않아 선이 없다. 나라 안 숫자는 `/layers/displacement` 에 있다).
- 빠지는 것: 같은 나라 안의 짝, 출신 미상(UNHCR 코드 `UNK`)과 무국적(`XXA`), 대표 좌표가 없는 곳(예: 티베트). 출신 미상은 UNHCR 표에서 두 글자 코드가 `UK` 라서 그대로 두면 영국에 찍히는 문제가 있어 서버가 막았다(나라별 `/layers/displacement` 에도 같이 고침).
- 선 굵기·밝기는 `total / max_total` 로 맞추면 된다. 수가 아주 큰 몇 개가 나머지를 덮으니 제곱근이나 로그로 줄이는 것을 권한다.
- 전 세계 짝(약 6,300개)을 하루에 한 번 받아 Redis 에 두고, `country`·`direction`·`limit` 는 그 안에서 고른다. 필터를 바꿔도 원본을 다시 부르지 않는다.

---

## 4. 분쟁 공역 경고 (EASA)

유럽 항공안전청(EASA)이 "이 나라 하늘은 분쟁 때문에 민항기 비행이 위험하다"고 낸 경고(Conflict Zone Information Bulletin) 목록이다. 2026-12-13 기준 유효 16건(시리아, 이란, 이라크, 레바논, 페르시아만, 요르단, 사우디, 소말리아, 말리, 예멘, 리비아, 아프가니스탄, 파키스탄 일부, 우크라이나, 수단, 러시아).

### GET /layers/airspace-warnings

| 파라미터 | 기본값 | 뜻 |
|---|---|---|
| `include_withdrawn` | false | 철회된 옛 경고도 포함할지 |

```json
{
  "layer": "airspace-warnings",
  "data": {
    "count": 1,
    "warnings": [
      {
        "id": "20599",
        "name": "Airspace of Syria",
        "status": "Active",
        "countries": [{"name": "Syria", "iso2": "SY", "lat": 34.8, "lon": 38.9}],
        "lat": 33.5130695,
        "lon": 36.3095814,
        "issued": "2017-03-31",
        "valid_until": "2027-04-30",
        "updated_at": "2026-11-16T07:43:12+00:00",
        "url": "https://www.easa.europa.eu/en/node/20599"
      }
    ]
  }
}
```

- 경계선 데이터는 없다. 경고 하나에 점 하나(`lat`/`lon`: EASA가 준 좌표, 없으면 첫 나라 대표 좌표)와 나라 목록만 있다. 나라를 색칠하려면 `countries[].iso2` 로 맞춘다.
- 페르시아만 경고처럼 여러 나라를 묶은 것도 있다(`countries` 여러 개).

---

## 5. 큰 불 (NASA FIRMS, Pro 전용)

디자인 요청: "산불은 큰 불부터 잘라 받기". 위성 열점(점 하나 = 위성이 본 뜨거운 칸 하나, 약 375m~1km)을 서버가 **불 하나 단위로 묶고, 큰 불부터 줄 세워 위에서 N개만** 준다. 원본은 이미 30분마다 모으고 있는 NASA FIRMS 열점이다(`/signals/firms` 와 같은 데이터, MODIS + VIIRS NOAA-20, 약한 열점은 수집할 때 이미 거름).

### GET /layers/fires

| 파라미터 | 기본값 | 뜻 |
|---|---|---|
| `hours` | 24 | 최근 몇 시간(1~24). 수집기가 열점을 24시간 뒤 지워서 그 이상은 없다 |
| `limit` | 100 | 큰 순으로 몇 개까지(1~500) |
| `min_frp` | 0 | 불 하나의 크기(`total_frp_mw`) 최솟값 |

아래 숫자는 모양을 보여 주는 예시다(운영 DB 를 못 봐서 실제 값이 아님).

```json
{
  "layer": "fires",
  "attribution": {
    "text": "Fire data: NASA FIRMS (MODIS, VIIRS NOAA-20)",
    "text_ko": "화재 데이터: NASA FIRMS (MODIS, VIIRS NOAA-20)",
    "acknowledgment": "We acknowledge the use of data and/or imagery from NASA's Fire Information for Resource Management System (FIRMS) (https://www.earthdata.nasa.gov/firms), part of NASA's Earth Science Data and Information System (ESDIS).",
    "url": "https://firms.modaps.eosdis.nasa.gov/",
    "disclaimer_url": "https://www.earthdata.nasa.gov/data/projects/lance/disclaimer"
  },
  "data": {
    "hours": 24,
    "min_frp": 0,
    "total_hotspots": 8421,
    "total_clusters": 2930,
    "shown": 100,
    "max_total_frp_mw": 2194.1,
    "fires": [
      {
        "rank": 1,
        "share_of_max": 1.0,
        "lat": -7.48,
        "lon": 30.51,
        "bbox": [30.012, -7.99, 30.987, -7.017],
        "total_frp_mw": 2194.1,
        "max_frp_mw": 312.4,
        "hotspots": 83,
        "by_sensor": {
          "MODIS_NRT": {"name": "MODIS (Aqua/Terra)", "hotspots": 30, "frp_mw": 1540.2},
          "VIIRS_NOAA20_NRT": {"name": "VIIRS (NOAA-20)", "hotspots": 53, "frp_mw": 2194.1}
        },
        "grid_area_km2": 3410,
        "first_seen": "2026-12-12T14:20:00+00:00",
        "last_seen": "2026-12-13T11:05:00+00:00",
        "part_of_wider_area": true
      }
    ]
  }
}
```

- 묶는 방법: 위도·경도 0.1도(약 11km) 칸으로 나누고, 옆이나 대각선 칸에 열점이 있으면 같은 불로 본다.
- 너무 넓게 이어지면(1도, 약 110km 넘게) 1도 칸으로 다시 나누고 `part_of_wider_area: true` 를 붙인다. 건기의 아프리카 초원처럼 작은 불이 끝없이 이어진 곳이 "거대한 불 하나"로 뭉치지 않게 하려는 것이다. 화면에서는 "넓은 화재 지역의 일부" 정도로 표시하면 된다.
- 크기 `total_frp_mw`: 화재 복사 에너지(FRP, 메가와트) 합. 두 위성이 같은 불을 같이 보기 때문에 위성별로 따로 더한 뒤 큰 쪽을 쓴다(두 번 세지 않게). 원 크기는 `share_of_max` 로 맞추면 된다.
- `lat`/`lon` 은 FRP 로 가중한 가운데, `bbox` 는 `[서, 남, 동, 북]`. `grid_area_km2` 는 0.1도 칸 개수로 센 **대략 범위**이지 실제로 탄 면적이 아니다.
- 나라 이름은 없다(원본 열점에 나라 코드가 없음). 필요하면 화면이 지구본 나라 경계로 찾는다.
- 30,000개 열점 기준 묶는 데 0.2초. 10분 캐시.
- 열점은 산불만이 아니다. 농사용 불, 가스 불꽃, 공장 열, 폭격으로 난 불도 잡힌다. 원인은 모른다.

---

## 6. 인터넷 끊김 나라별 심각도 (IODA, Pro 전용, 운영은 허락 뒤 켬)

디자인 요청: "통신 두절은 나라별 심각도". 조지아공대 IODA 가 계산한 나라별 끊김 점수를 단계로 바꿔 준다.

**운영 전에 할 일:** IODA 응답에 `Copyright Georgia Tech Research Corporation. All Rights Reserved.` 가 붙어 있고 공개 이용 약관이 없다. 유료 서비스에서 쓰려면 Georgia Tech 의 서면 허락이 필요하다(다른 서비스가 2026-12-12 서면 허락을 받았다고 밝힌 사례 있음). 그래서 서버는 운영(Railway)에서 환경 변수 `IODA_COMMERCIAL_PERMISSION=true` 를 넣기 전까지 이 레이어를 꺼 둔다(`503 SOURCE_PERMISSION_PENDING`). 개발 PC에서는 켜져 있어서 화면 작업은 지금 할 수 있다.

다른 후보도 확인했지만 지금은 모두 막혀 있다. Cloudflare Radar 는 비상업 전용(CC BY-NC), RIPEstat 은 약관 3.3조가 상업 이용에 서면 허락을 요구한다.

### GET /layers/outages

| 파라미터 | 기본값 | 뜻 |
|---|---|---|
| `hours` | 24 | 최근 몇 시간. `6`, `24`, `72`, `168` 중 하나 |
| `min_level` | 1 | 이 단계 이상만(1~3) |

```json
{
  "layer": "outages",
  "attribution": {
    "text": "Internet outage data: IODA, Georgia Tech (© Georgia Tech Research Corporation)",
    "text_ko": "인터넷 끊김 데이터: IODA, 조지아공대 (© Georgia Tech Research Corporation)",
    "url": "https://ioda.inetintel.cc.gatech.edu/",
    "permission": "pending"
  },
  "data": {
    "hours": 24,
    "from": "2026-12-12T13:00:00+00:00",
    "until": "2026-12-13T13:00:00+00:00",
    "min_level": 1,
    "levels": [
      {"level": 3, "min_score": 1000000.0, "name": {"ko": "심함", "en": "Severe"}},
      {"level": 2, "min_score": 100000.0, "name": {"ko": "중간", "en": "Moderate"}},
      {"level": 1, "min_score": 10000.0, "name": {"ko": "약함", "en": "Minor"}}
    ],
    "signals": {
      "bgp": {"ko": "인터넷 경로(BGP)", "en": "Routing (BGP)"},
      "ping-slash24": {"ko": "응답하는 기기(능동 핑)", "en": "Active probing"},
      "merit-nt": {"ko": "들어오는 잡음 트래픽(망원경)", "en": "Telescope traffic"}
    },
    "count": 52,
    "countries": [
      {
        "iso2": "TN",
        "name": "Tunisia",
        "lat": 33.89,
        "lon": 9.54,
        "score": 4760897462,
        "severity": 1.0,
        "level": 3,
        "level_name": {"ko": "심함", "en": "Severe"},
        "events": 2,
        "signals": [
          {"source": "ping-slash24", "name": {"ko": "응답하는 기기(능동 핑)", "en": "Active probing"}, "score": 212756},
          {"source": "bgp", "name": {"ko": "인터넷 경로(BGP)", "en": "Routing (BGP)"}, "score": 22351}
        ],
        "details_url": "https://ioda.inetintel.cc.gatech.edu/country/TN?from=1797080400&until=1797166800"
      }
    ]
  }
}
```

- 나라 색칠은 `iso2` 로 맞춘다. `severity`(0~1)는 점수를 로그로 줄인 값이라 색 진하기에 바로 쓰면 된다. `level`(1~3)은 범례용.
- 단계 기준은 우리가 정했다(IODA 공식 단계가 아님). 점수 1만 미만은 잡음으로 보고 뺀다. 망원경 신호 하나만 움직인 나라는 잡음이 많아 "약함"까지만 준다.
- 2026-12-13 실제 값: 튀니지·부룬디 심함, 이집트·프랑스령 폴리네시아 중간, 태평양 작은 섬나라 여럿 약함(작은 나라는 경로 몇 개만 끊겨도 점수가 오른다).
- IODA 원본 계산이 **한 번에 40~65초** 걸린다. 서버는 15분마다 새로 받되, 오래된 값을 먼저 주고 뒤에서 갱신한다. 서버가 켜진 뒤 첫 요청만 1분쯤 기다릴 수 있으니 화면은 불러오는 중 상태를 두면 된다. 1시간 넘게 못 받으면 `stale: true`.
- 끊김의 원인(정부 차단, 정전, 케이블 사고)은 알려 주지 않는다. "차단"이라고 단정하지 말 것.

---

## 뉴스 출처 표시 규칙 (GET /sources/terms)

이번에 수집기에 넣은 뉴스 출처 3곳(라디오 파르다, Current Time, Eurasianet)은 레이어가 아니라 기사 목록에 섞여 나온다. 출처마다 "어떻게 보여 줘도 되는지"가 달라서, 서버가 그 표를 내려 준다. 화면과 수집기가 같은 표(`backend/app/services/source_terms.py`)를 본다.

- `GET /sources/terms`: 전체 표
- `GET /sources/terms/lookup?url=https://www.radiofarda.com/a/...`: 기사 주소 하나에 맞는 규칙. 표에 없으면 `"terms": null`

```json
{
  "checked_at": "2026-12-13",
  "default": {"ko": "표에 없는 출처도 제목, 짧은 발췌, 원문 링크만 보여 준다. ...", "en": "..."},
  "labels": {
    "excerpt": {"ko": "발췌", "en": "Excerpt"},
    "translation": {"ko": "번역 · 원문 {lang}", "en": "Translated from {lang}"}
  },
  "sources": [
    {
      "id": "rferl",
      "name": "Radio Free Europe/Radio Liberty",
      "hosts": ["rferl.org", "radiofarda.com", "currenttime.tv", "svoboda.org", "..."],
      "terms_url": "https://about.rferl.org/use-our-content/",
      "credit": "RFE/RL",
      "label_excerpt": true,
      "label_translation": true,
      "link_required": true,
      "credit_author": false,
      "photos_allowed": false,
      "free_text_required": true,
      "edit_allowed": false,
      "ads_allowed": false,
      "ai_training_allowed": false,
      "max_text_chars": 1200
    },
    {
      "id": "eurasianet",
      "name": "Eurasianet",
      "terms_url": "https://eurasianet.org/about/republishing",
      "license": "CC BY-ND 4.0",
      "credit": "Eurasianet",
      "label_excerpt": false,
      "credit_author": true,
      "photos_allowed": false,
      "free_text_required": true,
      "edit_allowed": false,
      "max_text_chars": 600
    }
  ]
}
```

화면에서 지킬 것:

| 규칙 | RFE/RL (파르다·Current Time 등) | Eurasianet |
|---|---|---|
| 출처 표기 | `RFE/RL` 또는 채널 이름 | `저자 이름, Eurasianet` (RSS 저자가 있으면 앞에 붙임) |
| 원문 링크 | 같은 자리에 반드시 | 같은 자리에 반드시 |
| "발췌" 표시 | 제목·요약 옆에 `발췌` | 필요 없음 |
| 번역 표시 | 번역해서 보여 주면 `번역 · 원문 페르시아어` 처럼 | 같음 |
| 기사 사진·영상 | 쓰지 않음 | 쓰지 않음 |
| 유료 전용 화면 | 제목·요약을 유료 전용 자리에만 두지 않음. 유료 자리에선 출처 이름과 링크만 | 같음 |
| 원문 문장 고치기 | 안 됨. 우리 요약은 우리 글이라고 따로 표시 | 안 됨 |
| 광고·홍보물 | 스토어 화면, 마케팅 메일, 광고에 쓰지 않음 | 광고 붙은 페이지에 싣는 건 허용 |

- 기사 사진 허용 목록(`MEDIA_ALLOWED_HOSTS`, PR #16)에는 이 출처들의 주소를 절대 넣지 않는다.
- RFE/RL 기사(`ai_training_allowed: false`)는 서버가 분류·번역·이슈 제목을 유료 Claude API 로만 처리한다. 무료 Groq·Gemini와 비공식 구글 번역으로는 보내지 않고, SNS·주간 메일 요약을 만들 때 AI에게 주는 보도 목록에서도 뺀다(`worker/ai_source_policy.py`). Claude 를 못 쓰는 동안에는 키워드 규칙으로 분류하고 제목은 원문 그대로 둔다. 화면에서 따로 할 일은 없다.
- 독립 출처 수를 셀 때 RFE/RL 채널 여러 개(Radio Svoboda, Current Time, 파르다 등)는 한 곳으로 센다. 같은 회사라서 서로 다른 출처가 확인해 준 것이 아니기 때문이다.

## 화면 표시 요구사항 (약관 조건)

| 레이어 | 반드시 지킬 것 |
|---|---|
| 야간 조명 | 레이어가 켜져 있으면 지도 구석에 `attribution.text`(NASA GIBS / Black Marble) 표시. NASA가 우리 서비스를 보증하는 것처럼 보이면 안 됨(NASA 로고 쓰지 않기). 날짜를 같이 보여 줄 것(하루 영상이라 날짜 없으면 오해함) |
| 피해 지도 | 활성화를 보여 줄 때 그 건의 `credit` 문구(`Copernicus Emergency Management Service (© 2026 European Union), EMSR939`)를 표시하고 `page_url` 로 연결. 여러 건을 한꺼번에 보여 줄 땐 `Copernicus Emergency Management Service (© European Union, 2012-2026)` 한 줄도 됨. "정보 제공용, 정확성 보증 없음" 성격이라 안전 판단용처럼 쓰지 않기 |
| 난민 통계 | 출처 문구 `UNHCR Refugee Population Statistics Database` 를 그대로 표시하고, 데이터 링크를 줄 땐 UNHCR 데이터 이용 약관 주소(`attribution.terms_url`)도 함께. UNHCR 이름·로고를 우리가 협력·후원받는 것처럼 쓰면 안 됨 |
| 분쟁 공역 경고 | `Source: European Union Aviation Safety Agency (EASA), Conflict Zone Information Bulletins` 표시하고 각 경고는 `url` 로 연결. EASA 공식 발표처럼 보이게 꾸미지 말 것(EASA도 웹페이지 내용이 늦거나 빠질 수 있다고 적어 둠) |
| 난민 경로 | 난민 통계와 같다. 선은 "지금 그 나라에 머무는 사람"이지 실제로 지나간 길이 아니라는 걸 범례에 적을 것(예: "출신국 → 머무는 나라, 연말 기준") |
| 큰 불 | `attribution.text` 표시, 자세히 보기·정보 화면에 `acknowledgment` 문장과 `disclaimer_url`(NASA 면책 문구) 링크. NASA 로고 쓰지 않기. "위성이 본 열, 원인 미확인"이라고 적고 산불·폭격으로 단정하지 않기 |
| 인터넷 끊김 | 허락 받기 전에는 운영에 내보내지 않음(서버가 막음). 켜면 `attribution.text`(© Georgia Tech Research Corporation) 표시, 나라를 누르면 `details_url`(IODA 화면) 링크. 원인은 단정하지 않기 |
| 공통 | 출처 문구는 줄이거나 번역해서 바꾸지 말고 영어 원문 그대로 둘 것(한국어 화면은 `text_ko` 를 옆에 붙여도 됨). 레이어를 끄면 문구도 같이 사라져도 됨 |

군사 좌표 흐리기 규칙(PR #20, 50km·6시간 내 100km)은 이 레이어들에 해당하지 않는다. 야간 조명·피해 지도는 지나간 위성 영상이고, 난민 통계·경로, 공역 경고, 인터넷 끊김은 나라 단위라 부대 위치가 아니다. 큰 불은 누구나 받을 수 있는 NASA 공개 위성 열점이고 기존 `/signals/firms` 가 이미 점 하나하나를 주고 있어서, 묶은 가운데 좌표를 따로 흐리지 않았다.

## 확인한 원문 (2026-12-13)

- NASA 데이터 이용 정책: https://www.earthdata.nasa.gov/learn/use-data/data-use-policy ("data provided from a NASA led mission are licensed as Creative Commons Zero (CC0). There are no restrictions on the use of these data." / 보증처럼 쓰지 말 것)
- NASA GIBS 이용 안내: https://nasa-gibs.github.io/gibs-api-docs/ ("We acknowledge the use of imagery provided by services from NASA's Global Imagery Browse Services (GIBS), part of NASA's Earth Science Data and Information System (ESDIS).")
- Copernicus EMS 약관: https://mapping.emergency.copernicus.eu/terms-and-conditions/ (복제·배포·공개·변형 무료, 배포할 때 출처 표기 의무)
- Copernicus EMS 인용 방법: https://mapping.emergency.copernicus.eu/about/citation-guidelines/ ("Copernicus Emergency Management Service (© activation_year European Union), Activation ID")
- UNHCR 데이터 이용 약관: https://www.unhcr.org/what-we-do/data-and-publications/data-and-statistics/terms-use-datasets (CC BY 4.0, 표기 "UNHCR Refugee Population Statistics Database", 공유 시 약관 주소 같이)
- EASA 저작권 안내: https://www.easa.europa.eu/en/copyright-disclaimer ("Reproduction is authorised, provided the source is acknowledged, save where otherwise stated.")
- RFE/RL 콘텐츠 이용 안내: https://about.rferl.org/use-our-content/ (판매·광고·보증 사용 금지, AI 학습 금지, 발췌·번역 표시와 원문 링크, 사진·영상·음성은 서면 허락 필요)
- Eurasianet 재게시 안내: https://eurasianet.org/about/republishing (CC BY-ND 4.0, "Author Name, Eurasianet" 표기와 원문 링크, 수정 금지, 사진·영상 금지, 판매 금지지만 광고 붙은 페이지는 허용)
- NASA FIRMS 안내(README): https://nrt3.modaps.eosdis.nasa.gov/archive/FIRMS/README.pdf ("NASA promotes the full and open sharing of all data with the research and applications communities, private industry, academia, and the general public." / "If you provide LANCE / FIRMS data to a third party, please follow the acknowledgments guidelines and copy or link to the disclaimer"). 같은 문구가 Google Earth Engine FIRMS 카탈로그 이용 조건에도 있다: https://developers.google.com/earth-engine/datasets/catalog/FIRMS . 감사 문장은 earthdata FIRMS 페이지의 문장이다(earthdata.nasa.gov 는 자동 접속을 막아 검색 결과로 확인).
- FIRMS API 한도: https://firms.modaps.eosdis.nasa.gov/api/area/ ("MAP_KEY limit is 5000 transactions / 10-minute interval"). 수집기가 이미 쓰는 키 그대로.
- IODA: 응답 본문의 `"copyright": "This data is Copyright (c) 2021-2025 Georgia Tech Research Corporation. All Rights Reserved."`. 공개 약관 없음. 연락처 ioda-info@cc.gatech.edu
- RIPEstat 약관: https://www.ripe.net/about-us/legal/ripestat-service-terms-and-conditions/ (3.3조 "Use of the RIPEstat Service for commercial purposes ... is not allowed unless permission to do so is granted in writing by the RIPE NCC.")
- RIPE RIS 상업 이용: https://www.ripe.net/analyse/internet-measurements/routing-information-service-ris/commercial-use/ (RIS 원자료는 로고·링크·안내 문구를 지키면 기본 허락. RIPEstat 을 거치면 위 3.3조가 걸려서 쓰지 않음)

## 원본 주소 (서버가 부르는 곳, 모두 무료. 키는 FIRMS 수집기만 씀)

- NASA GIBS: `https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/1.0.0/{layer}/default/500m/all/{start}--{end}.xml` (최신 날짜 확인), WMS·WMTS 이미지
- Copernicus EMS: `https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations-info/` (목록), `.../public-activations/?code=EMSR939` (상세). 공식 문서가 없는 화면용 API라 바뀔 수 있다. 바뀌면 서버가 `stale` 로 버티고 로그에 남긴다.
- UNHCR: `https://api.unhcr.org/population/v1/population/`, `https://api.unhcr.org/population/v1/countries/`. 경로는 `?coo_all=true&coa_all=true&limit=10000&yearFrom=2026&yearTo=2026`(한 번에 약 6,300짝). `coo`/`coa` 는 UNHCR 자체 코드라(이집트 = `ARE`) `coo_iso`/`coa_iso` 를 쓴다
- NASA FIRMS: 서버가 직접 부르지 않는다. worker 수집기가 `https://firms.modaps.eosdis.nasa.gov/api/area/csv/{MAP_KEY}/{센서}/world/2` 로 30분마다 받아 DB(`signal_points`)에 넣고, API 는 DB 를 읽는다
- IODA: `https://api.ioda.inetintel.cc.gatech.edu/v2/outages/summary?from=&until=&entityType=country&limit=300`
- EASA: `https://www.easa.europa.eu/en/domains/air-operations/czibs/export-json?page&_format=json`
