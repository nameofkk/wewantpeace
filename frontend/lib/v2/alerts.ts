/**
 * /v2 콘솔의 알림·메일 스위치를 계정 설정에 잇는다. bridge.ts 위에 얹는 층이라
 * bridge.ts 의 함수는 그대로 두고, 필요한 것만 감싸서 window.WWP_API 에 더한다 (V2App.tsx 의 withAlerts).
 *
 * 시안(public/v2/app.js)이 쓰는 것
 *   onAlerts(fn)      로그인된 상태가 확인될 때마다 fn(현재 설정) 을 불러 콘솔 스위치를 맞춘다
 *   alerts()          현재 설정 읽기
 *   setAlerts(patch)  스위치를 바꿀 때마다 저장. 실패하면 시안이 스위치를 되돌린다
 *
 * 서버에 저장되는 곳
 *   verified·fast  팔로우한 나라마다 저장되는 값(/me/areas 의 notify_verified·notify_fast).
 *                  콘솔 스위치는 하나라서 팔로우한 모든 나라에 같은 값을 쓴다.
 *                  팔로우한 나라가 없으면 이 기기에 기본값으로 두었다가 다음 팔로우 때 그 값으로 등록한다.
 *   quiet          조용한 시간 23:00~07:00 (시안 문구 그대로), 이 기기의 시간대로 저장. Pro 이상
 *   hide           주제 숨기기. 서버는 "받을 주제" 목록(topics, 비어 있으면 전부)을 저장하므로
 *                  숨긴 주제를 뺀 목록으로 바꿔 저장한다. 시안에 칩이 없는 주제는 서버 값을 그대로 둔다
 *   weekly         주간 브리핑 메일 = 마케팅 수신 동의(marketing_agreed_at)
 *
 * 알림(verified·fast)을 켜면 이 기기의 푸시 권한을 묻고 토큰을 서버에 등록한다.
 * 브라우저는 누른 직후에만 권한 창을 띄워 주므로, setAlerts 는 기다리는 일 없이 먼저 권한부터 묻는다.
 */
import { call, ok, fail, type V2Api, type V2Result, type V2Session } from "./bridge";
import { requestAndGetFCMToken, isPushSupported, getStoredFCMToken } from "@/lib/fcm";

/** 서버가 아는 주제 전부 (worker/processor/normalizer.py 의 _VALID_TOPICS 중 사용자가 고를 수 있는 것) */
export const TOPICS = ["conflict", "terror", "coup", "sanctions", "cyber", "protest", "diplomacy", "maritime", "disaster", "health"];
const QUIET = { start: "23:00", end: "07:00" };

/** on: 이 기기로 알림이 온다 · off: 아직 허락 전 · blocked: 브라우저에서 막음 · unsupported: 이 브라우저는 알림을 못 띄움 */
export type V2Push = "on" | "off" | "blocked" | "unsupported";

export interface V2Alerts {
  verified: boolean;
  fast: boolean;
  quiet: boolean;
  hidden: string[]; // 숨긴 주제 (TOPICS 중)
  weekly: boolean;
  push: V2Push;
}

export interface V2AlertPatch {
  verified?: boolean;
  fast?: boolean;
  quiet?: boolean;
  hide?: Record<string, boolean>; // 주제별로 참 = 숨김, 거짓 = 다시 받기. 적지 않은 주제는 그대로
  weekly?: boolean;
}

interface AreaOut {
  id: number;
  area_type: string;
  country_code: string | null;
  notify_verified: boolean;
  notify_fast: boolean;
  is_active: boolean;
}
interface PrefsOut {
  topics: string[];
  quiet_hours_start: string | null;
  quiet_hours_end: string | null;
}

/* ── 이 기기의 기본값 (팔로우한 나라가 없을 때) ─────────────── */

const LANES_KEY = "wwp_v2_alert_lanes";
let lanes = { verified: true, fast: false };
try {
  const saved = typeof window !== "undefined" ? JSON.parse(localStorage.getItem(LANES_KEY) || "null") : null;
  if (saved && typeof saved.verified === "boolean" && typeof saved.fast === "boolean") lanes = saved;
} catch {
  /* 저장소를 못 쓰면 기본값 */
}
function keepLanes(next: typeof lanes) {
  lanes = next;
  try {
    localStorage.setItem(LANES_KEY, JSON.stringify(next));
  } catch {
    /* 무시 */
  }
}

/* ── 푸시 권한·토큰 ─────────────────────────────────────── */

const isNative = () => typeof window !== "undefined" && !!(window.__REACT_NATIVE__ || window.ReactNativeWebView);

