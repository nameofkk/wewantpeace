# 기사 장소 표기 규칙 (서버)

디자인 지시문 `docs/design-directives-1214.md` 17-2 의 요청에 대한 서버 쪽 답입니다.

> 러시아 제재 이야기는 place=Russia, region=Brussels 라서 이 순서로 쓰면 "Brussels, Russia"가 됩니다.
> 나라 밖에서 일어난 이야기는 region 을 비우거나 따로 표시하는 규칙이 서버 쪽에 필요합니다.

## 무엇이 문제였나

이슈(`/issues`)의 `country_code` 는 **기사가 다루는 나라**입니다. 일어난 곳과 다를 때가 있습니다.

| 기사 | country_code | 실제로 일어난 곳 |
|---|---|---|
| EU 가 브뤼셀에서 러시아 제재를 정함 | RU | 브뤼셀 (벨기에) |
| "Russian strikes on Kyiv kill seven" | RU (AI 가 공격한 쪽으로 분류) | 키이우 (우크라이나) |
| "Yemen's Houthis claim attacks on Riyadh landmark" | YE | 리야드 (사우디아라비아) |

지금까지 서버는 도시 이름을 따로 보내지 않았습니다. 그래서 화면이 도시를 붙이면 "도시, 기사 나라" 가 되어 "Brussels, Russia", "Kyiv, Russia" 같은 틀린 표기가 나옵니다.

운영 데이터(2026-12-16 `/issues` 1,024건)로 확인한 결과, 제목에 지명이 있는 이슈가 173건이고 그중 31건이 기사 나라 밖에서 일어난 이야기였습니다.

## 규칙

1. **장소 찾기**: 이슈 제목에서 지명 사전(`backend/app/services/place_label.py`, 약 350곳)에 있는 곳을 찾습니다. 먼저 나온 곳을 씁니다.
2. **장소로 안 보는 경우**
   - 정부를 뜻하는 수도 이름: "Moscow says …", "Kyiv accuses …", "talks with Beijing", "pressure on Moscow"
   - 하이픈 합성어: "Moscow-backed", "Kyiv-based"
   - 조약·매체 이름: "Geneva Conventions", "Minsk agreements", "The Jerusalem Post", "Kyiv Independent"
   - 소문자로 쓴 보통 낱말: "car tyre prices" 의 tyre
3. **기사 나라 밖 지명은 조심해서**: "그곳에서 일어났다"고 읽히는 자리(바로 앞이 in, at, on, near, targeting, outskirts of 등)에 있을 때만 씁니다. 제목 맨 앞은 안 됩니다. "Shanghai Vice Mayor Visits Taiwan" 의 Shanghai, "Houthi Strikes on Saudi Arabia Claimed After Aden Attack" 의 Aden 은 장소로 쓰지 않고 기사 나라 이름만 보여 줍니다. 틀린 도시를 붙이느니 나라만 보여 주는 쪽을 택했습니다.
4. **장소의 나라는 그 지명이 실제로 속한 나라**입니다(유엔이 인정하는 국경 기준). 기사 나라(`country_code`)는 바꾸지 않습니다. 나라 페이지, 나라 필터, 순위는 지금처럼 `country_code` 를 씁니다.
5. **표기는 작은 곳, 큰 곳**
   - 도시와 나라: `"Brussels, Belgium"`, `"Kyiv, Ukraine"`
   - 바다·해협(한 나라 것이 아님): `"Strait of Hormuz"`, `"Black Sea"`
   - 주권 분쟁 지역(나라를 붙이면 한쪽 편을 드는 곳): `"Crimea"`, `"Sevastopol"`, `"Golan Heights"`, `"Jerusalem"`, `"Kashmir"`, `"Transnistria"` 등. 목록은 코드의 `_DISPUTED`.
   - 제목에 지명이 없으면 기사 나라 이름: `"Ukraine"`
   - 같은 이름을 두 번 쓰지 않습니다(지명 사전에 나라 이름은 없음). "Colombia, Colombia" 는 나올 수 없습니다.

러시아가 2022년에 병합을 선언한 도네츠크·루한스크·자포리자·헤르손은 유엔 결의대로 우크라이나로 둡니다. 크림반도는 2014년부터 이름 자체로 따로 쓰이는 곳이라 지명만 씁니다. 바꾸고 싶으면 `_DISPUTED` 와 `_CITIES` 사이에서 줄을 옮기면 됩니다.

