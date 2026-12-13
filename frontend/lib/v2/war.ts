/**
 * /v2 지구본의 교전 레이어(Conflict)에 실제 교전 이벤트를 넣는다.
 *
 * - 서버 GET /conflict/events (PR #17). 좌표는 서버가 이미 흐려서 준다(약 55km, 6시간 안은 약 110km).
 *   화면은 받은 좌표를 그대로 쓰고, 정밀 위치처럼 보이지 않게 "약 N km 범위"라고 적는다.
 * - UCDP(사람이 검토한 기록)만 "확인됨". GDELT(기사 자동 분류)는 매체 수와 상관없이 "추정".
 * - 사망자 수는 UCDP 기록에서만 보여 준다.
 * - 서버에 API 가 없거나 실패하면 빈 목록을 준다. 그러면 시안의 예시 사건 대신 "보여 줄 교전 기록이 없다"가 뜬다.
 *   (window.WWP.war 가 아예 없을 때만 시안이 예시 사건을 그린다: 디자인 검토용)
 */
import { API_BASE } from "@/lib/api";
import { getCountryName } from "@/lib/countries";

type Lang = "ko" | "en";

interface ConflictEventOut {
  id: string;
  source: string; // ucdp | gdelt
  event_type: string; // battle | air_strike | shelling | bombing | unconventional | violence_civilians
  occurred_at: string;
  country_code: string | null;
  place_name: string | null;
  lat: number;
  lon: number;
  geo_precision: number; // 1 도시, 2 주·도, 3 나라
  precision_km: number | null;
  origin_lat: number | null;
  origin_lon: number | null;
  origin_estimated: boolean;
  fatalities: number | null;
  source_count: number;
  confidence: number;
  is_estimated: boolean;
  url: string | null;
}

/** 시안 교전 레이어(WE)가 읽는 모양 */
export interface V2WarEvent {
  id: string;
  place: string;
  cc: string;
  area: string;
  prec: "city" | "town" | "region";
  lat: number;
  lon: number;
  t: number;
  ty: string;
  c: boolean;
  basis: "ucdp" | "outlets";
  n: number;
  deaths: number | null;
  src: string;
  why: string;
  tk?: string;
  loc: string;
  foot: string;
  url?: string;
}

// 시안 WTY 의 열쇠로 (없는 유형은 시안에 같이 넣은 bomb·civ·other)
const TYPE: Record<string, string> = {
  battle: "clash",
  air_strike: "air",
  shelling: "shell",
  bombing: "bomb",
  violence_civilians: "civ",
  unconventional: "other",
};

const DAYS = 90;
// 사건 하나마다 지구본 물체를 4개씩 만든다. 휴대폰에서도 버티는 개수로 자른다(가장 최근 것부터).
const LIMIT = 600;

function mapEvent(e: ConflictEventOut, lang: Lang): V2WarEvent | null {
  const t = Date.parse(e.occurred_at);
  if (!Number.isFinite(t) || !Number.isFinite(e.lat) || !Number.isFinite(e.lon)) return null;
  const ko = lang === "ko";
  const cc = (e.country_code || "").toUpperCase();
  const country = (cc && getCountryName(cc, lang)) || cc || (ko ? "알 수 없는 곳" : "Unknown place");
  const reviewed = e.source === "ucdp" && !e.is_estimated;
  const n = Math.max(1, e.source_count || 1);
  const km = e.precision_km ? Math.round(e.precision_km) : 0;
  const deaths = reviewed && e.fatalities != null ? e.fatalities : null;

  const why = reviewed
    ? ko
      ? deaths != null
        ? `UCDP 가 몇 주 뒤 검토해 확인한 사건입니다. 사망자 추정치(최선값)는 ${deaths}명입니다.`
        : "UCDP 가 몇 주 뒤 검토해 확인한 사건입니다."
      : deaths != null
        ? `UCDP confirmed this event weeks later, with a best estimate of ${deaths} ${deaths === 1 ? "death" : "deaths"}.`
        : "UCDP confirmed this event weeks later."
    : ko
      ? `${n}곳의 매체 보도를 기계가 자동으로 분류했습니다. 사람이 검토한 기록(UCDP)이 나오기 전까지는 추정으로 둡니다.`
      : `Sorted automatically from ${n === 1 ? "one outlet's report" : `${n} outlets' reports`}. It stays estimated until a reviewed record (UCDP) confirms it.`;

  const loc = km
    ? ko
      ? `약 ${km}km 범위 (안전을 위해 흐림)`
      : `Within about ${km} km, blurred for safety`
    : e.geo_precision <= 1
      ? ko ? "도시 단위 위치" : "City-level location"
      : ko ? "지역 단위 위치" : "Region only";

  const foot = reviewed
    ? ko ? "UCDP 사건 기록(연구자 검토)." : "From a UCDP event record, reviewed by researchers."
    : ko ? "GDELT 기사 신호를 자동 분류한 추정 사건." : "An estimated event, sorted automatically from GDELT news signals.";

  return {
    id: e.id,
    place: (e.place_name || "").trim() || country,
    cc,
    area: country,
    prec: e.geo_precision <= 1 ? "city" : "region",
    lat: e.lat,
    lon: e.lon,
    t,
    ty: TYPE[e.event_type] || "clash",
    c: reviewed,
    basis: reviewed ? "ucdp" : "outlets",
    n,
    deaths,
    src: "",
    why,
    loc,
    foot,
    url: e.url && /^https?:\/\//i.test(e.url) ? e.url : undefined,
  };
}

/** 실패해도 화면은 떠야 하므로 예외를 밖으로 내지 않는다 */
export async function loadWar(lang: Lang, timeoutMs = 12000): Promise<V2WarEvent[]> {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_BASE}/conflict/events?days=${DAYS}&limit=${LIMIT}`, { signal: ctl.signal });
    if (!res.ok) return [];
    const rows = (await res.json()) as ConflictEventOut[];
    if (!Array.isArray(rows)) return [];
    return rows.map((e) => mapEvent(e, lang)).filter((e): e is V2WarEvent => !!e);
  } catch {
    return [];
  } finally {
    clearTimeout(timer);
  }
}
