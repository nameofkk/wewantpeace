/**
 * 팀원 기능이 /v2 화면에 그리는 작은 조각들의 공통 도구.
 *
 * 새 모양은 만들지 않고 시안에 이미 있는 부품(class)을 그대로 쓴다.
 *   알림 띠: #toast 안의 .ti (시안 toast() 와 같은 구조)
 *   덮개 창: .ov > .ovb.sm, 버튼 .tbtn / .btn.sm, 입력 .fg, 버튼 줄 .fba, 설명 .fbp
 *   패널 머리: .ph, 패널 바닥 줄: .pf, 빈 상태: .empty
 * 시안에 없는 아주 작은 배치(줄 간격 등)만 TEAM_CSS 에 둔다. 원래 세션이 시안에 정식 자리를 만들면 지운다.
 */

export const esc = (s: unknown) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c] as string);

export const $ = <T extends Element = HTMLElement>(q: string, r: ParentNode = document) => r.querySelector<T>(q);
export const $$ = <T extends Element = HTMLElement>(q: string, r: ParentNode = document) => [...r.querySelectorAll<T>(q)];

/* 시안 toast() 의 아이콘 그대로 */
const TI: Record<string, string> = {
  ok: '<svg viewBox="0 0 20 20"><path d="M5 10.4l3.3 3.3L15.2 6.8"/></svg>',
  info: '<svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="7.2"/><path d="M10 9.2v4.6"/><circle class="f" cx="10" cy="6.4" r="1"/></svg>',
  lock: '<svg viewBox="0 0 20 20"><rect x="4.8" y="8.8" width="10.4" height="8" rx="1.6"/><path d="M7.2 8.8V6.9a2.8 2.8 0 0 1 5.6 0v1.9"/></svg>',
};

export function toast(msg: string, o: { ic?: "ok" | "info" | "lock"; link?: [string, string]; ms?: number } = {}) {
  const box = document.getElementById("toast");
  if (!box) return;
  const ic = o.ic || "ok";
  const el = document.createElement("div") as HTMLDivElement & { _k?: number; _t?: number; _kill?: () => void };
  el.className = "ti ti-" + ic;
  el.setAttribute("role", ic === "lock" ? "alert" : "status");
  el.innerHTML = `<span class="tic" aria-hidden="true">${TI[ic] || TI.ok}</span><span class="tm"></span>${
    o.link ? `<a class="ta" href="${esc(o.link[1])}">${esc(o.link[0])}</a>` : ""
  }<button class="tx" aria-label="Dismiss"></button>`;
  (el.querySelector(".tm") as HTMLElement).textContent = msg;
  const kill = () => {
    if (el._k) return;
    el._k = 1;
    clearTimeout(el._t);
    el.classList.add("out");
    el.classList.remove("in");
    setTimeout(() => el.remove(), 260);
  };
  el._kill = kill;
  el.addEventListener("click", (e) => {
    const t = e.target as HTMLElement;
    if (t.closest(".ta") || t.closest(".tx")) kill();
  });
  box.append(el);
  const live = [...box.children].filter((x) => !(x as typeof el)._k) as (typeof el)[];
  if (live.length > (innerWidth < 900 ? 2 : 3)) live[0]._kill?.();
  requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add("in")));
  el._t = window.setTimeout(kill, o.ms || (o.link ? 6000 : 4200));
}

/* ── 덮개 창 하나를 돌려 쓴다 ─────────────────────────────── */

let ov: HTMLDivElement | null = null;
let lastFocus: Element | null = null;

function closeOv() {
  if (!ov) return;
  ov.classList.remove("on");
  if (!document.querySelector(".ov.on")) document.body.classList.remove("sheet");
  try {
    (lastFocus as HTMLElement | null)?.focus?.({ preventScroll: true });
  } catch {
    /* 무시 */
  }
}

