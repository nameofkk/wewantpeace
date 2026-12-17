/**
 * 요금제 개편(PRD 2026-12-14) 화면 연결.
 *
 * - 결제 단계 기록: 로그인 전에도 보낸다. 브라우저마다 세션 id(localStorage wwp_session_id) 하나로 묶는다.
 * - 로그인 뒤 결제 이어가기: 로그인 안 한 사람이 요금제를 누르면 고른 요금제·주기를 30분 동안 기억했다가
 *   로그인(구글·애플·이메일·가입)이 끝나면 그 결제를 바로 다시 연다 (bridge.ts resumePendingCheckout).
 * - 새 서버 기능 묶음: 시안(app.js)은 window.WWP_API.pricing.* 로 부른다. 화면 모양은 디자인 세션 몫이라
 *   여기에는 동작만 둔다. 무엇을 어디에 그릴지는 docs/design-handoff-pricing-1214.md.
 * - 절대 throw 하지 않는다. 결과는 lib/v2/team/http.ts 의 { ok, data } / { ok:false, status, code }.
 */
import { req, type Got } from "@/lib/v2/team/http";

/* ── 세션 id ─────────────────────────────────────────────── */

const SID_KEY = "wwp_session_id";

export function sessionId(): string {
  try {
    let v = localStorage.getItem(SID_KEY);
    if (!v || v.length > 64) {
      v = (crypto as Crypto & { randomUUID?: () => string }).randomUUID?.() || `s${Date.now()}${Math.random().toString(36).slice(2, 10)}`;
      localStorage.setItem(SID_KEY, v);
    }
    return v;
  } catch {
    return "";
  }
}

/* ── 결제 단계 기록 ──────────────────────────────────────── */

/** 서버 services/paywall.py ACTIONS 와 같은 이름 */
export type PaywallAction =
  | "shown"
  | "click"
  | "login_required"
  | "resume"
  | "trial"
  | "checkout_open"
  | "checkout_close"
  | "purchase"
  | "business_click"
  | "business_view"
  | "inquiry";

export function logPaywall(action: PaywallAction, trigger: string, extra: { plan?: string; source?: string; meta?: Record<string, unknown> } = {}): void {
  // 기록 실패가 화면을 막으면 안 되므로 기다리지 않는다
  void req("/me/paywall-event", {
    method: "POST",
    body: { action, trigger: trigger || "unknown", plan: extra.plan, source: extra.source || "v2", session_id: sessionId() || undefined, meta: extra.meta },
    timeoutMs: 6000,
  });
}

let plansWatched = false;
let lastShownAt = 0;
/**
 * 요금제 화면이 열린 것(shown)을 기록한다. 시안은 #plans 주소로 요금제 창을 열어서(app.js ovRoute)
 * 시안 코드를 고치지 않고 주소 바뀜만 본다. 직전 화면 이름을 meta.from 에 남기고, 30초 안에 다시 열면 한 번만 센다.
 */
export function watchPlansView(): void {
  if (plansWatched || typeof window === "undefined") return;
  plansWatched = true;
  const seen = (from: string) => {
    if (location.hash !== "#plans" || Date.now() - lastShownAt < 30_000) return;
    lastShownAt = Date.now();
    logPaywall("shown", "plans", { meta: { from: from || "direct" } });
  };
  window.addEventListener("hashchange", (e) => {
    let from = "";
    try {
      from = new URL(e.oldURL).hash.slice(1).slice(0, 32);
    } catch {
      /* 이전 주소를 못 읽으면 direct */
    }
    seen(from);
  });
  seen("direct");
}

/* ── 로그인 뒤 결제 이어가기 ─────────────────────────────── */

const PENDING_KEY = "wwp_pending_checkout";
const PENDING_TTL_MS = 30 * 60 * 1000;

export interface PendingCheckout {
  plan: "pro" | "travel_pass";
  cycle: "m" | "y" | "l";
  trigger: string;
  at: number;
}

export function savePendingCheckout(p: Omit<PendingCheckout, "at">): void {
  try {
    sessionStorage.setItem(PENDING_KEY, JSON.stringify({ ...p, at: Date.now() }));
  } catch {
    /* 저장 못 하면 이어가기만 빠진다 */
  }
}

/** 기억해 둔 결제를 꺼낸다(꺼내면 지운다). 30분이 지났으면 없음 */
export function takePendingCheckout(): PendingCheckout | null {
  try {
    const raw = sessionStorage.getItem(PENDING_KEY);
    sessionStorage.removeItem(PENDING_KEY);
    if (!raw) return null;
    const p = JSON.parse(raw) as PendingCheckout;
    if (!p || Date.now() - p.at > PENDING_TTL_MS) return null;
    if (p.plan !== "pro" && p.plan !== "travel_pass") return null;
    if (!["m", "y", "l"].includes(p.cycle)) return null;
    return p;
  } catch {
    return null;
  }
}

