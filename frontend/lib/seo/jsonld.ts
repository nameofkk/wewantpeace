/**
 * 검색·AI 답변 엔진용 구조화 데이터(JSON-LD) 한 곳 모음.
 *
 * 2026-12-17 검색 노출 점검: 예전엔 app/layout.tsx 에 통째로 있어서
 * - 첫 화면 봇 HTML(middleware.ts)에는 하나도 안 들어갔고 (구글이 로고·조직 정보를 못 읽음)
 * - 이슈·나라·약관 페이지마다 첫 화면용 FAQ·요금제가 같이 붙었다.
 * 이제 모든 페이지 공통은 siteGraph()(조직 + 사이트), 첫 화면만 homeGraph()(앱 소개 + 요금제 + 자주 묻는 질문).
 *
 * 가격·한도는 요금제 개편(#46) 값. 바꾸면 public/llms.txt 의 Plans 절도 같이 바꾼다.
 * 문장 규칙: em 대시·꾸민 말 금지, 사실만.
 */
import { UI_LANGS, htmlLangOf, type AppLang } from "@/lib/languages";

export const SITE = "https://www.wewantpeace.live";
export const ORG_ID = `${SITE}/#organization`;
export const WEBSITE_ID = `${SITE}/#website`;
/** 조직 로고: 새 앱 아이콘(정사각형, 흰 바탕에서도 보임). 옛 눈 로고(logo-eye.png)는 쓰지 않는다 */
export const LOGO_URL = `${SITE}/icons/icon-512.png`;
export const OG_IMAGE_URL = `${SITE}/og-image.png?v=6`;

const organization = {
  "@type": "Organization",
  "@id": ORG_ID,
  name: "WeWantPeace",
  alternateName: ["위원트피스", "We Want Peace"],
  url: SITE,
  logo: { "@type": "ImageObject", url: LOGO_URL, width: 512, height: 512 },
  image: OG_IMAGE_URL,
  description:
    "A world conflict briefing for people who want peace. A change is marked verified when three independent outlets report it, and each one is named.",
  email: "hello@wewantpeace.live",
  // 우리 것으로 확인된 곳만 적는다 (12/18). sameAs 는 "이 계정도 우리"라는 선언이라, 남의 계정을 적으면 검색·AI 가 그 글을 우리 것으로 읽는다.
  // x.com/wewantpeace_ 는 남의 계정으로 보여 뺐다 (옛 x.com/WeWantPeaceNews 는 정지). Threads·Instagram 은 주인 확인 전까지 뺀다.
  // 텔레그램 채널은 소개 글이 우리 주소를 가리킨다.
  sameAs: [
    "https://t.me/wewantpeace_live",
    "https://play.google.com/store/apps/details?id=com.wewantpeace.app",
    // github.com/nameofkk/wewantpeace-methodology 는 옛 0~100 점수·KScore 설명이라 고치기 전까지 넣지 않는다 (12/17)
  ],
  foundingDate: "2025",
  knowsAbout: ["Armed conflict monitoring", "Geopolitical news verification", "Crisis alerts"],
};

const website = {
  "@type": "WebSite",
  "@id": WEBSITE_ID,
  name: "WeWantPeace",
  alternateName: ["위원트피스"],
  url: SITE,
  inLanguage: UI_LANGS.map(htmlLangOf),
  publisher: { "@id": ORG_ID },
  // 검색창(SearchAction)은 뺐다: /search 는 캐빈으로 옮겨 가는 옛 주소이고, 구글 사이트링크 검색창도 2024-11 에 없어졌다.
};

