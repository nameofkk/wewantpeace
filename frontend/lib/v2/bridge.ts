/**
 * /v2 화면(시안 스크립트 public/v2/app.js)과 실제 기능을 잇는 다리.
 *
 * - 시안은 window.WWP_API 가 있으면 이것을 부르고, 없으면(시안 단독 실행) 예시 동작을 한다.
 * - 모든 함수는 throw 하지 않고 { ok:true, data } 또는 { ok:false, code } 를 돌려준다.
 *   화면 문구는 시안이 code 를 보고 고른다 (한국어·영어 문구를 한곳에서 관리하려고).
 * - 결제·구매 복원은 앱(안드로이드·iOS·토스)마다 방식이 달라서, 웹 결제만 여기서 직접 열고
 *   나머지는 이미 검증된 /upgrade 화면으로 보낸다.
 */
import { API_BASE } from "@/lib/api";
import { matchLang } from "@/lib/languages";
import { trackEvent } from "@/lib/analytics";
import { clearReferral, pendingReferral } from "@/lib/referral-capture";
import { hasPendingCheckout, logPaywall, pricingApi, savePendingCheckout, sessionId, takePendingCheckout, watchPlansView } from "@/lib/v2/pricing";

export type V2Plan = "pro" | "plus" | null;
export type V2Cycle = "m" | "y" | "l";
export type V2Code =
  | "auth" // 로그인 필요
  | "profile" // 로그인은 됐지만 닉네임·생년·약관 등록이 남음
  | "limit" // 팔로우 한도
  | "taken" // 닉네임·이메일 이미 사용 중
  | "age" // 만 14세 미만
  | "consent" // 필수 약관 미동의
  | "password" // 이메일 또는 비밀번호가 틀림
  | "weak" // 비밀번호가 너무 짧음
  | "browser" // 이 브라우저(인앱 브라우저)는 구글 로그인 불가
  | "cancelled" // 사용자가 창을 닫음
  | "notfound" // 대상(소식·구독)이 없음
  | "invalid" // 서버가 입력을 거절
  | "closed" // 새 가입을 잠시 받지 않음 (관리 콘솔 > 설정 > 새 가입 받기 꺼짐, 서버 403 signup_closed)
  | "network" // 연결 실패·시간 초과
  | "server"; // 그 밖의 서버 오류
export type V2Result<T = null> = { ok: true; data: T } | { ok: false; code: V2Code; detail?: string; limit?: number };

export interface V2Session {
  user: { email: string | null; nickname: string | null; provider?: string | null } | null; // provider: password · google · apple · other(카카오·토스)
  needsProfile: boolean;
  plan: V2Plan;
  cycle: V2Cycle | null;
  status: string | null; // active · trial · cancelled · grace_period
  renews: string | null; // 다음 결제일 (ISO)
  ends: string | null; // 해지 후 끝나는 날 (ISO)
  trialEnd: string | null;
  store: string | null; // 결제한 곳: dodopayments · google(서버 android) · apple(서버 ios) · trial · promo:코드
  // 요금제 관리 창이 무엇을 보여 줄지 (2026-12-18): web 웹 정기 결제(해지·해지 취소 가능) · store 앱 스토어 정기 결제(스토어에서 관리) ·
  // lifetime 평생 · trial 카드 없는 7일 체험 · promo 프로모 코드 · pass 여행 패스 · grant 관리자가 켠 등급(결제 없음) · business 업무용 · null 무료
  kind: "web" | "store" | "lifetime" | "trial" | "promo" | "pass" | "grant" | "business" | null;
  until: string | null; // 자동 갱신 없이 끝나는 날 (체험·프로모·패스·해지한 구독, ISO)
  switchTo: V2Cycle | null; // 예약된 결제 주기 변경 (연간 → 월간은 다음 결제일에 바뀐다, 2026-12-18)
  switchAt: string | null; // 그 변경이 일어나는 날 (ISO)
  follows: string[]; // 국가 코드
  marketing: boolean; // 주간 브리핑·소식 메일 수신 동의
  marketingAt: string | null; // 동의한 날 (ISO). 설정 화면에 '동의한 날'로 보여 줍니다 (정보통신망법 제50조)
  platform: string; // web · android-twa · android-native · ios-native · ios-app · toss
  // 요금제 개편(2026-12-14): plan 은 시안 호환용(업무용도 "pro"), 실제 등급은 tier. pass 는 여행 패스(30일, 자동 갱신 없음)
  tier: "free" | "pro" | "business";
  pass: boolean;
}

export interface V2Profile {
  nickname: string;
  birthYear: number;
  terms: boolean;
  privacy: boolean;
  marketing?: boolean;
}

export const MIN_AGE = 14;

export const ok = <T>(data: T): V2Result<T> => ({ ok: true, data });
export const fail = (code: V2Code, extra?: { detail?: string; limit?: number }): V2Result<never> => ({ ok: false, code, ...extra });

const auth = () => import("@/lib/auth");

async function idToken(force = false): Promise<string | null> {
  try {
    const a = await auth();
    await a.waitForAuth();
    return await a.getIdToken(force);
  } catch {
    return null;
  }
}

/** 서버 오류 응답을 화면용 code 로 */
function codeOf(status: number, body: unknown): V2Code {
  if (status === 0) return "network";
  if (status === 401) return "auth";
  if (status === 404) return "notfound";
  if (status === 409) return "taken";
  if (status === 400 || status === 422) return "invalid";
  if (status === 403) {
    const d = (body as { detail?: { error?: string; code?: string } | string })?.detail;
    // 한도(LIMIT_REACHED, 옛 FREE_AREA_LIMIT)와 요금제 부족(PLAN_REQUIRED)은 로그인 문제가 아니라 요금제 안내로
    const c = typeof d === "object" && d ? d.code || d.error || "" : "";
    if (/limit/i.test(c) || c === "PLAN_REQUIRED") return "limit";
    if (c === "signup_closed") return "closed";
    return "auth";
  }
  return "server";
}

function detailText(body: unknown): string | undefined {
  const d = (body as { detail?: unknown })?.detail;
  if (typeof d === "string") return d;
  if (Array.isArray(d)) return d.map((x: { msg?: string }) => x?.msg).filter(Boolean).join(", ");
  if (d && typeof d === "object" && "message" in d) return String((d as { message: unknown }).message);
  return undefined;
}

export interface CallOpts {
  method?: string;
  body?: unknown;
  query?: Record<string, string | number | undefined>;
  auth?: boolean; // 로그인 토큰을 붙일지 (기본: 있으면 붙임)
  token?: string | null; // 이미 받은 토큰 (가입 직후 등)
}

