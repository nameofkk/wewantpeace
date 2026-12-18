/**
 * 팀원 서버 기능(PR #20~#29)을 /v2 화면(시안 스크립트가 그린 DOM)에 잇는다.
 *
 * 시안(design/prototype/index.html)은 원래 세션이 계속 고치는 디자인 원본이라 손대지 않고,
 * 시안이 그려 둔 자리(아래 "기대는 자리")를 찾아 실제 데이터·동작을 붙인다.
 * 자리가 없으면(시안이 바뀌면) 그 기능만 조용히 건너뛴다. 서버 기능이 아직 없을 때도(배포 전) 시안 동작 그대로.
 *
 * 기대는 자리 (시안을 고칠 때 이 id·속성을 유지하거나, 바뀌면 여기도 함께 고친다)
 *   .pn.brief .flt            지난 방문 이후 칸을 이 아래에 넣음 (#22)
 *   .pn.bFx                   정정 칸 바닥에 "전체 기록 보기" (#22)
 *   #cardC .cmeta, #cardH     카드에 긴장도 순위 한 줄 (#21)
 *   #wCons .tg[data-off="Daily edition off."]   매일판 스위치 (#29)
 *   [data-invite] #invP #invN 초대 버튼·진행 막대 (#25)
 *   #share #shc #shUrl [data-p] [data-app]   공유 창의 실제 링크 (#28 share_landing)
 *   #wShelf [data-fb="src"]   Help verify 칸에 기여 배지 (#27)
 *   #wNote                    위젯 칸에 지금 위젯이 보여 줄 내용 (#25)
 *   #ovPlans .acct            요금표 아래 후원자 명단·운영 노트 (#26)
 */
import type { V2Data, V2Story } from "@/lib/v2/brief";
import { trackEvent } from "@/lib/analytics";
import * as api from "./api";
import { fixLine, type TeamCtx } from "./enrich";
import { req, signedIn } from "./http";
import { ago, apiLang, pn, tr, type Lang } from "./strings";
import { $, closeSheet, esc, injectCss, relayout, sheet, sheetBody, toast } from "./ui";

type Refresh = () => void;

/* ── 공통 ─────────────────────────────────────────────── */

/** 시안은 제목 끝 두 단어를 줄바꿈 없는 공백(\u00a0)으로 묶는다. 공백을 모두 한 칸으로 바꿔 비교한다 */
const norm = (t: string) => t.replace(/\s+/g, " ").trim();
const storyByTitle = (d: V2Data, h: string) => {
  const want = norm(h);
  return d.stories.find((s) => norm(s.h) === want);
};

/** 시안의 보드 목록에 같은 이야기가 있으면 그걸 눌러 카드를 연다. 없으면 기존 상세 화면으로 */
function openStory(d: V2Data, id: string, lang: Lang) {
  const i = d.stories.findIndex((s) => s.id === id);
  const it = i >= 0 ? $<HTMLElement>(`#brief .it[data-i="${i}"]`) : null;
  if (it) {
    it.click();
    return;
  }
  location.href = `/issues/${encodeURIComponent(id)}?lang=${lang}`;
}

const placeOf = (d: V2Data, cc: string | null) => (cc && d.names[cc]) || cc || "";

/* ── #22 지난 방문 이후 ───────────────────────────────────── */

const SEEN_KEY = "wwp_v2_seen"; // bridge.ts 의 markSeen 과 같은 키
const ANCHOR_KEY = "wwp_v2_since"; // 이번 탭에서는 같은 기준을 쓴다 (새로 고침해도 "바뀐 것 없음"이 되지 않게)

function sinceAnchor(): string | undefined {
  try {
    const kept = sessionStorage.getItem(ANCHOR_KEY);
    if (kept) return kept === "-" ? undefined : kept;
    const seen = localStorage.getItem(SEEN_KEY) || undefined;
    sessionStorage.setItem(ANCHOR_KEY, seen || "-");
    return seen;
  } catch {
    return undefined;
  }
}

function markSeen(now: string) {
  try {
    localStorage.setItem(SEEN_KEY, now);
  } catch {
    /* 무시 */
  }
}

