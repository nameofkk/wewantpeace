/**
 * WebView <-> Native 통신 브릿지.
 *
 * Web→Native: window.ReactNativeWebView.postMessage(JSON)
 * Native→Web: webViewRef.injectJavaScript → window.__handleNativeMessage(msg)
 */

import { WebView } from "react-native-webview";
import { Platform } from "react-native";
import { RefObject } from "react";

// ── Web → Native 메시지 타입 ──
export type WebToNativeMessage =
  | { type: "PURCHASE_REQUEST"; payload: { productId: string; authToken: string } }
  | { type: "GET_PRODUCTS"; payload: Record<string, never> }
  | { type: "GET_FCM_TOKEN"; payload: Record<string, never> }
  | { type: "RESTORE_PURCHASES"; payload: { authToken: string } }
  | { type: "REGISTER_FCM_TOKEN"; payload: { token: string; authToken: string } }
  | { type: "OPEN_URL"; payload: { url: string } }
  // 홈 화면 위젯·다이내믹 아일랜드: 팔로우 나라, 언어, (로그인했으면) 방금 받은 토큰
  | {
      type: "WIDGET_SYNC";
      payload: { countries: string[]; lang: "ko" | "en"; authToken?: string; liveActivity?: boolean };
    };

// ── Native → Web 메시지 타입 ──
export type NativeToWebMessage =
  | { type: "PURCHASE_RESULT"; payload: { success: boolean; cancelled?: boolean; error?: string; productId?: string; purchaseToken?: string; transactionId?: string } }
  | { type: "PRODUCTS_RESULT"; payload: { products: Array<{ productId: string; title: string; price: string }> } }
  | { type: "FCM_TOKEN"; payload: { token: string } }
  | { type: "PUSH_NOTIFICATION_CLICK"; payload: { url: string } }
  // 구매 복원 결과 (frontend/lib/restore-purchases.ts 가 기다림)
  | { type: "RESTORE_RESULT"; payload: { success: boolean; found: number; restored: number; ownedByOther?: boolean; error?: string } }
  // 네이티브가 새 토큰을 서버에 맡겨야 할 때 웹에 WIDGET_SYNC 를 다시 보내 달라고 한다(로그인 토큰은 1시간이면 만료)
  | { type: "REQUEST_WIDGET_SYNC"; payload: Record<string, never> };

/**
 * WebView에 주입할 JavaScript (로드 전).
 * window.__REACT_NATIVE__, __NATIVE_PLATFORM__, __nativeBridge 설정.
 */
export function getInjectedJavaScript(): string {
  const platform = Platform.OS; // "android" | "ios"
  return `
    (function() {
      window.__REACT_NATIVE__ = true;
      window.__NATIVE_PLATFORM__ = "${platform}";
      // 이 앱 빌드가 처리할 수 있는 웹 요청 (옛 빌드에는 없음 → 웹이 기다리지 않고 넘어감)
      window.__NATIVE_CAPS__ = ["restore"];
      window.__nativeBridge = {
        postToNative: function(type, payload) {
          if (window.ReactNativeWebView) {
            window.ReactNativeWebView.postMessage(JSON.stringify({ type: type, payload: payload || {} }));
          }
        }
      };
      // Native→Web 메시지 핸들러 (네이티브에서 injectJavaScript로 호출)
      window.__handleNativeMessage = function(msg) {
        // 이벤트 디스패치 → 웹 코드에서 addEventListener로 수신
        window.dispatchEvent(new CustomEvent('nativeMessage', { detail: msg }));
      };
      // mailto/tel 링크 클릭 → 네이티브에서 처리 (Android WebView에서 직접 못 열음)
      document.addEventListener('click', function(e) {
        var el = e.target;
        while (el && el.tagName !== 'A') el = el.parentElement;
        if (el && el.href && (el.href.startsWith('mailto:') || el.href.startsWith('tel:'))) {
          e.preventDefault();
          if (window.ReactNativeWebView) {
            window.ReactNativeWebView.postMessage(JSON.stringify({ type: 'OPEN_URL', payload: { url: el.href } }));
          }
        }
      }, true);
    })();
    true;
  `;
}

/**
 * Native → WebView 메시지 전송
 */
export function sendToWebView(
  webViewRef: RefObject<WebView | null>,
  message: NativeToWebMessage,
): void {
  // JSON.parse를 사용하여 XSS 방지 (직접 JS 컨텍스트에 삽입하지 않음)
  const encoded = JSON.stringify(JSON.stringify(message));
  const js = `
    if (window.__handleNativeMessage) {
      window.__handleNativeMessage(JSON.parse(${encoded}));
    }
    true;
  `;
  webViewRef.current?.injectJavaScript(js);
}

/**
 * Web→Native 메시지 파싱 (onMessage 핸들러에서 사용)
 */
export function parseWebMessage(data: string): WebToNativeMessage | null {
  try {
    const msg = JSON.parse(data);
    if (msg && typeof msg.type === "string") {
      return msg as WebToNativeMessage;
    }
  } catch {
    // ignore parse errors
  }
  return null;
}
