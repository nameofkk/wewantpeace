/**
 * /v2 지구본 지도 레이어 데이터: 시안이 부르는 window.WWP_API.layer(id) 를 더한다.
 *
 * 서버 API 모양을 시안이 몰라도 되게, 모든 레이어를 같은 모양으로 바꿔 준다.
 *   { points?: [{lat, lon, v?(0~1 크기), label?}], texture?: 지구 전체 그림 주소, attr: {text, url, terms}, when?, links?, stale, count }
 *
 * - 야간 조명·피해 지도·피란민·분쟁 공역 경고: GET /layers/* (PR #40, docs/layers-api.md). 로그인 없이 열림.
 *   원본 약관상 레이어가 켜져 있는 동안 출처 문구(attr)를 늘 보여야 한다. 문구는 영어 원문 그대로(번역·축약 금지),
 *   약관 주소가 있으면 같이(난민 통계), 야간 조명은 영상 날짜(when), 공역 경고는 경고마다 원문 링크(links).
 * - 위성 열점(FIRMS)·인터넷 단절(IODA): 기존 GET /signals/firms, /signals/outage. Pro 전용(서버가 막음).
 * - 서버에 아직 그 API 가 없으면(배포 전) { ok:false, code:"notfound" }.
 * - 그리는 모양(색·크기)은 시안의 LYS 표에 따로 있다. 디자인 세션이 레이어 시안을 만들면 그 표와 CSS 만 바꾸면 된다.
 */
import { call, fail, ok, type V2Result } from "@/lib/v2/bridge";

type Lang = "ko" | "en";

export type V2LayerId = "night" | "damage" | "displacement" | "airspace" | "fires" | "outage";

export interface V2LayerPoint {
  lat: number;
  lon: number;
  v?: number;
  label?: string;
}

export interface V2LayerData {
  points?: V2LayerPoint[];
  texture?: string;
  attr: { text: string; url?: string; terms?: string };
  /** 영상 날짜 (야간 조명: 하루 영상이라 날짜가 없으면 오해한다) */
  when?: string;
  /** 항목마다 원문 링크 (공역 경고: EASA 경고문) */
  links?: { label: string; url: string }[];
  stale: boolean;
  count: number;
}

interface LayerEnvelope<T> {
  stale?: boolean;
  attribution?: { text?: string; text_ko?: string; url?: string; terms_url?: string };
  data: T;
}

interface GeoJSONPoints {
  features?: { geometry?: { coordinates?: [number, number] }; properties?: { intensity?: number; country_code?: string } }[];
}

