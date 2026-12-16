/**
 * 요금제 페이지(/upgrade, 새 디자인)에서 웹 결제창(bridge.checkout) 말고 따로 거쳐야 하는 결제 (지시문 5-1, 인벤토리 "/upgrade 앱 결제 코드는 그대로 옮겨야 함").
 *
 * 앱(안드로이드 앱·TWA, iOS 앱·WKWebView)과 토스 미니앱에서 bridge.checkout 은 이 페이지(/upgrade)로 보낸다.
 * 그래서 여기서는 옛 /upgrade 화면(app/(main)/upgrade/client.tsx)의 앱·토스 결제와 프로모 코드를 그대로 옮겨 둔다.
 * 상품 ID·서버 검증 주소·토스 우회(폼 전송 + 새 창)·TWA 실패 시 웹 결제 전환까지 옛 화면과 같다.
 * 앱 결제는 옛 화면처럼 월 구독 상품만 쓴다(연·평생 앱 상품은 연결된 적이 없음).
 * 새 디자인 화면 스크립트(public/v2/pages.js)가 WWP_PAGE.pay 로 부른다. 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)일 때만 쓰인다.
 */
import { API_BASE, createDodoCheckout } from "@/lib/api";

export type PayResult =
  | { ok: true; go?: string }
  | { ok: false; cancelled?: boolean; auth?: boolean; status?: number; msg?: string };

// 옛 화면과 같은 상품 (월 구독)
const GOOGLE_PRO = "com.wewantpeace.pro_monthly";
const APPLE_PRO = "com.wewantpeace.pro.monthly";
const CYCLE_OUT: Record<string, string> = { m: "monthly", y: "annual", l: "lifetime" };
const DONE = "/upgrade/success?plan=pro";

async function authHeaders(): Promise<Record<string, string> | null> {
  const devUid = typeof window !== "undefined" ? localStorage.getItem("dev_uid") : null;
  if (devUid) return { "X-Dev-UID": devUid };
  const { waitForAuth, getIdToken } = await import("@/lib/auth");
  await waitForAuth();
  const token = await getIdToken().catch(() => null);
  return token ? { Authorization: `Bearer ${token}` } : null;
}

async function idToken(): Promise<string | null> {
  const { waitForAuth, getIdToken } = await import("@/lib/auth");
  await waitForAuth();
  return getIdToken().catch(() => null);
}

function detail(data: unknown): string {
  const d = (data as { detail?: unknown })?.detail;
  if (typeof d === "string") return d;
  const m = (d as { message?: unknown })?.message;
  return typeof m === "string" ? m : "";
}

let dodoReady = false;
async function dodoOverlay(checkoutUrl: string) {
  const { DodoPayments } = await import("dodopayments-checkout");
  if (!dodoReady) {
    DodoPayments.Initialize({ mode: "live", displayType: "overlay", onEvent: () => {} });
    dodoReady = true;
  }
  await DodoPayments.Checkout.open({ checkoutUrl });
}