function sinceLastVisit(d: V2Data, lang: Lang): Refresh {
  const list = $(".pn.brief #brief");
  if (!list) return () => {};
  const box = document.createElement("div");
  box.className = "tm-since";
  box.hidden = true;
  box.setAttribute("aria-live", "polite");
  /* 칸은 목록(#brief)의 맨 앞 한 칸으로 둔다: 시안의 "Since you were last here" 쪽지(.slip)와 같은 자리라 휴대폰 벽이 장을 나눌 때
     한 덩이로 옮겨진다(목록 위 머리 쪽에 두면 머리+칸+첫 소식이 짧은 휴대폰 한 장보다 길어 넘쳤다).
     시안이 목록을 다시 그리면(필터 등) 칸이 빠지므로 다시 넣고, 쪽지가 있으면 같은 말을 두 번 하지 않게 뺀다.
     숨길 때 display:none 대신 빼는 까닭: 시안의 장 나누기는 숨은 칸의 높이를 잘못 잰다 */
  const place = () => {
    const want = !box.hidden && !list.querySelector(":scope>.slip");
    if (want) {
      if (list.firstElementChild !== box) list.prepend(box);
    } else if (box.parentElement) box.remove();
  };
  new MutationObserver(place).observe(list, { childList: true });
  // 목록은 보드 안에서 펼치지 않고 덮개 창으로 연다: 벽(보드)은 높이가 정해져 있어 펼치면 아래가 잘린다
  let sheetHtml = "";

  const load = async () => {
    const since = sinceAnchor();
    const r = await api.getChanges(since, [], apiLang(lang));
    if (!r) {
      const was = !box.hidden;
      box.hidden = true;
      place();
      if (was) relayout();
      return;
    }
    markSeen(r.now);
    const c = r.counts;
    const head = r.since_defaulted ? tr(lang, "since_first") : tr(lang, "since_h");
    const when = r.since_defaulted ? "" : tr(lang, "since_ago", { t: ago(lang, r.since) });
    const p = pn(lang);
    const scope = r.scope === "global" ? tr(lang, "since_scope_global") : tr(lang, "since_scope_followed");
    const items = r.items.slice(0, 5);
    const fixes = r.corrections.slice(0, 3);
    const body = r.caught_up ? tr(lang, "since_caught") : tr(lang, "since_counts", { n: c.new_issues, u: c.updated_issues, c: c.corrections });
    const rows = [
      ...items.map(
        (x) =>
          `<li><button type="button" class="tm-lnk" data-tm-open="${esc(x.id)}">${esc(x.title)}</button><small>${esc(placeOf(d, x.country_code))}${p.comma}${esc(
            x.kind === "new" ? tr(lang, "since_new") : tr(lang, "since_upd"),
          )}${p.comma}${esc(tr(lang, x.verified ? "since_ver" : "since_unv", { n: x.sources }))}</small></li>`,
      ),
      ...fixes.map(
        (f) =>
          `<li>${f.issue_id ? `<button type="button" class="tm-lnk" data-tm-open="${esc(f.issue_id)}">` : "<span>"}${esc(fixLine(lang, f, d.names))}${
            f.issue_id ? "</button>" : "</span>"
          }<small>${esc(tr(lang, "since_fix"))}${p.comma}${esc(tr(lang, "ago_t", { t: ago(lang, f.at) }))}</small></li>`,
      ),
    ];
    sheetHtml = rows.length
      ? `<h2 id="tmSiH">${esc(head)}</h2><p class="fbp">${esc([when, scope].filter(Boolean).join(" · "))}</p><p class="fbp">${esc(body)}</p><ol class="tm-list" data-tm-since-list>${rows.join(
          "",
        )}</ol><div class="fba"><button type="button" class="tbtn solid" data-tx>${esc(tr(lang, "close"))}</button></div>`
      : "";
    // 휴대폰 벽(.wall.m)에서는 언제·어느 나라 줄(.tm-x)을 숨겨 두 줄로 줄인다: 칸이 길면 보드 첫 장에 안 들어가 장이 넘쳤다. 두 줄은 목록 창 머리에 그대로 있다
    box.innerHTML = `<div class="tm-row"><b>${esc(head)}</b>${when ? `<span class="tm-x">${esc(when)}</span>` : ""}<span class="tm-x">${esc(scope)}</span></div><div class="tm-row"><span>${esc(body)}</span>${
      sheetHtml ? `<button type="button" class="tm-tg" aria-haspopup="dialog">${esc(tr(lang, "since_show"))}</button>` : ""
    }</div>`;
    box.hidden = false;
    place();
    relayout();
  };

  box.addEventListener("click", (e) => {
    if (!(e.target as HTMLElement).closest(".tm-tg") || !sheetHtml) return;
    const c = sheet(sheetHtml, "tmSiH");
    c.querySelector("[data-tm-since-list]")?.addEventListener("click", (ev) => {
      const o = (ev.target as HTMLElement).closest<HTMLElement>("[data-tm-open]");
      if (!o?.dataset.tmOpen) return;
      closeSheet();
      openStory(d, o.dataset.tmOpen, lang);
    });
  });

  load();
  return () => {
    load();
  };
}

