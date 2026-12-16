/**
 * /v2 지구본 지도 레이어 데이터. 시안의 레이어 조작판(디자인 세션, design/prototype/index.html 의 LAYD)이 읽는 모양 그대로 만든다.
 *
 * 시작할 때 한 번 받아서 window.WWP.layers 로 넘긴다. 시안은 이 값이 있으면 들어 있던 견본(LAYD0) 대신 이것만 쓴다.
 * 받지 못한 레이어는 빈 목록으로 둔다. 견본 숫자가 오늘 자료처럼 보이면 안 되기 때문이다.
 *
 * - 야간 조명·피해 지도·피란민·분쟁 공역 경고: GET /layers/* (PR #40, docs/layers-api.md). 로그인 없이 열림.
 * - 위성 화재(FIRMS)·인터넷 끊김(IODA): GET /signals/firms, /signals/outage. Pro 전용(서버가 막음). Pro 가 아니면 비어 있고,
 *   시안이 버튼을 누를 때 Pro 안내를 띄운다.
 * - 출처 문구·약관 링크는 시안의 LY 표에 원문 그대로 있다(약관상 영어 원문). 여기서는 숫자와 위치만 넘긴다.
 *
 * 줄 모양(배열 순서)은 아래 타입과 시안의 LAYD0 견본이 같다.
 */
import { call, type V2Result } from "@/lib/v2/bridge";
import { getCountryName } from "@/lib/countries";
import type { AppLang } from "@/lib/languages";

/** 화면 언어 10개. 여기서 언어를 쓰는 곳은 나라 이름(Intl)뿐이다 */
type Lang = AppLang;

/** [code, name, category, country, event_time, activation_time, closed, lat, lon, n_aois, n_products] */
type DamageRow = [string, string, string, string, string, string, boolean, number, number, number, number];
/** [iso3, name, lat, lon, refugees, asylum_seekers, idps, other_protection, total] */
type DisplacedRow = [string, string, number, number, number, number, number, number, number];
/** [id, name, countries, lat, lon, issued, valid_until, updated, marker_is_country_point] */
type AirspaceRow = [string, string, string, number, number, string, string, string | null, boolean];
/** [lat, lon, frp] */
type FirePoint = [number, number, number];
/** [cc, name, lat, lon, events, size_score(6~10), signals] */
type OutageRow = [string, string, number, number, number, number, string[]];

export interface V2Layers {
  live: true;
  asOf: string;
  night: { date: string | null; compare: string | null; url?: string };
  damage: DamageRow[];
  displaced: { year: number | null; origin: DisplacedRow[]; asylum: DisplacedRow[] };
  airspace: AirspaceRow[];
  fires: { n: number; pts: FirePoint[] };
  outage: OutageRow[];
}

interface Envelope<T> {
  stale?: boolean;
  data: T;
}