const webApplication = {
  "@type": "WebApplication",
  "@id": `${SITE}/#webapp`,
  name: "WeWantPeace",
  url: SITE,
  applicationCategory: "NewsApplication",
  operatingSystem: "Web, Android",
  browserRequirements: "Requires JavaScript. Requires HTML5.",
  description:
    "A world conflict briefing for people who want peace, with up to five changes a day from the world's wars. A change is marked verified when three independent outlets report it, and each story lists those outlets with their report times and links. Read it on a globe, a board or a newspaper page, and get alerts for the places you follow.",
  offers: [
    {
      "@type": "Offer",
      name: "Free",
      price: "0",
      priceCurrency: "USD",
      description: "Today's verified changes with the outlets behind each one, 2 followed places, up to 5 alerts a day and 7 days of history",
    },
    {
      "@type": "Offer",
      name: "Pro",
      price: "6.99",
      priceCurrency: "USD",
      description:
        "Monthly. 10 followed places, up to 50 alerts a day with critical events arriving past the limit, 30 days of history, trip dates and share links. 7 days free to try, no card needed.",
    },
    {
      "@type": "Offer",
      name: "Travel pass",
      price: "5.99",
      priceCurrency: "USD",
      description: "Pro for 30 days, paid once. It does not renew.",
    },
    {
      "@type": "Offer",
      name: "Business",
      price: "49",
      priceCurrency: "USD",
      description: "For teams, from $49 a month for 3 people: 50 places, up to 200 alerts a day, 90-day history. Quote on request.",
    },
  ],
  featureList: [
    "A change is marked verified when three independent outlets report it",
    "Every story lists the outlets that reported it, with times and links",
    "Three views: a globe, a board and a newspaper page",
    "Country ranking by verified reporting over the last 7 days",
    "Push alerts for verified changes in the places you follow",
    "Sources: news RSS feeds, Telegram channels, GDELT, ReliefWeb and USGS",
    "Interface in 10 languages (English, Korean, Chinese, Spanish, Arabic, Portuguese, French, Japanese, Russian, Indonesian)",
  ],
  screenshot: OG_IMAGE_URL,
  publisher: { "@id": ORG_ID },
};

export type Faq = { q: string; a: string }[];

/** 첫 화면 자주 묻는 질문. 봇 HTML(middleware.ts)이 같은 문장을 화면 글로도 싣는다 (구조화 데이터는 보이는 글과 같아야 한다) */
export const FAQ: Partial<Record<AppLang, Faq>> = {
  en: [
    {
      q: "What is WeWantPeace?",
      a: "WeWantPeace is a world conflict briefing for people who want peace, read on a live war map. Each day it shows up to five changes from the world's wars and the outlets that reported them. It collects reports from international news feeds, Telegram channels and public data sources, groups reports about the same event, and marks a change as verified when three independent outlets report it. Each story lists those outlets with their report times and links to the original articles.",
    },
    {
      q: "When is a change marked verified?",
      a: "A change is marked verified when three independent outlets report the same event. Each outlet is a separate newsroom, and wire copy repeated by several outlets counts once. With one or two outlets the change is shown as unconfirmed, with the outlets found so far, and it sends no verified alert.",
    },
    {
      q: "How is the country ranking made?",
      a: "Places are ranked by how many independent outlets confirmed their changes in the last 7 days. Beside each place, a line shows those 7 days against that country's own 30-day range. There is no 0-100 score; each change is described in words with the outlets that reported it.",
    },
    {
      q: "What data sources does WeWantPeace use?",
      a: "WeWantPeace reads international news RSS feeds and Telegram channels every 10 minutes, the GDELT event files every 15 minutes, ReliefWeb every 30 minutes and USGS earthquake reports every 15 minutes. An AI model sorts each report by topic and place and groups reports about the same event. WeWantPeace shows headlines, outlet names and links only, and sends readers to the original article.",
    },
    {
      q: "Is WeWantPeace free to use?",
      a: "Yes. The free plan shows today's verified changes with the outlets behind each one, and lets you follow 2 places with up to 5 alerts a day and 7 days of history. Pro is $6.99 a month, $62.99 a year or $149.99 once, with 7 days free to try and no card needed: 10 places, up to 50 alerts a day and 30 days of history. A travel pass gives Pro for 30 days for $5.99 and does not renew. Teams can ask about the Business plan, from $49 a month for 3 people.",
    },
    {
      q: "How do alerts work?",
      a: "Follow a place and WeWantPeace sends a push notification when a change there is verified by three independent outlets, at most 5 a day on Free and 50 on Pro, and never twice for the same event. Each alert names the outlets behind the change.",
    },
    {
      q: "How often is the data updated?",
      a: "News feeds and Telegram channels are read every 10 minutes and GDELT every 15 minutes. Stories and the country ranking are recalculated every 15 minutes, and alerts go out as soon as a change reaches three independent outlets.",
    },
  ],
  ko: [
    {
      q: "위원트피스(WeWantPeace)는 어떤 서비스인가요?",
      a: "평화를 바라는 사람을 위한 세계 분쟁 브리핑이고, 실시간 전쟁 지도에서 봅니다. 하루 다섯 가지 이내의 변화와 그 일을 보도한 매체를 보여 줍니다. 국제 뉴스 RSS, 텔레그램 채널, 공개 데이터에서 보도를 모아 같은 사건끼리 묶고, 서로 다른 매체 세 곳이 보도하면 확인됨으로 표시합니다. 기사마다 보도한 매체와 보도 시각, 원문 링크를 적습니다.",
    },
    {
      q: "언제 확인됨으로 표시되나요?",
      a: "서로 다른 매체 세 곳이 같은 사건을 보도하면 확인됨으로 표시합니다. 매체는 편집국이 따로 있는 곳만 세고, 여러 매체가 받아 쓴 통신사 기사는 한 곳으로 셉니다. 한두 곳만 보도했으면 미확인으로 두고 지금까지 찾은 매체를 함께 보여 주며, 확인 알림은 보내지 않습니다.",
    },
    {
      q: "나라별 순위는 어떻게 정하나요?",
      a: "최근 7일 동안 독립 매체가 확인한 변화가 많은 곳부터 줄을 세웁니다. 나라마다 그 7일을 그 나라의 지난 30일 범위와 비교한 선을 함께 보여 줍니다. 0~100 점수는 없고, 변화는 말로 풀어 쓰고 보도한 매체를 밝힙니다.",
    },
    {
      q: "무료로 쓸 수 있나요?",
      a: "네. 무료 요금제로 오늘 확인된 변화와 매체를 보고, 2곳을 따라가며 하루 5건까지 알림과 7일 기록을 받을 수 있습니다. Pro는 월 6.99달러, 연 62.99달러, 평생 149.99달러이고 카드 없이 7일 무료 체험이 됩니다. 30일 동안만 Pro를 쓰는 여행 패스는 5.99달러이며 자동 갱신되지 않습니다.",
    },
    {
      q: "얼마나 자주 갱신되나요?",
      a: "뉴스 RSS와 텔레그램은 10분마다, GDELT는 15분마다 읽습니다. 기사와 나라별 순위는 15분마다 다시 계산하고, 매체 세 곳이 보도하는 즉시 알림을 보냅니다.",
    },
  ],
};