/* ── #22 정정 기록 전체 ───────────────────────────────────── */

function correctionsLog(d: V2Data, lang: Lang, live: boolean) {
  const pn = $(".pn.bFx");
  // 서버에 정정 목록이 있을 때만 버튼을 보인다 (enrich 에서 이미 물어봤다)
  if (!pn || !live) return;
  const pf = document.createElement("div");
  pf.className = "pf";
  pf.innerHTML = `<button type="button" class="tm-lnk">${esc(tr(lang, "fix_all"))}</button>`;
  pn.append(pf);
  relayout();
  pf.querySelector("button")?.addEventListener("click", () => openLog());

  let before: number | null = null;
  const row = (c: api.CorrectionItem) => {
    const t = new Date(c.at);
    const when = `${t.toISOString().slice(0, 10)} ${t.toISOString().slice(11, 16)} UTC`;
    return `<li><time>${esc(when)}</time>${esc(fixLine(lang, c, d.names))}${
      c.issue_id ? ` <a href="/issues/${esc(c.issue_id)}?lang=${lang}">${esc(tr(lang, "fix_open"))}</a>` : ""
    }</li>`;
  };
  const more = async (btn?: HTMLButtonElement) => {
    if (btn) btn.disabled = true;
    const r = await api.getCorrections(apiLang(lang), before, 30);
    const c = sheetBody();
    const ul = c?.querySelector(".tm-list");
    if (!c || !ul) return;
    if (!r) {
      toast(tr(lang, "network"), { ic: "info" });
      if (btn) btn.disabled = false;
      return;
    }
    if (!r.items.length && before == null) ul.outerHTML = `<p class="empty">${esc(tr(lang, "fix_empty"))}</p>`;
    else ul.insertAdjacentHTML("beforeend", r.items.map(row).join(""));
    before = r.next_before_id;
    c.querySelector("[data-tm-more]")?.toggleAttribute("hidden", before == null);
    if (btn) btn.disabled = false;
  };
  const openLog = () => {
    before = null;
    const c = sheet(
      `<h2 id="tmFxH">${esc(tr(lang, "fix_all_h"))}</h2><p class="fbp">${esc(tr(lang, "fix_all_p"))}</p><ol class="tm-list"></ol><div class="fba"><button type="button" class="tbtn" data-tm-more hidden>${esc(
        tr(lang, "more"),
      )}</button><button type="button" class="tbtn solid" data-tx>${esc(tr(lang, "close"))}</button></div>`,
      "tmFxH",
    );
    c.querySelector<HTMLButtonElement>("[data-tm-more]")?.addEventListener("click", (e) => more(e.currentTarget as HTMLButtonElement));
    more();
  };
}

/* ── #21 카드의 긴장도 순위 ─────────────────────────────────── */

function cardRank(d: V2Data, ctx: TeamCtx) {
  const card = $("#cardC");
  if (!card || !ctx.rank || !ctx.rankBy.size) return;
  const total = ctx.rank.total;
  const paint = () => {
    const meta = card.querySelector(".cmeta");
    const h = card.querySelector("#cardH")?.textContent || "";
    if (!meta || meta.querySelector(".tm-trk")) return;
    const s: V2Story | undefined = storyByTitle(d, h);
    const r = s && ctx.rankBy.get(s.cc);
    if (!r) return;
    const ch =
      r.rank_change == null
        ? tr(ctx.lang, "card_rank_new")
        : r.rank_change > 0
          ? tr(ctx.lang, "card_rank_up", { n: r.rank_change })
          : r.rank_change < 0
            ? tr(ctx.lang, "card_rank_down", { n: -r.rank_change })
            : tr(ctx.lang, "card_rank_same");
    const el = document.createElement("span");
    el.className = "tm-trk";
    // 숫자만 고정폭(.num)으로, 문장은 본문 서체로
    const nums = (t: string) => esc(t).replace(/\d+/g, (n) => `<span class="num">${n}</span>`);
    el.innerHTML = `${nums(tr(ctx.lang, "card_rank", { r: r.rank, t: total }))}${pn(ctx.lang).comma}${nums(ch)}`;
    meta.append(el);
  };
  new MutationObserver(paint).observe(card, { childList: true, subtree: true });
  paint();
}