export async function call<T>(path: string, o: CallOpts = {}): Promise<V2Result<T>> {
  const url = new URL(`${API_BASE}${path}`);
  for (const [k, v] of Object.entries(o.query || {})) if (v !== undefined && v !== "") url.searchParams.set(k, String(v));
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  const devUid = typeof window !== "undefined" ? localStorage.getItem("dev_uid") : null;
  const tok = o.token !== undefined ? o.token : o.auth === false ? null : await idToken();
  if (devUid && o.auth !== false) headers["X-Dev-UID"] = devUid;
  else if (tok) headers.Authorization = `Bearer ${tok}`;
  if (o.auth === true && !headers.Authorization && !headers["X-Dev-UID"]) return fail("auth");

  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), 20000);
  try {
    let res = await fetch(url.toString(), {
      method: o.method || "GET",
      headers,
      body: o.body === undefined ? undefined : JSON.stringify(o.body),
      signal: ctl.signal,
    });
    // 토큰이 막 만료된 경우 한 번만 새로 받아 다시 시도
    if (res.status === 401 && headers.Authorization && o.token === undefined) {
      const fresh = await idToken(true);
      if (fresh) {
        headers.Authorization = `Bearer ${fresh}`;
        res = await fetch(url.toString(), {
          method: o.method || "GET",
          headers,
          body: o.body === undefined ? undefined : JSON.stringify(o.body),
          signal: ctl.signal,
        });
      }
    }
    const body = res.status === 204 ? null : await res.json().catch(() => null);
    if (!res.ok) {
      const d = (body as { detail?: { limit?: number } })?.detail;
      return fail(codeOf(res.status, body), {
        detail: detailText(body),
        limit: typeof d === "object" && d && typeof d.limit === "number" ? d.limit : undefined,
      });
    }
    return ok(body as T);
  } catch {
    return fail("network");
  } finally {
    clearTimeout(timer);
  }
}

/** 서버에 그 길(엔드포인트)이 아직 없을 때 (새 기능이 배포 전) — FastAPI 기본 404 */
const routeMissing = (r: V2Result<unknown>) => !r.ok && r.code === "notfound" && (!r.detail || r.detail === "Not Found");

/* ── 플랫폼 ─────────────────────────────────────────────── */

async function platform(): Promise<string> {
  const [{ detectPlatform }, { isTossMiniApp }] = await Promise.all([
    import("@/lib/platform-detect"),
    import("@/lib/platform"),
  ]);
  return isTossMiniApp() ? "toss" : detectPlatform();
}

/** 토스 미니앱 안인지 (빌드 변수 또는 *.tossmini.com 주소) */
const inToss = async () => (await import("@/lib/platform")).isTossMiniApp();

// Pro+ 는 판매 중단(2026-12-14). 남은 Pro+ 는 Pro 와 같은 권한이라 시안에는 "pro" 로 보여 준다. 업무용도 시안 호환으로 "pro"
const PLAN_IN: Record<string, V2Plan> = { pro: "pro", pro_plus: "pro", plus: "pro", business: "pro" };
const TIER_IN: Record<string, "free" | "pro" | "business"> = { pro: "pro", pro_plus: "pro", plus: "pro", business: "business" };
const PASS_INTERVAL = "pass_30d";
const PLAN_OUT: Record<"pro" | "plus", string> = { pro: "pro", plus: "pro_plus" };
const CYCLE_IN: Record<string, V2Cycle> = { monthly: "m", annual: "y", yearly: "y", lifetime: "l" };
const CYCLE_OUT: Record<V2Cycle, string> = { m: "monthly", y: "annual", l: "lifetime" };

/* ── 계정 ───────────────────────────────────────────────── */

// 팔로우 국가 코드 → 서버 행 번호 (팔로우 끊을 때 필요)
const areaIds = new Map<string, number>();

interface MeOut {
  email: string | null;
  nickname: string | null;
  plan: string;
  agreed_terms_at?: string | null;
  marketing_agreed_at?: string | null;
}
interface SubOut {
  plan: string;
  status: string;
  admin_granted?: boolean;
  auto_renewing?: boolean | null;
  billing_interval?: string;
  platform?: string;
  next_billing_at?: string | null;
  expires_at?: string | null;
  cancelled_at?: string | null;
  trial_end?: string | null;
  scheduled_interval?: string | null; // 예약된 결제 주기 변경 (monthly)
  scheduled_at?: string | null;
}
interface AreaOut {
  id: number;
  area_type: string;
  country_code: string | null;
  is_active: boolean;
}

/* ── 운영 스위치 (관리 콘솔 > 설정) ───────────────────────── */

export type SiteConfig = { maintenance_mode: boolean; allow_signup: boolean; notice_banner: string };
let siteCache: { at: number; r: Promise<V2Result<SiteConfig>> } | null = null;

/**
 * GET /public/site-config: 점검 중, 새 가입 받기, 공지 띠. 로그인 없이 읽는다.
 * 첫 화면(V2App)과 캐빈이 거의 같은 때에 읽으므로 30초 동안은 처음 받은 답을 같이 쓴다.
 * fresh 는 점검 화면의 "다시 확인"처럼 지금 값을 꼭 봐야 할 때 (브라우저·중간 캐시도 건너뛴다).
 */
function siteConfig(o: { fresh?: boolean } = {}): Promise<V2Result<SiteConfig>> {
  const now = Date.now();
  if (!o.fresh && siteCache && now - siteCache.at < 30_000) return siteCache.r;
  const r = call<SiteConfig>("/public/site-config", { auth: false, query: o.fresh ? { t: now } : undefined }).then((x) =>
    x.ok
      ? ok({
          maintenance_mode: x.data?.maintenance_mode === true,
          allow_signup: x.data?.allow_signup !== false,
          notice_banner: String(x.data?.notice_banner || "").trim().slice(0, 120),
        })
      : x,
  );
  siteCache = { at: now, r };
  void r.then((x) => {
    if (!x.ok && siteCache?.r === r) siteCache = null; // 실패한 답은 들고 있지 않는다
  });
  return r;
}

