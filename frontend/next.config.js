/** @type {import('next').NextConfig} */
const withPWA = require("next-pwa")({
  dest: "public",
  register: true,
  skipWaiting: true,
  disable: process.env.NODE_ENV === "development",
  // 주의(12-15 확인): 지금 sw.js 는 등록되지 않는다. next-pwa 5.6 은 pages 라우터(main.js)에만 자동 등록을 넣고,
  // 이 앱은 app 라우터다. 손으로 등록해도 /_next/app-build-manifest.json(404) 때문에 설치가 실패하고,
  // 같은 범위(/)에 푸시 알림용 firebase-messaging-sw.js 가 있어서 등록하면 푸시가 끊긴다. 그래서 아래 오프라인 화면은 아직 안 뜬다.
  fallbacks: {
    // 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜진 빌드는 새 디자인 오프라인 화면 (지시문 5-1). 꺼지면 옛 화면
    document: process.env.NEXT_PUBLIC_V2_HOME === "1" ? "/v2/offline.html" : "/offline.html",
  },
  // 서비스 워커가 설치될 때 public 폴더 전부를 미리 받는다(next-pwa 기본). 새 디자인의 그림·소리(약 9MB)와 시안 미리보기는
  // 끊겼을 때 쓸 일이 없어서 뺀다. 위의 등록을 고치면 방문자마다 뒤에서 받는 양이 13.7MB 에서 4.6MB 로 준다 (첫 항목은 기본값)
  publicExcludes: ["!noprecache/**/*", "!v2/tex/**/*", "!v2/sound/**/*", "!v2/pages.html"],
  runtimeCaching: [
    {
      urlPattern: /^https:\/\/basemaps\.cartocdn\.com\/.*/i,
      handler: "CacheFirst",
      options: {
        cacheName: "map-tiles-cache",
        expiration: {
          maxEntries: 200,
          maxAgeSeconds: 60 * 60 * 24, // 24시간
        },
      },
    },
    {
      urlPattern: /^\/api\/.*/i,
      handler: "NetworkFirst",
      options: {
        cacheName: "api-cache",
        expiration: {
          maxEntries: 100,
          maxAgeSeconds: 60 * 5, // 5분
        },
      },
    },
  ],
});

const path = require("path");
const fs = require("fs");
const crypto = require("crypto");

// 새 화면(public/v2) 판 번호: 파일 내용의 짧은 해시. 화면 스크립트·스타일·사전·글씨체 주소에 ?v= 로 붙여서
// 파일이 바뀔 때만 브라우저가 새로 받고, 그 사이에는 1년 캐시를 바로 쓴다 (lib/v2/boot.ts).
// 예전에는 손으로 올리는 숫자(V = "2")였고, 주소마다 매번 서버에 "바뀌었나" 물어서(max-age=0) 첫 로딩이 늦었다.
function v2Rev() {
  const root = path.join(__dirname, "public/v2");
  const h = crypto.createHash("sha1");
  const walk = (d) => {
    for (const e of fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
      const f = path.join(d, e.name);
      if (e.isDirectory()) walk(f);
      else h.update(path.relative(root, f)).update(fs.readFileSync(f));
    }
  };
  try {
    walk(root);
  } catch {
    return "dev";
  }
  return h.digest("hex").slice(0, 10);
}
const V2_REV = v2Rev();

