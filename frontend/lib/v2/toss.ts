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
 *   2-3 같은 이유로 살 수 없는 유료 요금제(Pro·Business) 안내도 지운다: 요금제 이름표, Pro 전용 스위치 줄, Pro 레이어 표시,
 *       시간 여행 안내 문장, 주간 보고서(Business) 줄. 잠긴 기능을 누르면 뜨는 "Pro 에 포함" 안내와 팔로우 한도 문장은
 *       요금제 이름 없는 문장으로 바꾼다 (2026-12-18 콘솔 스크린샷 점검에서 "Pro 50건, Business 200건" 등이 보임).
 *   2-3 내 계정 창의 "플랜" 줄(Free 한도 문장과 플랜 보기·관리 버튼)과 플랜 관리 주소(#manage, PR #80)도 토스에선 숨긴다.
 */

/** 토스에서 열면 안 되는 캐빈 창(주소의 #). 열리면 캐빈 첫 화면으로 돌린다 */
const BLOCKED = /^#(plans|manage|widgets|shelf|business-[a-z-]+|weekly-report|printer)$/;

const CSS = `
html,body{touch-action:pan-x pan-y}
#wAuth .sso [data-sso="Apple"],#wAuth .sso [data-sso="Google"],#wAuth .or,#wAuth #tForm,#wAuth .tfoot{display:none!important}
a[href="#plans"],a[href="#widgets"],a[href="#shelf"],a[href^="#business"],a[href^="/business"],[data-v="plans"],[data-v="shelf"],
.upsell,#proCta,.wgga,.gapp,a[href*="play.google.com"],a[href*="apps.apple.com"],
[data-share],[data-share-app],.plc:has([data-share-app]),
#plnA,#tmNote,.tpl,.hpro,#layBk .lpb em.pro{display:none!important}
a[href="#manage"],#wAuth .arow:has(> a[href="#plans"]),#wAuth .arow:has(> a[href="#manage"]),
#wAuth .arow:has(> a[href*="play.google.com"]),#wAuth .arow:has(> a[href*="apps.apple.com"]){display:none!important}
`;

/** 잠긴 기능 안내를 바꿀 문장. follow: 팔로우 한도(2곳)에 닿았을 때, other: 그 밖의 잠긴 기능 */
const LOCK_MSG: Record<string, { follow: string; other: string }> = {
  en: { follow: "You can follow up to 2 places. Unfollow one, then add another.", other: "This isn't available in the Toss mini app yet." },
  ko: { follow: "팔로우는 2곳까지 할 수 있습니다. 한 곳을 팔로우 취소한 뒤 다시 추가해 주세요.", other: "토스 미니앱에서는 아직 제공하지 않는 기능입니다." },
  ja: { follow: "フォローできるのは2か所までです。1か所のフォローを外してから追加してください。", other: "この機能はTossミニアプリではまだ使えません。" },
  zh: { follow: "最多可关注 2 个地方。请先取消关注一个，再添加。", other: "此功能暂未在 Toss 小程序中提供。" },
  es: { follow: "Puedes seguir hasta 2 lugares. Deja de seguir uno y luego añade otro.", other: "Esta función aún no está disponible en la miniapp de Toss." },
  pt: { follow: "Você pode seguir até 2 lugares. Deixe de seguir um e depois adicione outro.", other: "Este recurso ainda não está disponível no miniapp da Toss." },
  fr: { follow: "Vous pouvez suivre jusqu'à 2 lieux. Cessez d'en suivre un, puis ajoutez-en un autre.", other: "Cette fonction n'est pas encore disponible dans la mini-app Toss." },
  ru: { follow: "Можно следить максимум за 2 местами. Отпишитесь от одного, затем добавьте другое.", other: "Эта функция пока недоступна в мини-приложении Toss." },
  ar: { follow: "يمكنك متابعة مكانين كحد أقصى. ألغِ متابعة أحدهما ثم أضف مكانًا آخر.", other: "هذه الميزة غير متاحة بعد في تطبيق Toss المصغر." },
  id: { follow: "Anda bisa mengikuti hingga 2 tempat. Berhenti ikuti satu, lalu tambahkan yang lain.", other: "Fitur ini belum tersedia di aplikasi mini Toss." },
};

/** 요금제 이름이 든 문장인지 (번역해도 Pro·Business 는 영어 그대로 둔다: i18n/ko.js 머리말). JS 의 \b 는 ASCII 기준이라 "Pro로"·"Proの" 도 잡힌다 */
const PLAN_RX = /\b(Pro|Business)\b/;
/** 팔로우 한도 문장인지: 원문 "Free follows 2 places. Unfollow one, or follow 10 with Pro." 는 어느 언어든 숫자 2 와 10 이 남는다 */
const isFollowLimit = (t: string) => /(^|\D)2(\D|$)/.test(t) && /(^|\D)10(\D|$)/.test(t);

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

  // 유료 요금제 안내 지우기. 캐빈은 창을 열 때·로그인 상태가 바뀔 때 안을 다시 그리므로 바뀔 때마다 다시 본다
  const msg = LOCK_MSG[lang] || LOCK_MSG.en;
  const hideRow = (el: Element) => {
    const row = el.closest(".sw, .tmsh") || el;
    if ((row as HTMLElement).style.display !== "none") (row as HTMLElement).style.display = "none";
  };
  // 요금제 이름이 든 문장만 바꾼다. 바꾼 문장엔 요금제 이름이 없어서 다시 건드리지 않는다
  // (같은 문장인지 글자로 비교하면 언어 사전이 띄어쓰기를 고칠 때마다 서로 고쳐 쓰며 멈추지 않는다)
  const fixText = (el: Element | null, lockToast: boolean) => {
    if (!el) return;
    const t = el.textContent || "";
    if (!PLAN_RX.test(t)) return;
    el.textContent = isFollowLimit(t) || !lockToast ? msg.follow : msg.other;
  };
  const stripPlans = () => {
    // Pro 전용 스위치·버튼이 든 줄(하루 알림 한도, 요약으로 받기, 조용한 시간, 매일판, 순간 공유)
    document.querySelectorAll("#wCons [data-pro]").forEach(hideRow);
    // 주간 보고서(Business) 줄
    document.querySelectorAll('#wCons a[href="#weekly-report"]').forEach(hideRow);
    // 잠긴 기능을 누르면 뜨는 안내(자물쇠 토스트)와 팔로우 한도 문장
    document.querySelectorAll("#toast .ti-lock .tm").forEach((el) => fixText(el, true));
    fixText(document.getElementById("tErr"), false);
    fixText(document.getElementById("plErr"), false);
  };

  new MutationObserver(() => {
    addToss();
    stripPlans();
  }).observe(document.body, { childList: true, subtree: true, characterData: true });
  addToss();
  stripPlans();
}