async function session(): Promise<V2Result<V2Session>> {
  watchPlansView(); // 요금제 화면 열림 기록 (로그인 전 사람도 센다, 한 번만 설치)
  const plat = await platform();
  const empty: V2Session = {
    user: null,
    needsProfile: false,
    plan: null,
    cycle: null,
    status: null,
    renews: null,
    ends: null,
    trialEnd: null,
    store: null,
    follows: [],
    marketing: false,
    marketingAt: null,
    platform: plat,
    tier: "free",
    pass: false,
    kind: null,
    until: null,
    switchTo: null,
    switchAt: null,
  };
  const tok = await idToken();
  if (!tok && !(typeof window !== "undefined" && localStorage.getItem("dev_uid"))) return ok(empty);

  const me = await call<MeOut>("/me");
  if (!me.ok && me.code === "closed") {
    // 구글·애플·이메일 로그인은 됐지만 새 가입을 막아 우리 계정이 안 만들어졌다.
    // Firebase 에만 로그인된 어중간한 상태로 두지 않고 여기서 로그아웃한다 (캐빈 문구: "여기서 로그아웃했습니다")
    await signOut();
    return me;
  }
  if (!me.ok) {
    // 파이어베이스 로그인은 됐지만 우리 서버에 가입 전
    if (me.code === "notfound" || me.code === "auth") {
      const a = await auth();
      const u = a.getFirebaseAuth()?.currentUser;
      return ok({ ...empty, user: { email: u?.email ?? null, nickname: null }, needsProfile: true });
    }
    return me;
  }
  const fu = (await auth()).getFirebaseAuth()?.currentUser;
  const pid = fu?.providerData[0]?.providerId || "";
  // 토스 로그인은 서버가 만든 커스텀 토큰이라 providerData 가 비고 uid 가 toss: 로 시작한다 (backend routers/auth.py toss-login)
  const provider = pid === "password" ? "password" : pid === "google.com" ? "google" : pid === "apple.com" ? "apple" : fu?.uid?.startsWith("toss:") ? "toss" : fu ? "other" : null;
  const user = { email: me.data.email, nickname: me.data.nickname, provider };
  if (!me.data.nickname || !me.data.agreed_terms_at) return ok({ ...empty, user, needsProfile: true });

  const [sub, areas] = await Promise.all([call<SubOut>("/subscriptions/my"), call<AreaOut[]>("/me/areas")]);
  const s = sub.ok ? sub.data : null;
  areaIds.clear();
  const follows: string[] = [];
  if (areas.ok)
    for (const a of areas.data)
      if (a.area_type === "country" && a.country_code && a.is_active) {
        areaIds.set(a.country_code, a.id);
        follows.push(a.country_code);
      }
  // 권한은 계정의 plan 이 기준 (업무용은 관리자가 켜서 구독 기록이 없을 수 있다)
  const rawPlan = me.data.plan && me.data.plan !== "free" ? me.data.plan : s?.plan || "free";
  const pass = s?.billing_interval === PASS_INTERVAL;
  const live = s && s.status !== "free" ? s : null; // 지금 유효한 구독 행 (없으면 null)
  const subPlat = live?.platform || ""; // 구독 결제 경로 (위의 plat 은 기기 종류)
  const tier = TIER_IN[rawPlan] ?? "free";
  // 돈을 내는 구독(웹·앱 스토어)이 있으면 그걸 먼저 보여 준다: 관리자가 등급을 같이 켰어도 결제는 계속되니 해지할 길이 보여야 한다.
  // 스토어 무료 체험(Play 7일)도 status 가 trial 이지만 끝나면 스토어가 결제하므로 store 로 본다 (카드 없는 체험은 platform "trial")
  const paid = !!live && (subPlat === "dodopayments" || subPlat === "android" || subPlat === "ios");
  const kind: V2Session["kind"] =
    tier === "free"
      ? null
      : tier === "business"
        ? "business"
        : pass
          ? "pass"
          : paid && live.billing_interval === "lifetime"
            ? "lifetime"
            : paid
              ? subPlat === "dodopayments"
                ? "web"
                : "store"
              : s?.admin_granted || !live
                ? "grant"
                : live.status === "trial" || subPlat === "trial"
                  ? "trial"
                  : subPlat.startsWith("promo:")
                    ? "promo"
                    : live.billing_interval === "lifetime"
                      ? "lifetime"
                      : "grant";
  // 자동 갱신 없이 끝나는 구독(체험·프로모·패스·해지함)은 다음 결제일이 없다
  const stops = !!live && (kind === "trial" || kind === "promo" || kind === "pass" || !!live.cancelled_at || live.status === "cancelled");
  const out: V2Session = {
    ...empty,
    user,
    plan: PLAN_IN[rawPlan] ?? null,
    cycle: live?.billing_interval ? CYCLE_IN[live.billing_interval] ?? null : null,
    status: live ? live.status : null,
    renews: stops || kind === "lifetime" ? null : live?.next_billing_at ?? null,
    ends: stops && kind !== "trial" && kind !== "promo" ? live?.expires_at ?? null : null,
    trialEnd: s?.trial_end ?? null,
    // 서버는 앱 결제를 android·ios 로 적는다. 화면(캐빈·/upgrade)은 google·apple 로 읽는다 (예전엔 그대로 넘겨 Play 구독자가 웹 결제처럼 보였다)
    store: subPlat === "android" ? "google" : subPlat === "ios" ? "apple" : subPlat || null,
    follows,
    marketing: !!me.data.marketing_agreed_at,
    marketingAt: me.data.marketing_agreed_at ?? null,
    tier,
    pass,
    kind,
    until: stops ? live?.expires_at ?? live?.trial_end ?? null : null,
    switchTo: live?.scheduled_interval ? CYCLE_IN[live.scheduled_interval] ?? null : null,
    switchAt: live?.scheduled_interval ? live?.scheduled_at ?? null : null,
  };
  scheduleResume();
  return ok(out);
}

/* ── 로그인 뒤 결제 이어가기 (lib/v2/pricing.ts) ─────────── */

let resumeScheduled = false;
/** 로그인 전에 누른 결제가 있으면, 로그인이 끝나 session() 이 사용자를 돌려줄 때 한 번 다시 연다 */
function scheduleResume() {
  if (resumeScheduled || typeof window === "undefined" || !hasPendingCheckout()) return;
  resumeScheduled = true;
  // 로그인 창이 닫히고 화면이 바뀐 다음에 연다
  setTimeout(() => {
    const p = takePendingCheckout();
    resumeScheduled = false;
    if (!p) return;
    logPaywall("resume", p.trigger, { plan: p.plan, meta: { cycle: p.cycle } });
    void (p.plan === "travel_pass" ? buyPass(p.trigger) : checkout("pro", p.cycle, p.trigger));
  }, 500);
}

function firebaseCode(e: unknown): V2Code {
  const c = (e as { code?: string })?.code || "";
  const m = (e as { message?: string })?.message || "";
  if (/popup-closed|cancelled-popup|user-cancel/.test(c)) return "cancelled";
  if (/email-already-in-use|account-exists/.test(c)) return "taken";
  if (/wrong-password|user-not-found|invalid-credential|invalid-login/.test(c)) return "password";
  if (/weak-password/.test(c)) return "weak";
  if (/network/.test(c) || /network/i.test(m)) return "network";
  return "server";
}