/* ── #29 매일판 스위치 ────────────────────────────────────── */

function dailyEdition(lang: Lang): Refresh {
  // aria-label 로 찾으면 안 된다: 사전(l10n.js)이 aria-label 을 화면 언어로 바꿔 영어 밖 9개 언어에서 못 찾았다
  // (12/17 운영: ko·ja 등에서 스위치가 서버에 안 붙어 눌러도 저장 안 됨). data-* 는 사전이 안 건드린다
  const sw =
    $<HTMLButtonElement>('#wCons .tg[data-off="Daily edition off."]') ??
    $<HTMLButtonElement>('#wCons .tg[aria-label="Daily edition"]');
  if (!sw) return () => {};
  let live = false; // 서버에 매일판 API 가 있는지
  let state: api.DailyEdition | null = null;
  const paint = () => sw.setAttribute("aria-checked", String(!!state?.enabled));

  const load = async () => {
    const r = await req<api.DailyEdition>("/me/daily-edition"); // 토큰이 있으면 붙는다
    if (!r.ok && r.missing) return; // 배포 전: 시안 동작 그대로
    live = true;
    state = r.ok ? r.data : null;
    paint();
  };

  sw.addEventListener("click", async (e) => {
    if (!live) return;
    e.stopPropagation(); // 시안의 예시 동작(#wCons) 대신
    e.preventDefault();
    if (!(await signedIn())) {
      toast(tr(lang, "login_first"), { ic: "info", link: [tr(lang, "log_in"), "#login"] });
      return;
    }
    if (sw.disabled) return;
    sw.disabled = true;
    const want = !state?.enabled;
    const r = await api.putDaily(want);
    sw.disabled = false;
    if (r.ok) {
      state = r.data;
      paint();
      if (window.WWP) window.WWP.daily = r.data.enabled ? r.data : null; // 시안이 보는 받는 시각도 맞춘다
      if (want && !r.data.eligible) toast(tr(lang, "daily_paused"), { ic: "info" });
      else toast(tr(lang, want ? "daily_on" : "daily_off"), { ic: want ? "ok" : "info" });
      return;
    }
    if (r.status === 403) toast(tr(lang, "daily_pro"), { ic: "lock", link: [tr(lang, "see_plans"), "#plans"], ms: 6500 });
    else if (r.code === "NO_EMAIL") toast(tr(lang, "daily_noemail"), { ic: "info" });
    else if (r.status === 401) toast(tr(lang, "login_first"), { ic: "info", link: [tr(lang, "log_in"), "#login"] });
    else toast(tr(lang, "network"), { ic: "info" });
  });

  load();
  return () => {
    load();
  };
}

/* ── #25 초대 ─────────────────────────────────────────────── */

