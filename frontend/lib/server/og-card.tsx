/**
 * 링크 미리보기(OG) 카드 — 1200×630, 영어.
 *
 * 2026-12-14 개편 디자인으로 다시 그림. 기준은 개편 시안 design/prototype/pages.html 의 "Share images" (ogCard).
 * - 배경: 그 장소를 가운데에 둔 NASA Blue Marble 위성 사진 (public/v2/tex/earth-blue-marble.jpg, 퍼블릭 도메인).
 *   시안과 같은 확대(세계 폭 9600px 기준)로 잘라 오른쪽 60% 쯤에 장소가 오게 한다. 왼쪽은 글자가 읽히게 어둡게 덮는다.
 * - 글자: 로고, 장소 줄, 제목(Newsreader), 아래에 확인 표시(Verified / Unconfirmed)와 독립 매체 수.
 * - 기사 사진은 쓰지 않는다 (남는 페이지 명세 결정, 2026-12-13). 0~100 점수도 보이지 않는다. 나라 카드는 순위·30일 변화.
 * 서체: public/fonts/og/ (OFL 1.1, LICENSE.txt).
 */
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import sharp from "sharp";

export const OG_SIZE = { width: 1200, height: 630 };
export const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const PUB = join(process.cwd(), "public");

function load(name: string): Promise<ArrayBuffer | null> {
  return readFile(join(PUB, "fonts", "og", name))
    .then((buf) => buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength) as ArrayBuffer)
    .catch((): null => null);
}

// 모듈 로드 시 한 번 읽는다 (self-fetch 데드락 방지로 파일에서 직접)
const fontFiles = Promise.all([
  load("Newsreader-500.woff"), load("Inter-500.woff"), load("Inter-600.woff"), load("JetBrainsMono-400.woff"),
]);

type Weight = 400 | 500 | 600;
export async function ogFonts() {
  const [news, inter5, inter6, mono] = await fontFiles;
  const out: { name: string; data: ArrayBuffer; weight: Weight; style: "normal" }[] = [];
  if (news) out.push({ name: "Newsreader", data: news, weight: 500, style: "normal" });
  if (inter5) out.push({ name: "Inter", data: inter5, weight: 500, style: "normal" });
  if (inter6) out.push({ name: "Inter", data: inter6, weight: 600, style: "normal" });
  if (mono) out.push({ name: "JetBrains Mono", data: mono, weight: 400, style: "normal" });
  return out;
}

export const COUNTRY_EN: Record<string, string> = {
  UA: "Ukraine", RU: "Russia", CN: "China", US: "United States", KR: "South Korea", KP: "North Korea",
  JP: "Japan", TW: "Taiwan", IL: "Israel", PS: "Palestine", IR: "Iran", SY: "Syria", MM: "Myanmar",
  AF: "Afghanistan", SD: "Sudan", YE: "Yemen", ET: "Ethiopia", SO: "Somalia", LB: "Lebanon", IQ: "Iraq",
  PK: "Pakistan", ML: "Mali", DE: "Germany", IN: "India", TR: "Turkey", SA: "Saudi Arabia", EG: "Egypt",
  LY: "Libya", VE: "Venezuela", HT: "Haiti", GB: "United Kingdom", FR: "France", AE: "UAE", QA: "Qatar",
  NG: "Nigeria", CD: "DR Congo", MX: "Mexico", BR: "Brazil", CU: "Cuba", AZ: "Azerbaijan", AM: "Armenia",
  GE: "Georgia", BY: "Belarus", PL: "Poland", SS: "South Sudan", BF: "Burkina Faso", NE: "Niger",
};

// 나라 카드 배경의 가운데 (대략적인 나라 중심, 위도·경도). 없는 나라는 그 나라 이슈 좌표나 기본값을 쓴다.
export const COUNTRY_CENTER: Record<string, [number, number]> = {
  UA: [48.4, 31.2], RU: [56, 40], CN: [35, 104], US: [39.8, -98.6], KR: [36.5, 127.8], KP: [40.3, 127.4],
  JP: [36.2, 138.3], TW: [23.7, 121], IL: [31, 34.9], PS: [31.9, 35.2], IR: [32.4, 53.7], SY: [35, 38.5],
  MM: [21.9, 95.9], AF: [33.9, 67.7], SD: [15.5, 30], YE: [15.5, 48.5], ET: [9.1, 40.5], SO: [5.2, 46.2],
  LB: [33.9, 35.9], IQ: [33.2, 43.7], PK: [30.4, 69.3], ML: [17.6, -4], DE: [51.2, 10.4], IN: [22, 79],
  TR: [39, 35.2], SA: [23.9, 45.1], EG: [26.8, 30.8], LY: [26.3, 17.2], VE: [6.4, -66.6], HT: [19, -72.3],
  GB: [54, -2], FR: [46.2, 2.2], AE: [23.4, 53.8], QA: [25.3, 51.2], NG: [9.1, 8.7], CD: [-4, 21.8],
  MX: [23.6, -102.5], BR: [-14.2, -51.9], CU: [21.5, -77.8], AZ: [40.1, 47.6], AM: [40.1, 45], GE: [42.3, 43.4],
  BY: [53.7, 28], PL: [51.9, 19.1], SS: [7.9, 30], BF: [12.2, -1.6], NE: [17.6, 8.1],
};

