/**
 * 구매 복원 (PRD 8장 "결제 점검", 서버 PR #24 의 POST /subscriptions/store/restore).
 *
 * 구매는 계정에 붙어 있어서, 같은 계정으로 로그인하면 웹·앱 어디서나 그대로 보인다.
 * 그래도 스토어 결제 직후 서버 검증이 끊겼거나 기기를 바꾼 경우를 위해, 기기의 스토어 구매 기록을
 * 서버에 한 번 더 보내 계정에 다시 붙인다. 화면은 이걸 부른 뒤 구독 상태를 다시 읽으면 된다.
 *
 *   web            : 결제(Dodo)가 이미 계정 기록이라 보낼 것이 없다 → 상태만 다시 읽는다
 *   android-native : 앱 껍데기(mobile/App.tsx)에 RESTORE_PURCHASES 를 보내고 RESTORE_RESULT 를 기다린다
 *                    (스토어 조회와 서버 전송은 앱이 한다. 이 기능이 없는 옛 앱은 답이 없어 시간 초과 → 상태만 다시 읽음)
 *   ios-native     : 위와 같다 (React Native 앱)
 *   android-twa    : 브라우저의 Digital Goods API listPurchases() → 서버로
 *   ios-app        : WKWebView StoreKit 연결(lib/ios-storekit.ts) → 서버로
 *   toss           : 토스 결제는 계정 기록이라 상태만 다시 읽는다
 */
import { API_BASE } from "@/lib/api";
import type { AppPlatform } from "@/lib/platform-detect";

export interface RestoreOutcome {
  /** 기기 스토어에 물어봤는지 (웹이면 false) */
  asked: boolean;
  /** 스토어에서 찾은 구매 수 */
  found: number;
  /** 서버가 받아들인 수 */
  restored: number;
  /** 서버가 거절한 이유 (남의 구독 403 등). 화면 문구는 부르는 쪽이 고른다 */
  error?: "timeout" | "unavailable" | "owned_by_other" | "failed";
}

type Body = { platform: "android" | "ios"; purchase_token?: string; transaction_id?: string };

async function send(body: Body, token: string): Promise<"ok" | "owned_by_other" | "failed"> {
  try {
    const res = await fetch(`${API_BASE}/subscriptions/store/restore`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify(body),
    });
    if (res.ok) return "ok";
    return res.status === 403 ? "owned_by_other" : "failed";
  } catch {
    return "failed";
  }
}

async function sendAll(bodies: Body[], token: string): Promise<RestoreOutcome> {
  let restored = 0;
  let error: RestoreOutcome["error"];
  for (const b of bodies) {
    const r = await send(b, token);
    if (r === "ok") restored++;
    else error = error || r;
  }
  return { asked: true, found: bodies.length, restored, error: restored ? undefined : error };
}

interface NativeRestoreResult {
  type: "RESTORE_RESULT";
  payload: { success: boolean; found?: number; restored?: number; ownedByOther?: boolean; error?: string };
}

/** React Native 앱 껍데기에 복원을 맡긴다 */
function viaNativeApp(token: string, timeoutMs = 25000): Promise<RestoreOutcome> {
  // 복원을 처리하는 앱 빌드만 __NATIVE_CAPS__ 에 "restore" 를 넣는다 (mobile/src/services/bridge.ts).
  // 옛 빌드는 답을 안 하니 기다리지 않는다.
  const caps = (window as unknown as { __NATIVE_CAPS__?: string[] }).__NATIVE_CAPS__;
  if (!Array.isArray(caps) || !caps.includes("restore")) {
    return Promise.resolve({ asked: false, found: 0, restored: 0, error: "unavailable" });
  }
  return new Promise((resolve) => {
    if (!window.__handleNativeMessage) {
      window.__handleNativeMessage = (msg: unknown) => window.dispatchEvent(new CustomEvent("nativeMessage", { detail: msg }));
    }
    let done = false;
    const finish = (o: RestoreOutcome) => {
      if (done) return;
      done = true;
      window.removeEventListener("nativeMessage", onMsg);
      clearTimeout(timer);
      resolve(o);
    };
    const onMsg = (e: Event) => {
      const msg = (e as CustomEvent).detail as NativeRestoreResult | undefined;
      if (msg?.type !== "RESTORE_RESULT") return;
      const p = msg.payload || { success: false };
      finish({
        asked: true,
        found: p.found ?? 0,
        restored: p.restored ?? 0,
        error: p.success ? undefined : p.ownedByOther ? "owned_by_other" : "failed",
      });
    };
    window.addEventListener("nativeMessage", onMsg);
    const timer = setTimeout(() => finish({ asked: false, found: 0, restored: 0, error: "timeout" }), timeoutMs);
    const payload = { authToken: token };
    if (window.__nativeBridge) window.__nativeBridge.postToNative("RESTORE_PURCHASES", payload);
    else if (window.ReactNativeWebView) window.ReactNativeWebView.postMessage(JSON.stringify({ type: "RESTORE_PURCHASES", payload }));
    else finish({ asked: false, found: 0, restored: 0, error: "unavailable" });
  });
}

interface DgPurchase {
  itemId: string;
  purchaseToken: string;
}

/** Android TWA: Digital Goods API 로 이 기기 계정의 구매 목록 */
async function viaDigitalGoods(token: string): Promise<RestoreOutcome> {
  try {
    const svc = (await window.getDigitalGoodsService?.("https://play.google.com/billing")) as
      | { listPurchases?: () => Promise<DgPurchase[]> }
      | undefined;
    if (!svc?.listPurchases) return { asked: false, found: 0, restored: 0, error: "unavailable" };
    const list = (await svc.listPurchases()) || [];
    return sendAll(
      list.filter((p) => p.purchaseToken).map((p) => ({ platform: "android" as const, purchase_token: p.purchaseToken })),
      token,
    );
  } catch {
    return { asked: false, found: 0, restored: 0, error: "unavailable" };
  }
}

/** iOS 앱 (WKWebView + StoreKit 2 연결) */
async function viaStoreKit(token: string): Promise<RestoreOutcome> {
  try {
    const { restoreViaStoreKit } = await import("@/lib/ios-storekit");
    const txs = (await restoreViaStoreKit()) || [];
    return sendAll(
      txs.filter((t) => t.transactionId).map((t) => ({ platform: "ios" as const, transaction_id: t.transactionId })),
      token,
    );
  } catch {
    return { asked: false, found: 0, restored: 0, error: "unavailable" };
  }
}

/**
 * 기기 스토어의 구매를 계정에 다시 붙인다. 로그인 토큰이 있어야 한다.
 * platform 은 lib/platform-detect 의 값 (토스면 "toss").
 */
export async function restoreStorePurchases(platform: AppPlatform | "toss", token: string): Promise<RestoreOutcome> {
  switch (platform) {
    case "android-native":
    case "ios-native":
      return viaNativeApp(token);
    case "android-twa":
      return viaDigitalGoods(token);
    case "ios-app":
      return viaStoreKit(token);
    default:
      return { asked: false, found: 0, restored: 0 };
  }
}