## API 칸 (`GET /issues`, `GET /issues/{id}`)

기존 칸은 그대로이고 다섯 칸이 늘었습니다.

| 칸 | 예 (브뤼셀 제재 기사) | 설명 |
|---|---|---|
| `country_code` | `"RU"` | 기사가 다루는 나라 (기존 그대로) |
| `place_name` | `"Brussels"` | 일어난 곳, 영어. 제목에 지명이 없으면 `null` |
| `place_name_ko` | `"브뤼셀"` | 같은 곳, 한국어 |
| `place_country_code` | `"BE"` | `place_name` 이 실제로 속한 나라. 바다·분쟁 지역·지명 없음이면 `null` |
| `place_label` | `"Brussels, Belgium"` | 바로 쓰는 영어 표기. 지명이 없으면 기사 나라 이름 |
| `place_abroad` | `true` | 일어난 곳의 나라가 `country_code` 와 다름 |

더 많은 예:

| 제목 | country_code | place_label | place_country_code | place_abroad |
|---|---|---|---|---|
| Russian attack on Zaporizhzhia kills one | UA | Zaporizhzhia, Ukraine | UA | false |
| Russian strikes on Kyiv kill seven | RU | Kyiv, Ukraine | UA | true |
| A new tanker was attacked in the Strait of Hormuz | IR | Strait of Hormuz | null | false |
| Jerusalem tower fire brought under control | IL | Jerusalem | null | false |
| Moscow says it downed 50 drones | RU | Russia | null | false |

## 화면에서 쓰는 법 (권장)

화면(`frontend/lib/v2/brief.ts` 의 `V2Story`)은 지금 `place` 와 `region` 에 둘 다 나라 이름을 넣고 있습니다. 서버 칸이 들어오면 이렇게 바꾸면 됩니다.

```ts
const nm = (cc: string) => getCountryName(cc, lang);
// 작은 곳: 도시 이름(한국어 화면은 place_name_ko), 없으면 나라 이름
const region = (lang === "ko" && c.place_name_ko) || c.place_name || nm(cc);
// 큰 곳: 도시가 속한 나라. 바다·분쟁 지역이면 비움, 도시가 없으면 기사 나라
const place = c.place_name ? (c.place_country_code ? nm(c.place_country_code) : "") : nm(cc);
```

- 카드 머리줄은 이미 "region 과 place 가 같으면 한 번만" 규칙이 있으니, 위처럼 넣으면 "Kyiv, Ukraine", "Strait of Hormuz", "Ukraine" 이 그대로 나옵니다. `place` 가 빈 문자열이면 쉼표 없이 `region` 만 보여야 합니다.
- `place` 글자에 나라 페이지 링크(`#place-${cc}`)를 거는 곳은, `place_abroad` 가 true 면 링크 대상과 글자가 다른 나라가 됩니다(글자는 Belgium, 링크는 러시아 페이지). 이때는 장소 표기를 링크 없는 글자로 두고, 기사 나라는 카드의 다른 자리(나라 칩 등)에 두는 것을 권합니다. 모양은 디자인 몫입니다.
- 다른 언어 화면은 도시 이름을 영어로 두고 나라 이름만 그 언어로 바꿉니다(`getCountryName`). 도시 이름 번역은 영어·한국어만 있습니다.
- 지도 핀 좌표(`lat`, `lon`)는 바꾸지 않았습니다. AI 가 나라만 정한 기사는 지금처럼 나라 중심에 찍힙니다. 핀을 도시로 옮기려면 군사 좌표 흐리기 규칙(PR #20)과 함께 정해야 해서 이번 범위에서 뺐습니다.

## 아직 안 한 것

- 실시간 띠(SSE, PR #16)와 `/v2` 실시간 연출(`live.ts`, PR #38)은 `place: 나라 이름, area: ""` 로 보내고 있습니다. 같은 함수 `place_label(title, country_code)` 를 불러 `area` 에 `place_name` 을 넣으면 됩니다.
- 위젯·메일·알림 문구는 도시를 쓰지 않아 지금은 고칠 것이 없습니다. 나중에 도시를 쓰게 되면 `place_label` 을 쓰면 됩니다.
- 지명 사전에 없는 곳은 나라 이름만 나옵니다. 새 지명은 `_CITIES` 에 한 줄씩 넣으면 됩니다(같은 이름이 두 번 들어가면 서버가 시작할 때 오류를 냅니다).
