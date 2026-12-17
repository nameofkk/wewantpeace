/**
 * 첫 화면 봇 HTML(middleware.ts)에 넣는 "지금 보도 중인 변화"와 "보도가 많은 곳" 링크.
 *
 * 왜: 예전 봇 HTML 은 설명 6줄과 약관·요금제 링크뿐이었다. 그래서
 * - 구글은 나라·이슈 페이지를 사이트맵으로만 찾았고 (첫 화면에서 가는 길이 없음)
 * - 스크립트를 실행하지 않는 AI 검색 봇(ChatGPT·Claude·Perplexity)은 첫 화면에서 오늘 소식을 하나도 못 봤다.
 * 이제 독립 매체 2곳 이상이 보도한 최근 변화 12개와 나라 페이지 16곳을 링크로 싣는다. 사람 화면(캐빈)과 같은 데이터(서버 /issues).
 *
 * middleware(Edge)에서 돈다: Node 전용 API 를 쓰지 않는다. 10분 메모리 캐시, 서버가 2초 안에 답하지 않으면 빈 문자열.
 */
import { htmlLangOf, type AppLang } from "@/lib/languages";

const SITE = "https://www.wewantpeace.live";
const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const TTL_MS = 10 * 60 * 1000;
const TIMEOUT_MS = 2000;

export interface LiveCopy {
  latest: string;
  places: string;
  outlets: (n: number) => string;
  verified: string;
}

interface LiveIssue {
  id: string;
  title: string;
  title_ko?: string | null;
  topic?: string | null;
  country_code?: string | null;
  is_verified?: boolean;
  independent_sources?: number | null;
  last_event_at?: string | null;
  first_event_at?: string | null;
}

let cache: { at: number; items: LiveIssue[] } | null = null;

/** 독립 매체 2곳 이상(또는 확인됨)만. 미분류·미래 시각(매체 시간대 오류)은 뺀다 */
export function pickLive(items: LiveIssue[], now: number = Date.now()): LiveIssue[] {
  return items.filter((i) => {
    if (!i.id || !i.title || i.topic === "unknown") return false;
    if (!(i.is_verified || (i.independent_sources ?? 0) >= 2)) return false;
    const t = i.first_event_at ? Date.parse(i.first_event_at) : NaN;
    return !(t > now + 5 * 60 * 1000);
  });
}

async function fetchLive(): Promise<LiveIssue[]> {
  if (cache && Date.now() - cache.at < TTL_MS) return cache.items;
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), TIMEOUT_MS);
  try {
    const res = await fetch(`${API_BASE}/issues?limit=400`, { signal: ctl.signal, cache: "no-store" });
    if (!res.ok) return cache?.items ?? [];
    const data = await res.json();
    const list: LiveIssue[] = Array.isArray(data) ? data : [];
    const items = pickLive(list);
    cache = { at: Date.now(), items };
    return items;
  } catch {
    return cache?.items ?? [];
  } finally {
    clearTimeout(timer);
  }
}

const esc = (t: string) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

function regionName(code: string, lang: AppLang): string {
  try {
    const n = new Intl.DisplayNames([htmlLangOf(lang)], { type: "region" }).of(code);
    return n && n !== code ? n : code;
  } catch {
    return code;
  }
}

/** 봇 HTML 에 그대로 넣을 <section> 두 개. 보여 줄 게 없거나 서버가 안 되면 "" */
export async function botLiveSection(lang: AppLang, copy: LiveCopy): Promise<string> {
  const items = await fetchLive();
  if (!items.length) return "";
  // 이슈·나라 페이지의 언어 주소는 영어(기본)와 한국어(?lang=ko)뿐이다. 다른 언어로 링크하면 같은 페이지 주소만 늘어난다
  const q = lang === "ko" ? "?lang=ko" : "";

  const stories = items.slice(0, 12).map((i) => {
    const title = lang === "ko" && i.title_ko ? i.title_ko : i.title;
    const bits = [
      i.country_code ? regionName(i.country_code.toUpperCase(), lang) : "",
      i.independent_sources ? copy.outlets(i.independent_sources) : "",
      i.is_verified ? copy.verified : "",
      (i.last_event_at || "").slice(0, 10),
    ].filter(Boolean);
    return `<li><a href="${SITE}/issues/${encodeURIComponent(i.id)}${q}">${esc(title)}</a> (${esc(bits.join(", "))})</li>`;
  });

  const counts = new Map<string, number>();
  for (const i of items) {
    const cc = (i.country_code || "").toUpperCase();
    if (/^[A-Z]{2}$/.test(cc)) counts.set(cc, (counts.get(cc) || 0) + 1);
  }
  const places = Array.from(counts.entries())
    .sort((a, b) => b[1] - a[1])
    .slice(0, 16)
    .map(([cc]) => `<li><a href="${SITE}/issues/country/${cc.toLowerCase()}${q}">${esc(regionName(cc, lang))}</a></li>`);

  return [
    `<section>\n<h2>${esc(copy.latest)}</h2>\n<ul>\n${stories.join("\n")}\n</ul>\n</section>`,
    places.length ? `<section>\n<h2>${esc(copy.places)}</h2>\n<ul>\n${places.join("\n")}\n</ul>\n</section>` : "",
  ].join("\n");
}