const web = (u?: string | null) => (u && /^https?:\/\//.test(u) ? u : undefined);
const num = (v: unknown) => (typeof v === "number" && Number.isFinite(v) ? v : null);
const day = (s?: string | null) => (s ? String(s).slice(0, 10) : "");
const minute = (s?: string | null) => (s ? String(s).slice(0, 16) : "");

// 시작을 오래 붙잡지 않게 레이어마다 8초까지만 기다린다
function within<T>(p: Promise<V2Result<T>>, ms = 8000): Promise<V2Result<T> | null> {
  return Promise.race([p.catch(() => null), new Promise<null>((r) => setTimeout(() => r(null), ms))]);
}

async function get<T>(path: string, query?: Record<string, string | number>, auth = false): Promise<T | null> {
  const r = await within(call<T>(path, { query, auth }));
  return r && r.ok ? r.data : null;
}

async function night(): Promise<V2Layers["night"]> {
  const e = await get<Envelope<{ date?: string; compare_date?: string; globe_texture?: { url?: string } }>>("/layers/night-lights", { width: 2048 });
  const d = e?.data;
  return { date: d?.date || null, compare: d?.compare_date || null, url: web(d?.globe_texture?.url) };
}

async function damage(): Promise<DamageRow[]> {
  type A = { code: string; name: string; category?: string; countries?: string[]; event_time?: string; activation_time?: string; closed?: boolean; lat: number; lon: number; n_aois?: number; n_products?: number };
  const e = await get<Envelope<{ activations?: A[] }>>("/layers/damage-maps", { days: 90, limit: 100 });
  return (e?.data?.activations || [])
    .filter((a) => num(a.lat) != null && num(a.lon) != null)
    .map((a): DamageRow => [a.code, a.name, a.category || "Other", (a.countries || [])[0] || "", minute(a.event_time), minute(a.activation_time), !!a.closed, a.lat, a.lon, a.n_aois || 1, a.n_products || 0]);
}

// 나라 이름은 화면 언어로 (iso2 가 있으면 브라우저 내장 이름, 없으면 서버가 준 영어 이름)
const place = (iso2: string | undefined, name: string, lang: Lang) => (iso2 && /^[A-Z]{2}$/.test(iso2) ? getCountryName(iso2, lang) || name : name);

async function displaced(lang: Lang): Promise<V2Layers["displaced"]> {
  type C = { iso3?: string; iso2?: string; name: string; lat: number | null; lon: number | null; refugees?: number; asylum_seekers?: number; idps?: number; other_protection?: number; total?: number };
  const one = async (view: "origin" | "asylum") => {
    const e = await get<Envelope<{ year?: number; countries?: C[] }>>("/layers/displacement", { view });
    const rows = (e?.data?.countries || [])
      .filter((c) => num(c.lat) != null && num(c.lon) != null && (c.total || 0) > 0)
      .sort((a, b) => (b.total || 0) - (a.total || 0))
      .slice(0, 24)
      .map((c): DisplacedRow => [c.iso3 || c.iso2 || c.name, place(c.iso2, c.name, lang), c.lat as number, c.lon as number, c.refugees || 0, c.asylum_seekers || 0, c.idps || 0, c.other_protection || 0, c.total || 0]);
    return { year: e?.data?.year ?? null, rows };
  };
  const [o, a] = await Promise.all([one("origin"), one("asylum")]);
  return { year: o.year ?? a.year, origin: o.rows, asylum: a.rows };
}

async function airspace(lang: Lang): Promise<AirspaceRow[]> {
  type W = { id: string | number; name: string; countries?: { name: string; iso2?: string; lat?: number; lon?: number }[]; lat: number; lon: number; issued?: string; valid_until?: string; updated_at?: string };
  const e = await get<Envelope<{ warnings?: W[] }>>("/layers/airspace-warnings");
  return (e?.data?.warnings || [])
    .filter((w) => num(w.lat) != null && num(w.lon) != null)
    .map((w): AirspaceRow => {
      const cs = w.countries || [];
      // EASA 가 좌표를 안 주면 서버가 첫 나라 대표 좌표를 넣는다(docs/layers-api.md)
      const est = !!cs[0] && cs[0].lat === w.lat && cs[0].lon === w.lon;
      // "Airspace of Syria" 의 나라 이름만 화면 언어로 바꾼다. 나머지 말은 시안 사전(패턴 ^Airspace of (.+)$)이 옮긴다
      const name = cs.length === 1 && cs[0].iso2 ? w.name.replace(cs[0].name, place(cs[0].iso2, cs[0].name, lang)) : w.name;
      return [String(w.id), name, cs.map((c) => place(c.iso2, c.name, lang)).join(", "), w.lat, w.lon, day(w.issued), day(w.valid_until), day(w.updated_at) || null, est];
    });
}

interface GeoPoints {
  features?: { geometry?: { coordinates?: [number, number] }; properties?: { intensity?: number; raw_value?: number; country_code?: string; metadata?: Record<string, unknown> } }[];
}

async function fires(): Promise<V2Layers["fires"]> {
  const g = await get<GeoPoints>("/signals/firms", { hours: 24 }, true);
  const f = g?.features || [];
  const pts = f
    .map((x): FirePoint | null => {
      const [lon, lat] = x.geometry?.coordinates || [NaN, NaN];
      const frp = num(x.properties?.raw_value) ?? num(x.properties?.metadata?.frp) ?? 1;
      return Number.isFinite(lat) && Number.isFinite(lon) ? [Math.round(lat * 100) / 100, Math.round(lon * 100) / 100, frp] : null;
    })
    .filter((p): p is FirePoint => !!p)
    .sort((a, b) => b[2] - a[2])
    .slice(0, 1500);
  return { n: f.length, pts };
}

// 인터넷 끊김(IODA)은 상업 이용 약관을 확인하기 전까지 시안에서 숨김(시안의 IODA_OK=false).
// 시안에서 켤 때 이 값도 같이 true 로 바꾼다. 꺼져 있으면 서버에 묻지 않는다.
const IODA_ON = false;

async function outage(lang: Lang): Promise<OutageRow[]> {
  if (!IODA_ON) return [];
  // 수집기가 48시간 뒤 지우고, 시안도 "48 h" 로 보여 준다
  const g = await get<GeoPoints>("/signals/outage", { hours: 48 }, true);
  const by = new Map<string, { lat: number; lon: number; n: number; top: number; sig: Set<string> }>();
  for (const x of g?.features || []) {
    const cc = x.properties?.country_code;
    const [lon, lat] = x.geometry?.coordinates || [NaN, NaN];
    if (!cc || !Number.isFinite(lat) || !Number.isFinite(lon)) continue;
    const o = by.get(cc) || { lat, lon, n: 0, top: 0, sig: new Set<string>() };
    o.n++;
    o.top = Math.max(o.top, num(x.properties?.intensity) ?? 0);
    const ds = String(x.properties?.metadata?.datasource || "");
    if (/bgp/i.test(ds)) o.sig.add("bgp");
    else if (/ping/i.test(ds)) o.sig.add("ping");
    by.set(cc, o);
  }
  return [...by.entries()]
    .map(([cc, o]): OutageRow => [cc, getCountryName(cc, lang) || cc, o.lat, o.lon, o.n, 6 + 4 * Math.max(0, Math.min(1, o.top)), [...o.sig]])
    .sort((a, b) => b[5] - a[5]);
}

/** 아무것도 못 받았을 때 (시작이 늦어질 때 V2App 이 쓴다) */
export const emptyLayers = (): V2Layers => ({
  live: true, asOf: new Date().toISOString(), night: { date: null, compare: null }, damage: [],
  displaced: { year: null, origin: [], asylum: [] }, airspace: [], fires: { n: 0, pts: [] }, outage: [],
});

/** 시작할 때 부른다. 실패한 레이어는 비어 있고, 전체가 실패해도 throw 하지 않는다. */
export async function loadLayers(lang: Lang): Promise<V2Layers> {
  const [n, dm, dp, as, fr, ou] = await Promise.all([night(), damage(), displaced(lang), airspace(lang), fires(), outage(lang)]);
  return { live: true, asOf: new Date().toISOString(), night: n, damage: dm, displaced: dp, airspace: as, fires: fr, outage: ou };
}