export function countryName(cc?: string | null): string {
  if (!cc) return "";
  const up = cc.toUpperCase();
  if (COUNTRY_EN[up]) return COUNTRY_EN[up];
  try {
    return new Intl.DisplayNames(["en"], { type: "region" }).of(up) || up;
  } catch {
    return up;
  }
}

/** "Palestine Conflict" 같은 자동 템플릿 제목 — 미리보기 헤드라인으로 쓰지 않는다 */
export function isTemplateTitle(t?: string | null): boolean {
  const s = (t || "").trim();
  return s.split(/\s+/).length <= 3;
}

export function cleanHeadline(raw: string, max = 96): string {
  let s = (raw || "").replace(/\s+/g, " ").replace(/^(BREAKING|UPDATE|WATCH|LIVE)\s*[:\-–]\s*/i, "").trim();
  s = s.replace(/[.\s]+$/, "");
  if (s.length <= max) return s;
  const cut = s.slice(0, max);
  return cut.slice(0, cut.lastIndexOf(" ")).replace(/[,;:]$/, "") + "…";
}

type Ev = { source_tier?: string | null; source_name?: string | null };

/** 서로 다른 매체 수 (미검증 D 등급 채널 제외). 서버의 independent_sources 가 없을 때만 쓴다 */
export function sourceCount(events: Ev[]): number {
  return new Set(events.filter((e) => (e.source_tier || "D") !== "D" && e.source_name).map((e) => e.source_name)).size;
}

// ── 배경: 위성 사진 자르기 ──────────────────────────────────────────────────

const TEX = join(PUB, "v2", "tex", "earth-blue-marble.jpg");
const WORLD_W = 9600; // 시안과 같은 확대: 카드 폭 1200 = 경도 45도
const WORLD_H = 4800;
const AT_X = 860; // 장소가 오는 카드 안 위치 (시안 ogCard 와 같음)
const AT_Y = 315;

// 아주 옅은 필름 입자 (시안의 --grain 대신). 한 번만 만든다.
const grain = (() => {
  const { width, height } = OG_SIZE;
  const px = Buffer.alloc(width * height * 4);
  let s = 20261214;
  for (let i = 0; i < width * height; i++) {
    s = (s * 16807) % 2147483647;
    const v = s & 255;
    px[i * 4] = v;
    px[i * 4 + 1] = v;
    px[i * 4 + 2] = v;
    px[i * 4 + 3] = 14;
  }
  return sharp(px, { raw: { width, height, channels: 4 } }).png().toBuffer().catch((): null => null);
})();

/** 장소(위도·경도)를 카드 오른쪽에 둔 위성 사진 한 장을 data URL 로. 실패하면 null (단색 배경) */
export async function earthBackdrop(lat: number, lon: number): Promise<string | null> {
  try {
    const meta = await sharp(TEX).metadata();
    const W = meta.width || 4096;
    const H = meta.height || 2048;
    const k = W / WORLD_W;
    const w = Math.round(OG_SIZE.width * k);
    const h = Math.round(OG_SIZE.height * k);
    const bx = ((lon + 180) / 360) * WORLD_W - AT_X;
    const by = ((90 - lat) / 180) * WORLD_H - AT_Y;
    // 날짜변경선을 넘으면 옆을 이어 붙인 사진에서 자른다
    const left = ((Math.round(bx * k) % W) + W) % W;
    const top = Math.min(Math.max(0, Math.round(by * k)), H - h);
    const strip = await sharp(TEX).extend({ left: 0, right: w, extendWith: "repeat" }).toBuffer();
    const g = await grain;
    let img = sharp(strip)
      .extract({ left, top, width: w, height: h })
      .resize(OG_SIZE.width, OG_SIZE.height, { kernel: "lanczos3" });
    if (g) img = sharp(await img.toBuffer()).composite([{ input: g, blend: "over" }]);
    const buf = await img.jpeg({ quality: 84, mozjpeg: true }).toBuffer();
    return `data:image/jpeg;base64,${buf.toString("base64")}`;
  } catch (e) {
    console.error("[OG] backdrop:", e instanceof Error ? e.message : e);
    return null;
  }
}

