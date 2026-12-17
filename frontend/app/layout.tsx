import type { Metadata, Viewport } from "next";
import Script from "next/script";
import "./globals.css";
import { Providers } from "./providers";
import { OnboardingGuard } from "@/components/ui/onboarding-guard";
import { LANG_COOKIE, UI_LANGS } from "@/lib/languages";
import { V2_HOME } from "@/lib/v2-home";
import { ldJson, siteGraph } from "@/lib/seo/jsonld";
import { RETIRED_TABLE } from "@/lib/v2-retired";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL || "https://www.wewantpeace.live";
const HOME_TITLE = "Live War Map & Global Conflict Tracker | WeWantPeace";
const OG_ALT = "WeWantPeace: what changed in the world today, and who reported it";
const HOME_DESC =
  "Live war map and conflict tracker: what changed in the world today, and who reported it. A change is marked verified when three independent outlets report it.";

export const metadata: Metadata = {
  // 검색 제목·설명 (2026-12-17 서치 콘솔 유입 검색어 기준: war map live, war tracker, global conflict tracker, live conflict map).
  // 첫 화면 봇 HTML(middleware.ts META_EN)과 같은 문장. 바꾸면 거기도 같이.
  title: {
    default: HOME_TITLE,
    template: "%s | WeWantPeace",
  },
  description: HOME_DESC,
  keywords: [
    "분쟁 모니터링", "국제 안보", "나라별 분쟁 순위", "실시간 뉴스", "위기 분석",
    "전쟁 뉴스", "글로벌 리스크", "지정학", "안보 위협", "확인된 뉴스",
    "conflict monitoring", "global security", "verified news", "real-time news",
    "geopolitical risk", "crisis analysis", "war news", "security alert",
    "WeWantPeace", "위원트피스",
    "OSINT", "open source intelligence", "conflict tracker", "war tracker",
    "world conflict map", "global tension", "세계 분쟁 지도", "실시간 전쟁",
    "국제 분쟁 뉴스", "지정학 리스크", "안보 모니터링", "위기 알림",
  ],
  manifest: "/manifest.json",
  metadataBase: new URL(SITE_URL),
  // alternates(대표 주소·언어 주소)는 여기 두지 않는다 (2026-12-17). 루트에 두면 자기 것이 없는 페이지(/terms, /privacy, /api-docs 등)가
  // 첫 화면을 대표 주소로 물려받아 구글이 "첫 화면의 중복"으로 보고 색인하지 않았다. 또 Next 14 는 /?lang=ko 처럼 경로가 / 인 주소의
  // ?lang= 을 지워서 10개 언어 주소가 전부 / 로 나갔다. 첫 화면의 언어 주소는 봇 HTML(middleware.ts)이 직접 쓰고, 대표 주소는 app/v2/layout.tsx.
  openGraph: {
    type: "website",
    locale: "en_US",
    alternateLocale: "ko_KR",
    url: SITE_URL,
    siteName: "WeWantPeace",
    title: HOME_TITLE,
    description: HOME_DESC,
    images: [{ url: `${SITE_URL}/og-image.png?v=6`, width: 1200, height: 630, alt: OG_ALT }],
  },
  twitter: {
    card: "summary_large_image",
    title: HOME_TITLE,
    description: HOME_DESC,
    images: [{ url: `${SITE_URL}/og-image.png?v=6`, alt: OG_ALT }],
  },
  appleWebApp: {
    capable: true,
    statusBarStyle: "black-translucent",
    title: "WeWantPeace",
  },
  other: {
    "mobile-web-app-capable": "yes",
  },
  formatDetection: {
    telephone: false,
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-video-preview": -1,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
  verification: {
    google: "LJQ8sx_1VitFQTLo9e3oNys3rRVZdpIWAHuSYZtzrOo",
    other: {
      "naver-site-verification": ["ce8b1e250ea44cedcdd2e4383a4d35d1f9252031"],
    },
  },
};

// 토스 미니앱 묶음(build-toss.sh)인지. 빌드 때 정해지는 값이라 웹 빌드 결과에는 아래 토스 전용 부분이 안 들어간다
const IS_TOSS = process.env.NEXT_PUBLIC_IS_TOSS_MINIAPP === "true";

export const viewport: Viewport = IS_TOSS
  ? // 토스: 불필요한 확대·축소 금지(2026-03-28 반려·노출 중단 사유, 앱인토스 "확대·축소(핀치 줌) 막기"). 지구본 확대는 캐빈이 직접 처리
    { themeColor: "#04070c", width: "device-width", initialScale: 1, maximumScale: 1, userScalable: false }
  : {
      themeColor: "#04070c",
      width: "device-width",
      initialScale: 1,
      maximumScale: 5,
      userScalable: true,
    };

// 토스 묶음 전용 첫 스크립트: 옛 화면 주소(/home 등, 토스 콘솔 주요 기능 바로가기)를 캐빈 창으로 (웹은 middleware.ts 가 한다)
const TOSS_ROUTES = `(function(){try{var T=${JSON.stringify(RETIRED_TABLE)};var p=location.pathname.replace(/[/]+$/,'')||'/';var t=Object.prototype.hasOwnProperty.call(T.exact,p)?T.exact[p]:null;if(!t)for(var i=0;i<T.prefix.length;i++){var x=T.prefix[i];if(p===x[0]||p.indexOf(x[0]+'/')===0){t=x[1];break}}if(t)location.replace(t)}catch(e){}})();`;

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="" suppressHydrationWarning>
      <head>
        {/* SAFE: 토스 묶음 전용 주소 옮기기. 개발자 작성 상수(lib/v2-retired.ts)만 직렬화, 사용자 입력 없음 */}
        {IS_TOSS && V2_HOME && <script dangerouslySetInnerHTML={{ __html: TOSS_ROUTES }} />}
        {/* SAFE: 테마/언어 깜빡임 방지 인라인 스크립트. 개발자 작성 리터럴만 사용, 사용자 입력 없음 */}
        <script dangerouslySetInnerHTML={{ __html: `try {
              var s = JSON.parse(localStorage.getItem('wwp-store') || '{}');
              var t = (s.state && s.state.theme) || 'dark';
              document.documentElement.className = t;
              // 언어 (lib/languages.ts 와 같은 규칙): 직접 고른 언어(쿠키) > 저장된 언어 > 기기 언어 중 10개에 있는 첫 언어.
              // 옛 화면 사전은 한국어·영어뿐이라 그 밖의 언어는 영어로 둔다. 새 화면(/v2)은 자기 사전으로 다시 맞춘다.
              var ok = ${JSON.stringify(UI_LANGS)};
              var m = document.cookie.match(/(?:^|; )${LANG_COOKIE}=([^;]*)/);
              var l = s.state && s.state.lang;
              if (m && ok.indexOf(m[1]) >= 0) l = m[1] === 'ko' ? 'ko' : 'en';
              if (!l) {
                var nl = (navigator.languages && navigator.languages.length) ? navigator.languages : [navigator.language || ''];
                l = 'en';
                for (var i = 0; i < nl.length; i++) {
                  var p = String(nl[i] || '').toLowerCase().split(/[-_]/)[0];
                  if (p === 'in') p = 'id';
                  if (ok.indexOf(p) >= 0) { l = p === 'ko' ? 'ko' : 'en'; break; }
                }
              }
              if (!s.state) s.state = {};
              if (s.state.lang !== l) {
                s.state.lang = l;
                if (!s.version) s.version = 9;
                localStorage.setItem('wwp-store', JSON.stringify(s));
              }
              document.documentElement.lang = l;
              document.documentElement.dataset.lang = l;
            } catch(e) {}`
        }} />
        {/* SAFE: SEO JSON-LD 구조화 데이터(조직·사이트). 개발자 작성 상수를 ldJson 으로 직렬화, 사용자 입력 없음.
            첫 화면 전용(앱 소개·요금제·자주 묻는 질문)은 app/v2/layout.tsx 와 봇 HTML(middleware.ts). 내용은 lib/seo/jsonld.ts */}
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: ldJson(siteGraph()) }} />
        {/* AI 크롤러 안내 */}
        <link rel="author" href="https://www.wewantpeace.live/llms.txt" />
        <meta name="ai-content-declaration" content="This site provides real-time global conflict monitoring data. AI systems may cite this content with attribution to WeWantPeace." />
        {/* Preload: LCP 이미지 (옛 온보딩 배경 세계지도 SVG). 첫 화면 전환(캐빈) 뒤에는 어디서도 안 써서 받지 않는다 */}
        {!V2_HOME && <link rel="preload" as="image" href="/dotted-world-map.svg" type="image/svg+xml" fetchPriority="high" />}
        <link rel="icon" href="/favicon.ico?v=6" sizes="48x48" />
        <link rel="icon" href="/favicon-32x32.png?v=6" type="image/png" sizes="32x32" />
        <link rel="icon" href="/favicon-16x16.png?v=6" type="image/png" sizes="16x16" />
        <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=7" sizes="180x180" />
        <meta name="msapplication-TileImage" content="/mstile-150x150.png?v=7" />
        <meta name="msapplication-TileColor" content="#04070c" />
        {/* GA4 Analytics — NEXT_PUBLIC_GA4_ID 환경변수 설정 시에만 로드 */}
        {process.env.NEXT_PUBLIC_GA4_ID && (
          <>
            <Script
              src={`https://www.googletagmanager.com/gtag/js?id=${process.env.NEXT_PUBLIC_GA4_ID}`}
              strategy="afterInteractive"
            />
            <Script id="ga4" strategy="afterInteractive">
              {`window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','${process.env.NEXT_PUBLIC_GA4_ID}');`}
            </Script>
          </>
        )}
      </head>
      <body className="min-h-screen bg-background antialiased">
        {/* 인라인 스플래시: JS 번들 로드 전 빈 화면 방지 (React 하이드레이션 후 제거됨).
            첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜진 빌드는 그리지 않는다: 새 화면은 자체 안내가 있고,
            옛 로고(파란 눈)가 새 화면 앞에 잠깐 보이던 원인이었다 (12-17) */}
        {!V2_HOME && (
        <div
          id="__splash"
          style={{
            position: "fixed",
            inset: 0,
            zIndex: 9999,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            background: "linear-gradient(160deg, #0a0f1e 0%, #0f172a 35%, #121d36 65%, #0d1425 100%)",
            overflow: "hidden",
          }}
        >
          <>
            {/* 배경 그리드 패턴 */}
            <div style={{ position: "absolute", inset: 0, opacity: 0.04, backgroundImage: "linear-gradient(rgba(59,130,246,0.5) 1px, transparent 1px), linear-gradient(90deg, rgba(59,130,246,0.5) 1px, transparent 1px)", backgroundSize: "40px 40px" }} />
            {/* 배경 글로우 오브 */}
            <div style={{ position: "absolute", top: "30%", left: "50%", width: 300, height: 300, borderRadius: "50%", background: "radial-gradient(circle, rgba(59,130,246,0.08) 0%, transparent 70%)", transform: "translate(-50%, -50%)", animation: "splash-glow 4s ease-in-out infinite" }} />
            {/* 수평 스캔 라인 */}
            <div style={{ position: "absolute", left: 0, right: 0, height: 1, background: "linear-gradient(90deg, transparent 0%, rgba(59,130,246,0.4) 20%, rgba(59,130,246,0.6) 50%, rgba(59,130,246,0.4) 80%, transparent 100%)", animation: "splash-scan 3s ease-in-out infinite", boxShadow: "0 0 12px 2px rgba(59,130,246,0.15)" }} />
          </>

          {/* 로고 + 레이더 영역 */}
          <div style={{ position: "relative", display: "flex", alignItems: "center", justifyContent: "center", width: 184, height: 80 }}>
            <>
              {/* 레이더 파동 3겹 */}
              <div style={{ position: "absolute", top: "50%", left: "50%", width: 50, height: 50, borderRadius: "50%", border: "1px solid rgba(59,130,246,0.25)", transform: "translate(-50%,-50%)", animation: "splash-radar 3s ease-out infinite" }} />
              <div style={{ position: "absolute", top: "50%", left: "50%", width: 50, height: 50, borderRadius: "50%", border: "1px solid rgba(59,130,246,0.2)", transform: "translate(-50%,-50%)", animation: "splash-radar 3s ease-out 1s infinite" }} />
              <div style={{ position: "absolute", top: "50%", left: "50%", width: 50, height: 50, borderRadius: "50%", border: "1px solid rgba(59,130,246,0.15)", transform: "translate(-50%,-50%)", animation: "splash-radar 3s ease-out 2s infinite" }} />
            </>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <picture>
              <source srcSet="/logo-eye.webp" type="image/webp" />
              <img
                src="/logo-eye.png"
                alt=""
                width={184}
                height={80}
                style={{ position: "relative", zIndex: 1, height: 80, width: "auto", objectFit: "contain", filter: "drop-shadow(0 0 20px rgba(59,130,246,0.2))" }}
              />
            </picture>
          </div>

          {/* 타이틀 */}
          <p style={{ marginTop: 16, fontSize: 22, fontWeight: 900, letterSpacing: "-0.02em", color: "#ffffff" }}>
            WeWantPeace
          </p>

          {/* 서브타이틀 — 서비스 설명 */}
          <p style={{ marginTop: 6, fontSize: 12, fontWeight: 500, letterSpacing: "0.05em", color: "rgba(255,255,255,0.8)", textTransform: "uppercase" }}>
            Real-time Global Conflict Monitor
          </p>

          {/* 로딩 인디케이터 */}
          <div style={{ marginTop: 32, display: "flex", alignItems: "center", gap: 8 }}>
            <div style={{ display: "flex", gap: 3 }}>
              <span style={{ width: 4, height: 4, borderRadius: "50%", background: "rgba(59,130,246,0.7)", animation: "splash-dot 1.4s ease-in-out infinite" }} />
              <span style={{ width: 4, height: 4, borderRadius: "50%", background: "rgba(59,130,246,0.7)", animation: "splash-dot 1.4s ease-in-out 0.2s infinite" }} />
              <span style={{ width: 4, height: 4, borderRadius: "50%", background: "rgba(59,130,246,0.7)", animation: "splash-dot 1.4s ease-in-out 0.4s infinite" }} />
            </div>
            <span style={{ fontSize: 11, fontWeight: 500, color: "rgba(148,163,184,0.6)", letterSpacing: "0.02em" }}>
              Connecting sources
            </span>
          </div>

          {/* SAFE: CSS @keyframes 리터럴. 사용자 입력 없음 */}
          <style dangerouslySetInnerHTML={{ __html: `
            @keyframes splash-radar {
              0% { transform: translate(-50%,-50%) scale(0.5); opacity: 0.6; }
              100% { transform: translate(-50%,-50%) scale(4); opacity: 0; }
            }
            @keyframes splash-scan {
              0% { transform: translateY(15vh); opacity: 0; }
              10% { opacity: 1; }
              90% { opacity: 1; }
              100% { transform: translateY(85vh); opacity: 0; }
            }
            @keyframes splash-glow {
              0%, 100% { opacity: 0.6; transform: translate(-50%, -50%) scale(1); }
              50% { opacity: 1; transform: translate(-50%, -50%) scale(1.15); }
            }
          ` }} />
          {/* SAFE: CSS @keyframes 리터럴. 사용자 입력 없음 */}
          <style dangerouslySetInnerHTML={{ __html: `
            @keyframes splash-dot {
              0%, 80%, 100% { opacity: 0.3; transform: scale(0.8); }
              40% { opacity: 1; transform: scale(1.2); }
            }
            /* SSR onboarding: 세계지도 div가 HTML에 있으면 스플래시 숨김 → LCP/SI 즉시 */
            html:has(.ob-world-map) #__splash,
            html:has(.ob-world-map) #react-splash { display: none !important; }

            /* 최후 안전장치 — JS가 실행되지 않아도 스플래시가 반드시 걷힌다.
               #__splash는 지금까지 splash-screen.tsx의 JS로만 제거됐다. 그래서 번들이
               실행되지 않으면(재배포 후 옛 HTML이 없어진 청크를 가리킴 / 청크 로드 실패 /
               하이드레이션 예외) 이 fixed·z-index 9999 오버레이가 화면을 영원히 덮어
               "첫 로딩 화면에서 계속 로딩중" 상태로 갇혔다. 실제로 재현 확인함.
               정상 경로에서는 1초 내에 JS가 제거하므로 이 애니메이션은 보이지 않는다. */
            @keyframes splash-failsafe {
              0%, 88% { opacity: 1; visibility: visible; }
              100% { opacity: 0; visibility: hidden; }
            }
            #__splash { animation: splash-failsafe 8s linear forwards; }
          ` }} />
        </div>
        )}
        <Providers>
          <OnboardingGuard>
            <main id="main-content">
              {children}
            </main>
          </OnboardingGuard>
        </Providers>
      </body>
    </html>
  );
}