/**
 * 구글·애플(토스 미니앱에서는 토스)로 계속하기. 결과의 needsProfile 이 참이면 등록 단계(닉네임·생년·약관)로.
 * 토스: 앱인토스 정책상 미니앱 안 로그인은 토스 로그인만 된다 (lib/v2/toss.ts 가 캐빈 로그인 창에 토스 버튼만 남긴다).
 */
async function signIn(provider: "google" | "apple" | "toss"): Promise<V2Result<V2Session>> {
  try {
    const a = await auth();
    if (provider === "toss") {
      await a.signInWithToss();
    } else if (provider === "google") {
      const { isGoogleOAuthBlocked } = await import("@/lib/browser-detect");
      if (isGoogleOAuthBlocked()) return fail("browser");
      await a.signInWithGoogle();
    } else await a.signInWithApple();
  } catch (e) {
    // 앱(WebView)에서는 리다이렉트로 넘어가므로 여기서 멈춘다
    if ((e as { message?: string })?.message === "redirect") return fail("cancelled");
    return fail(firebaseCode(e));
  }
  const r = await session();
  if (r.ok && !r.data.needsProfile) trackEvent("auth_success", { provider, source: "v2_login" });
  return r;
}

async function emailSignIn(email: string, password: string): Promise<V2Result<V2Session>> {
  try {
    await (await auth()).signInWithEmail(email.trim(), password);
  } catch (e) {
    return fail(firebaseCode(e));
  }
  const r = await session();
  if (r.ok && !r.data.needsProfile) trackEvent("auth_success", { provider: "email", source: "v2_login" });
  return r;
}

/** 이메일로 새 계정. 만든 뒤 등록 단계(register)가 이어진다 */
async function emailSignUp(email: string, password: string): Promise<V2Result<V2Session>> {
  if (password.length < 8) return fail("weak");
  // 새 가입을 막아 두었으면 Firebase 계정을 만들기 전에 멈춘다 (만든 뒤 403 이면 Firebase 쪽에 빈 계정이 남는다).
  // 설정을 못 읽으면 막지 않고 진행한다: 서버가 403 으로 한 번 더 막는다
  const sc = await siteConfig();
  if (sc.ok && sc.data.allow_signup === false) return fail("closed");
  try {
    await (await auth()).createEmailUser(email.trim(), password);
  } catch (e) {
    return fail(firebaseCode(e));
  }
  return session();
}

async function resetPassword(email: string): Promise<V2Result> {
  try {
    await (await auth()).sendPasswordResetEmail(email.trim());
    return ok(null);
  } catch (e) {
    // 없는 이메일이어도 같은 답을 준다 (가입 여부가 드러나지 않게)
    const c = firebaseCode(e);
    return c === "password" ? ok(null) : fail(c);
  }
}

async function checkNickname(nickname: string): Promise<V2Result<{ available: boolean }>> {
  const n = nickname.trim();
  if (n.length < 2) return fail("invalid");
  return call<{ available: boolean }>("/auth/check-nickname", { query: { nickname: n }, auth: false });
}

/** 가입 마무리: 닉네임·생년·약관 동의. 기기에서 고른 나라도 함께 올린다 */
async function register(p: V2Profile, countries: string[] = []): Promise<V2Result<V2Session>> {
  if (!p.terms || !p.privacy) return fail("consent");
  const year = new Date().getFullYear();
  if (!Number.isInteger(p.birthYear) || p.birthYear > year - MIN_AGE) return fail("age");
  if (p.birthYear < year - 100) return fail("invalid");
  const a = await auth();
  const u = a.getFirebaseAuth()?.currentUser;
  const tok = await idToken();
  if (!u || !tok) return fail("auth");
  const r = await call("/auth/register", {
    method: "POST",
    auth: false,
    body: {
      firebase_token: tok,
      nickname: p.nickname.trim(),
      birth_year: p.birthYear,
      agreed_terms: p.terms,
      agreed_privacy: p.privacy,
      marketing_agreed: !!p.marketing,
      display_name: u.displayName || undefined,
      email: u.email || undefined,
      referral_code: pendingReferral(), // 초대 링크(?ref=)로 들어왔으면 (lib/referral-capture.ts)
    },
  });
  if (!r.ok) return r.detail && /nickname|닉네임/i.test(r.detail) ? fail("taken", { detail: r.detail }) : r;
  trackEvent("auth_success", { provider: u.providerData[0]?.providerId || "email", source: "v2_register" });
  clearReferral();
  for (const cc of countries.slice(0, 2)) await follow(cc);
  return session();
}

async function signOut(): Promise<V2Result> {
  try {
    await (await auth()).signOut();
  } catch {
    /* 이미 나가 있으면 그대로 */
  }
  areaIds.clear();
  return ok(null);
}

/* ── 계정 삭제 ───────────────────────────────────────────── */

/**
 * 계정 삭제 (Google Play·App Store 정책: 앱 안에서 찾기 쉽게).
 * 이메일 계정은 비밀번호로 한 번 더 확인한다(창이 뜨지 않아 앱 WebView 에서도 됨).
 * 구글·애플·카카오·토스 계정은 다시 로그인 창을 띄우지 않는다 — 앱에서는 리다이렉트라 흐름이 끊기고,
 * 서버가 관리자 권한으로 지우므로 최근 로그인이 필요 없다. 화면이 "되돌릴 수 없음" 확인을 받는다.
 * 서버 DELETE /auth/account: 개인정보 익명화, 기기 토큰·관심 지역 삭제, Firebase 사용자 삭제.
 * 스토어 구독은 이걸로 끝나지 않는다(화면이 먼저 안내).
 */
async function deleteAccount(o: { password?: string | null } = {}): Promise<V2Result> {
  if (o.password) {
    try {
      const a = await auth();
      const u = a.getFirebaseAuth()?.currentUser;
      if (!u?.email) return fail("auth");
      const fb = await import("firebase/auth");
      await fb.reauthenticateWithCredential(u, fb.EmailAuthProvider.credential(u.email, o.password));
    } catch (e) {
      return fail(firebaseCode(e));
    }
  }
  // 웹 결제 구독은 계정을 지우면서 같이 해지한다 (Medium·Notion 처럼). 활성 구독이 없으면 404 라 그냥 넘어간다.
  // 스토어(Google Play·App Store) 구독은 서버가 store_cancel_required 를 돌려주고 아무것도 바꾸지 않는다: 화면에서 스토어 해지를 먼저 안내한다.
  // 서버의 /subscriptions/cancel 은 Dodo 자동 결제도 멈춘다(PR #24, 2026-12-12). 평생 이용권은 409 라 그대로 지운다.
  const c = await call<{ status?: string }>("/subscriptions/cancel", { method: "POST", auth: true, body: { reason: "account_deleted" } });
  if (!c.ok && c.code !== "notfound" && c.code !== "taken") return c;
  const r = await call<null>("/auth/account", { method: "DELETE", auth: true });
  if (!r.ok) return r;
  try {
    await (await auth()).getFirebaseAuth()?.currentUser?.delete();
  } catch {
    /* 서버가 이미 지웠으면 여기서 실패해도 된다 */
  }
  await signOut();
  try {
    localStorage.clear();
  } catch {
    /* 저장소를 못 쓰는 브라우저 */
  }
  return ok(null);
}