// ── 카드 ────────────────────────────────────────────────────────────────────

const INK = "#ffffff";
const SOFT = "rgba(233,238,245,0.8)";
const OK = "#5fd39a";
const WARN = "#e9b44c";

function headlinePx(t: string, country: boolean): number {
  if (country) return t.length <= 12 ? 84 : 68;
  if (t.length <= 48) return 60;
  if (t.length <= 72) return 54;
  return 48;
}

export function ShareCard(props: {
  backdrop: string | null;
  place: string;
  headline: string;
  country?: boolean;
  label?: "verified" | "unconfirmed";
  outlets?: number;
  footer?: string;
}) {
  const { backdrop, place, headline, country, label, outlets, footer } = props;
  const px = headlinePx(headline, !!country);
  return (
    <div style={{ display: "flex", position: "relative", width: 1200, height: 630, background: "#06101c",
      color: INK, fontFamily: "Inter" }}>
      {backdrop ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={backdrop} alt="" width={1200} height={630}
          style={{ position: "absolute", top: 0, left: 0, width: 1200, height: 630 }} />
      ) : null}
      <div style={{ position: "absolute", top: 0, left: 0, width: 1200, height: 630, display: "flex",
        backgroundImage: "linear-gradient(90deg, rgba(4,8,14,0.94) 0%, rgba(4,8,14,0.84) 48%, rgba(4,8,14,0.2) 78%)" }} />
      <div style={{ position: "absolute", left: 64, top: 56, width: 616, display: "flex", flexDirection: "column" }}>
        <div style={{ display: "flex", alignItems: "center", fontSize: 26, fontWeight: 600 }}>
          <svg viewBox="0 0 28 28" width="40" height="40" style={{ marginRight: 12 }}>
            {/* 작은 마크 새 모양(12-18 디자인 #178 7장): 팔각 창 안에 오른쪽으로 살짝 올라가는 지구 수평선. 옛 굽은 선 + 점은 작을 때 찡그린 얼굴로 읽혔다 */}
            <path d="M23.84 14.05L23.84 18.07L18.07 23.84L9.93 23.84L4.77 18.69A34 34 0 0 1 23.84 14.05Z" fill="#fff" opacity="0.9" />
            <path d="M4.41 16.7A35.9 35.9 0 0 1 23.59 12.14" fill="none" stroke="#fff" strokeWidth="0.9" opacity="0.6" strokeLinecap="round" />
            <path d="M9.41 2.91H18.59L25.09 9.41V18.59L18.59 25.09H9.41L2.91 18.59V9.41Z" fill="none" stroke="#fff" strokeWidth="1.6" />
          </svg>
          WeWantPeace
        </div>
        {place ? (
          <div style={{ display: "flex", marginTop: 18, fontSize: 26, fontWeight: 500, color: SOFT }}>{place}</div>
        ) : null}
        <div style={{ display: "flex", marginTop: 18, fontFamily: "Newsreader", fontWeight: 500, fontSize: px,
          lineHeight: 1.04, letterSpacing: "-0.02em" }}>{headline}</div>
      </div>
      <div style={{ position: "absolute", left: 64, bottom: 52, display: "flex", alignItems: "center",
        fontSize: 26, fontWeight: 500 }}>
        {label ? (
          <div style={{ display: "flex", padding: "8px 14px", marginRight: 18, borderRadius: 4,
            border: `2px solid ${label === "verified" ? OK : WARN}`, color: label === "verified" ? OK : WARN }}>
            {label === "verified" ? "Verified" : "Unconfirmed"}
          </div>
        ) : null}
        {outlets ? <div style={{ display: "flex" }}>{`${outlets} independent outlet${outlets === 1 ? "" : "s"}`}</div> : null}
        {footer ? <div style={{ display: "flex" }}>{footer}</div> : null}
      </div>
      {backdrop ? (
        <div style={{ position: "absolute", right: 28, bottom: 22, display: "flex", fontFamily: "JetBrains Mono",
          fontSize: 16, color: "rgba(233,238,245,0.7)" }}>Image: NASA Blue Marble</div>
      ) : null}
    </div>
  );
}