export function sheet(html: string, labelId: string): HTMLElement {
  if (!ov) {
    ov = document.createElement("div");
    ov.className = "ov";
    ov.id = "teamOv";
    ov.setAttribute("role", "dialog");
    ov.innerHTML = `<div class="ovb sm"><button class="x" data-tx aria-label="Close">×</button><div id="teamC"></div></div>`;
    (document.getElementById("v2root") || document.body).append(ov);
    ov.addEventListener("click", (e) => {
      const t = e.target as HTMLElement;
      if (t === ov || t.closest("[data-tx]")) closeOv();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && ov?.classList.contains("on")) closeOv();
    });
  }
  ov.setAttribute("aria-labelledby", labelId);
  const c = ov.querySelector("#teamC") as HTMLElement;
  c.innerHTML = html;
  if (!ov.classList.contains("on")) lastFocus = document.activeElement;
  ov.classList.add("on");
  document.body.classList.add("sheet");
  return c;
}

/**
 * 휴대폰 벽(보드·콘솔·선반)과 덮개 창은 시안이 장(페이지)으로 잘라 보여 준다. 시안은 벽의 바로 아래 자식이 바뀔 때만
 * 다시 자르므로, 패널 안에 팀원 칸을 넣거나 글이 바뀐 뒤에는 다시 자르라고 알려 준다 (안 하면 1장이 아래로 넘쳐 잘림).
 * 시안이 이 길(window.__pgw.all)을 없애면 아무것도 하지 않는다.
 */
export function relayout() {
  try {
    const g = (window as unknown as { __pgw?: { all?: () => void; PS?: Map<Element, { key?: string | null }> } }).__pgw;
    // 넓은 화면의 칸(.pb)은 벽 크기·글 길이가 같으면 다시 자르지 않는다. 칸 밑에 줄(.pf)을 더하면 칸만 낮아지므로 기억을 지워 다시 자르게 한다
    g?.PS?.forEach((st) => {
      st.key = null;
    });
    g?.all?.();
  } catch {
    /* 무시 */
  }
}

export const sheetBody = () => document.getElementById("teamC");
export const closeSheet = closeOv;

/* ── 작은 배치용 스타일 (시안 변수만 씀) ─────────────────────── */

export const TEAM_CSS = `
.tm-since{margin:0 0 8px;padding:8px 10px;border:1px solid var(--line);border-radius:10px;background:rgba(233,238,245,.03);font-size:13.5px;color:var(--dim)}
.tm-since b{color:var(--ink);font-weight:600}
.tm-since .tm-row{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline}
.wall.m .tm-since{padding:6px 10px;margin-bottom:6px}.wall.m .tm-since .tm-x{display:none}.wall.m .tm-since .tm-tg{min-height:28px}
.tm-since .tm-tg{margin-left:auto;background:none;border:0;color:var(--dim);font:inherit;text-decoration:underline;cursor:pointer;min-height:32px;padding:0 2px}
.tm-since ol{margin:6px 0 0;padding:0;list-style:none;display:grid;gap:4px}
.tm-since li a,.tm-since li button{display:block;width:100%;text-align:left;background:none;border:0;padding:4px 0;color:var(--ink);font:inherit;cursor:pointer;text-decoration:none;border-top:1px solid var(--line)}
.tm-since li small{display:block;color:var(--dim);font-size:12.5px}
.tm-list{display:grid;gap:0;margin:0 0 12px;padding:0;list-style:none}
.tm-list li{padding:10px 0;border-top:1px solid var(--line);font-size:14.5px}
.tm-list li small,.tm-list time{display:block;color:var(--dim);font-size:12.5px;font-family:var(--mono,ui-monospace,Menlo,monospace)}
.tm-list li a{color:var(--ink);white-space:nowrap}
.tm-list li .tm-lnk{display:block;color:var(--ink)}
.tm-line{display:block;margin-top:6px;color:var(--dim);font-size:13px}
.tm-lnk{background:none;border:0;padding:0;min-height:32px;color:inherit;font:inherit;text-decoration:underline;cursor:pointer;text-align:left}
.tm-trk{color:var(--dim)}
.tm-perks{margin:0 0 12px;padding-left:18px;color:var(--dim);font-size:14px}
.tm-sw{display:flex;gap:12px;align-items:center;justify-content:space-between;margin:0 0 12px}
.tm-sw small{display:block;color:var(--dim);font-size:12.5px}
.tm-note{white-space:pre-wrap;font-size:15px;line-height:1.6;color:var(--ink)}
`;

export function injectCss() {
  if (document.getElementById("team-css")) return;
  const s = document.createElement("style");
  s.id = "team-css";
  s.textContent = TEAM_CSS;
  document.head.append(s);
}
