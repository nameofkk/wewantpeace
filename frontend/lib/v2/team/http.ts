/**
 * 팀원 서버 기능(PR #20~#29)을 /v2 화면에서 부를 때 쓰는 작은 fetch 도우미.
 *
 * - 절대 throw 하지 않는다. 결과는 { ok:true, data } 또는 { ok:false, status, missing }.
 * - missing: 서버에 그 길(엔드포인트)이 아직 없다는 뜻 (FastAPI 기본 404 "Not Found").
 *   팀원 PR 이 main 에 합쳐져 배포되기 전에는 이 값이 참이고, 화면은 원래 시안 동작을 그대로 둔다.
 * - 로그인 토큰은 lib/auth 에서 받는다. 개발용 X-Dev-UID 도 bridge.ts 와 같은 방식으로 붙인다.
 */
import { API_BASE } from "@/lib/api";

export type Got<T> =
  | { ok: true; data: T }
  | { ok: false; status: number; missing: boolean; code?: string; detail?: unknown };

export interface ReqOpts {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  body?: unknown;
  query?: Record<string, string | number | undefined | null>;
  /** true: 로그인 필요 (토큰 없으면 부르지 않고 status 401) · false: 토큰 안 붙임 · 생략: 있으면 붙임 */
  auth?: boolean;
  timeoutMs?: number;
}

export async function idToken(force = false): Promise<string | null> {
  try {
    const a = await import("@/lib/auth");
    await a.waitForAuth();
    return await a.getIdToken(force);
  } catch {
    return null;
  }
}

function devUid(): string | null {
  try {
    return typeof window !== "undefined" ? localStorage.getItem("dev_uid") : null;
  } catch {
    return null;
  }
}

/** 로그인해 있는지 (토큰을 받을 수 있는지) */
export async function signedIn(): Promise<boolean> {
  return !!devUid() || !!(await idToken());
}

function errCode(body: unknown): string | undefined {
  const d = (body as { detail?: unknown })?.detail;
  if (typeof d === "string") return d;
  if (d && typeof d === "object" && "code" in d) return String((d as { code: unknown }).code);
  return undefined;
}

export async function req<T>(path: string, o: ReqOpts = {}): Promise<Got<T>> {
  let url: URL;
  try {
    url = new URL(`${API_BASE}${path}`);
  } catch {
    return { ok: false, status: 0, missing: false };
  }
  for (const [k, v] of Object.entries(o.query || {})) {
    if (v !== undefined && v !== null && v !== "") url.searchParams.set(k, String(v));
  }
  const headers: Record<string, string> = {};
  if (o.body !== undefined) headers["Content-Type"] = "application/json";
  if (o.auth !== false) {
    const dev = devUid();
    if (dev) headers["X-Dev-UID"] = dev;
    else {
      const tok = await idToken();
      if (tok) headers.Authorization = `Bearer ${tok}`;
    }
    if (o.auth === true && !headers.Authorization && !headers["X-Dev-UID"]) {
      return { ok: false, status: 401, missing: false, code: "auth" };
    }
  }

  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), o.timeoutMs ?? 12000);
  try {
    const send = () =>
      fetch(url.toString(), {
        method: o.method || "GET",
        headers,
        body: o.body === undefined ? undefined : JSON.stringify(o.body),
        signal: ctl.signal,
      });
    let res = await send();
    // 토큰이 막 만료된 경우 한 번만 새로 받아 다시
    if (res.status === 401 && headers.Authorization) {
      const fresh = await idToken(true);
      if (fresh) {
        headers.Authorization = `Bearer ${fresh}`;
        res = await send();
      }
    }
    const body: unknown = res.status === 204 ? null : await res.json().catch(() => null);
    if (!res.ok) {
      const code = errCode(body);
      const missing = res.status === 404 && (!code || code === "Not Found");
      return { ok: false, status: res.status, missing, code, detail: (body as { detail?: unknown })?.detail };
    }
    return { ok: true, data: body as T };
  } catch {
    return { ok: false, status: 0, missing: false, code: "network" };
  } finally {
    clearTimeout(timer);
  }
}

/** 읽기 전용: 실패하면(없거나 오류) null */
export async function getOrNull<T>(path: string, o: ReqOpts = {}): Promise<T | null> {
  const r = await req<T>(path, o);
  return r.ok ? r.data : null;
}