function invite(lang: Lang): Refresh {
  const btn = $<HTMLButtonElement>("[data-invite]");
  const prog = $("#invP");
  const note = $("#invN");
  if (!btn) return () => {};
  let ref: api.ReferralOut | null = null;

  const paint = () => {
    if (!ref) return;
    const per = ref.progress?.invites_per_reward ?? 3;
    const toward =
      ref.progress?.toward_next ?? ref.rewards.filter((x) => x.reward_type !== "pro_7d" && !x.rewarded).length % per;
    if (prog) prog.innerHTML = Array.from({ length: per }, (_, i) => `<i${i < toward ? ' class="f"' : ""}></i>`).join("");
    if (note) {
      note.innerHTML = `<span class="num">${esc(tr(lang, "inv_joined", { n: toward, k: per }))}</span>`;
      note.title = tr(lang, "inv_more", { n: per - toward });
    }
  };

  const load = async () => {
    ref = (await signedIn()) ? await api.getReferral() : null;
    paint();
  };

  btn.addEventListener("click", async (e) => {
    e.stopPropagation(); // 시안의 예시 초대 창(가짜 링크) 대신 실제 링크
    e.preventDefault();
    if (!(await signedIn())) {
      toast(tr(lang, "login_first"), { ic: "info", link: [tr(lang, "log_in"), "#login"] });
      return;
    }
    if (!ref) ref = await api.getReferral();
    if (!ref) {
      toast(tr(lang, "network"), { ic: "info" });
      return;
    }
    paint();
    const text = tr(lang, "inv_text");
    trackEvent("referral_share", { code: ref.referral_code, source: "v2" });
    try {
      if (navigator.share) {
        await navigator.share({ title: "WeWantPeace", text, url: ref.referral_url });
        return;
      }
    } catch (err) {
      if ((err as Error)?.name === "AbortError") return;
    }
    try {
      await navigator.clipboard.writeText(`${text} ${ref.referral_url}`);
      toast(tr(lang, "inv_copied"), { ic: "ok" });
    } catch {
      toast(ref.referral_url, { ic: "info", ms: 9000 });
    }
  });

  load();
  return () => {
    load();
  };
}

/* ── #28 공유 창: 시안의 예시 주소 대신 실제 주소 (share_landing 이 쌓이게) ── */

function shareLinks(d: V2Data, lang: Lang) {
  const ov = $("#share");
  const shc = $("#shc");
  if (!ov || !shc) return;

  // 지금 창이 어느 이야기를 공유하는지: 창의 설명 줄이 "나라: 제목" 이다. 초대 창이면 못 찾고 null
  // (초대는 [data-invite] 에서 실제 링크로 따로 처리한다).
  const current = (): { url: string; story: V2Story } | null => {
    const app = shc.querySelector<HTMLElement>("[data-app][aria-pressed='true']")?.dataset.app || "tg";
    const line = shc.querySelector(".shs")?.textContent || "";
    const want = norm(line);
    const s = d.stories.find((x) => norm(`${x.place}: ${x.h}`) === want);
    if (!s) return null;
    const u = new URL(`/issues/${encodeURIComponent(s.id)}`, location.origin);
    u.searchParams.set("ref", "share");
    u.searchParams.set("ch", app === "rd" ? "reddit" : app === "tg" ? "telegram" : app === "wa" ? "whatsapp" : app === "msg" ? "sheet" : app);
    u.searchParams.set("lang", lang);
    return { url: u.toString(), story: s };
  };

  // 창 내용이 바뀔 때마다 링크 칸을 실제 주소로
  new MutationObserver(() => {
    const c = current();
    const inp = shc.querySelector<HTMLInputElement>("#shUrl");
    if (c && inp && inp.value !== c.url) inp.value = c.url;
  }).observe(shc, { childList: true, subtree: true });

  ov.addEventListener(
    "click",
    (e) => {
      const t = (e.target as HTMLElement).closest<HTMLElement>("[data-p]");
      if (!t) return;
      const k = t.dataset.p;
      if (k !== "copy" && k !== "send") return;
      const c = current();
      if (!c) return;
      e.stopPropagation();
      e.preventDefault();
      const text = shc.querySelector<HTMLTextAreaElement>("#shT")?.value || c.story?.h || "";
      const app = shc.querySelector<HTMLElement>("[data-app][aria-pressed='true']")?.dataset.app || "tg";
      if (k === "copy") {
        navigator.clipboard.writeText(c.url).then(
          () => toast(tr(lang, "link_copied"), { ic: "ok" }),
          () => toast(c.url, { ic: "info", ms: 9000 }),
        );
        trackEvent("share", { channel: "copy", id: c.story?.id, source: "v2" });
        return;
      }
      const enc = encodeURIComponent;
      const target =
        app === "x"
          ? `https://twitter.com/intent/tweet?text=${enc(text)}&url=${enc(c.url)}`
          : app === "rd"
            ? `https://www.reddit.com/submit?url=${enc(c.url)}&title=${enc(text)}`
            : app === "tg"
              ? `https://t.me/share/url?url=${enc(c.url)}&text=${enc(text)}`
              : app === "wa"
                ? `https://wa.me/?text=${enc(`${text} ${c.url}`)}`
                : null;
      trackEvent("share", { channel: app, id: c.story?.id, source: "v2" });
      if (target) window.open(target, "_blank", "noopener");
      else if (navigator.share) navigator.share({ title: "WeWantPeace", text, url: c.url }).catch(() => {});
      else navigator.clipboard.writeText(`${text} ${c.url}`).then(() => toast(tr(lang, "link_copied"), { ic: "ok" }));
      ov.querySelector<HTMLElement>("[data-x]")?.click(); // 보낸 뒤 창을 닫는다 (예시 "게시됨" 화면은 실제가 아니므로)
    },
    true,
  );
}

