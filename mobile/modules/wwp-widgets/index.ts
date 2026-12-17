/**
 * WeWantPeace 위젯·다이내믹 아일랜드 네이티브 모듈 (mobile/modules/wwp-widgets).
 *
 * 안드로이드: 홈 화면 위젯(지구본, 소식) 설정과 새로 고침.
 * iOS: 위젯(App Group 에 설정 저장 + WidgetKit 새로 고침)과 라이브 액티비티(다이내믹 아일랜드).
 */
import { Platform } from "react-native";
import { requireOptionalNativeModule } from "expo";

/** Swift IssueAlertAttributes.ContentState 와 서버 worker/push/live_activity.py content_state 와 같은 모양 */
export type IssueAlertState = {
  issueId: string;
  country: string;
  title: string;
  /** 심각도 4단계: 1 관심 · 2 주의 · 3 경계 · 4 심각 */
  level: number;
  verified: boolean;
  sources: number;
  url: string;
  /** 유닉스 초 */
  eventAt: number;
  followed: boolean;
};

export type LiveActivityToken = {
  kind: "start" | "update";
  token: string;
  activityId?: string;
  sandbox: boolean;
};

type NativeModule = {
  setConfig(countries: string[], lang: string | null): void;
  reload(): void;
  isLiveActivitySupported(): boolean;
  startLiveActivity(state: IssueAlertState): Promise<string | null>;
  endLiveActivities(): Promise<void>;
  pendingLiveActivityTokens(): LiveActivityToken[];
  clearLiveActivityTokens(tokens: string[]): void;
  addListener?(event: "onLiveActivityToken", cb: (t: LiveActivityToken) => void): { remove(): void };
};

// 새 빌드 전(모듈이 없는 예전 앱)에도 앱이 죽지 않게 없으면 null
const native = requireOptionalNativeModule<NativeModule>("WwpWidgets");

export const widgetsAvailable = !!native;

export function setWidgetConfig(countries: string[], lang: "ko" | "en" | null) {
  try {
    native?.setConfig(countries, lang);
  } catch (e) {
    console.warn("[widgets] setConfig 실패", e);
  }
}

export function reloadWidgets() {
  try {
    native?.reload();
  } catch {}
}

export function liveActivitySupported(): boolean {
  return Platform.OS === "ios" && !!native?.isLiveActivitySupported();
}

/** 앱이 켜져 있을 때 새 소식을 받으면 직접 띄운다(꺼져 있을 때는 서버가 푸시로 띄움) */
export async function startIssueActivity(state: IssueAlertState): Promise<string | null> {
  if (!liveActivitySupported()) return null;
  try {
    return (await native?.startLiveActivity(state)) ?? null;
  } catch (e) {
    console.warn("[widgets] 라이브 액티비티 시작 실패", e);
    return null;
  }
}

export async function endIssueActivities() {
  if (!liveActivitySupported()) return;
  await native?.endLiveActivities();
}

/** 아직 서버에 못 보낸 토큰(앱이 백그라운드에서 받은 것 포함) */
export function pendingTokens(): LiveActivityToken[] {
  if (!liveActivitySupported()) return [];
  return native?.pendingLiveActivityTokens() ?? [];
}

export function markTokensSent(tokens: string[]) {
  if (!tokens.length) return;
  native?.clearLiveActivityTokens(tokens);
}

export function onLiveActivityToken(cb: (t: LiveActivityToken) => void): () => void {
  if (!liveActivitySupported() || !native?.addListener) return () => {};
  const sub = native.addListener("onLiveActivityToken", cb);
  return () => sub.remove();
}
