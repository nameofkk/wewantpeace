/**
 * 은퇴하는 옛 화면 주소 → 캐빈(새 첫 화면 /)의 해당 창.
 *
 * 근거: 디자인 이식 지시문 docs/handoff-main-service-1214.md 5-3, 12/15 신혁님 결정(캐빈을 첫 화면 / 으로).
 * 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1, lib/v2-home.ts)가 켜졌을 때만 middleware.ts 가 쓴다.
 * 꺼져 있으면 옛 화면이 지금처럼 열린다.
 * 메일·푸시·북마크·앱 바로가기에 남은 옛 주소(/map, /settings 등)도 이 길로 살린다.
 *
 * 일부러 뺀 것:
 * - /search, /community/* : 지시문 3장 결정(남길지) 뒤에 정한다
 * - /issues/view, /issues/country-view, /community/post-view : 토스 미니앱이 쓴다
 * - /login : 앱 WebView 의 구글 로그인 복귀(checkGoogleRedirectResult)가 아직 여기서만 처리된다
 * - /settings/ 아래 다른 주소 : 앞으로 생길 /settings/business 같은 새 페이지를 잘못 보내지 않도록 정확한 주소만
 */
import { V2_HOME } from "./v2-home";

const RETIRED: Record<string, string> = {
  "/onboarding": "/",
  "/home": "/#board",
  "/map": "/#window",
  "/tension": "/#board",
  "/feed": "/#list",
  "/notifications": "/#inbox",
  "/settings": "/#settings",
  "/settings/referral": "/#shelf",
  "/settings/glossary": "/#method",
};

/** 스위치가 켜져 있고 옛 주소면 캐빈 쪽 주소(해시 포함), 아니면 null. 끝의 / 는 무시한다. */
export function retiredTarget(pathname: string, on: boolean = V2_HOME): string | null {
  if (!on) return null;
  const p = pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
  return Object.prototype.hasOwnProperty.call(RETIRED, p) ? RETIRED[p] : null;
}