/* ── 팔로우 ─────────────────────────────────────────────── */

/** fast: 세 번째 매체 확인 전 빠른 알림 (틀릴 수 있어서 가입 때 기본은 끔) */
async function follow(cc: string, opts: { fast?: boolean; verified?: boolean } = {}): Promise<V2Result> {
  if (areaIds.has(cc)) return ok(null);
  const r = await call<AreaOut>("/me/areas", {
    method: "POST",
    auth: true,
    body: { area_type: "country", country_code: cc, notify_verified: opts.verified ?? true, notify_fast: opts.fast ?? false },
  });
  if (!r.ok) return r;
  areaIds.set(cc, r.data.id);
  trackEvent("watch_country_add", { code: cc });
  return ok(null);
}

async function unfollow(cc: string): Promise<V2Result> {
  const id = areaIds.get(cc);
  if (id == null) return ok(null);
  const r = await call(`/me/areas/${id}`, { method: "DELETE", auth: true });
  if (!r.ok && r.code !== "notfound") return r;
  areaIds.delete(cc);
  return ok(null);
}

/** 주간 브리핑·소식 메일 (마케팅 수신 동의와 같은 값) */
async function setMarketing(on: boolean): Promise<V2Result> {
  const r = await call("/me", { method: "PATCH", auth: true, body: { marketing_agreed_at: on ? "now" : "" } });
  return r.ok ? ok(null) : r;
}

/** 설정 화면의 별명 바꾸기 (서버는 같은 별명이 있으면 409 → "taken") */
async function setNickname(nick: string): Promise<V2Result> {
  const n = nick.trim();
  if (!/^[A-Za-z0-9_가-힣]{2,20}$/.test(n)) return fail("invalid");
  const r = await call("/me", { method: "PATCH", auth: true, body: { nickname: n } });
  return r.ok ? ok(null) : r;
}

/** 서비스가 지원하는 10개 언어 (frontend/lib/languages.ts LANGUAGES, backend SUPPORTED_LANGS 와 같은 목록) */
const V2_LANGS = ["en", "ko", "zh", "es", "ar", "pt", "fr", "ja", "ru", "id"] as const;
type V2Lang = (typeof V2_LANGS)[number];

/** 화면·알림·주간 메일 언어. 설정에서 직접 고른 값이라 language_source 는 "chosen"
 *  (그 필드를 모르는 서버는 무시함). worker 의 push_service·weekly/send 가 language 를 읽음 */
async function setLanguage(lang: V2Lang): Promise<V2Result> {
  if (!(V2_LANGS as readonly string[]).includes(lang)) return fail("invalid");
  const r = await call("/me/preferences", { method: "PATCH", auth: true, body: { language: lang, language_source: "chosen" } });
  return r.ok ? ok(null) : r;
}

/** 설정 화면 "Send feedback" — 옛 설정 화면과 같은 POST /auth/feedback */
async function feedback(message: string): Promise<V2Result> {
  const m = message.trim();
  if (!m) return fail("invalid");
  const r = await call("/auth/feedback", { method: "POST", auth: true, body: { message: m.slice(0, 1000) } });
  return r.ok ? ok(null) : r;
}

/* ── 알림함 (콘솔 옆 업링크 프린터) ───────────────────────── */
type V2Alert = { id: number; type: string; cluster_id: string | null; title: string; body: string; is_read: boolean; feedback: string | null; created_at: string; machine_translated?: boolean };
/** 받은 알림 30개: 안 읽은 것 먼저(그 안에서 새것 먼저), 그 뒤에 읽은 것. 이름이 inbox 인 까닭: alerts 는 #38 알림 설정
 *  (lib/v2/alerts.ts withAlerts)가 쓰는 이름.
 *  lang = 지금 화면 언어. 서버가 이슈 알림 제목을 그 언어로 다시 고른다 (저장된 글은 계정 언어라
 *  화면 언어를 바꾸면 다를 수 있다. 예전 알림은 제목이 늘 한국어였다, 2026-12-18).
 *  unread_first: 새것 30개만 받으면 안 읽은 알림이 30개보다 많을 때 하나 읽어도 더 오래된 안 읽은 알림이 채워져
 *  ALERTS 숫자가 30에서 안 줄었다 (2026-12-18). 숫자 자체는 unreadCount 가 센 전체 수 */
async function inbox(): Promise<V2Result<V2Alert[]>> {
  const lang = (typeof document !== "undefined" && matchLang(document.documentElement.dataset.lang)) || "en";
  return call<V2Alert[]>("/me/notifications", { auth: true, query: { limit: 30, lang, unread_first: "true" } });
}
/** 안 읽은 알림 전체 수 (inbox 가 받은 30개 밖의 것까지) */
async function unreadCount(): Promise<V2Result<number>> {
  const r = await call<{ unread: number }>("/me/notifications/unread-count", { auth: true });
  return r.ok ? ok(Math.max(0, Number(r.data?.unread) || 0)) : r;
}
async function markRead(id: number): Promise<V2Result> {
  const r = await call(`/me/notifications/${id}/read`, { method: "PATCH", auth: true });
  return r.ok ? ok(null) : r;
}
async function markAllRead(): Promise<V2Result> {
  const r = await call("/me/notifications/read-all", { method: "PATCH", auth: true });
  return r.ok ? ok(null) : r;
}
/** 알림 아래 "Useful? Yes / No" */
async function alertFeedback(id: number, useful: boolean): Promise<V2Result> {
  const r = await call(`/me/notifications/${id}/feedback`, { method: "PATCH", auth: true, body: { feedback: useful ? "thumbs_up" : "thumbs_down" } });
  return r.ok ? ok(null) : r;
}

