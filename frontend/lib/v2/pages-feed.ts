/**
 * 이슈 상세(/issues/{id})·나라(/issues/country/{code}) 페이지를 디자인 시안(public/v2/pages.js)으로 그릴 때 넣는 실제 데이터 (지시문 5-1).
 *
 * 시안은 window.WWP(하루 브리프와 같은 모양)를 읽는다.
 * - 순위·나라 이름은 캐빈과 같게 loadBrief 결과를 그대로 쓴다.
 * - 브리프에 없는 이슈(알림·메일·공유·검색으로 들어온 것)는 그 이슈 하나를 brief.ts 와 같은 규칙으로 만든다.
 *   loadBrief 의 이슈 만들기가 바뀌면(확인 기준, 번역 제목 등) storyFrom 도 같이 맞춘다.
 * - 운영에 없는 값(표본 숫자, AI 요약, 독자 출처 예시)은 넣지 않는다. 시안이 SITE 일 때 그 칸을 숨긴다.
 */
import { API_BASE } from "@/lib/api";
import { getCountryName } from "@/lib/countries";
import { loadBrief, outletsOf, sevOf, shorten, titleOf, verifiedOf, type V2Data, type V2Story } from "@/lib/v2/brief";

type Lang = "ko" | "en";
type Cluster = Parameters<typeof sevOf>[0];
type Ev = Parameters<typeof outletsOf>[0][number];

interface ChangeLog {
  field: string;
  old_value?: string | null;
  new_value?: string | null;
  reason?: string | null;
  created_at: string;
}

/** 서버 GET /issues/{id} 의 모양 (본문 body 는 쓰지 않는다) */
export type IssueDetail = Cluster & { events: Ev[]; change_logs?: ChangeLog[] };

/** 정정 기록 한 줄: 시안의 "Page change notice". 누가 고쳤는지는 넣지 않는다 */
export interface V2Fix {
  t: string;
  f: string;
  a: string;
  b: string;
  why: string;
}

export type V2PageStory = V2Story & { fx?: V2Fix[] };

/** UCDP 기록 (GET /issues/country/{code}/context) */
export interface V2Ucdp {
  total_events: number;
  period_start: string | null;
  period_end: string | null;
  top_actors: string[];
  total_fatalities_low: number;
  total_fatalities_high: number;
}

export type V2PageData = Omit<V2Data, "stories"> & { stories: V2PageStory[]; ucdp?: V2Ucdp | null };

const MAX_OUTLETS = 12;
const BRIEF_WAIT_MS = 6000;