const finite = (p: V2LayerPoint) => Number.isFinite(p.lat) && Number.isFinite(p.lon);
const web = (u?: string | null) => (u && /^https?:\/\//.test(u) ? u : undefined);
// 출처 문구는 약관상 영어 원문 그대로 둔다 (docs/layers-api.md "화면 표시 요구사항")
const attrOf = (e: LayerEnvelope<unknown>) => ({
  text: e.attribution?.text || "",
  url: web(e.attribution?.url),
  terms: web(e.attribution?.terms_url),
});

async function envelope<T>(path: string, query?: Record<string, string | number>): Promise<V2Result<LayerEnvelope<T>>> {
  return call<LayerEnvelope<T>>(path, { query, auth: false });
}

async function load(id: V2LayerId, lang: Lang): Promise<V2Result<V2LayerData>> {
  const ko = lang === "ko";
  switch (id) {
    case "night": {
      // 휴대폰도 버티는 2048 폭(약 0.8MB)
      const r = await envelope<{ date?: string; globe_texture?: { url?: string } }>("/layers/night-lights", { width: 2048 });
      if (!r.ok) return r;
      const url = web(r.data.data?.globe_texture?.url);
      if (!url) return fail("server");
      const d = r.data.data?.date ? new Date(`${r.data.data.date}T00:00:00Z`) : null;
      const when = d && !isNaN(+d)
        ? new Intl.DateTimeFormat(ko ? "ko-KR" : "en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }).format(d)
        : undefined;
      return ok({ texture: url, when, attr: attrOf(r.data), stale: !!r.data.stale, count: 1 });
    }
    case "damage": {
      const r = await envelope<{ activations?: { lat: number; lon: number; name: string; category?: string }[] }>(
        "/layers/damage-maps", { days: 90, limit: 100, include_closed: "false" },
      );
      if (!r.ok) return r;
      const points = (r.data.data?.activations || []).map((a) => ({ lat: a.lat, lon: a.lon, label: a.name })).filter(finite);
      return ok({ points, attr: attrOf(r.data), stale: !!r.data.stale, count: points.length });
    }
    case "displacement": {
      const r = await envelope<{ max_total?: number; countries?: { lat: number | null; lon: number | null; name: string; total: number }[] }>(
        "/layers/displacement",
      );
      if (!r.ok) return r;
      const max = r.data.data?.max_total || 1;
      const fmt = new Intl.NumberFormat(ko ? "ko-KR" : "en-US", { notation: "compact", maximumFractionDigits: 1 });
      const points = (r.data.data?.countries || [])
        .filter((c) => c.lat != null && c.lon != null && c.total > 0)
        .map((c) => ({ lat: c.lat as number, lon: c.lon as number, v: Math.sqrt(c.total / max), label: `${c.name}: ${fmt.format(c.total)}` }))
        .filter(finite);
      return ok({ points, attr: attrOf(r.data), stale: !!r.data.stale, count: points.length });
    }
    case "airspace": {
      const r = await envelope<{ warnings?: { lat: number; lon: number; name: string; url?: string }[] }>("/layers/airspace-warnings");
      if (!r.ok) return r;
      const ws = r.data.data?.warnings || [];
      const points = ws.map((w) => ({ lat: w.lat, lon: w.lon, label: w.name })).filter(finite);
      // EASA 약관: 경고마다 원문으로 연결
      const links = ws.flatMap((w) => { const u = web(w.url); return u ? [{ label: w.name, url: u }] : []; });
      return ok({ points, links, attr: attrOf(r.data), stale: !!r.data.stale, count: points.length });
    }
    case "fires":
    case "outage": {
      const r = await call<GeoJSONPoints>(id === "fires" ? "/signals/firms" : "/signals/outage", {
        auth: true, query: { hours: id === "fires" ? 24 : 48 },
      });
      if (!r.ok) return r;
      const points = (r.data.features || [])
        .map((f) => {
          const [lon, lat] = f.geometry?.coordinates || [NaN, NaN];
          const v = f.properties?.intensity;
          return { lat, lon, v: typeof v === "number" ? Math.max(0, Math.min(1, v)) : undefined };
        })
        .filter(finite);
      const attr =
        id === "fires"
          ? { text: ko ? "위성 열점: NASA FIRMS (VIIRS·MODIS)" : "Hotspots: NASA FIRMS (VIIRS, MODIS)", url: "https://firms.modaps.eosdis.nasa.gov/" }
          : { text: ko ? "인터넷 단절: IODA (조지아 공대)" : "Internet outages: IODA (Georgia Tech)", url: "https://ioda.inetintel.cc.gatech.edu/" };
      return ok({ points, attr, stale: false, count: points.length });
    }
  }
}

// 같은 레이어를 껐다 켤 때마다 다시 받지 않게 5분 보관
const CACHE_MS = 5 * 60_000;
const cache = new Map<string, { at: number; r: V2Result<V2LayerData> }>();

export function withLayers<T extends object>(base: T, lang: Lang) {
  return {
    ...base,
    layer: async (id: V2LayerId): Promise<V2Result<V2LayerData>> => {
      const key = `${lang}:${id}`;
      const hit = cache.get(key);
      if (hit && Date.now() - hit.at < CACHE_MS) return hit.r;
      const r = await load(id, lang);
      if (r.ok) cache.set(key, { at: Date.now(), r });
      return r;
    },
  };
}