/* ── #27 기여 배지 ────────────────────────────────────────── */

function verifyBadge(lang: Lang): Refresh {
  const anchor = $("#wShelf [data-fb='src']")?.closest(".pn");
  if (!anchor) return () => {};
  const line = document.createElement("span");
  line.className = "tm-line";
  line.hidden = true;
  anchor.append(line);
  const name = (b: api.BadgeKey) => tr(lang, `badge_${b}` as "badge_contributor");
  const load = async () => {
    const me = (await signedIn()) ? await api.getMyContrib() : null;
    if (!me) {
      line.hidden = true;
      return;
    }
    const parts = [me.badge ? tr(lang, "badge_have", { b: name(me.badge), n: me.accepted }) : tr(lang, "badge_none", { n: me.accepted })];
    if (me.next) parts.push(tr(lang, "badge_next", { b: name(me.next.badge), n: me.next.remaining }));
    if (me.pending) parts.push(tr(lang, "badge_pending", { n: me.pending }));
    const p = pn(lang);
    line.textContent = parts.join(p.stop) + p.stop.trim();
    line.hidden = false;
    relayout();
  };
  load();
  return () => {
    load();
  };
}

/* ── #25 위젯이 지금 보여 줄 내용 ─────────────────────────────── */

function widgetPreview(d: V2Data, lang: Lang): Refresh {
  const wn = $("#wNote");
  if (!wn) return () => {};
  const line = document.createElement("span");
  line.className = "tm-line";
  line.hidden = true;
  wn.insertAdjacentElement("afterend", line);
  const load = async () => {
    const mine = await signedIn();
    const w = await api.getWidget([], apiLang(lang), mine);
    if (!w) {
      line.hidden = true;
      return;
    }
    const p = pn(lang);
    const cut = (s: string) => (s.length > 60 ? s.slice(0, 60).replace(/\s+\S*$/, "") + "…" : s);
    const rows = w.countries.length
      ? w.countries.map((c) => tr(lang, "widget_line", { place: placeOf(d, c.code), n: c.verified_24h }))
      : w.top.slice(0, 2).map((x) => `${placeOf(d, x.country_code)}${p.colon}${cut(x.title)}`);
    if (!rows.length) rows.push(tr(lang, "widget_none"));
    line.textContent = `${rows.join(" · ")}${w.updated_at ? `${p.open}${tr(lang, "widget_upd", { t: ago(lang, w.updated_at) })}${p.close}` : ""}`;
    line.hidden = false;
    relayout();
  };
  load();
  return () => {
    load();
  };
}

/* ── #26 Pro+ 후원자 명단·운영 노트·명단 스위치 ─────────────────── */