const nextConfig = {
  output: "standalone",
  env: { NEXT_PUBLIC_V2_REV: V2_REV },
  reactStrictMode: true,
  swcMinify: true,
  poweredByHeader: false,
  experimental: {
    optimizeCss: true,
    // instrumentation.ts 활성화 — 메모리 가드용. Next 15에선 기본 활성화, 14.2는 opt-in 필요.
    instrumentationHook: true,
  },
  // self-host 기본 캐시 상한(50MB)을 명시. issues/[id]·[id]/og처럼 고유 ID가
  // 수만 개인 동적 라우트가 계속 새 URL로 캐시되는 구조라, 상한이 안 걸리면
  // 실측상 하루 ~0.5GB씩 무한정 늘어난다(2026-08-08, 2.46GB→3.77GB/2.65일).
  cacheMaxMemorySize: 50 * 1024 * 1024,
  webpack: (config, { isServer, webpack }) => {
    if (!isServer) {
      // 모던 브라우저 (Chrome 93+, Safari 15.4+) 에서 불필요한 폴리필 제거 → ~11KB 절감
      config.plugins.push(
        new webpack.NormalModuleReplacementPlugin(
          /[\\/]polyfill-module\.js$/,
          path.join(__dirname, "lib/empty-polyfill.js")
        )
      );
    }
    return config;
  },
  typescript: {
    ignoreBuildErrors: false,
  },
  eslint: {
    ignoreDuringBuilds: false,
  },
  images: {
    domains: [],
    formats: ["image/webp"],
    minimumCacheTTL: 86400,
  },
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "Strict-Transport-Security", value: "max-age=63072000; includeSubDomains; preload" },
          { key: "Cross-Origin-Opener-Policy", value: "same-origin-allow-popups" },
          { key: "Cross-Origin-Resource-Policy", value: "cross-origin" },
          { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=(self)" },
          {
            key: "Content-Security-Policy",
            value: [
              "default-src 'self'",
              "script-src 'self' 'unsafe-inline' https://js.dodo.dev https://*.firebaseio.com https://apis.google.com https://www.gstatic.com https://www.googletagmanager.com",
              "style-src 'self' 'unsafe-inline' https://unpkg.com https://fonts.googleapis.com",
              "img-src 'self' data: blob: https:",
              "font-src 'self' data: https://fonts.gstatic.com",
              "connect-src 'self' https://api.wewantpeace.live https://backend-production-3af7.up.railway.app https://*.firebaseio.com https://*.googleapis.com https://*.cartocdn.com https://identitytoolkit.googleapis.com https://securetoken.googleapis.com https://firebaseinstallations.googleapis.com https://www.gstatic.com https://accounts.google.com https://appleid.apple.com https://kauth.kakao.com https://www.google-analytics.com https://www.googletagmanager.com",
              "frame-src https://checkout.dodopayments.com https://accounts.google.com https://appleid.apple.com https://*.firebaseapp.com",
              "worker-src 'self' blob:",
              "frame-ancestors 'none'",
            ].join("; "),
          },
        ],
      },
      // 새 화면 파일 캐시. ?v=판번호 가 붙은 주소(화면 스크립트·스타일·사전·글씨체 CSS)는 내용이 바뀌면 주소도 바뀌어서 1년 그대로 쓴다
      {
        source: "/v2/:path*",
        has: [{ type: "query", key: "v" }],
        headers: [{ key: "Cache-Control", value: "public, max-age=31536000, immutable" }],
      },
      // 글꼴 파일은 판 이름이 붙은 폴더(pretendard-1.3.9 등)라 바뀌지 않는다
      {
        source: "/v2/type/fonts/:path*",
        headers: [{ key: "Cache-Control", value: "public, max-age=31536000, immutable" }],
      },
      // 지구 사진·손 그림·소리·3D 라이브러리: 하루는 묻지 않고 쓰고, 그 뒤 일주일은 쓰면서 뒤에서 새로 받는다
      {
        source: "/v2/:dir(tex|sound|vendor)/:path*",
        headers: [{ key: "Cache-Control", value: "public, max-age=86400, stale-while-revalidate=604800" }],
      },
      {
        source: "/llms.txt",
        headers: [
          { key: "Content-Type", value: "text/plain; charset=utf-8" },
          { key: "Cache-Control", value: "public, max-age=3600, s-maxage=86400" },
          { key: "X-Robots-Tag", value: "noindex" },
        ],
      },
      {
        source: "/.well-known/llms.txt",
        headers: [
          { key: "Content-Type", value: "text/plain; charset=utf-8" },
          { key: "Cache-Control", value: "public, max-age=3600, s-maxage=86400" },
        ],
      },
    ];
  },
};

module.exports = withPWA(nextConfig);
