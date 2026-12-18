import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";
import { UI_LANGS, htmlLangOf, isRtl, matchLang, type AppLang } from "./lib/languages";
import { HOME_META_EXTRA, OG_LOCALE, homeUrl, type HomeMeta } from "./lib/seo/home-meta";
import { V2_HOME } from "./lib/v2-home";
import { FAQ, homeGraph, ldJson } from "./lib/seo/jsonld";
import { botLiveSection, type LiveCopy } from "./lib/seo/bot-live";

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
 *
 * 2026-12-17 검색 노출 점검으로 더한 것:
 * - 아이콘 줄(<link rel="icon">): 없어서 구글 검색 결과에 옛 눈 아이콘이 남아 있었다 (구글은 첫 화면 HTML 의 아이콘 줄을 읽는다).
 * - 구조화 데이터(조직·로고·앱 소개·요금제·자주 묻는 질문): 봇 HTML 에는 하나도 없었다.
 * - 지금 보도 중인 변화와 나라 페이지 링크(lib/seo/bot-live.ts): 예전엔 약관·요금제 링크뿐이라 나라·이슈 페이지로 가는 길이 사이트맵뿐이었다.
 *   AI 검색 봇(ChatGPT·Claude·Perplexity)은 스크립트를 실행하지 않으므로 이 HTML 이 그들이 보는 첫 화면 전부다.
 * - 봇 목록에 AI 검색·답변 봇, 서치 콘솔 URL 검사 도구, 링크 미리보기 봇을 더했다.
 */

const KOREAN_BOT_RE = /Yeti|NaverBot|Daumoa/i;

// 은퇴한 옛 화면 주소 → 캐빈 창 (첫 화면 전환 스위치가 켜졌을 때만). 다른 PR 들이 맨 위 import 줄을 고치고 있어 겹치지 않게 여기 둔다
import { retiredTarget } from "./lib/v2-retired";

// ^Google$: 사용자 에이전트가 딱 "Google" 인 구글 검사기(OAuth 로그인 화면 브랜딩 검사, Play 웹사이트 확인 등).
// 12/17 Railway 로그: 이 검사기가 캐빈 화면을 30초 넘게 불러오다(실시간 연결·텍스처·소리) "홈페이지 응답 없음"으로 떨어뜨렸다.
// Googlebot 과 같은 봇 HTML(앱 설명·/privacy 링크)을 준다.
const GLOBAL_BOT_RE =
  /^Google$|Googlebot|Google-InspectionTool|GoogleOther|Google Favicon|bingbot|BingPreview|Slurp|DuckDuckBot|DuckAssistBot|YandexBot|Baiduspider|SeznamBot|Twitterbot|facebookexternalhit|meta-externalagent|kakaotalk-scrap|line-poker|Discordbot|Slackbot|TelegramBot|WhatsApp|LinkedInBot|Pinterestbot|redditbot|Applebot|PetalBot|Bytespider|Amazonbot|ChatGPT-User|OAI-SearchBot|GPTBot|PerplexityBot|Perplexity-User|Claude-SearchBot|Claude-User|ClaudeBot|MistralAI-User|YouBot|CopilotBot|cohere-ai/i;

const SITE = "https://www.wewantpeace.live";

// 한국어 제목에 한글 이름 "위원트피스"를 넣는다: 네이버에서 "위원트피스"로 찾으면 우리 사이트가 안 나왔다 (12/17 확인)
// 한국어 제목·h1 은 12/18 신혁님이 고른 대표 문구, 설명은 그 부제. 영어 제목(META_EN)은 검색어 그대로 둔다:
// 서치 콘솔 3개월 클릭 743번이 거의 영어 검색어(war map live, global conflict tracker)에서 왔고,
// 한국에서 온 클릭은 28번, 그것도 영어 검색어라 한국어 키워드형 제목이 지키는 유입이 없다 (12/18 확인).
const META_KO = {
  lang: "ko",
  title: "평화를 바라는 사람을 위한 세계 분쟁 브리핑 | 위원트피스 WeWantPeace",
  desc: "전쟁 소식을 하루 다섯 가지 이내로 추립니다. 매체 세 곳이 확인한 것만 싣고, 다 읽으면 오늘 것은 끝입니다. 실시간 전쟁 지도와 나라별 순위도 있습니다.",
  ogTitle: "평화를 바라는 사람을 위한 세계 분쟁 브리핑 | 위원트피스 WeWantPeace",
  ogDesc: "전쟁 소식을 하루 다섯 가지 이내로 추립니다. 매체 세 곳이 확인한 것만 싣고, 다 읽으면 오늘 것은 끝입니다. 실시간 전쟁 지도와 나라별 순위도 있습니다.",
  h1: "평화를 바라는 사람을 위한 세계 분쟁 브리핑",
  body: `<p>전쟁 소식을 하루 다섯 가지 이내로 추립니다. 매체 세 곳이 확인한 것만 싣고, 다 읽으면 오늘 것은 끝입니다.</p>
<ul>
<li>확인 기준: 서로 다른 매체 세 곳이 같은 일을 보도하면 확인됨으로 표시합니다. 여러 매체가 받아 쓴 통신사 기사는 한 곳으로 셉니다.</li>
<li>출처: 소식마다 보도한 매체와 보도 시각, 원문 링크를 적습니다.</li>
<li>보는 방법: 지구본, 게시판, 신문 세 가지 화면</li>
<li>나라별 순위: 최근 7일 동안 확인된 보도 수 기준, 15분마다 갱신</li>
<li>알림: 팔로우한 곳에 확인된 변화가 생기면 푸시 알림</li>
<li>수집: 뉴스 RSS와 텔레그램 10분마다, GDELT 15분마다, ReliefWeb, USGS</li>
</ul>`,
  nav: `<a href="${SITE}/brief">주간 브리핑</a> <a href="${SITE}/upgrade">요금제</a> <a href="${SITE}/business">팀용 요금제</a> <a href="${SITE}/api-docs">API</a> <a href="${SITE}/terms">이용약관</a> <a href="${SITE}/privacy">개인정보 처리방침</a>`,
};