function supporters(lang: Lang) {
  const acct = $("#ovPlans .acct");
  if (!acct) return;
  // 서버에 후원 기능이 있을 때만 줄을 보인다.
  // Pro+ 는 2026-12-14 판매 중단: 지금 Pro+ 인 후원자에게만 보인다 (그 밖의 사람에게는 살 수 없는 요금제 안내라서 숨김)
  api.getSupporters().then(async (probe) => {
    if (!probe) return;
    const me = (await signedIn()) ? await api.getSupporterMe() : null;
    if (!me || !me.ok || !(me.data.eligible || me.data.perks_unlocked)) return;
    const row = document.createElement("div");
    row.className = "acct";
    row.innerHTML = `<span>${esc(tr(lang, "perks_h"))}</span><button class="btn sm" data-tm-wall>${esc(tr(lang, "sup_see"))}</button><button class="btn sm" data-tm-notes>${esc(
      tr(lang, "notes_h"),
    )}</button>`;
    acct.insertAdjacentElement("afterend", row);
    relayout();
    row.querySelector("[data-tm-wall]")?.addEventListener("click", () => openWall());
    row.querySelector("[data-tm-notes]")?.addEventListener("click", () => openNotes());
  });

  const wallList = (w: api.SupportersOut | null) =>
    !w || !w.supporters.length
      ? `<p class="empty">${esc(tr(lang, "sup_empty"))}</p>`
      : `<ol class="tm-list">${w.supporters
          .map(
            (s) =>
              `<li>${esc(s.display_name || tr(lang, "sup_anon"))}${s.message ? `<small>${esc(s.message)}</small>` : ""}${
                s.since ? `<small>${esc(tr(lang, "sup_since", { m: s.since }))}</small>` : ""
              }</li>`,
          )
          .join("")}</ol>`;

  const meForm = (me: api.SupporterMe) => {
    const p = me.profile;
    if (!me.eligible) return `<p class="fbp">${esc(tr(lang, "sup_me_paid"))}</p>`;
    return `<form class="tm-me" novalidate><div class="tm-sw"><span><b>${esc(tr(lang, "sup_me_h"))}</b><small>${esc(
      tr(lang, "sup_me_p"),
    )}</small></span><button type="button" class="tg" role="switch" aria-checked="${p.listed}" aria-label="${esc(tr(lang, "sup_me_h"))}" data-tm-listed></button></div>${
      p.hidden_by_admin ? `<p class="fbp">${esc(tr(lang, "sup_me_hidden"))}</p>` : ""
    }<div class="fg"><label for="tmSupN">${esc(tr(lang, "sup_me_name"))}</label><input id="tmSupN" maxlength="40" autocomplete="off" value="${esc(
      p.display_name || "",
    )}"></div><div class="fg"><label for="tmSupM">${esc(tr(lang, "sup_me_msg"))}</label><textarea id="tmSupM" rows="2" maxlength="140">${esc(
      p.message || "",
    )}</textarea></div><div class="err" role="alert" id="tmSupE"></div><div class="fba"><button class="tbtn solid" type="submit">${esc(
      tr(lang, "sup_me_save"),
    )}</button></div></form>`;
  };

  const openWall = async () => {
    const c = sheet(`<h2 id="tmSupH">${esc(tr(lang, "sup_h"))}</h2><p class="fbp">${esc(tr(lang, "loading"))}</p>`, "tmSupH");
    const [w, me, perks] = await Promise.all([
      api.getSupporters(),
      (async () => ((await signedIn()) ? api.getSupporterMe() : null))(),
      req<{ perks: { key: string; ko: string; en: string }[] }>("/supporters/perks", { auth: false }),
    ]);
    if (!c.isConnected) return;
    const perkList = perks.ok ? `<ul class="tm-perks">${perks.data.perks.map((x) => `<li>${esc(lang === "ko" ? x.ko : x.en)}</li>`).join("")}</ul>` : "";
    c.innerHTML = `<h2 id="tmSupH">${esc(tr(lang, "sup_h"))}</h2><p class="fbp">${esc(tr(lang, "sup_p"))}</p>${perkList}${
      me && me.ok ? meForm(me.data) : ""
    }${wallList(w)}`;
    const form = c.querySelector<HTMLFormElement>(".tm-me");
    if (!form) return;
    const sw = form.querySelector<HTMLButtonElement>("[data-tm-listed]");
    sw?.addEventListener("click", () => sw.setAttribute("aria-checked", String(sw.getAttribute("aria-checked") !== "true")));
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const er = form.querySelector("#tmSupE") as HTMLElement;
      const sb = form.querySelector<HTMLButtonElement>("[type=submit]");
      if (sb) sb.disabled = true;
      const name = (form.querySelector<HTMLInputElement>("#tmSupN")?.value || "").trim() || null;
      const msg = (form.querySelector<HTMLTextAreaElement>("#tmSupM")?.value || "").trim() || null;
      const r = await api.putSupporterMe(sw?.getAttribute("aria-checked") === "true", name, msg);
      if (sb) sb.disabled = false;
      if (r.ok) {
        er.textContent = "";
        toast(tr(lang, "sup_me_saved"), { ic: "ok" });
        const fresh = await api.getSupporters();
        const list = c.querySelector(".tm-list, p.empty");
        if (list) list.outerHTML = wallList(fresh);
        return;
      }
      er.textContent =
        r.code === "TOO_LONG"
          ? tr(lang, "sup_me_long")
          : r.code === "NO_LINKS"
            ? tr(lang, "sup_me_link")
            : r.status === 403
              ? tr(lang, "sup_me_paid")
              : tr(lang, "network");
    });
  };

  const openNotes = async () => {
    const c = sheet(`<h2 id="tmNoH">${esc(tr(lang, "notes_h"))}</h2><p class="fbp">${esc(tr(lang, "loading"))}</p>`, "tmNoH");
    const n = await api.getNotes();
    if (!c.isConnected) return;
    const title = (x: api.NoteHead) => (lang === "ko" ? x.title_ko : x.title_en) || x.title_en || x.title_ko;
    c.innerHTML = `<h2 id="tmNoH">${esc(tr(lang, "notes_h"))}</h2><p class="fbp">${esc(tr(lang, "notes_p"))}</p>${
      !n || !n.notes.length
        ? `<p class="empty">${esc(tr(lang, "notes_empty"))}</p>`
        : `<ol class="tm-list" data-tm-notes-list>${n.notes
            .map(
              (x) =>
                `<li><button type="button" class="tm-lnk" data-tm-note="${x.id}">${esc(title(x))}</button><small>${esc(x.month)}${
                  n.can_read ? "" : ` · ${esc(tr(lang, "notes_lock"))}`
                }</small></li>`,
            )
            .join("")}</ol>`
    }`;
    // 목록 요소에 붙인다 (덮개 창 내용 상자는 여러 창이 돌려 쓰므로 거기에 붙이면 쌓인다)
    c.querySelector("[data-tm-notes-list]")?.addEventListener("click", async (e) => {
      const b = (e.target as HTMLElement).closest<HTMLElement>("[data-tm-note]");
      if (!b) return;
      if (!n?.can_read) {
        toast(tr(lang, "notes_lock"), { ic: "lock", link: [tr(lang, "see_plans"), "#plans"], ms: 6500 });
        return;
      }
      const r = await api.getNote(Number(b.dataset.tmNote));
      if (!r.ok) {
        toast(r.status === 403 ? tr(lang, "notes_lock") : tr(lang, "network"), { ic: "info" });
        return;
      }
      const x = r.data;
      sheet(
        `<h2 id="tmNoH">${esc(title(x))}</h2><p class="fbp">${esc(x.month)}</p><div class="tm-note">${esc(
          lang === "ko" ? x.body_ko : x.body_en,
        )}</div><div class="fba"><button type="button" class="tbtn" data-tm-back>${esc(tr(lang, "notes_back"))}</button></div>`,
        "tmNoH",
      )
        .querySelector("[data-tm-back]")
        ?.addEventListener("click", () => openNotes());
    });
  };
}

