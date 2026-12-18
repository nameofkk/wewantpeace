/**
 * 토스 미니앱(앱인토스) 안에서만 캐빈을 토스 규칙에 맞춘다. 웹·앱 화면은 그대로다.
 *
 * 왜: 2026-03-28 새 버전 반려, 그 뒤 "정책 위반으로 노출 중단" (토스 콘솔, 12-17 확인).
 *   1. 토스 내비게이션 바의 뒤로가기와 미니앱 자체 뒤로가기가 같이 보임 → apps-in-toss.config.ts 에서 토스 쪽 뒤로가기를 끈다.
 *      캐빈은 창마다 자기 Back 이 있고, 휴대폰 뒤로가기(안드로이드 버튼·iOS 밀기)는 주소의 # 기록으로 창을 닫는다.
 *   2. 불필요한 확대·축소(핀치 줌) → 토스 빌드의 viewport(app/layout.tsx) + 여기서 touch-action·iOS gesture 막기.
 *      지구본 돌리기·확대는 캐빈이 직접 처리하는 손가락 이벤트라 그대로 된다.
 * 서비스 오픈 정책(developers-apps-in-toss.toss.im/guide/undefined.md)에 맞춰 함께 막는 것:
 *   2-3 로그인은 토스 로그인만: 로그인 창에 "토스로 계속하기" 하나만 남긴다 (bridge.ts signIn("toss")).
 *   2-3 디지털 상품은 토스 인앱 결제만: 아직 연동 전이라 요금제·결제로 가는 길을 숨긴다 (bridge.ts checkout 도 막음).
 *   2-2 자사 앱 설치 유도 금지: 구글 플레이 링크·QR, 앱 위젯 소개 창을 숨긴다.
 *   2-2 공유 링크가 자사 웹사이트로 가면 안 됨: 공유 버튼을 숨긴다 (토스 내비게이션 바 "더보기 > 공유하기"가 미니앱 링크를 보낸다).
 */

/** 토스에서 열면 안 되는 캐빈 창(주소의 #). 열리면 캐빈 첫 화면으로 돌린다 */
const BLOCKED = /^#(plans|widgets|shelf|business-[a-z-]+)$/;

const CSS = `
html,body{touch-action:pan-x pan-y}
#wAuth .sso [data-sso="Apple"],#wAuth .sso [data-sso="Google"],#wAuth .or,#wAuth #tForm,#wAuth .tfoot{display:none!important}
a[href="#plans"],a[href="#widgets"],a[href="#shelf"],a[href^="#business"],a[href^="/business"],[data-v="plans"],[data-v="shelf"],
.upsell,#proCta,.wgga,.gapp,a[href*="play.google.com"],a[href*="apps.apple.com"],
[data-share],[data-share-app],.plc:has([data-share-app]){display:none!important}
`;

const TOSS_BTN: Record<string, string> = {
  en: "Continue with Toss",
  ko: "토스로 계속하기",
  ja: "Tossで続ける",
  zh: "使用 Toss 继续",
  es: "Continuar con Toss",
  pt: "Continuar com Toss",
  fr: "Continuer avec Toss",
  ru: "Продолжить с Toss",
  ar: "المتابعة باستخدام Toss",
  id: "Lanjutkan dengan Toss",
};

let on = false;

/** 캐빈을 짓기 전에 한 번 부른다 (components/v2/V2App.tsx). 토스 밖이면 아무것도 하지 않는다 */
export function tossMode(lang: string): void {
  if (on || typeof window === "undefined") return;
  on = true;

  const st = document.createElement("style");
  st.id = "wwp-toss";
  st.textContent = CSS;
  document.head.appendChild(st);

  // iOS 는 viewport 의 user-scalable=no 를 무시할 때가 있어 확대 몸짓 자체를 막는다 (캐빈의 지구본은 touch·pointer 이벤트를 쓴다)
  const stop = (e: Event) => e.preventDefault();
  for (const ev of ["gesturestart", "gesturechange", "gestureend"]) document.addEventListener(ev, stop, { passive: false });

  // 막힌 창으로 가는 주소(옛 알림·북마크의 #plans 등)는 캐빈 첫 화면으로. 캐빈의 hashchange 보다 먼저 붙인다
  const guard = () => {
    if (BLOCKED.test(location.hash)) history.replaceState(null, "", location.pathname + location.search);
  };
  guard();
  window.addEventListener("hashchange", guard);

  // 로그인 창(#wAuth)은 단계가 바뀔 때마다 안을 새로 그린다: 그릴 때마다 토스 버튼을 넣는다.
  // 누르면 캐빈의 [data-sso] 처리가 WWP_API.signIn("toss") 를 부른다 (bridge.ts)
  const label = TOSS_BTN[lang] || TOSS_BTN.en;
  const addToss = () => {
    const sso = document.querySelector("#wAuth .sso");
    if (!sso || sso.querySelector('[data-sso="Toss"]')) return;
    const b = document.createElement("button");
    b.type = "button";
    b.className = "tbtn";
    b.dataset.sso = "Toss";
    b.textContent = label;
    sso.prepend(b);
  };
  new MutationObserver(addToss).observe(document.body, { childList: true, subtree: true });
  addToss();
}
