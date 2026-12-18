/**
 * 토스 미니앱(앱인토스) 묶음 전용 설정. build-toss.sh 가 잠깐 next.config.js 자리에 놓고 빌드한 뒤 되돌린다.
 * 정적 파일만 만든다(output: export): 미들웨어·서버 라우트는 묶음에 못 들어간다 (build-toss.sh 가 잠시 치운다).
 * @type {import('next').NextConfig}
 */
const path = require("path");
const fs = require("fs");
const crypto = require("crypto");

// 새 화면(public/v2) 판 번호: next.config.js 와 같은 방법(파일 내용 해시). 캐빈 스크립트 주소의 ?v= 에 붙는다 (lib/v2/boot.ts)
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

const nextConfig = {
  output: "export",
  env: { NEXT_PUBLIC_V2_REV: v2Rev() },
  trailingSlash: true,
  reactStrictMode: true,
  typescript: {
    ignoreBuildErrors: true,
  },
  eslint: {
    ignoreDuringBuilds: true,
  },
  images: {
    unoptimized: true,
  },
  distDir: ".next-toss",
};

module.exports = nextConfig;
