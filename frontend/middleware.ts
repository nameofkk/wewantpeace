import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";
import { UI_LANGS, htmlLangOf, isRtl, matchLang, type AppLang } from "./lib/languages";
import { HOME_META_EXTRA, OG_LOCALE, homeUrl, type HomeMeta } from "./lib/seo/home-meta";
import { V2_HOME } from "./lib/v2-home";

/**
 * 검색 봇 UA 감지 → 깔끔한 HTML 직접 반환 (root `/` 전용).
 *
 * Next.js SSR은 <head> 안에 <script> 태그를 <title>/<meta> 앞에 삽입하기 때문에
 * NAVER 등 일부 크롤러가 <title>/<meta description>/OG 태그를 파싱하지 못함.
 * 봇에게는 script 없는 깨끗한 HTML을 직접 반환하여 메타태그를 확실히 전달.
 *
 * 언어: 주소에 ?lang=xx(10개 언어)가 있으면 그 언어. 없으면 NAVER/Daum 봇 → 한국어, 그 외 봇 → 영어.
 * 언어별 주소(영어 /, 나머지 /?lang=xx)를 hreflang 으로 서로 알린다 (구글 권고: 언어마다 다른 주소).
 * 사람은 주소를 옮기지 않는다. 화면이 lib/languages.ts 규칙(직접 고른 언어 > ?lang= > 기기 언어 > 영어)으로 언어를 정한다.
 * 일반 유저: 온보딩 미완료 시 /onboarding으로 rewrite.
 */

const KOREAN_BOT_RE = /Yeti|NaverBot|Daumoa/i;

const GLOBAL_BOT_RE =
  /Googlebot|bingbot|Slurp|DuckDuckBot|Baiduspider|Twitterbot|facebookexternalhit|kakaotalk-scrap|line-poker|Discordbot|Applebot|PetalBot|Bytespider|ChatGPT-User|OAI-SearchBot|PerplexityBot|CopilotBot/i;

const SITE = "https://www.wewantpeace.live";

const META_KO = {
  lang: "ko",
  title: "실시간 전쟁 지도 · 분쟁 뉴스 트래커 | WeWantPeace",
  desc: "전쟁·분쟁이 내 삶에 미치는 영향을 실시간 추적. 나라별 긴장도 순위, AI 분석, 분쟁 지도",
  ogTitle: "실시간 전쟁 지도 · 분쟁 뉴스 트래커 | WeWantPeace",
  ogDesc: "전쟁·분쟁이 내 삶에 미치는 영향을 실시간 추적. 나라별 긴장도 순위, AI 분석, 분쟁 지도",
  h1: "실시간 전쟁 지도 · 분쟁 뉴스 트래커",
  body: `<p>전 세계 전쟁·분쟁이 내 삶에 미치는 영향을 실시간으로 추적하세요.</p>
<ul>
<li>긴장도 순위: 나라별 긴장도 순위, 15분마다 갱신</li>
<li>리스크 레이더: 군사·에너지·무역·식량·금융 5축 위험 평가</li>
<li>시장 스냅샷: 원유·금·가스 가격 및 환율과 분쟁 연계 분석</li>
<li>글로벌 분쟁 지도: 히트맵 + 실시간 마커</li>
<li>관심 국가 알림: 팔로우한 나라의 새 소식을 푸시 알림으로</li>
</ul>`,
  nav: `<a href="${SITE}/home">대시보드</a> <a href="${SITE}/tension">긴장도 순위</a> <a href="${SITE}/feed">분쟁 피드</a> <a href="${SITE}/map">글로벌 지도</a>`,
};

const META_EN = {
  lang: "en",
  title: "Live War Map &amp; Conflict Tracker | WeWantPeace",
  desc: "Track wars &amp; conflicts worldwide in real time. Live map, country tension ranking, AI analysis &amp; alerts",
  ogTitle: "Live War Map &amp; Conflict Tracker | WeWantPeace",
  ogDesc: "Track wars &amp; conflicts worldwide in real time. Live map, country tension ranking, AI analysis &amp; alerts",
  h1: "Live War Map &amp; Conflict Tracker",
  body: `<p>Track how war and conflict impact your daily life in real time.</p>
<ul>
<li>Tension ranking: countries ranked by tension, updated every 15 minutes</li>
<li>Risk Radar: Military, Energy, Trade, Food, Finance - 5-axis risk assessment</li>
<li>Market Snapshot: Oil, gold, gas prices and exchange rates linked to conflicts</li>
<li>Global Conflict Map: Heatmap + real-time markers</li>
<li>Alerts: push notifications for the countries you follow</li>
</ul>`,
  nav: `<a href="${SITE}/home">Dashboard</a> <a href="${SITE}/tension">Tension Ranking</a> <a href="${SITE}/feed">Conflict Feed</a> <a href="${SITE}/map">Global Map</a>`,
};

