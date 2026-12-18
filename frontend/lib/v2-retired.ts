/**
 * 은퇴하는 옛 화면 주소 → 캐빈(새 첫 화면 /)의 해당 창.
 *
 * 근거: 디자인 이식 지시문 docs/handoff-main-service-1214.md 5-3, 12/15 신혁님 결정(캐빈을 첫 화면 / 으로).
 * 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1, lib/v2-home.ts)가 켜졌을 때만 middleware.ts 가 쓴다.
 * 꺼져 있으면 옛 화면이 지금처럼 열린다.
 * 메일·푸시·북마크·앱 바로가기에 남은 옛 주소(/map, /settings 등)도 이 길로 살린다.
 *
 * 2026-12-17 추가(배포 전 노출 전수조사, 권장안대로): /search, /community/*, /login 도 캐빈으로.
 *   새 디자인이 없고 새 화면 어디에서도 링크하지 않아 옛 북마크로만 들어온다. 서버 API·글 데이터는 그대로 둔다.
 *   /login 은 옛 커뮤니티 글쓰기 등이 보내던 곳이고, 캐빈 로그인은 캐빈 안(#login)에서 시작해 캐빈으로 돌아온다.
 *   토스 미니앱은 정적 묶음이라 미들웨어를 거치지 않으므로 토스 전용 주소(/issues/view 등)에는 영향이 없다.
 *
 * 일부러 뺀 것:
 * - /issues/view, /issues/country-view : 토스 미니앱이 쓴다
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
  "/search": "/#list",
  "/login": "/#login",
};

/** 아래 주소로 시작하는 곳은 전부 같은 창으로 (정확한 주소만 보는 RETIRED 와 따로) */
const RETIRED_PREFIX: [string, string][] = [["/community", "/#list"]];

/**
 * 토스 미니앱 묶음(정적 파일, build-toss.sh)은 미들웨어가 없어서 app/layout.tsx 의 첫 스크립트가 같은 표로 옮긴다.
 * 토스 콘솔의 주요 기능 바로가기(intoss://wewantpeace/home·/tension·/map)가 옛 화면 대신 캐빈 창을 열게 하려는 것.
 */
export const RETIRED_TABLE = { exact: RETIRED, prefix: RETIRED_PREFIX };

/** 스위치가 켜져 있고 옛 주소면 캐빈 쪽 주소(해시 포함), 아니면 null. 끝의 / 는 무시한다. */
export function retiredTarget(pathname: string, on: boolean = V2_HOME): string | null {
  if (!on) return null;
  const p = pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
  if (Object.prototype.hasOwnProperty.call(RETIRED, p)) return RETIRED[p];
  for (const [pre, to] of RETIRED_PREFIX) if (p === pre || p.startsWith(pre + "/")) return to;
  return null;
}