/* ── 로그인 상태가 바뀌면 로그인 의존 칸을 다시 ───────────────── */

async function onAuthChange(fn: () => void) {
  try {
    const [{ getFirebaseAuth }, { onAuthStateChanged }] = await Promise.all([import("@/lib/auth"), import("firebase/auth")]);
    const a = getFirebaseAuth();
    if (!a) return;
    let first = true;
    onAuthStateChanged(a, () => {
      if (first) {
        first = false; // 처음 한 번은 위에서 이미 불렀다
        return;
      }
      fn();
    });
  } catch {
    /* 로그인 모듈이 없으면 처음 상태 그대로 */
  }
}

export function attachTeamFeatures(d: V2Data, ctx: TeamCtx) {
  try {
    injectCss();
    const lang = ctx.lang;
    const refreshers: Refresh[] = [
      sinceLastVisit(d, lang),
      dailyEdition(lang),
      invite(lang),
      verifyBadge(lang),
      widgetPreview(d, lang),
    ];
    correctionsLog(d, lang, ctx.fixesLive);
    cardRank(d, ctx);
    shareLinks(d, lang);
    supporters(lang);
    onAuthChange(() => refreshers.forEach((f) => f()));
  } catch (e) {
    console.warn("[v2 team] attach", e);
  }
}