export function hasPendingCheckout(): boolean {
  try {
    return !!sessionStorage.getItem(PENDING_KEY);
  } catch {
    return false;
  }
}

/* ── 서버 기능 묶음 ──────────────────────────────────────── */

export interface City {
  geonameid: number;
  name: string;
  asciiname: string;
  country_code: string;
  admin1: string;
  lat: number;
  lon: number;
  population: number;
}

export type Frequency = "instant" | "daily" | "weekly";

async function downloadCsv(days: number, country?: string): Promise<Got<{ filename: string }>> {
  const { API_BASE } = await import("@/lib/api");
  const { idToken } = await import("@/lib/v2/team/http");
  const tok = await idToken();
  const dev = typeof window !== "undefined" ? localStorage.getItem("dev_uid") : null;
  if (!tok && !dev) return { ok: false, status: 401, missing: false, code: "auth" };
  const url = new URL(`${API_BASE}/business/export/stories.csv`);
  url.searchParams.set("days", String(days));
  if (country) url.searchParams.set("country", country);
  try {
    const res = await fetch(url.toString(), { headers: dev ? { "X-Dev-UID": dev } : { Authorization: `Bearer ${tok}` } });
    if (!res.ok) {
      const body = await res.json().catch(() => null);
      const d = (body as { detail?: { code?: string } })?.detail;
      return { ok: false, status: res.status, missing: res.status === 404, code: typeof d === "object" ? d?.code : undefined, detail: d };
    }
    const blob = await res.blob();
    const cd = res.headers.get("Content-Disposition") || "";
    const filename = /filename="([^"]+)"/.exec(cd)?.[1] || "wewantpeace-stories.csv";
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 10000);
    return { ok: true, data: { filename } };
  } catch {
    return { ok: false, status: 0, missing: false };
  }
}

async function uploadCalendar(file: File): Promise<Got<unknown>> {
  const { API_BASE } = await import("@/lib/api");
  const { idToken } = await import("@/lib/v2/team/http");
  const tok = await idToken();
  const dev = typeof window !== "undefined" ? localStorage.getItem("dev_uid") : null;
  if (!tok && !dev) return { ok: false, status: 401, missing: false, code: "auth" };
  const fd = new FormData();
  fd.append("file", file);
  try {
    const res = await fetch(`${API_BASE}/me/calendar-feeds/upload`, {
      method: "POST",
      headers: dev ? { "X-Dev-UID": dev } : { Authorization: `Bearer ${tok}` },
      body: fd,
    });
    const body = await res.json().catch(() => null);
    if (!res.ok) {
      const d = (body as { detail?: { code?: string } })?.detail;
      return { ok: false, status: res.status, missing: false, code: typeof d === "object" ? d?.code : undefined, detail: d };
    }
    return { ok: true, data: body };
  } catch {
    return { ok: false, status: 0, missing: false };
  }
}