/* ── 주간 리포트 (콘솔 옆 업링크 프린터가 찍음, 서버의 pro_plus = 화면의 Business) ── */
type V2WeeklyIssue = { cluster_id: string; title: string; kscore: number; impact_score: number; country_codes: string[]; topic: string };
type V2Weekly = { week_start: string; week_end: string; home_country: string; top_issues: V2WeeklyIssue[]; tension_summary: Record<string, unknown>; total_events: number; highlight: string; generated_at: string };
/** 지난 7일(부른 순간까지) 주간 리포트. 화면은 highlight 가 긴장도 점수가 든 대체 문장이면 찍지 않음 */
async function weeklyReport(): Promise<V2Result<V2Weekly>> {
  return call<V2Weekly>("/impact/weekly-report", { auth: true });
}
/** 이번 주 PDF 가 실제로 있는지 (서버가 HEAD 로 확인한 뒤 available) */
async function weeklyPdf(): Promise<V2Result<{ url: string | null; week: string; available: boolean }>> {
  return call<{ url: string | null; week: string; available: boolean }>("/impact/weekly-pdf", { auth: true });
}

/* ── 요금제 ─────────────────────────────────────────────── */

let dodoReady: Promise<typeof import("dodopayments-checkout").DodoPayments> | null = null;
function dodo() {
  if (!dodoReady)
    dodoReady = import("dodopayments-checkout").then(({ DodoPayments }) => {
      DodoPayments.Initialize({
        mode: "live",
        displayType: "overlay",
        onEvent: (e: { event_type?: string }) => {
          if (e?.event_type === "checkout.closed") logPaywall("checkout_close", lastTrigger, { plan: lastPlan });
        },
      });
      return DodoPayments;
    });
  return dodoReady;
}

/**
 * 카드 없는 7일 Pro 체험 (서버 /subscriptions/start-trial). 끝나면 자동 결제 없이 무료로 돌아간다.
 * 가격표의 "Start 7-day free trial"·"7 days free" 약속을 지키려고 결제 창 대신 이것부터 연다(12/13 전수 검토 B1).
 * 카드를 받는 체험(자동 결제)은 한국 전자상거래법(2025-02-14 시행)상 유료 전환 전 30일 안에 따로 동의를 받아야 해서 쓰지 않는다.
 * 돌려주는 값: 시작함 → ok(true), 이미 체험·무료 혜택을 썼음 → ok(false), 그 밖의 실패 → 실패 그대로.
 */
async function startTrial(trigger = "plans"): Promise<V2Result<boolean>> {
  const r = await call<{ trial_end: string }>("/subscriptions/start-trial", {
    method: "POST",
    auth: true,
    body: { session_id: sessionId() || undefined, trigger },
  });
  if (r.ok) {
    trackEvent("trial_start", { source: "v2" });
    return ok(true);
  }
  if (r.code === "taken") return ok(false); // 409: 이미 썼음 → 결제로
  return r;
}

/**
 * 결제 열기. 웹은 이 화면 위에 결제 창(Dodo)을 바로 띄운다.
 * 앱·토스는 스토어 결제·검증이 이미 갖춰진 /upgrade 로 보낸다 (data.redirect 참).
 * Pro 월·연 결제를 누른 무료 사용자가 아직 체험을 안 썼으면 결제 창 대신 카드 없는 7일 체험을 시작한다.
 */
let lastTrigger = "plans";
let lastPlan = "pro";

async function checkout(plan: "pro" | "plus", cycle: V2Cycle, trigger = "plans"): Promise<V2Result<{ redirect: boolean; trial?: boolean }>> {
  // 토스 미니앱: 디지털 상품은 토스 인앱 결제만 허용(앱인토스 서비스 오픈 정책 2-3). 아직 연동 전이라 결제를 열지 않는다.
  // 요금제로 가는 길은 lib/v2/toss.ts 가 화면에서 숨긴다. 여기는 남은 길로 들어와도 바깥 결제창이 뜨지 않게 막는 안전장치
  if (await inToss()) return fail("cancelled");
  lastTrigger = trigger;
  lastPlan = "pro";
  // Pro+ 는 판매 중단(2026-12-14). 시안의 두 번째 요금제 버튼은 업무용 안내로 보낸다
  if (plan === "plus") {
    logPaywall("business_click", trigger, { plan: "business" });
    location.href = `/business?from=${encodeURIComponent(trigger)}`;
    return ok({ redirect: true });
  }
  const s = await session();
  if (!s.ok) return s;
  if (!s.data.user || s.data.needsProfile) {
    // 로그인(또는 가입 마무리) 뒤 이 결제를 바로 다시 연다
    savePendingCheckout({ plan: "pro", cycle, trigger });
    logPaywall("login_required", trigger, { plan: "pro", meta: { cycle } });
    return fail(s.data.user ? "profile" : "auth");
  }
  logPaywall("click", trigger, { plan: "pro", meta: { cycle } });
  trackEvent("paywall_cta_click", { plan, cycle, source: "v2" });
  if (s.data.platform !== "web") {
    location.href = `/upgrade?plan=${PLAN_OUT[plan]}&cycle=${CYCLE_OUT[cycle]}&source=v2`;
    return ok({ redirect: true });
  }
  if (plan === "pro" && cycle !== "l" && !s.data.plan && !s.data.trialEnd) {
    const t = await startTrial(trigger);
    if (!t.ok) return t;
    if (t.data) {
      // 요금제 표시·팔로우 한도가 Pro 로 바뀌도록 화면을 새로 읽는다
      location.reload();
      return ok({ redirect: true, trial: true });
    }
  }
  return openDodo({ plan: PLAN_OUT[plan], billing_interval: CYCLE_OUT[cycle], trigger });
}

async function openDodo(body: { plan: string; billing_interval: string; trigger: string }): Promise<V2Result<{ redirect: boolean }>> {
  const r = await call<{ checkout_url: string }>("/payments/dodo/create-checkout", {
    method: "POST",
    auth: true,
    body: { ...body, session_id: sessionId() || undefined },
  });
  if (!r.ok) return r;
  if (!r.data.checkout_url) return fail("server");
  try {
    const D = await dodo();
    await D.Checkout.open({ checkoutUrl: r.data.checkout_url });
  } catch {
    // 결제 창 스크립트를 못 불러오면 결제 페이지로 직접 이동
    location.href = r.data.checkout_url;
    return ok({ redirect: true });
  }
  return ok({ redirect: false });
}

/**
 * 여행 패스: 30일 Pro, 한 번 결제, 자동 갱신 없음 (PRD H-1). 웹에서만 판다(앱은 스토어 규정상 스토어 결제만 가능).
 * 이미 자동 갱신 Pro·업무용이면 서버가 409(taken). 패스 중에 다시 사면 남은 날짜 뒤에 30일이 붙는다.
 */
