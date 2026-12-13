# IMF 교역 자료 상업 이용 허락 요청 메일 (초안, 보내는 건 사용자)

## 왜 보내나요

WeWantPeace 는 IMF IMTS(나라별 수출입 숫자)를 받아 영향 브리핑과 업무용 업종별 영향 분석에 씁니다. 나중에 업무용 CSV 내보내기·상업용 API 에도 넣을 수 있게 그 범위까지 같이 묻습니다.
IMF 이용 약관은 자료를 받아 가공·배포하는 것은 출처를 밝히면 허락하지만, 상업 재사용은 따로 허락을 받으라고 합니다.

- 약관 원문: "For any potential commercial reuse of IMF Data, email copyright@imf.org to request permission."
- 출처 표기 규칙: "Distributed or reproduced Data must appear accurately with attribution to the IMF as the source"
- 판매 조건: 자료 자체를 따로 팔 때는 "IMF 에서 무료로 받을 수 있다"고 구매자에게 알려야 한다.
- AI 학습: IMF 는 명시적 허락 없이 대형 언어 모델 학습에 쓰는 것을 허락하지 않는다. 우리는 학습에 쓰지 않는다.
- 근거: https://www.imf.org/en/about/copyright-and-terms (2026-12-13 확인)

허락을 받기 전까지 서버는 업무용 업종별 영향 분석에서 IMF 숫자를 뺍니다(지금 CSV·API 에는 교역 숫자가 없습니다)(`backend/app/core/data_licenses.py` 의 `imf_commercial_permitted()`).
허락 답장을 받으면 운영 서버(backend, worker) 환경 변수에 `IMF_COMMERCIAL_PERMISSION=true` 를 넣으면 다시 들어갑니다.

## 보내는 법

1. 받는 사람: copyright@imf.org
2. 보내는 주소: 서비스 주소(hello@wewantpeace.live)로 보내는 것을 권합니다. 답장을 프로젝트에서 같이 볼 수 있습니다.
3. 아래 영어 본문을 그대로 붙여 넣고, 대괄호 칸만 채웁니다.
4. 답장이 오면 답장 전문을 프로젝트에 올려 주세요. 허락 조건(표기 방식, 비용, 기간)을 코드와 화면에 맞춥니다.

IMF 페이지는 요청에 무엇을 적으라고 정해 두지 않았습니다. 아래 본문은 보통 허락 담당자가 묻는 것(누가, 어떤 자료를, 어디에, 얼마나, 돈을 받는지, 출처를 어떻게 적는지)을 미리 적은 것입니다.

---

**Subject:** Permission request: commercial reuse of IMF IMTS data in WeWantPeace

Hello,

I run WeWantPeace (https://www.wewantpeace.live), a service that tracks verified conflict and crisis news by country.

We would like permission to reuse IMF data commercially, as described below.

**Data**
- International Merchandise Trade Statistics (IMTS), retrieved through the IMF SDMX API (IMF.STA, IMTS).
- We use annual totals of exports and imports between pairs of countries, for the last three years. We do not use any other IMF database.

**How we use it**
- To show which trade partners of a country may be affected when a crisis happens there, as a short line such as "Country A exports about USD X billion a year to Country B".
- Free users see this on the website and in the app.
- Paying business customers also see these figures in a sector impact view and a weekly sector report. Later we may add the same figures to CSV downloads and API responses for business customers, and we ask permission for that use too.

**What we do not do**
- We do not sell IMF data on its own. The figures appear only as part of our analysis of a news event or a sector.
- We do not use IMF data or content to train AI models.

**Scale**
- Fewer than [숫자] country pairs. We check the API once a day for revised annual figures.
- Expected business customers in the first year: fewer than [숫자].

**Attribution**
Every place that shows the figures will read: "Source: International Monetary Fund, International Merchandise Trade Statistics (IMTS), https://data.imf.org/". If we add the figures to CSV or API output, the same line goes into a source field there.

Could you let me know whether this use is permitted, and whether there are any conditions or fees?

Thank you,
[이름]
WeWantPeace
hello@wewantpeace.live