async function getJSON<T>(path: string, timeoutMs = 12000): Promise<T> {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_BASE}${path}`, { signal: ctl.signal });
    if (!res.ok) throw Object.assign(new Error(`${path} ${res.status}`), { status: res.status });
    return (await res.json()) as T;
  } finally {
    clearTimeout(t);
  }
}

const tryJSON = <T>(path: string, fallback: T) => getJSON<T>(path).catch(() => fallback);

/** 순위·이름은 캐빈과 같은 값. 늦거나 실패하면 순위 없이 그린다 (이슈 자체는 따로 받았으니) */
function briefOrNull(lang: Lang): Promise<V2Data | null> {
  return Promise.race([
    loadBrief(lang).catch(() => null),
    new Promise<null>((ok) => setTimeout(() => ok(null), BRIEF_WAIT_MS)),
  ]);
}

function empty(): V2PageData {
  return {
    captured: new Date().toISOString(),
    checked: 0,
    events24: 0,
    stories: [],
    fixes: [],
    held: [],
    rank: [],
    notices: [],
    names: {},
    health: { feeds: 0, pass: "", api: true, beat: true },
  } as unknown as V2PageData;
}

const TOPIC_EN: Record<string, string> = {
  conflict: "Armed clashes",
  terror: "Attack",
  coup: "Challenge to the government",
  protest: "Protest",
  disaster: "Natural hazard",
  maritime: "Incident at sea",
  cyber: "Cyber incident",
  health: "Health emergency",
  sanctions: "Sanctions",
  diplomacy: "Diplomacy",
};
const SVW = ["", "Watch", "Serious", "Severe", "Critical"];
const cut = (s: string, n = 120) => (s.length > n ? s.slice(0, n - 1) + "…" : s);

/** 정정 기록을 시안의 표 한 줄로. 값은 사람이 읽는 말로 바꾸고(심각도 숫자는 4단계 이름), 고친 사람은 넣지 않는다 */
function fixesOf(logs: ChangeLog[], c: Cluster, lang: Lang): V2Fix[] {
  return logs.map((l) => {
    const raw = (v?: string | null) => (v == null ? "" : String(v));
    let f = l.field.replace(/_/g, " ");
    let a = raw(l.old_value);
    let b = raw(l.new_value);
    if (l.field === "title" || l.field === "title_ko") f = "Headline";
    else if (l.field === "topic") {
      f = "Topic";
      a = TOPIC_EN[a] || a;
      b = TOPIC_EN[b] || b;
    } else if (l.field === "severity") {
      f = "How serious";
      const lv = (v: string) => (v === "" || isNaN(+v) ? "" : SVW[sevOf({ ...c, severity: +v }, lang).l] || "");
      a = lv(a);
      b = lv(b);
    } else if (l.field === "is_active") {
      f = "Listing";
      const on = (v: string) => (v === "" ? "" : /^(true|1)$/i.test(v) ? "Listed" : "Removed");
      a = on(a);
      b = on(b);
    } else if (l.field === "country_code") {
      f = "Country";
      a = a ? getCountryName(a, lang) || a : "";
      b = b ? getCountryName(b, lang) || b : "";
    } else f = f.charAt(0).toUpperCase() + f.slice(1);
    return { t: l.created_at, f, a: cut(a), b: cut(b), why: cut(raw(l.reason), 300) };
  });
}

/** 이슈 하나 → 시안 이야기 한 개. loadBrief 의 stories 와 같은 규칙 (z 는 그 나라 긴장도 이상치) */
export function storyFrom(d: IssueDetail, lang: Lang, z = 0): V2PageStory {
  const cc = d.country_code || "";
  const h = titleOf(d, lang);
  const outlets = outletsOf(d.events || [], lang).slice(0, MAX_OUTLETS);
  const n = Math.max(d.independent_sources || 0, outlets.length);
  const name = (cc && getCountryName(cc, lang)) || cc;
  return {
    id: d.id,
    cc,
    place: name,
    region: name,
    lb: name,
    loc: lang === "ko" ? "나라 단위로 표시합니다." : "Shown for the country.",
    h,
    why: "",
    short: shorten(h, 44),
    lat: d.lat as number,
    lon: d.lon as number,
    topic: d.topic,
    n,
    ver: verifiedOf(d),
    need: verifiedOf(d) ? 0 : Math.max(0, 3 - n),
    outlets,
    more: Math.max(0, n - outlets.length),
    t: d.last_event_at,
    first: d.first_event_at,
    dir: z >= 1.5 ? "worse" : z <= -1.5 ? "ease" : "flat",
    k: d.kscore,
    sev: sevOf(d, lang),
    prec: d.location_precision_km ?? null,
    fx: fixesOf(d.change_logs || [], d, lang),
  };
}

const zOf = (tension: { country_code: string; anomaly_z?: number | null }[], cc: string) =>
  tension.find((x) => x.country_code === cc)?.anomaly_z ?? 0;

/**
 * 이슈 상세 페이지. seed 는 서버가 이미 받아 둔 같은 이슈(검색용으로 그린 것)라 새로 받기에 실패해도 쓴다.
 * 없는 이슈면 stories 에 넣지 않는다 (시안이 "이 이야기는 더 없습니다" 장을 그린다).
 */
export async function issueFeed(id: string, lang: Lang, seed?: IssueDetail | null): Promise<V2PageData> {
  const [w, fresh, tension] = await Promise.all([
    briefOrNull(lang),
    getJSON<IssueDetail>(`/issues/${encodeURIComponent(id)}`).catch((e) => (e?.status === 404 ? null : undefined)),
    tryJSON<{ country_code: string; anomaly_z?: number | null }[]>("/tension/all", []),
  ]);
  const d = fresh === undefined ? seed : fresh;
  if (fresh === undefined && !seed) throw new Error("issue not loaded");
  const data: V2PageData = w ? { ...w } : empty();
  const inBrief = data.stories.find((s) => s.id === id);
  if (!d) {
    data.stories = data.stories.filter((s) => s.id !== id);
    return data;
  }
  const mine = storyFrom(d, lang, zOf(tension, d.country_code || ""));
  // 브리프에 있는 이슈는 캐빈과 똑같은 모양을 쓰고, 정정 기록만 붙인다
  const story: V2PageStory = inBrief ? { ...inBrief, why: "", fx: mine.fx } : mine;
  data.stories = [story, ...data.stories.filter((s) => s.id !== id)];
  return data;
}

/** 나라 페이지: 그 나라의 지난 48시간 이슈(서버 목록 기준), 위 5개는 출처·정정까지, UCDP 기록 */
export async function countryFeed(code: string, lang: Lang): Promise<V2PageData> {
  const cc = code.toUpperCase();
  const [w, list, ucdp, tension] = await Promise.all([
    briefOrNull(lang),
    getJSON<Cluster[]>(`/issues?country_code=${encodeURIComponent(cc)}&sort_by=kscore&limit=60`),
    tryJSON<V2Ucdp | null>(`/issues/country/${encodeURIComponent(cc)}/context`, null),
    tryJSON<{ country_code: string; anomaly_z?: number | null }[]>("/tension/all", []),
  ]);
  const shown = list
    .filter((c) => c.severity > 0 && c.topic !== "unknown")
    .sort((a, b) => (b.independent_sources || 0) - (a.independent_sources || 0) || b.kscore - a.kscore);
  const z = zOf(tension, cc);
  const top = await Promise.all(
    shown.slice(0, 5).map((c) => tryJSON<IssueDetail | null>(`/issues/${encodeURIComponent(c.id)}`, null)),
  );
  const stories = shown.map((c, i) => storyFrom(top[i] || { ...c, events: [] }, lang, z));
  const data: V2PageData = w ? { ...w } : empty();
  data.stories = stories;
  data.ucdp = ucdp && ucdp.total_events > 0 ? ucdp : null;
  return data;
}