/** 앱 안 결제: 안드로이드(앱 껍데기·TWA)와 iOS(앱 껍데기·WKWebView StoreKit). 끝나면 결제 완료 주소로 */
export async function appBuy(source?: string): Promise<PayResult> {
  const { detectPlatform, isReactNative } = await import("@/lib/platform-detect");
  const p = detectPlatform();
  const token = await idToken();
  if (!token) return { ok: false, auth: true };
  try {
    if (p === "android-native" || p === "android-twa") {
      const { purchaseSubscription, isDigitalGoodsAvailable } = await import("@/lib/play-billing");
      // 앱 껍데기: 네이티브가 결제·검증까지 한다
      if (isReactNative()) {
        const r = await purchaseSubscription(GOOGLE_PRO, token);
        return r ? { ok: true, go: DONE } : { ok: false, cancelled: true };
      }
      // TWA: Digital Goods API → 안 되면 웹 결제(Dodo)로 (옛 화면과 같음)
      if (isDigitalGoodsAvailable()) {
        try {
          const purchaseToken = await purchaseSubscription(GOOGLE_PRO);
          if (!purchaseToken) return { ok: false, cancelled: true };
          const res = await fetch(`${API_BASE}/subscriptions/store/google/verify`, {
            method: "POST",
            headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
            body: JSON.stringify({ purchase_token: purchaseToken, product_id: GOOGLE_PRO, source: source || undefined }),
          });
          if (!res.ok) return { ok: false, status: res.status, msg: detail(await res.json().catch(() => ({}))) };
          return { ok: true, go: DONE };
        } catch (e) {
          console.warn("[upgrade] Play Billing 불가, 웹 결제 전환:", e);
        }
      }
      const { checkout_url } = await createDodoCheckout("pro", "monthly");
      if (!checkout_url) return { ok: false };
      await dodoOverlay(checkout_url);
      return { ok: true };
    }
    if (p === "ios-native" || p === "ios-app") {
      if (isReactNative()) {
        const { purchaseSubscription } = await import("@/lib/play-billing");
        const r = await purchaseSubscription(APPLE_PRO, token);
        return r ? { ok: true, go: DONE } : { ok: false, cancelled: true };
      }
      const { purchaseViaStoreKit } = await import("@/lib/ios-storekit");
      const r = await purchaseViaStoreKit(APPLE_PRO);
      if (!r) return { ok: false, cancelled: true };
      const res = await fetch(`${API_BASE}/subscriptions/store/apple/verify`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ transaction_id: r.transactionId, product_id: APPLE_PRO, source: source || undefined }),
      });
      if (!res.ok) return { ok: false, status: res.status, msg: detail(await res.json().catch(() => ({}))) };
      return { ok: true, go: DONE };
    }
    return { ok: false };
  } catch (e) {
    const err = e as { message?: string; status?: number; body?: unknown };
    console.error("[upgrade] app purchase", e);
    return { ok: false, status: err.status, msg: detail(err.body) || "" };
  }
}

/**
 * 토스 미니앱: 토스 웹뷰는 JSON fetch 의 사전 요청(CORS preflight)을 막아서 폼 전송으로 결제 주소를 받고,
 * 웹뷰 자체를 옮기면 멈추므로 결제창은 새 창(토스 인앱 브라우저)으로 연다 (옛 화면과 같음)
 */
export async function tossBuy(cycle: string): Promise<PayResult> {
  const token = await idToken();
  if (!token) return { ok: false, auth: true };
  const params = new URLSearchParams();
  params.set("plan", "pro");
  params.set("token", token);
  params.set("billing_interval", CYCLE_OUT[cycle] || "monthly");
  const ctrl = new AbortController();
  const tid = setTimeout(() => ctrl.abort(), 15000);
  try {
    const res = await fetch(`${API_BASE}/payments/dodo/create-checkout-simple`, { method: "POST", body: params, signal: ctrl.signal });
    clearTimeout(tid);
    if (!res.ok) return { ok: false, status: res.status, msg: detail(await res.json().catch(() => ({}))) };
    const { checkout_url } = await res.json();
    if (!checkout_url) return { ok: false };
    window.open(checkout_url, "_blank");
    return { ok: true };
  } catch (e) {
    clearTimeout(tid);
    console.error("[upgrade] toss checkout", e);
    return { ok: false };
  }
}

/** 프로모 코드 (웹). 서버가 보내는 안내 문장(detail)을 그대로 돌려준다 */
export async function redeemPromo(code: string): Promise<PayResult> {
  const h = await authHeaders();
  if (!h) return { ok: false, auth: true };
  try {
    const res = await fetch(`${API_BASE}/subscriptions/redeem-promo`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...h },
      body: JSON.stringify({ code: code.trim() }),
    });
    if (res.ok) return { ok: true };
    return { ok: false, status: res.status, msg: detail(await res.json().catch(() => ({}))) };
  } catch {
    return { ok: false };
  }
}
