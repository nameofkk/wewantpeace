/**
 * 홈 화면 위젯·다이내믹 아일랜드 연결 (앱 쪽).
 *
 * - 웹 화면이 WIDGET_SYNC 로 팔로우 나라·언어를 알려 주면 위젯에 저장한다.
 * - iOS 라이브 액티비티 토큰을 서버(/widget/live-activity/token)에 맡긴다.
 *   토큰은 앱이 백그라운드에서 받을 수도 있어서 네이티브가 쌓아 두고, 로그인 토큰이 있을 때 보낸다.
 * - 위젯을 누르면 wewantpeace://open?path=/issues/… 로 앱이 열린다. 그 경로를 웹 화면으로 넘긴다.
 */
import {
  setWidgetConfig,
  pendingTokens,
  markTokensSent,
  liveActivitySupported,
  type LiveActivityToken,
} from "../../modules/wwp-widgets";
import { API_BASE } from "../utils/constants";

/** wewantpeace://open?path=%2Fissues%2F… → "/issues/…" (앱 안 경로만 허용) */
export function pathFromDeepLink(url: string | null | undefined): string | null {
  if (!url || !url.startsWith("wewantpeace://")) return null;
  const m = url.match(/[?&]path=([^&#]+)/);
  if (!m) return "/";
  let path: string;
  try {
    path = decodeURIComponent(m[1]);
  } catch {
    return null;
  }
  if (!path.startsWith("/") || path.startsWith("//") || path.includes("\\")) return null;
  return path;
}

let lastSync: { countries: string[]; lang: "ko" | "en" } | null = null;

export async function handleWidgetSync(payload: {
  countries: string[];
  lang: "ko" | "en";
  authToken?: string;
  liveActivity?: boolean;
}) {
  const countries = (payload.countries || []).filter((c) => /^[A-Z]{2}$/.test(c)).slice(0, 5);
  const lang = payload.lang === "ko" ? "ko" : "en";
  const changed =
    !lastSync || lastSync.lang !== lang || lastSync.countries.join(",") !== countries.join(",");
  if (changed) {
    setWidgetConfig(countries, lang);
    lastSync = { countries, lang };
  }
  if (payload.authToken && payload.liveActivity !== false) {
    await flushLiveActivityTokens(payload.authToken, lang);
  }
}

/** 쌓인 라이브 액티비티 토큰을 서버에 보낸다. 보낸 것만 지운다. */
export async function flushLiveActivityTokens(authToken: string, lang: "ko" | "en") {
  if (!liveActivitySupported()) return;
  const toks = pendingTokens();
  if (!toks.length) return;
  const sent: string[] = [];
  for (const t of toks) {
    if (await postToken(t, authToken, lang)) sent.push(t.token);
  }
  markTokensSent(sent);
}

async function postToken(t: LiveActivityToken, authToken: string, lang: "ko" | "en"): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/widget/live-activity/token`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${authToken}` },
      body: JSON.stringify({
        kind: t.kind,
        token: t.token,
        activity_id: t.activityId ?? null,
        lang,
        sandbox: t.sandbox,
      }),
    });
    return res.ok;
  } catch {
    return false;
  }
}