function faqPage(faq: Faq, lang: AppLang) {
  return {
    "@type": "FAQPage",
    "@id": `${SITE}/#faq-${lang}`,
    inLanguage: htmlLangOf(lang),
    mainEntity: faq.map(({ q, a }) => ({
      "@type": "Question",
      name: q,
      acceptedAnswer: { "@type": "Answer", text: a },
    })),
  };
}

/** 모든 페이지 공통: 조직 + 사이트 */
export function siteGraph() {
  return { "@context": "https://schema.org", "@graph": [organization, website] };
}

/**
 * 첫 화면: 조직 + 사이트 + 앱 소개(요금제) + 그 언어의 자주 묻는 질문(있으면).
 * withFaq 는 같은 질문·답이 화면 글로도 보이는 곳(봇 HTML)에서만 켠다.
 */
export function homeGraph(lang: AppLang = "en", withFaq = true) {
  const faq = withFaq ? FAQ[lang] : undefined;
  return {
    "@context": "https://schema.org",
    "@graph": [organization, website, webApplication, ...(faq ? [faqPage(faq, lang)] : [])],
  };
}

/** 앱 소개(요금제)만. 사람이 여는 첫 화면은 루트 layout 이 조직·사이트를 이미 내므로 이것만 더한다 */
export function appGraph() {
  return { "@context": "https://schema.org", "@graph": [webApplication] };
}

/** <script type="application/ld+json"> 안에 넣을 문자열. </script> 로 끊기지 않게 < 를 바꾼다 */
export function ldJson(data: unknown): string {
  return JSON.stringify(data).replace(/</g, "\\u003c");
}

/** 미래 시각(일부 매체가 시간대를 틀리게 줌)은 지금으로 자른다. 구조화 데이터의 날짜가 미래면 구글이 오류로 본다 */
export function clampToNow(iso: string | null | undefined, now: Date = new Date()): string | undefined {
  if (!iso) return undefined;
  const t = new Date(iso).getTime();
  if (Number.isNaN(t)) return undefined;
  return new Date(Math.min(t, now.getTime())).toISOString();
}
