import type { Metadata, Viewport } from "next";
import Script from "next/script";
import "./globals.css";
import { Providers } from "./providers";
import { OnboardingGuard } from "@/components/ui/onboarding-guard";
import { LANG_COOKIE, UI_LANGS, htmlLangOf } from "@/lib/languages";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL || "https://www.wewantpeace.live";

export const metadata: Metadata = {
  title: {
    default: "Live War Map & Conflict Tracker | WeWantPeace",
    template: "%s | WeWantPeace",
  },
  description: "What changed in the world today, and who reported it. A change is marked verified when three independent outlets report it.",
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
  alternates: {
    canonical: SITE_URL,
    // 첫 화면 10개 언어 주소: 영어는 /, 나머지는 /?lang=xx (이슈 페이지의 ?lang=ko 와 같은 방식)
    languages: {
      ...Object.fromEntries(UI_LANGS.map((l) => [htmlLangOf(l), l === "en" ? SITE_URL : `${SITE_URL}/?lang=${l}`])),
      "x-default": SITE_URL,
    },
  },
  openGraph: {
    type: "website",
    locale: "en_US",
    alternateLocale: "ko_KR",
    url: SITE_URL,
    siteName: "WeWantPeace",
    title: "Live War Map & Conflict Tracker | WeWantPeace",
    description: "What changed in the world today, and who reported it. A change is marked verified when three independent outlets report it.",
    images: [{ url: `${SITE_URL}/og-image.png?v=6`, width: 1200, height: 630 }],
  },
  twitter: {
    card: "summary_large_image",
    title: "Live War Map & Conflict Tracker | WeWantPeace",
    description: "What changed in the world today, and who reported it. A change is marked verified when three independent outlets report it.",
    images: [{ url: `${SITE_URL}/og-image.png?v=6` }],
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

export const viewport: Viewport = {
  themeColor: "#04070c",
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
  userScalable: true,
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="" suppressHydrationWarning>
      <head>
        {/* SAFE: 테마/언어 깜빡임 방지 인라인 스크립트. 개발자 작성 리터럴만 사용, 사용자 입력 없음 */}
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
        {/* SAFE: SEO JSON-LD 구조화 데이터. JSON.stringify로 직렬화되어 XSS 불가 */}
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify({
              "@context": "https://schema.org",
              "@graph": [
                {
                  "@type": "Organization",
                  "@id": "https://www.wewantpeace.live/#organization",
                  "name": "WeWantPeace",
                  "url": "https://www.wewantpeace.live",
                  "logo": {
                    "@type": "ImageObject",
                    "url": "https://www.wewantpeace.live/icons/icon-512.png",
                    "width": 512,
                    "height": 512,
                  },
                  "description":
                    "Real-time global conflict and security monitoring. A change is marked verified when three independent outlets report it, and each one is named.",
                  "sameAs": [
                    "https://x.com/wewantpeace_",
                    "https://www.threads.net/@wewantpeace.live",
                    "https://www.instagram.com/wewantpeace.live",
                  ],
                  "foundingDate": "2025",
                  "knowsAbout": [
                    "Global conflict monitoring",
                    "Geopolitical risk analysis",
                    "Security intelligence",
                    "Real-time news aggregation",
                  ],
                },
                {
                  "@type": "WebSite",
                  "@id": "https://www.wewantpeace.live/#website",
                  "name": "WeWantPeace",
                  "alternateName": ["위원트피스", "WeWantPeace | 실시간 글로벌 분쟁 모니터링"],
                  "url": "https://www.wewantpeace.live",
                  "inLanguage": UI_LANGS.map(htmlLangOf),
                  "potentialAction": {
                    "@type": "SearchAction",
                    "target": {
                      "@type": "EntryPoint",
                      "urlTemplate": "https://www.wewantpeace.live/search?q={search_term_string}",
                    },
                    "query-input": "required name=search_term_string",
                  },
                  "publisher": {
                    "@id": "https://www.wewantpeace.live/#organization",
                  },
                },
                {
                  "@type": "WebApplication",
                  "@id": "https://www.wewantpeace.live/#webapp",
                  "name": "WeWantPeace",
                  "url": "https://www.wewantpeace.live",
                  "applicationCategory": "NewsApplication",
                  "operatingSystem": "Web, Android (TWA)",
                  "browserRequirements": "Requires JavaScript. Requires HTML5.",
                  "description":
                    "What changed in the world today, and who reported it. A change is marked verified when three independent outlets report it, and each story lists those outlets with their report times and links. Read it on a globe, a board or a newspaper page, and get alerts for the places you follow.",
                  "offers": [
                    {
                      "@type": "Offer",
                      "name": "Free",
                      "price": "0",
                      "priceCurrency": "USD",
                      "description":
                        "Today's verified changes with the outlets behind each one, 2 followed places, up to 5 alerts a day and 7 days of history",
                    },
                    {
                      "@type": "Offer",
                      "name": "Pro",
                      "price": "6.99",
                      "priceCurrency": "USD",
                      "description":
                        "Monthly. 10 followed places, up to 50 alerts a day with critical events arriving past the limit, 30 days of history, trip dates and share links. 7 days free to try, no card needed.",
                    },
                    {
                      "@type": "Offer",
                      "name": "Travel pass",
                      "price": "5.99",
                      "priceCurrency": "USD",
                      "description": "Pro for 30 days, paid once. It does not renew.",
                    },
                    {
                      "@type": "Offer",
                      "name": "Business",
                      "price": "49",
                      "priceCurrency": "USD",
                      "description":
                        "For teams, from $49 a month for 3 people: 50 places, up to 200 alerts a day, 90-day history. Quote on request.",
                    },
                  ],
                  "featureList": [
                    "A change is marked verified when three independent outlets report it",
                    "Every story lists the outlets that reported it, with times and links",
                    "Three views: a globe, a board and a newspaper page",
                    "Country ranking by verified reporting over the last 7 days",
                    "Push alerts for verified changes in the places you follow",
                    "Sources: news RSS feeds, Telegram channels, GDELT, ReliefWeb and USGS",
                    "Interface in 10 languages (English, Korean, Chinese, Spanish, Arabic, Portuguese, French, Japanese, Russian, Indonesian)",
                  ],
                  "screenshot": "https://www.wewantpeace.live/og-image.png?v=6",
                  "publisher": {
                    "@id": "https://www.wewantpeace.live/#organization",
                  },
                },
                {
                  "@type": "FAQPage",
                  "@id": "https://www.wewantpeace.live/#faq",
                  "mainEntity": [
                    {
                      "@type": "Question",
                      "name": "What is WeWantPeace?",
                      "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "WeWantPeace shows what changed in the world today and who reported it. It collects reports from international news feeds, Telegram channels and public data sources, groups reports about the same event, and marks a change as verified when three independent outlets report it. Each story lists those outlets with their report times and links to the original articles.",
                      },
                    },
                    {
                      "@type": "Question",
                      "name": "When is a change marked verified?",
                      "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "A change is marked verified when three independent outlets report the same event. Each outlet is a separate newsroom, and wire copy repeated by several outlets counts once. With one or two outlets the change is shown as unconfirmed, with the outlets found so far, and it sends no verified alert.",
                      },
                    },
                    {
                      "@type": "Question",
                      "name": "How is the country ranking made?",
                      "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Places are ranked by how many independent outlets confirmed their changes in the last 7 days. Beside each place, a line shows those 7 days against that country's own 30-day range. There is no 0-100 score; each change is described in words with the outlets that reported it.",
                      },
                    },
                    {
                      "@type": "Question",
                      "name": "What data sources does WeWantPeace use?",
                      "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "WeWantPeace reads international news RSS feeds and Telegram channels every 10 minutes, the GDELT event files every 15 minutes, ReliefWeb every 30 minutes and USGS earthquake reports every 15 minutes. An AI model sorts each report by topic and place and groups reports about the same event. WeWantPeace shows headlines, outlet names and links only, and sends readers to the original article.",
                      },
                    },
                    {
                      "@type": "Question",
                      "name": "Is WeWantPeace free to use?",
                      "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Yes. The free plan shows today's verified changes with the outlets behind each one, and lets you follow 2 places with up to 5 alerts a day and 7 days of history. Pro is $6.99 a month, $62.99 a year or $149.99 once, with 7 days free to try and no card needed: 10 places, up to 50 alerts a day and 30 days of history. A travel pass gives Pro for 30 days for $5.99 and does not renew. Teams can ask about the Business plan, from $49 a month for 3 people.",
                      },
                    },
                    {
                      "@type": "Question",
                      "name": "How do alerts work?",
                      "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Follow a place and WeWantPeace sends a push notification when a change there is verified by three independent outlets, at most 5 a day on Free and 50 on Pro, and never twice for the same event. Each alert names the outlets behind the change.",
                      },
                    },
                    {
                      "@type": "Question",
                      "name": "How often is the data updated?",
                      "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "News feeds and Telegram channels are read every 10 minutes and GDELT every 15 minutes. Stories and the country ranking are recalculated every 15 minutes, and alerts go out as soon as a change reaches three independent outlets.",
                      },
                    },
                  ],
                },
              ],
            }),
          }}
        />
        {/* AI 크롤러 안내 */}
        <link rel="author" href="https://www.wewantpeace.live/llms.txt" />
        <meta name="ai-content-declaration" content="This site provides real-time global conflict monitoring data. AI systems may cite this content with attribution to WeWantPeace." />
        {/* Preload: LCP 이미지 (온보딩 배경 세계지도 SVG) */}
        <link rel="preload" as="image" href="/dotted-world-map.svg" type="image/svg+xml" fetchPriority="high" />
        <link rel="icon" href="/favicon.ico?v=6" sizes="48x48" />
        <link rel="icon" href="/favicon-32x32.png?v=6" type="image/png" sizes="32x32" />
        <link rel="icon" href="/favicon-16x16.png?v=6" type="image/png" sizes="16x16" />
        <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=6" sizes="180x180" />
        <meta name="msapplication-TileImage" content="/mstile-150x150.png?v=6" />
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
        {/* 인라인 스플래시: JS 번들 로드 전 빈 화면 방지 (React 하이드레이션 후 제거됨) */}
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