function pushState(): V2Push {
  if (isNative()) return getStoredFCMToken() ? "on" : "off";
  if (!isPushSupported()) return "unsupported";
  if (Notification.permission === "denied") return "blocked";
  return Notification.permission === "granted" && getStoredFCMToken() ? "on" : "off";
}

let pushing: Promise<V2Push> | null = null;
/** 권한을 묻고(이미 허락했으면 묻지 않음) 받은 토큰을 서버에 등록. 꼭 누름 처리 안에서 바로 부를 것 */
function ensurePush(): Promise<V2Push> {
  const now = pushState();
  if (now !== "off") return Promise.resolve(now);
  if (pushing) return pushing;
  const asked = requestAndGetFCMToken(); // 여기서 바로 권한 창이 뜬다 (await 전에 불러야 함)
  pushing = (async () => {
    try {
      const token = await asked;
      if (!token) return pushState() === "blocked" ? "blocked" : "off";
      const platform = isNative() ? (window.__NATIVE_PLATFORM__ === "ios" ? "ios" : "android") : "web";
      const r = await call("/me/push-tokens", { method: "POST", auth: true, body: { fcm_token: token, platform } });
      return r.ok ? "on" : "off";
    } catch {
      return "off";
    } finally {
      pushing = null;
    }
  })();
  return pushing;
}

/* ── 읽기 ───────────────────────────────────────────────── */

const countryAreas = (all: AreaOut[]) => all.filter((a) => a.area_type === "country" && a.is_active);
const hiddenOf = (topics: string[] | null | undefined) => (topics && topics.length ? TOPICS.filter((t) => !topics.includes(t)) : []);

let lastTopics: string[] = [];

async function alerts(weekly?: boolean): Promise<V2Result<V2Alerts>> {
  const [areas, prefs, me] = await Promise.all([
    call<AreaOut[]>("/me/areas", { auth: true }),
    call<PrefsOut>("/me/preferences", { auth: true }),
    weekly === undefined ? call<{ marketing_agreed_at?: string | null }>("/me", { auth: true }) : Promise.resolve(null),
  ]);
  if (!areas.ok) return areas;
  if (!prefs.ok) return prefs;
  const mine = countryAreas(areas.data);
  if (mine.length) keepLanes({ verified: mine.some((a) => a.notify_verified), fast: mine.some((a) => a.notify_fast) });
  lastTopics = prefs.data.topics || [];
  return ok({
    ...lanes,
    quiet: !!(prefs.data.quiet_hours_start && prefs.data.quiet_hours_end),
    hidden: hiddenOf(lastTopics),
    weekly: weekly ?? !!(me && me.ok && me.data.marketing_agreed_at),
    push: pushState(),
  });
}

/* ── 저장 ───────────────────────────────────────────────── */

const timezone = () => {
  try {
    return Intl.DateTimeFormat().resolvedOptions().timeZone || "";
  } catch {
    return "";
  }
};

/** 시간대 이름을 서버가 모르면(400) 시간대만 빼고 한 번 더 */
async function savePrefs(body: Record<string, unknown>): Promise<V2Result<PrefsOut>> {
  const r = await call<PrefsOut>("/me/preferences", { method: "PATCH", auth: true, body });
  if (!r.ok && r.code === "invalid" && "timezone" in body) {
    const { timezone: _drop, ...rest } = body;
    void _drop;
    return Object.keys(rest).length ? call<PrefsOut>("/me/preferences", { method: "PATCH", auth: true, body: rest }) : ok(null as unknown as PrefsOut);
  }
  return r;
}

async function saveLanes(p: V2AlertPatch): Promise<V2Result> {
  const next = { verified: p.verified ?? lanes.verified, fast: p.fast ?? lanes.fast };
  const areas = await call<AreaOut[]>("/me/areas", { auth: true });
  if (!areas.ok) return areas;
  // 서버의 수정 API 는 두 값을 늘 함께 받는다 (예전 서버는 빠진 값을 "켜짐"으로 덮었다)
  const rs = await Promise.all(
    countryAreas(areas.data).map((a) =>
      call(`/me/areas/${a.id}`, {
        method: "PATCH",
        auth: true,
        body: { notify_verified: p.verified ?? a.notify_verified, notify_fast: p.fast ?? a.notify_fast },
      }),
    ),
  );
  const bad = rs.find((r) => !r.ok);
  if (bad) return bad;
  keepLanes(next);
  return ok(null);
}

