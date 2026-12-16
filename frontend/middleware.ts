import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

/**
 * 검색 봇 UA 감지 → 깔끔한 HTML 직접 반환 (root `/` 전용).
 *
 * Next.js SSR은 <head> 안에 <script> 태그를 <title>/<meta> 앞에 삽입하기 때문에
 * NAVER 등 일부 크롤러가 <title>/<meta description>/OG 태그를 파싱하지 못함.
 * 봇에게는 script 없는 깨끗한 HTML을 직접 반환하여 메타태그를 확실히 전달.
 *
 * NAVER/Daum 봇 → 한국어, 그 외 봇 → 영어.
 * 일반 유저: 온보딩 미완료 시 /onboarding으로 rewrite.
 */

const KOREAN_BOT_RE = /Yeti|NaverBot|Daumoa/i;

// 은퇴한 옛 화면 주소 → 캐빈 창 (첫 화면 전환 스위치가 켜졌을 때만). 다른 PR 들이 맨 위 import 줄을 고치고 있어 겹치지 않게 여기 둔다
import { retiredTarget } from "./lib/v2-retired";

const GLOBAL_BOT_RE =
  /Googlebot|bingbot|Slurp|DuckDuckBot|Baiduspider|Twitterbot|facebookexternalhit|kakaotalk-scrap|line-poker|Discordbot|Applebot|PetalBot|Bytespider|ChatGPT-User|OAI-SearchBot|PerplexityBot|CopilotBot/i;

const SITE = "https://www.wewantpeace.live";

const META_KO = {
  lang: "ko",
  title: "실시간 전쟁 지도 · 분쟁 뉴스 트래커 | WeWantPeace",
  desc: "오늘 세계에서 달라진 일과 그 일을 보도한 곳. 서로 다른 매체 세 곳이 보도하면 확인됨으로 표시합니다.",
  ogTitle: "실시간 전쟁 지도 · 분쟁 뉴스 트래커 | WeWantPeace",
  ogDesc: "오늘 세계에서 달라진 일과 그 일을 보도한 곳. 서로 다른 매체 세 곳이 보도하면 확인됨으로 표시합니다.",
  h1: "실시간 전쟁 지도 · 분쟁 뉴스 트래커",
  body: `<p>오늘 세계에서 달라진 일과 그 일을 보도한 곳을 보여 줍니다.</p>
<ul>
<li>확인 기준: 서로 다른 매체 세 곳이 같은 일을 보도하면 확인됨으로 표시합니다. 여러 매체가 받아 쓴 통신사 기사는 한 곳으로 셉니다.</li>
<li>출처: 기사마다 보도한 매체와 보도 시각, 원문 링크를 적습니다.</li>
<li>보는 방법: 지구본, 상황판, 신문 세 가지 화면</li>
<li>나라별 순위: 최근 7일 동안 확인된 보도 수 기준, 15분마다 갱신</li>
<li>알림: 내가 고른 곳에서 확인된 변화가 생기면 푸시 알림</li>
<li>수집: 뉴스 RSS와 텔레그램 10분마다, GDELT 15분마다, ReliefWeb, USGS</li>
</ul>`,
  nav: `<a href="${SITE}/home">오늘 달라진 일</a> <a href="${SITE}/tension">나라별 순위</a> <a href="${SITE}/feed">신문 보기</a> <a href="${SITE}/map">지구본</a>`,
};

const META_EN = {
  lang: "en",
  title: "Live War Map &amp; Conflict Tracker | WeWantPeace",
  desc: "What changed in the world today, and who reported it. A change is marked verified when three independent outlets report it.",
  ogTitle: "Live War Map &amp; Conflict Tracker | WeWantPeace",
  ogDesc: "What changed in the world today, and who reported it. A change is marked verified when three independent outlets report it.",
  h1: "Live War Map &amp; Conflict Tracker",
  body: `<p>What changed in the world today, and who reported it.</p>
<ul>
<li>Verification: a change is marked verified when three independent outlets report the same event. Wire copy repeated by several outlets counts once.</li>
<li>Sources: every story lists the outlets that reported it, with report times and links to the original articles.</li>
<li>Views: a globe, a board and a newspaper page</li>
<li>Country ranking: by verified reporting over the last 7 days, updated every 15 minutes</li>
<li>Alerts: push notifications for verified changes in the places you follow</li>
<li>Collection: news RSS feeds and Telegram every 10 minutes, GDELT every 15 minutes, ReliefWeb, USGS</li>
</ul>`,
  nav: `<a href="${SITE}/home">Today's changes</a> <a href="${SITE}/tension">Country ranking</a> <a href="${SITE}/feed">Newspaper</a> <a href="${SITE}/map">Globe</a>`,
};

function botHtml(m: typeof META_KO) {
  return `<!DOCTYPE html>
<html lang="${m.lang}">
<head>
<meta charset="utf-8">
<title>${m.title}</title>
<meta name="description" content="${m.desc}">
<meta name="robots" content="index, follow">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="canonical" href="${SITE}">
<link rel="alternate" hreflang="ko" href="${SITE}">
<link rel="alternate" hreflang="en" href="${SITE}">
<link rel="alternate" hreflang="x-default" href="${SITE}">
<meta property="og:type" content="website">
<meta property="og:title" content="${m.ogTitle}">
<meta property="og:description" content="${m.ogDesc}">
<meta property="og:image" content="${SITE}/og-image.png?v=6">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="${SITE}">
<meta property="og:site_name" content="WeWantPeace">
<meta property="og:locale" content="${m.lang === "ko" ? "ko_KR" : "en_US"}">
<meta property="og:locale:alternate" content="${m.lang === "ko" ? "en_US" : "ko_KR"}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${m.ogTitle}">
<meta name="twitter:description" content="${m.ogDesc}">
<meta name="twitter:image" content="${SITE}/og-image.png?v=6">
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
  // 첫 화면 전환 뒤: 은퇴한 옛 화면 주소는 캐빈의 해당 창으로 (지시문 5-3, lib/v2-retired.ts).
  // 되돌릴 수 있게 임시 이동(307). 몇 주 안정되면 영구 이동(308)으로 바꾼다.
  const moved = retiredTarget(request.nextUrl.pathname);
  if (moved) return NextResponse.redirect(new URL(moved, request.url), 307);
  // 아래 봇 HTML·온보딩 처리는 첫 페이지 전용
  if (request.nextUrl.pathname !== "/") return;

  const ua = request.headers.get("user-agent") || "";

  if (KOREAN_BOT_RE.test(ua)) {
    return new NextResponse(botHtml(META_KO), {
      status: 200,
      headers: {
        "Content-Type": "text/html; charset=utf-8",
        "Cache-Control": "public, max-age=3600, s-maxage=86400",
      },
    });
  }

  if (GLOBAL_BOT_RE.test(ua)) {
    return new NextResponse(botHtml(META_EN), {
      status: 200,
      headers: {
        "Content-Type": "text/html; charset=utf-8",
        "Cache-Control": "public, max-age=3600, s-maxage=86400",
      },
    });
  }

  if (request.cookies.get("onboarding_done")) return;
  return NextResponse.rewrite(new URL("/onboarding", request.url));
}

export const config = {
  // www 이동 검사 때문에 모든 페이지에 걸되, 빌드 정적 파일은 제외
  matcher: ["/((?!_next/static|_next/image).*)"],
};