const BOT_META: Record<AppLang, HomeMeta> = {
  en: META_EN as HomeMeta,
  ko: META_KO as HomeMeta,
  ...HOME_META_EXTRA,
};

const HREFLANG_LINKS = [
  ...UI_LANGS.map((l) => `<link rel="alternate" hreflang="${htmlLangOf(l)}" href="${homeUrl(l)}">`),
  `<link rel="alternate" hreflang="x-default" href="${SITE}">`,
].join("\n");

/** canonical: ?lang=xx 로 들어온 언어 주소면 그 주소, 아니면 대표 주소(/) */
function botHtml(m: HomeMeta, canonical: string) {
  const ogLocale = OG_LOCALE[m.lang];
  const ogAlternates = UI_LANGS.filter((l) => l !== m.lang)
    .map((l) => `<meta property="og:locale:alternate" content="${OG_LOCALE[l]}">`)
    .join("\n");
  return `<!DOCTYPE html>
<html lang="${htmlLangOf(m.lang)}"${isRtl(m.lang) ? ' dir="rtl"' : ""}>
<head>
<meta charset="utf-8">
<title>${m.title}</title>
<meta name="description" content="${m.desc}">
<meta name="robots" content="index, follow">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="canonical" href="${canonical}">
${HREFLANG_LINKS}
<meta property="og:type" content="website">
<meta property="og:title" content="${m.ogTitle}">
<meta property="og:description" content="${m.ogDesc}">
<meta property="og:image" content="${SITE}/og-image.png?v=5">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="${canonical}">
<meta property="og:site_name" content="WeWantPeace">
<meta property="og:locale" content="${ogLocale}">
${ogAlternates}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${m.ogTitle}">
<meta name="twitter:description" content="${m.ogDesc}">
<meta name="twitter:image" content="${SITE}/og-image.png?v=5">
<meta name="google-site-verification" content="LJQ8sx_1VitFQTLo9e3oNys3rRVZdpIWAHuSYZtzrOo">
<meta name="naver-site-verification" content="ce8b1e250ea44cedcdd2e4383a4d35d1f9252031">
</head>
<body>
<h1>${m.h1}</h1>
${m.body}
<nav>${m.nav}</nav>
</body>
</html>`;
}

function botResponse(lang: AppLang, canonical: string) {
  return new NextResponse(botHtml(BOT_META[lang], canonical), {
    status: 200,
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "public, max-age=3600, s-maxage=86400",
    },
  });
}

const APEX_HOST = "wewantpeace.live";

export function middleware(request: NextRequest) {
  // www 없는 주소는 www 로 영구 이동 — 같은 페이지가 두 주소로 열리면 서치 콘솔이 중복 페이지로 잡고,
  // 2026-11-04 에는 구글이 www 없는 주소에서 404 를 받았다 (URL 검사 결과).
  const host = (request.headers.get("x-forwarded-host") || request.headers.get("host") || "")
    .split(",")[0].trim().split(":")[0].toLowerCase();
  if (host === APEX_HOST) {
    const { pathname, search } = request.nextUrl;
    return NextResponse.redirect(`${SITE}${pathname}${search}`, 301);
  }
  // 아래 봇 HTML·온보딩 처리는 첫 페이지 전용
  if (request.nextUrl.pathname !== "/") return;

  const ua = request.headers.get("user-agent") || "";
  const isKoreanBot = KOREAN_BOT_RE.test(ua);

  if (isKoreanBot || GLOBAL_BOT_RE.test(ua)) {
    // ?lang=xx 언어 주소면 그 언어, 아니면 예전처럼 국내 포털 봇은 한국어·그 밖은 영어
    const urlLang = matchLang(request.nextUrl.searchParams.get("lang"));
    const lang: AppLang = urlLang ?? (isKoreanBot ? "ko" : "en");
    return botResponse(lang, urlLang ? homeUrl(urlLang) : SITE);
  }

  // 전환 스위치가 켜지면 첫 페이지는 새 화면 (주소는 / 그대로)
  if (V2_HOME) return NextResponse.rewrite(new URL("/v2", request.url));
  if (request.cookies.get("onboarding_done")) return;
  return NextResponse.rewrite(new URL("/onboarding", request.url));
}

export const config = {
  // www 이동 검사 때문에 모든 페이지에 걸되, 빌드 정적 파일은 제외
  matcher: ["/((?!_next/static|_next/image).*)"],
};