// app/layout.tsx 의 HOME_TITLE·HOME_DESC 와 같은 문장 (서치 콘솔 유입 검색어 war map live, global conflict tracker 기준, 12/17)
const META_EN = {
  lang: "en",
  title: "Live War Map &amp; Global Conflict Tracker | WeWantPeace",
  desc: "A world conflict briefing for people who want peace. Live war map with up to five changes a day, each confirmed by three separate outlets.",
  ogTitle: "Live War Map &amp; Global Conflict Tracker | WeWantPeace",
  ogDesc: "A world conflict briefing for people who want peace. Live war map with up to five changes a day, each confirmed by three separate outlets.",
  h1: "Live War Map &amp; Global Conflict Tracker",
  body: `<p>A world conflict briefing for people who want peace. Up to five changes a day from the world's wars, each confirmed by three separate outlets. Read them and you're done for the day.</p>
<ul>
<li>Verification: a change is marked verified when three independent outlets report the same event. Wire copy repeated by several outlets counts once.</li>
<li>Sources: every story lists the outlets that reported it, with report times and links to the original articles.</li>
<li>Views: a globe, a board and a newspaper page</li>
<li>Country ranking: by verified reporting over the last 7 days, updated every 15 minutes</li>
<li>Alerts: push notifications for verified changes in the places you follow</li>
<li>Collection: news RSS feeds and Telegram every 10 minutes, GDELT every 15 minutes, ReliefWeb, USGS</li>
</ul>`,
  nav: `<a href="${SITE}/brief">Weekly brief</a> <a href="${SITE}/upgrade">Plans</a> <a href="${SITE}/business">For teams</a> <a href="${SITE}/api-docs">API</a> <a href="${SITE}/terms">Terms</a> <a href="${SITE}/privacy">Privacy</a>`,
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
function botHtml(m: HomeMeta, canonical: string, live = "") {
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
<meta property="og:image" content="${SITE}/og-image.png?v=6">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="${canonical}">
<meta property="og:site_name" content="WeWantPeace">
<meta property="og:locale" content="${ogLocale}">
${ogAlternates}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${m.ogTitle}">
<meta name="twitter:description" content="${m.ogDesc}">
<meta name="twitter:image" content="${SITE}/og-image.png?v=6">
<meta property="og:image:alt" content="WeWantPeace">
<meta name="google-site-verification" content="LJQ8sx_1VitFQTLo9e3oNys3rRVZdpIWAHuSYZtzrOo">
<meta name="naver-site-verification" content="ce8b1e250ea44cedcdd2e4383a4d35d1f9252031">
${ICON_LINKS}
<script type="application/ld+json">${ldJson(homeGraph(m.lang))}</script>
</head>
<body>
<header><a href="${SITE}"><img src="${SITE}/logo-mark.png" alt="WeWantPeace" width="48" height="48"></a></header>
<main>
<h1>${m.h1}</h1>
${m.body}
${live}
${faqHtml(m.lang)}
</main>
<nav>${m.nav}</nav>
</body>
</html>`;
}

/**
 * 아이콘 줄: app/layout.tsx 의 사용자 HTML 과 같은 파일. 구글은 첫 화면 HTML 의 rel="icon" 으로 검색 결과 아이콘을 고른다.
 * favicon* 은 ?v=6 그대로, apple-touch-icon 은 앱 아이콘 교체 PR(?v=7)과 맞춘다 (주소 뒤 ?v 는 캐시용이라 파일은 같다).
 */
const ICON_LINKS = [
  `<link rel="icon" href="${SITE}/favicon.ico?v=6" sizes="48x48">`,
  `<link rel="icon" href="${SITE}/favicon-32x32.png?v=6" type="image/png" sizes="32x32">`,
  `<link rel="icon" href="${SITE}/favicon-16x16.png?v=6" type="image/png" sizes="16x16">`,
  `<link rel="apple-touch-icon" href="${SITE}/apple-touch-icon.png?v=7" sizes="180x180">`,
  `<link rel="manifest" href="${SITE}/manifest.json">`,
].join("\n");

const esc = (t: string) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

/** 자주 묻는 질문을 화면 글로 (구조화 데이터 FAQPage 와 같은 문장). 영어·한국어만 있다 */
function faqHtml(lang: AppLang): string {
  const faq = FAQ[lang];
  if (!faq) return "";
  const h = lang === "ko" ? "자주 묻는 질문" : "Questions";
  return `<section>\n<h2>${h}</h2>\n${faq.map(({ q, a }) => `<h3>${esc(q)}</h3>\n<p>${esc(a)}</p>`).join("\n")}\n</section>`;
}

async function botResponse(lang: AppLang, canonical: string) {
  // 지금 보도 중인 변화·나라 링크. 서버가 느리거나 실패하면 빈 문자열(예전 봇 HTML 그대로), 최대 2초
  const live = await botLiveSection(lang, LIVE_COPY[lang]);
  return new NextResponse(botHtml(BOT_META[lang], canonical, live), {
    status: 200,
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      // 목록이 바뀌므로 하루씩 두지 않는다
      "Cache-Control": "public, max-age=600, s-maxage=600",
    },
  });
}

/** 봇 HTML "지금 보도 중" 칸의 말 (10개 언어). 기사 제목은 서버가 주는 영어(한국어 화면은 한국어 제목) */
const LIVE_COPY: Record<AppLang, LiveCopy> = {
  en: { latest: "Latest reported changes", places: "Places in the news", outlets: (n) => `${n} independent outlets`, verified: "verified" },
  ko: { latest: "최근 보도된 변화", places: "보도가 많은 곳", outlets: (n) => `독립 매체 ${n}곳`, verified: "확인됨" },
  zh: { latest: "最新报道的变化", places: "新闻中的地点", outlets: (n) => `${n} 家独立媒体`, verified: "已确认" },
  es: { latest: "Cambios informados recientemente", places: "Lugares en las noticias", outlets: (n) => `${n} medios independientes`, verified: "verificado" },
  ar: { latest: "أحدث التغييرات المُبلَّغ عنها", places: "أماكن في الأخبار", outlets: (n) => `${n} وسائل إعلام مستقلة`, verified: "مؤكد" },
  pt: { latest: "Mudanças relatadas recentemente", places: "Lugares no noticiário", outlets: (n) => `${n} veículos independentes`, verified: "verificado" },
  fr: { latest: "Derniers changements signalés", places: "Lieux dans l'actualité", outlets: (n) => `${n} médias indépendants`, verified: "vérifié" },
  ja: { latest: "最近報じられた変化", places: "ニュースに出ている場所", outlets: (n) => `独立した媒体 ${n} 社`, verified: "確認済み" },
  ru: { latest: "Последние сообщения об изменениях", places: "Места в новостях", outlets: (n) => `независимых источников: ${n}`, verified: "подтверждено" },
  id: { latest: "Perubahan yang baru dilaporkan", places: "Tempat dalam berita", outlets: (n) => `${n} media independen`, verified: "terverifikasi" },
};

const APEX_HOST = "wewantpeace.live";

export async function middleware(request: NextRequest) {
  // www 없는 주소는 www 로 영구 이동 — 같은 페이지가 두 주소로 열리면 서치 콘솔이 중복 페이지로 잡고,
  // 2026-11-04 에는 구글이 www 없는 주소에서 404 를 받았다 (URL 검사 결과).
  const host = (request.headers.get("x-forwarded-host") || request.headers.get("host") || "")
    .split(",")[0].trim().split(":")[0].toLowerCase();
  if (host === APEX_HOST) {
    const { pathname, search } = request.nextUrl;
    return NextResponse.redirect(`${SITE}${pathname}${search}`, 301);
  }
  // 첫 화면 전환 뒤: 은퇴한 옛 화면 주소는 캐빈의 해당 창으로 (지시문 5-3, lib/v2-retired.ts).
  // 2026-12-17: 영구 이동(308)으로. 임시 이동(307)이면 구글이 옛 주소(/map 등, 지난 3개월 클릭 128회)를 색인에 계속 두고
  // 그 주소가 받던 평가를 첫 화면으로 넘기지 않는다. 대신 브라우저가 1시간만 기억하게 해서(Cache-Control) 되돌려도 금방 풀린다.
  const moved = retiredTarget(request.nextUrl.pathname);
  if (moved) {
    const res = NextResponse.redirect(new URL(moved, request.url), 308);
    res.headers.set("Cache-Control", "public, max-age=3600");
    return res;
  }
  // 아래 봇 HTML·온보딩 처리는 첫 페이지 전용
  if (request.nextUrl.pathname !== "/") return;

  const ua = request.headers.get("user-agent") || "";
  const isKoreanBot = KOREAN_BOT_RE.test(ua);

  if (isKoreanBot || GLOBAL_BOT_RE.test(ua)) {
    // ?lang=xx 언어 주소면 그 언어, 아니면 예전처럼 국내 포털 봇은 한국어·그 밖은 영어
    const urlLang = matchLang(request.nextUrl.searchParams.get("lang"));
    const lang: AppLang = urlLang ?? (isKoreanBot ? "ko" : "en");
    return await botResponse(lang, urlLang ? homeUrl(urlLang) : SITE);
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