async function buyPass(trigger = "plans"): Promise<V2Result<{ redirect: boolean }>> {
  if (await inToss()) return fail("cancelled"); // checkout 과 같은 이유
  lastTrigger = trigger;
  lastPlan = "travel_pass";
  const s = await session();
  if (!s.ok) return s;
  if (s.data.platform !== "web") return fail("notfound", { detail: "web_only" });
  if (!s.data.user || s.data.needsProfile) {
    savePendingCheckout({ plan: "travel_pass", cycle: "m", trigger });
    logPaywall("login_required", trigger, { plan: "travel_pass" });
    return fail(s.data.user ? "profile" : "auth");
  }
  logPaywall("click", trigger, { plan: "travel_pass" });
  return openDodo({ plan: "travel_pass", billing_interval: "monthly", trigger });
}

/**
 * 구매 복원. 구매는 계정에 붙어 있어서, 같은 계정으로 로그인하면 웹·앱 어디서나 그대로다.
 * 앱(안드로이드·iOS 앱 껍데기, TWA, iOS StoreKit)은 기기 스토어의 구매 기록을 서버에 한 번 더 보내고
 * (lib/restore-purchases.ts, 서버 PR #24), 그다음 구독 상태를 다시 읽는다. 웹은 상태만 다시 읽는다.
 */
async function restore(): Promise<V2Result<V2Session>> {
  const before = await session();
  if (!before.ok) return before;
  if (!before.data.user) return fail("auth");
  const tok = await idToken();
  if (tok) {
    const { restoreStorePurchases } = await import("@/lib/restore-purchases");
    const out = await restoreStorePurchases(before.data.platform as Parameters<typeof restoreStorePurchases>[0], tok);
    if (out.restored) trackEvent("purchase_restored", { platform: before.data.platform, count: out.restored, source: "v2" });
    if (out.error === "owned_by_other") {
      const [{ toast }, { tr }, { matchLang }] = await Promise.all([import("@/lib/v2/team/ui"), import("@/lib/v2/team/strings"), import("@/lib/languages")]);
      const lang = matchLang(document.documentElement.dataset.lang) ?? "en";
      toast(tr(lang, "restore_owned"), { ic: "info", ms: 8000 });
    }
  }
  return session();
}

/**
 * 요금제 관리·해지는 이제 캐빈 요금제 창 안에서 한다 (cancelPlan·resumePlan).
 * 예전엔 여기서 /settings 로 보냈는데, 그 주소는 캐빈 /#settings 로 넘어가며 페이지를 새로 불러서
 * 로그인 확인이 끝나기 전에 "Welcome back" 로그인 창이 뜨고 그대로 멈췄다 (2026-12-18 신고).
 * 브라우저에 남은 옛 화면 스크립트가 부를 수 있어 이름은 남겨 두고, 새로 불러오지 않게 해시만 바꾼다.
 */
function manage(): V2Result<{ redirect: false }> {
  location.hash = "account";
  return ok({ redirect: false });
}

export type V2PlanChange = {
  /** 바뀐 뒤 계정 상태 (화면이 그대로 다시 그린다) */
  session: V2Session | null;
  /** 앱 스토어 구독이라 거기서 해야 함: 스토어 이름·관리 주소 */
  store?: { name: string; url: string };
  /** 끝나는 날 (해지했을 때, ISO) */
  ends?: string | null;
};

/**
 * 해지: 웹(Dodo) 정기 결제는 이번 기간이 끝나면 멈춘다(이미 낸 기간은 그대로 쓴다).
 * 앱 스토어 구독은 서버가 아무것도 바꾸지 않고 스토어 주소를 준다. 평생 이용권은 해지할 게 없어 "taken"(409).
 */
async function cancelPlan(reason = "user_request"): Promise<V2Result<V2PlanChange>> {
  const r = await call<{ status?: string; store?: string; manage_url?: string; expires_at?: string | null }>("/subscriptions/cancel", {
    method: "POST",
    auth: true,
    body: { reason },
  });
  if (!r.ok) return r;
  if (r.data.status === "store_cancel_required") return ok({ session: null, store: { name: r.data.store || "", url: r.data.manage_url || "" } });
  trackEvent("subscription_cancel", { source: "v2" });
  const s = await session();
  return ok({ session: s.ok ? s.data : null, ends: r.data.expires_at ?? null });
}

/** 해지 취소: 해지했지만 기간이 남은 웹 구독을 다시 자동 갱신으로 (서버 /subscriptions/resume) */
async function resumePlan(): Promise<V2Result<V2PlanChange>> {
  const r = await call<{ status?: string; store?: string; manage_url?: string }>("/subscriptions/resume", { method: "POST", auth: true });
  if (!r.ok) return r;
  if (r.data.status === "store_resume_required") return ok({ session: null, store: { name: r.data.store || "", url: r.data.manage_url || "" } });
  trackEvent("subscription_resume", { source: "v2" });
  const s = await session();
  return ok({ session: s.ok ? s.data : null });
}

/** 결제 주기 바꾸기 미리보기: 오늘 얼마를 내는지 (월간 → 연간), 연간 → 월간은 오늘 0원이고 결제일부터 월간 */
export type V2CyclePreview = {
  when: "now" | "next_billing_date" | "same";
  charge: number; // 오늘 결제 금액 (가장 작은 단위, 센트)
  currency: string;
  next: string | null; // 바꾼 뒤 다음 결제일 (now) 또는 바뀌는 날 (next_billing_date), ISO
  store?: { name: string; url: string };
};

type CycleOut = {
  status?: string;
  code?: string;
  when?: V2CyclePreview["when"];
  charge?: number;
  currency?: string;
  next_billing_at?: string | null;
  at?: string | null;
  store?: string;
  manage_url?: string;
};
const INTERVAL_OUT = { m: "monthly", y: "annual" } as const;

async function previewCycle(c: "m" | "y"): Promise<V2Result<V2CyclePreview>> {
  const r = await call<CycleOut>("/subscriptions/change-cycle/preview", { method: "POST", auth: true, body: { interval: INTERVAL_OUT[c] } });
  if (!r.ok) return r;
  const d = r.data;
  if (d.status === "store_change_required")
    return ok({ when: "same", charge: 0, currency: "USD", next: null, store: { name: d.store || "", url: d.manage_url || "" } });
  return ok({ when: d.when ?? "same", charge: d.charge ?? 0, currency: d.currency || "USD", next: d.next_billing_at ?? d.at ?? null });
}

export type V2CycleChange = V2PlanChange & {
  /** 연간 결제가 아직 확인 중 (결제사 알림이 오면 저절로 바뀐다) */
  pending?: boolean;
  /** 예약해 둔 변경을 취소하고 지금 주기를 그대로 둠 */
  kept?: boolean;
};

