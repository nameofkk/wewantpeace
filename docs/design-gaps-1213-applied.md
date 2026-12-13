# 디자인 수정 목록(design-gaps-1213) 적용 결과 (2026-12-13)

원본 목록: 브랜치 `claude/project-thread-oze81l` 의 `docs/design-gaps-1213.md`.
적용한 곳: `design/prototype/index.html` → `scripts/sync_v2.py` → `frontend/public/v2/app.js`, `app.css` (브랜치 `claude/redesign-v2`).
운영 배포는 하지 않았다(신혁님 확인 뒤).

## 1. 항목별 결과

| # | 결과 | 한 일 |
|---|---|---|
| B1 | 적용 | 체험 창: "Try Pro for 7 days", "$0 for 7 days", "No card needed", "When the 7 days end you go back to Free. Nothing is charged unless you choose a plan." 고정 날짜 문장·"Continue to payment"·"Prototype:" 문장 삭제. 체험일 때 버튼은 "Start 7 free days"와 "Pay for Pro now instead"(누르면 기간 선택·결제 화면). 앱 연결 `checkout()`이 `trial:true`를 돌려주면 토스트 "Pro is on for 7 days. No card needed; after that you go back to Free." 내 플랜 창의 체험 중 문구도 "Then back to Free. Nothing is charged." |
| D1 | 적용 | `IODA_OK=false` 동안 인터넷 끊김 버튼을 숨김(지도 레이어 판 버튼 5개). 허락을 받으면 `IODA_OK=true` 한 줄만 바꾸면 됨. 범례·카드 문구는 미리 "48 h · Pro", "Internet outage · last 48 hours · Pro"로 바꿈 |
| D2 | 적용 | "Fire data: NASA FIRMS (MODIS, VIIRS NOAA-20)" + 옆에 "Disclaimer" 링크(earthdata LANCE 면책 문서) |
| D3 | 적용 | 피해 지도 "In the app, zooming in…" 문장 삭제 |
| D4 | 적용 | "Your own alert rules" 전부 삭제: 요금표 줄은 "Quiet hours", Pro 혜택 목록·구매 창 혜택·요금 요약·요금 화면 소개 문장, 콘솔 "Your own rules / Set rules" 줄, 어제 알림 권유 문장("Pro sends up to 20 a day, with quiet hours.") |
| D5 | 적용 | "Prototype: no payment…", "Turn the dial on the real console…", "The editor opens here in the real service.", "…it is already on your desktop.", "Widget N added…", "Sample event drawn for this prototype…" 삭제·교체. 위젯 추가는 "Widgets are added on the device: install the WeWantPeace app on your phone or the desktop widget on your computer, then pick a country on the widget." 교전 카드 아래는 "Built from GDELT event signals, outlet counts and UCDP records." 공유 창의 "In the real service" 도 "On a phone" 으로 |
| D6 | 적용 | "Weekly email", "Weekly brief", "Monday mornings: …", "It arrives on Monday mornings, in your language.", 이메일 칸 머리 "In your language", 가입 마지막 단계 "Monday mornings, in your language" |
| D7 | 적용 | 계산법 Locations 문장을 권장안 그대로 |
| D8 | 적용 | 교전 카드 Location 칸(군사 위치) "Blurred to about 55 km, 110 km in the first 6 hours" |
| D9 | 적용 | 계산법 출처 문장: 서버 값이 있으면 "About {feeds} news feeds, read in a full pass about every {n} minutes", 없으면 숫자 없이. Telegram channels, GDELT(링크), UCDP(링크, 인용 안내), ReliefWeb, USGS, travel advisories, NASA FIRMS 까지 적음 |
| D10 | 적용 | Summaries 항목 삭제 |
| D11 | 적용 | "if it holds up, it is added to the story's sources and counts toward your contributor badge." |
| D12 | 적용 | "and above that country's 30-day range" 삭제 |
| D13 | 다음 차례 | 소리 스위치·CC BY 출처 목록은 효과음 작업(#86, PR #41 모듈)과 같이 만든다 |
| D14-1 | 적용 | "Last story" 칸이 `D.health.last`(ISO)로 몇 분 전을 그림. 값이 없으면 "--" |
| D14-2 | 적용 | 피드 수·한 바퀴 고정값(230, 19 min) 삭제. 값이 없으면 "--". API·수집기 상태도 값이 없으면 "--" |
| D14-3 | 적용(화면 쪽) | 순위 줄 작은 선은 `r.range`([최소, 최대])가 오면 그 범위로 눈금을 정하고, 색은 `r.dir`(worse·ease·flat)이 오면 그대로 씀. 앱 연결 쪽 할 일 아래 2번 |
| D14-4 | 적용(화면 쪽) | 타임머신 7·30·90일을 누르면 `WWP_API.history(d)`를 부름. 실패 코드가 `limit` 이거나, 로그인한 상태에서 `auth`(지금 bridge 는 403 PLAN_REQUIRED 를 auth 로 바꿈)면 요금제 안내. 받은 값은 `wwp-history` 이벤트(detail: {days, data})로 내보내고, 안내 문장의 "older stories" 수·나라 이름은 받은 값으로 셈 |
| D14-5 | 적용 | 출처 이름 옆 작은 글자 "Excerpt only", "Translated from Russian"(`o.x`, `o.tl`). 이슈 카드·리스트 펼침·신문 "Who reported it" 세 곳 |
| D14-6 | 해당 없음 | 프로젝트 스레드 brief.ts 가 이미 `level`로 단계를 정함 |
| D14-7 | 적용 | "Every morning at 07:00 your time", 켤 때 "It arrives at 07:00 your time." `D.daily.timezone_known === false` 면 "11:00 UTC" |
| D14-8 | 확인 | 화면에 "tension" 낱말 없음(계산법 소개 문장의 의도적 설명만) |
| D14-9 | 적용 | 알림 미리보기 두 곳: 확인 전이면 제목이 "Unconfirmed · {나라}" |

## 2. 앱 연결 코드(`frontend/lib/v2/*`) 쪽에 부탁할 것

1. `D.health.last` — brief.ts 가 이미 줌. 그대로 두면 됨.
2. 순위: `team/enrich.ts` applyRank 의 항목에 `range: r.range_30d`, `dir: r.direction` 을 넣어 주면 작은 선 눈금과 색이 서버 기준이 됨.
3. 매일판: `/me/daily-edition` 값을 `D.daily = { timezone_known, local_hour, timezone }` 로 넣어 주면 시간대를 모를 때 "11:00 UTC" 로 바뀜.
4. 타임머신: `history()` 응답이 배열이거나 `{items|stories: [...]}` 면 화면이 수를 셈. 항목의 `country_code`(또는 `cc`)로 나라 이름을 찾음. 지구본에 지난 이야기를 찍는 일은 `wwp-history` 이벤트를 받아서.
5. 403 PLAN_REQUIRED 를 bridge `codeOf()` 에서 `"plan"` 같은 따로 된 코드로 돌려주면 더 정확함(지금은 `auth`). 화면은 `limit`·`auth`(로그인 상태) 둘 다 요금제 안내로 처리.

## 3. 다시 번역해야 할 영어 문장 (문구·언어 스레드 몫, ko.js 와 10개 언어)

- Try Pro for 7 days / for 7 days / No card needed
- When the 7 days end you go back to Free. Nothing is charged unless you choose a plan.
- Start 7 free days / Pay for Pro now instead / Starting your 7 days / No card and no payment page.
- Your 7 free days start today. No card is on file; when they end you go back to Free.
- Then back to Free. Nothing is charged.
- Pro is on for 7 days. No card needed; after that you go back to Free.
- 5 countries, 20 alerts a day, 30 days of history. 7 days free
- You pay for more countries, more alerts and the globe's history.
- Quiet hours (요금표 줄, Pro 혜택)
- 20 alerts a day and quiet hours / 100 alerts a day and quiet hours
- You opened yesterday's alert. Pro sends up to 20 a day, with quiet hours.
- Your limit is {n} alerts a day on {plan}.
- Free includes one widget. Pro adds more and lets you pick their countries.
- Widgets are added on the device: install the WeWantPeace app on your phone or the desktop widget on your computer, then pick a country on the widget.
- Built from GDELT event signals, outlet counts and UCDP records.
- On a phone (공유 창 안내 첫 낱말)
- Weekly email / Weekly brief / In your language
- Monday mornings: what got worse or eased, and your countries. Free
- Weekly brief on. It arrives on Monday mornings, in your language.
- Monday mornings, in your language
- Every morning at 07:00 your time. Pro / Daily edition on. It arrives at 07:00 your time. / 11:00 UTC
- Most pins sit at the country's center, or at a city when reports name one. Military positions are blurred to about 55 km, and to about 110 km in the first 6 hours.
- News feeds from outlets around the world, read in full passes through the day / About {feeds} news feeds, read in a full pass about every {n} minutes
- , plus Telegram channels, the GDELT Project, UCDP (cited as each dataset asks), ReliefWeb, USGS, travel advisories and NASA FIRMS.
- Blurred to about 55 km, 110 km in the first 6 hours
- if it holds up, it is added to the story's sources and counts toward your contributor badge.
- 3 independent outlets (알림 설명)
- Fire data: NASA FIRMS (MODIS, VIIRS NOAA-20) / Disclaimer
- 48 h · Pro / Internet outage · last 48 hours · Pro
- Excerpt only / Translated from {언어}
- Unconfirmed · {나라}
