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
  desc: "전 세계 전쟁·분쟁 소식을 지구본과 매일 브리프로 봅니다. 독립 매체 세 곳이 확인한 변화만 출처와 함께 보여 줍니다.",
  ogTitle: "실시간 전쟁 지도 · 분쟁 뉴스 트래커 | WeWantPeace",
  ogDesc: "전 세계 전쟁·분쟁 소식을 지구본과 매일 브리프로 봅니다. 독립 매체 세 곳이 확인한 변화만 출처와 함께 보여 줍니다.",
  h1: "실시간 전쟁 지도 · 분쟁 뉴스 트래커",
  body: `<p>독립 매체들이 확인한 분쟁·안보 변화를 장소별로 봅니다.</p>
<ul>
<li>지구본: 장소별로 확인된 변화와 그 소식을 보도한 매체</li>
<li>매일 브리프: 오늘 확인된 소식을 보도한 독립 매체 수 순서로</li>
<li>알림: 팔로우한 곳의 소식을 매체 세 곳이 확인하면 푸시 알림. 확인 전 빠른 알림은 선택</li>
<li>주간 브리프 메일: 계정 없이 구독</li>
<li>계산법: 확인·순위 기준과 모든 정정 기록</li>
</ul>`,
  nav: `<a href="${SITE}/brief">주간 브리프</a> <a href="${SITE}/upgrade">요금제</a> <a href="${SITE}/api-docs">API</a> <a href="${SITE}/terms">이용약관</a> <a href="${SITE}/privacy">개인정보처리방침</a>`,
};

const META_EN = {
  lang: "en",
  title: "Live War Map &amp; Conflict Tracker | WeWantPeace",
  desc: "Track wars and conflicts worldwide. A globe and a daily brief show only changes that 3 independent outlets confirm, each with its sources.",
  ogTitle: "Live War Map &amp; Conflict Tracker | WeWantPeace",
  ogDesc: "Track wars and conflicts worldwide. A globe and a daily brief show only changes that 3 independent outlets confirm, each with its sources.",
  h1: "Live War Map &amp; Conflict Tracker",
  body: `<p>See which conflict and security changes independent outlets have confirmed, and where.</p>
<ul>
<li>Globe: confirmed changes by place, with the outlets that reported each one</li>
<li>Daily brief: today's confirmed stories, ranked by how many independent outlets report them</li>
<li>Alerts: push alerts for the places you follow, sent once 3 outlets agree. Fast alerts before that are optional</li>
<li>Weekly brief by email, no account needed</li>
<li>Method: how stories are checked and ranked, with every correction on record</li>
</ul>`,
  nav: `<a href="${SITE}/brief">Weekly brief</a> <a href="${SITE}/upgrade">Plans</a> <a href="${SITE}/api-docs">API</a> <a href="${SITE}/terms">Terms</a> <a href="${SITE}/privacy">Privacy</a>`,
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