export const pricingApi = {
  sessionId,
  logPaywall,
  /** 요금표 + 요금제별 한도 (GET /plans) */
  plans: () => req<unknown>("/plans", { auth: false }),
  /** 도시 검색 (GeoNames, 출처 표기 attribution 을 화면에 꼭 보여 줄 것) */
  searchPlaces: (q: string, country?: string) =>
    req<{ items: City[]; attribution: string }>("/places/search", { auth: false, query: { q, country } }),
  /** 도시 + 반경 장소 추가. 반경은 25·50·100·200 km. 날짜는 Pro 이상 */
  addPlace: (p: { geonameid: number; radius_km?: 25 | 50 | 100 | 200; starts_on?: string; ends_on?: string; notify_fast?: boolean; label?: string }) =>
    req<unknown>("/me/areas", { method: "POST", auth: true, body: { area_type: "radius", ...p } }),
  updatePlace: (id: number, p: { radius_km?: number; starts_on?: string; ends_on?: string; clear_dates?: boolean; label?: string }) =>
    req<unknown>(`/me/areas/${id}`, { method: "PATCH", auth: true, body: p }),
  places: () => req<unknown[]>("/me/areas", { auth: true }),
  removePlace: (id: number) => req<null>(`/me/areas/${id}`, { method: "DELETE", auth: true }),
  /** 알림 빈도. 무료는 instant 만 (다른 값은 403 PLAN_REQUIRED) */
  setFrequency: (f: Frequency) => req<unknown>("/me/preferences", { method: "PATCH", auth: true, body: { alert_frequency: f } }),

  /* 업무용 */
  businessInfo: () => req<unknown>("/business/info", { auth: false }),
  sendInquiry: (b: {
    email: string;
    use_case: string;
    name?: string;
    company?: string;
    role?: string;
    team_size?: "1-2" | "3-10" | "11-50" | "51+";
    interests?: string[];
    country?: string;
    lang?: string;
    source?: string;
    website?: string; // 숨은 칸: 화면에 보이지 않게 두고 비워 둔다
  }) => req<{ status: string; id?: number }>("/business/inquiries", { method: "POST", body: { ...b, session_id: sessionId() || undefined } }),
  sectors: () =>
    req<{ sectors: string[]; max: number; choices: { key: string; label_en: string; label_ko: string }[] }>("/me/sectors", { auth: true }),
  setSectors: (sectors: string[]) => req<{ sectors: string[]; max: number }>("/me/sectors", { method: "PUT", auth: true, body: { sectors } }),
  mySectors: (lang: string) => req<unknown>("/impact/my-sectors", { auth: true, query: { lang } }),
  downloadCsv,
  apiKeys: () => req<unknown>("/me/api-keys", { auth: true }),
  createApiKey: (name?: string) => req<{ key: string }>("/me/api-keys", { method: "POST", auth: true, body: { name } }),
  revokeApiKey: (id: number) => req<null>(`/me/api-keys/${id}`, { method: "DELETE", auth: true }),
  webhooks: () => req<unknown>("/me/webhooks", { auth: true }),
  addWebhook: (url: string, label?: string) => req<unknown>("/me/webhooks", { method: "POST", auth: true, body: { url, label } }),
  removeWebhook: (id: number) => req<null>(`/me/webhooks/${id}`, { method: "DELETE", auth: true }),
  testWebhook: (id: number) => req<{ status: string }>(`/me/webhooks/${id}/test`, { method: "POST", auth: true }),
  broadcast: (message: string) => req<unknown>("/business/broadcast", { method: "POST", auth: true, body: { message } }),

  /* 안전 연락처·안부 (무료 1명, Pro 5명) · 업무용 팀 받는 사람(kind=team) */
  contacts: () => req<unknown>("/me/contacts", { auth: true }),
  addContact: (email: string, name?: string, kind: "safety" | "team" = "safety") =>
    req<unknown>("/me/contacts", { method: "POST", auth: true, body: { email, name, kind } }),
  removeContact: (id: number) => req<null>(`/me/contacts/${id}`, { method: "DELETE", auth: true }),
  resendContact: (id: number) => req<unknown>(`/me/contacts/${id}/resend`, { method: "POST", auth: true }),
  checkins: () => req<unknown>("/me/checkins", { auth: true }),
  sendCheckin: (status: "safe" | "need_help", note?: string, place_label?: string) =>
    req<unknown>("/me/checkins", { method: "POST", auth: true, body: { status, note, place_label } }),

  /* 그 순간 공유·여행 카드·과거 시각 */
  historyAt: (ts: string, country?: string) => req<unknown>("/history/at", { query: { ts, country } }),
  shareMoment: (b: { ts: string; lat?: number; lon?: number; zoom?: number; story_id?: string; note?: string }) =>
    req<{ slug: string; url: string; globe_url: string }>("/share/moments", { method: "POST", auth: true, body: b }),
  moment: (slug: string) => req<unknown>(`/share/moments/${encodeURIComponent(slug)}`, { auth: false }),
  shareTrip: (areaId: number, showDates = false) =>
    req<{ slug: string; url: string }>(`/me/areas/${areaId}/share`, { method: "POST", auth: true, body: { show_dates: showDates } }),
  unshareTrip: (areaId: number) => req<null>(`/me/areas/${areaId}/share`, { method: "DELETE", auth: true }),
  trip: (slug: string) => req<unknown>(`/share/trips/${encodeURIComponent(slug)}`, { auth: false }),

  /* 캘린더 가져오기 (Pro 3개, 업무용 10개) */
  feeds: () => req<unknown>("/me/calendar-feeds", { auth: true }),
  addFeed: (url: string, label?: string) => req<unknown>("/me/calendar-feeds", { method: "POST", auth: true, body: { url, label } }),
  uploadCalendar,
  syncFeed: (id: number) => req<unknown>(`/me/calendar-feeds/${id}/sync`, { method: "POST", auth: true }),
  removeFeed: (id: number) => req<null>(`/me/calendar-feeds/${id}`, { method: "DELETE", auth: true }),

  /* 출처별 마지막 수집 시각 (방법 페이지) */
  freshness: () => req<unknown>("/sources/freshness", { auth: false }),
};
export type PricingApi = typeof pricingApi;