function topicsAfter(hide: Record<string, boolean>): string[] | null {
  const keep = new Set(lastTopics.length ? lastTopics : TOPICS);
  for (const [t, h] of Object.entries(hide)) {
    if (!TOPICS.includes(t)) continue;
    if (h) keep.delete(t);
    else keep.add(t);
  }
  if (!keep.size) return null; // 빈 목록은 서버에서 "전부"라서 전부 숨길 수는 없다
  return keep.size === TOPICS.length ? [] : TOPICS.filter((t) => keep.has(t));
}

async function setAlerts(patch: V2AlertPatch): Promise<V2Result<{ push: V2Push | null }>> {
  // 권한 창은 누른 직후에만 뜨므로 다른 일보다 먼저
  const pushP = patch.verified === true || patch.fast === true ? ensurePush() : null;

  const jobs: Promise<V2Result<unknown>>[] = [];
  if (patch.verified !== undefined || patch.fast !== undefined) jobs.push(saveLanes(patch));

  const prefs: Record<string, unknown> = {};
  if (patch.quiet !== undefined)
    Object.assign(
      prefs,
      patch.quiet
        ? { quiet_hours_start: QUIET.start, quiet_hours_end: QUIET.end, ...(timezone() ? { timezone: timezone() } : {}) }
        : { quiet_hours_start: "", quiet_hours_end: "" },
    );
  if (patch.hide) {
    const topics = topicsAfter(patch.hide);
    if (!topics) return fail("invalid");
    prefs.topics = topics;
  }
  if (Object.keys(prefs).length)
    jobs.push(
      savePrefs(prefs).then((r) => {
        if (r.ok && r.data && Array.isArray(r.data.topics)) lastTopics = r.data.topics;
        return r;
      }),
    );

  if (patch.weekly !== undefined)
    jobs.push(call("/me", { method: "PATCH", auth: true, body: { marketing_agreed_at: patch.weekly ? "now" : "" } }));

  const rs = await Promise.all(jobs);
  const bad = rs.find((r) => !r.ok);
  if (bad && !bad.ok) return bad;
  return ok({ push: pushP ? await pushP : null });
}

/* ── 로그인될 때마다: 콘솔 맞추기 + 이 기기의 언어·시간대 한 번 맞추기 ── */

let listener: ((a: V2Alerts) => void) | null = null;
function onAlerts(fn: (a: V2Alerts) => void) {
  listener = fn;
}

const synced = new Set<string>();
/** 서버 기본값이 Asia/Seoul 이라 조용한 시간이 어긋난다. 계정마다 이 기기에서 한 번만.
 *  언어는 여기서 보내지 않는다: AccountLangSync(app/providers.tsx)가 10개 언어 기준으로
 *  직접 고른 언어(chosen)와 기기 언어(device)를 구분해 저장한다 (여기서 ko/en 을 보내면 고른 언어를 덮는다) */
function syncDevice(s: V2Session) {
  const who = s.user?.email || s.user?.nickname;
  if (!who || synced.has(who)) return;
  synced.add(who);
  const key = `wwp_prefs_synced_v1:${who}`;
  try {
    if (localStorage.getItem(key)) return;
  } catch {
    return;
  }
  const tz = timezone();
  if (!tz) return;
  void savePrefs({ timezone: tz }).then((r) => {
    if (!r.ok) return;
    try {
      localStorage.setItem(key, "1");
    } catch {
      /* 무시 */
    }
  });
}

function afterSession(r: V2Result<V2Session>): V2Result<V2Session> {
  if (r.ok && r.data.user && !r.data.needsProfile) {
    syncDevice(r.data);
    if (listener) {
      const fn = listener;
      void alerts(r.data.marketing).then((a) => {
        if (a.ok) fn(a.data);
      });
    }
  }
  return r;
}

/** bridge 의 WWP_API 에 알림 설정을 더한다. 로그인 결과를 돌려주는 함수는 감싸서 콘솔을 맞춘다 */
export function withAlerts(base: V2Api) {
  return {
    ...base,
    session: () => base.session().then(afterSession),
    signIn: (provider: Parameters<V2Api["signIn"]>[0]) => base.signIn(provider).then(afterSession),
    emailSignIn: (email: string, password: string) => base.emailSignIn(email, password).then(afterSession),
    register: (...a: Parameters<V2Api["register"]>) => base.register(...a).then(afterSession),
    // 새로 팔로우하는 나라도 콘솔의 Verified·Fast 값을 따른다 (시안이 따로 정해 주면 그 값)
    follow: (cc: string, opts: { fast?: boolean; verified?: boolean } = {}) =>
      base.follow(cc, { verified: lanes.verified, fast: lanes.fast, ...opts }),
    alerts: () => alerts(),
    setAlerts,
    onAlerts,
  };
}
export type V2ApiWithAlerts = ReturnType<typeof withAlerts>;
