/**
 * 친구 추천 코드 보관 (서버 PR #25: 친구 3명 가입마다 추천인 Pro 30일, 가입한 친구 Pro 7일).
 *
 * 초대 링크는 https://www.wewantpeace.live/?ref=ABCD1234 모양이다 (/me/referral 의 referral_url).
 * 예전에는 가입할 때 이 코드를 서버에 보내지 않아 추천이 실제로 쌓이지 않았다.
 * 이제 들어올 때 코드를 30일 보관하고, 가입(/auth/register) 때 referral_code 로 함께 보낸다.
 * ?ref=share_x, ?ref=threads 같은 유입 표시는 추천 코드가 아니라서 보관하지 않는다.
 */
const KEY = "wwp_ref_code";
const KEEP_MS = 30 * 24 * 3600e3;
const CODE = /^[A-Z0-9]{8}$/;

export function captureReferral(search: string = typeof location !== "undefined" ? location.search : ""): void {
  try {
    const raw = new URLSearchParams(search).get("ref") || "";
    const code = raw.trim().toUpperCase();
    if (!CODE.test(code)) return;
    localStorage.setItem(KEY, JSON.stringify({ code, at: Date.now() }));
  } catch {
    /* 저장소를 못 쓰면 추천 없이 진행 */
  }
}

export function pendingReferral(): string | undefined {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) || "null") as { code?: string; at?: number } | null;
    if (!v?.code || !CODE.test(v.code) || !v.at || Date.now() - v.at > KEEP_MS) return undefined;
    return v.code;
  } catch {
    return undefined;
  }
}

/** 가입이 끝나면 지운다 (한 번만 쓰이게) */
export function clearReferral(): void {
  try {
    localStorage.removeItem(KEY);
  } catch {
    /* 무시 */
  }
}
