# 지도 레이어 데이터 API (야간 조명 · 피해 지도 · 난민 통계 · 분쟁 공역 경고)

화면(지구본·2D 지도)에 새 레이어를 얹을 때 쓰는 서버 API 명세다.
서버는 데이터와 출처 표기만 준다. 어떻게 그릴지는 디자인 세션이 정하고, 화면에 넣기 전에 사용자에게 시안을 먼저 보여 준다.

- 모든 엔드포인트는 로그인 없이 열려 있다(요금제 제한 없음). Pro 전용으로 하려면 화면에서 막거나, 라우터에 `plan_required("pro")` 한 줄을 넣으면 된다.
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
      "endpoint": "/layers/night-lights",
      "attribution": { }
    },
    {"id": "damage-maps", "kind": "polygon", "update": "hourly", "endpoint": "/layers/damage-maps"},
    {"id": "displacement", "kind": "country-value", "update": "twice-yearly", "endpoint": "/layers/displacement"},
    {"id": "airspace-warnings", "kind": "country-value", "update": "as-issued", "endpoint": "/layers/airspace-warnings"}
  ],
  "existing": [
    {"id": "firms", "endpoint": "/signals/firms", "note": "위성 열점(산불·화재), Pro 전용, 이미 있음"},
    {"id": "outage", "endpoint": "/signals/outage", "note": "인터넷 단절(IODA), Pro 전용, 이미 있음"}
  ]
}
```

`kind` 값: `raster`(위성 사진을 덮음), `polygon`(구역 경계선·점·선), `country-value`(나라마다 숫자 하나).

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
| 공통 | 출처 문구는 줄이거나 번역해서 바꾸지 말고 영어 원문 그대로 둘 것(한국어 화면은 `text_ko` 를 옆에 붙여도 됨). 레이어를 끄면 문구도 같이 사라져도 됨 |

군사 좌표 흐리기 규칙(PR #20, 50km·6시간 내 100km)은 이 네 레이어에 해당하지 않는다. 야간 조명·피해 지도는 지나간 위성 영상이고, 난민 통계와 공역 경고는 나라 단위라 부대 위치가 아니다.

## 확인한 원문 (2026-12-13)

- NASA 데이터 이용 정책: https://www.earthdata.nasa.gov/learn/use-data/data-use-policy ("data provided from a NASA led mission are licensed as Creative Commons Zero (CC0). There are no restrictions on the use of these data." / 보증처럼 쓰지 말 것)
- NASA GIBS 이용 안내: https://nasa-gibs.github.io/gibs-api-docs/ ("We acknowledge the use of imagery provided by services from NASA's Global Imagery Browse Services (GIBS), part of NASA's Earth Science Data and Information System (ESDIS).")
- Copernicus EMS 약관: https://mapping.emergency.copernicus.eu/terms-and-conditions/ (복제·배포·공개·변형 무료, 배포할 때 출처 표기 의무)
- Copernicus EMS 인용 방법: https://mapping.emergency.copernicus.eu/about/citation-guidelines/ ("Copernicus Emergency Management Service (© activation_year European Union), Activation ID")
- UNHCR 데이터 이용 약관: https://www.unhcr.org/what-we-do/data-and-publications/data-and-statistics/terms-use-datasets (CC BY 4.0, 표기 "UNHCR Refugee Population Statistics Database", 공유 시 약관 주소 같이)
- EASA 저작권 안내: https://www.easa.europa.eu/en/copyright-disclaimer ("Reproduction is authorised, provided the source is acknowledged, save where otherwise stated.")
- RFE/RL 콘텐츠 이용 안내: https://about.rferl.org/use-our-content/ (판매·광고·보증 사용 금지, AI 학습 금지, 발췌·번역 표시와 원문 링크, 사진·영상·음성은 서면 허락 필요)
- Eurasianet 재게시 안내: https://eurasianet.org/about/republishing (CC BY-ND 4.0, "Author Name, Eurasianet" 표기와 원문 링크, 수정 금지, 사진·영상 금지, 판매 금지지만 광고 붙은 페이지는 허용)

## 원본 주소 (서버가 부르는 곳, 모두 무료·키 없음)

- NASA GIBS: `https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/1.0.0/{layer}/default/500m/all/{start}--{end}.xml` (최신 날짜 확인), WMS·WMTS 이미지
- Copernicus EMS: `https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations-info/` (목록), `.../public-activations/?code=EMSR939` (상세). 공식 문서가 없는 화면용 API라 바뀔 수 있다. 바뀌면 서버가 `stale` 로 버티고 로그에 남긴다.
- UNHCR: `https://api.unhcr.org/population/v1/population/`, `https://api.unhcr.org/population/v1/countries/`
- EASA: `https://www.easa.europa.eu/en/domains/air-operations/czibs/export-json?page&_format=json`