/**
 * 결제 주기 바꾸기 (웹 정기 결제만, 서버 /subscriptions/change-cycle).
 * 월간 → 연간은 바로 결제하고, 우리 DB 는 결제사 알림(웹훅)이 오면 바뀌어서 몇 초 기다리며 다시 읽는다.
 * 연간 → 월간은 다음 결제일로 예약된다. 지금 주기를 다시 고르면 예약을 취소한다.
 */
async function changeCycle(c: "m" | "y"): Promise<V2Result<V2CycleChange>> {
  const r = await call<CycleOut>("/subscriptions/change-cycle", { method: "POST", auth: true, body: { interval: INTERVAL_OUT[c] } });
  if (!r.ok) return r;
  const d = r.data;
  if (d.status === "store_change_required") return ok({ session: null, store: { name: d.store || "", url: d.manage_url || "" } });
  trackEvent("subscription_change_cycle", { source: "v2", to: INTERVAL_OUT[c], code: d.code || "" });
  let s = await session();
  if (d.status === "pending")
    for (let i = 0; i < 5 && s.ok && s.data.cycle !== "y"; i++) {
      await new Promise((res) => setTimeout(res, 1500));
      s = await session();
    }
  const sess = s.ok ? s.data : null;
  return ok({ session: sess, pending: d.status === "pending" && sess?.cycle !== "y", kept: d.code === "CYCLE_CHANGE_CANCELLED" });
}

/* ── 오류 신고·출처 추가 ────────────────────────────────── */

export type V2Mistake = "wrong_topic" | "wrong_country" | "wrong_place" | "wrong_facts" | "duplicate" | "other";

async function feedbackFallback(category: string, lines: string[]): Promise<V2Result<{ queued: true }>> {
  const r = await call("/auth/feedback", { method: "POST", auth: true, body: { category, message: lines.filter(Boolean).join("\n") } });
  return r.ok ? ok({ queued: true }) : r;
}

async function report(storyId: string, type: V2Mistake, note?: string, url?: string): Promise<V2Result<{ queued: true }>> {
  const r = await call(`/verification/clusters/${encodeURIComponent(storyId)}/reports`, {
    method: "POST",
    auth: true,
    body: { mistake_type: type, note: note || undefined, url: url || undefined },
  });
  if (r.ok) return ok({ queued: true });
  if (routeMissing(r)) return feedbackFallback("report", [`[v2 report] story ${storyId}`, `type: ${type}`, note || "", url || ""]);
  return r;
}

async function addSource(storyId: string, url: string, note?: string): Promise<V2Result<{ queued: true }>> {
  if (!/^https?:\/\/\S+\.\S+/.test(url.trim())) return fail("invalid");
  const r = await call(`/verification/clusters/${encodeURIComponent(storyId)}/sources`, {
    method: "POST",
    auth: true,
    body: { url: url.trim(), note: note || undefined },
  });
  if (r.ok) return ok({ queued: true });
  if (routeMissing(r)) return feedbackFallback("source", [`[v2 source] story ${storyId}`, url.trim(), note || ""]);
  return r;
}

/* ── 읽기 전용 (새 서버 기능이 배포 전이면 data 가 null, 시안은 예시 그대로) ── */

const maybe = async <T>(path: string, o?: CallOpts): Promise<V2Result<T | null>> => {
  const r = await call<T>(path, o);
  return r.ok ? r : routeMissing(r) ? ok(null) : r;
};

const SEEN_KEY = "wwp_v2_seen";
/** 지난 방문 뒤 바뀐 것. 보여 준 다음 markSeen(now) 을 불러 기준을 옮긴다 */
async function changes(lang: "ko" | "en", countries: string[]) {
  let since: string | undefined;
  try {
    since = localStorage.getItem(SEEN_KEY) || undefined;
  } catch {
    /* 저장소를 못 쓰면 처음 방문처럼 */
  }
  return maybe<unknown>("/changes/since", { query: { since, countries: countries.join(","), lang }, auth: false });
}
function markSeen(now: string) {
  try {
    localStorage.setItem(SEEN_KEY, now);
  } catch {
    /* 무시 */
  }
}
const corrections = (lang: "ko" | "en", country?: string) => maybe<unknown>("/corrections", { query: { lang, country, limit: 20 }, auth: false });
const rank = () => maybe<unknown>("/tension/rank", { query: { limit: 20 }, auth: false });
/** 지난 이야기 다시 보기 (Time machine). 7일은 무료, 30일 Pro, 90일 Pro+. 요금제가 모자라면 403(code PLAN_REQUIRED).
 *  지난 24시간은 빠져 있다(오늘 화면이 보여 줌). 다음 쪽은 받은 next_before 를 before 로 넘긴다. */
const history = (days: 7 | 30 | 90, opts: { country?: string; before?: string } = {}) =>
  maybe<unknown>("/history/stories", { query: { days, country: opts.country, before: opts.before, limit: 100 } });
const supporters = () => maybe<unknown>("/supporters", { auth: false });
const supporterPerks = (lang: "ko" | "en") => maybe<unknown>("/supporters/perks", { query: { lang }, auth: false });
const supporterMe = () => maybe<unknown>("/supporters/me", { auth: true });
const setSupporterMe = (listed: boolean, name?: string, message?: string) =>
  maybe<unknown>("/supporters/me", { method: "PUT", auth: true, body: { listed, name, message } });
const badges = () => maybe<unknown>("/verification/me", { auth: true });
const referral = () => maybe<unknown>("/me/referral", { auth: true });

function track(name: string, props?: Record<string, unknown>) {
  trackEvent(name, props);
}

export const WWP_API = {
  siteConfig,
  session,
  signIn,
  emailSignIn,
  emailSignUp,
  resetPassword,
  checkNickname,
  register,
  signOut,
  deleteAccount,
  follow,
  unfollow,
  setMarketing,
  setNickname,
  setLanguage,
  feedback,
  inbox,
  unreadCount,
  markRead,
  markAllRead,
  alertFeedback,
  weeklyReport,
  weeklyPdf,
  checkout,
  buyPass,
  startTrial,
  restore,
  manage,
  cancelPlan,
  resumePlan,
  previewCycle,
  changeCycle,
  report,
  addSource,
  changes,
  markSeen,
  corrections,
  rank,
  history,
  supporters,
  supporterPerks,
  supporterMe,
  setSupporterMe,
  badges,
  referral,
  track,
  /** 요금제 개편 새 기능 묶음 (lib/v2/pricing.ts) */
  pricing: pricingApi,
};
export type V2Api = typeof WWP_API;
