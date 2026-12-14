/**
 * /v2 실시간 반영.
 *
 * - 서버 GET /live/stream (SSE, PR #16) 신호를 듣는다. 신호는 짧다({type:"cluster"|"notice"|"tension", ...}).
 *   - cluster: 그 이슈를 다시 받아서, 지구본에 이미 있는 이야기면 출처 수·확인 여부를 고치고,
 *     막 확인됐으면 위 띠에 "확인됨"으로 올린다. 지구본에 없는 이슈는 띠에만 올린다(누르면 이슈 페이지).
 *   - notice: 띠 항목(/live/ticker)을 다시 받는다.
 *   - tension: /v2 는 긴장도 숫자를 쓰지 않으므로 무시한다.
 * - 신호가 몰리면 1.5초 모아서 한 번에. 탭을 60초 넘게 안 보면 연결을 닫고, 다시 보면 연다.
 * - SSE 가 안 되거나 서버가 꽉 차도 5분마다 /live/ticker 를 받아 띠를 채운다(예비).
 * - NEXT_PUBLIC_LIVE_EVENTS=0 이면 SSE 를 끄고 예비 폴링만 한다(옛 화면과 같은 스위치).
 * - 화면 쪽 손잡이는 시안이 만든 window.__live (design/prototype/index.html, "live updates" 블록).
 * - 새 이슈 연출(보드 띠 끼어들기·보드 맨 위 새 줄·선반 기기·알림 표시등)은 시안의 window.__news.live(단계, 사건)로 넘긴다
 *   (디자인 지시문 docs/handoff-main-service-1214.md 2장 ⑤, PR #48). 1단계 = 새 보도(아직 확인 전), 2단계 = 독립 매체 3곳이 확인.
 *   같은 이슈는 단계마다 한 번만. 연출 간격(15초)·대기열(5개)·띠 끊김(3분에 한 번)은 시안이 맡는다.
 */
import { API_BASE } from "@/lib/api";
import { verifiedOf } from "./brief";
import { getCountryName } from "@/lib/countries";
import { communityPostPath } from "@/lib/toss-nav";

type Lang = "ko" | "en";

interface TickerItem {
  t: number;
  tg: string;
  cls: string;
  pl?: string;
  tx: string;
  i?: number;
  u?: string;
}

/** 시안의 새 이슈 연출 (PR #48 window.__news). i = 지구본 이야기 번호(있으면 그 카드로 엶) */
interface NewsEvent {
  id: string; place: string; area: string; cc: string; title: string; n: number; t: number; i?: number;
}
interface NewsHook {
  live(stage: 1 | 2, e: NewsEvent): boolean;
}

interface LiveHook {
  /** 지구본에 있는 이야기면 고치고 {i, was} 를, 없으면 null */
  story(id: string, patch: { n?: number; ver?: boolean; need?: number; t?: string }): { i: number; was: { n: number; ver: boolean } } | null;
  /** 위 띠에 한 칸. quiet 면 반짝이지 않고 시간 순서 자리에. 이미 있으면 false */
  tk(item: TickerItem, quiet?: boolean): boolean;
}

declare global {
  interface Window {
    __live?: LiveHook;
    __news?: NewsHook;
  }
}

interface IssueOut {
  id: string;
  title: string;
  title_ko?: string | null;
  country_code: string | null;
  is_verified: boolean;
  cause_status?: "show" | "unverified" | "hide" | null;
  independent_sources?: number | null;
  last_event_at: string;
}

interface TickerOut {
  items: { kind: "verified" | "correction" | "notice"; id: string; country_code?: string | null; title: string; sources?: number; field?: string; at: string }[];
}

const BATCH_MS = 1500;
const HIDDEN_CLOSE_MS = 60_000;
const BUSY_RETRY_MS = 60_000;
const POLL_MS = 5 * 60_000;

const FIELD: Record<string, Record<Lang, string>> = {
  title: { ko: "제목", en: "headline" },
  topic: { ko: "주제", en: "topic" },
  severity: { ko: "심각도", en: "severity" },
};

async function getJSON<T>(path: string): Promise<T | null> {
  try {
    const res = await fetch(`${API_BASE}${path}`);
    return res.ok ? ((await res.json()) as T) : null;
  } catch {
    return null;
  }
}

let stopCurrent: (() => void) | null = null;

export function startLive(lang: Lang): () => void {
  stopCurrent?.();
  const ko = lang === "ko";
  const name = (cc?: string | null) => (cc ? getCountryName(cc, lang) || cc : "");
  const tag = { verified: ko ? "확인됨" : "Verified", correction: ko ? "정정" : "Correction", notice: ko ? "공지" : "Notice" };
  const verTx = (n: number, title: string) => (ko ? `매체 ${n}곳이 확인 · ${title}` : `verified by ${n} outlets · ${title}`);

  let es: EventSource | null = null;
  let batch: ReturnType<typeof setTimeout> | null = null;
  let hideT: ReturnType<typeof setTimeout> | null = null;
  let busyT: ReturnType<typeof setTimeout> | null = null;
  let stopped = false;
  const ids = new Set<string>();
  let wantTicker = false;

  const hook = () => window.__live;

  // 새 이슈 연출: 같은 이슈는 단계마다 한 번만, 확인된 뒤에는 1단계를 다시 보내지 않는다
  const told = { 1: new Set<string>(), 2: new Set<string>() };
  const news = (d: IssueOut, n: number, ver: boolean, r: ReturnType<LiveHook["story"]>) => {
    const fx = window.__news;
    const cc = d.country_code || "";
    if (!fx || typeof fx.live !== "function" || !cc) return;
    const stage: 1 | 2 = ver ? 2 : 1;
    // 지구본에 이미 확인된 이야기로 있던 것, 이미 보낸 단계는 넘긴다
    if (told[2].has(d.id) || told[stage].has(d.id) || (ver && r?.was.ver)) return;
    const title = (ko && d.title_ko ? d.title_ko : d.title).trim();
    const sent = fx.live(stage, {
      id: d.id, place: name(cc), area: "", cc, title, n,
      t: Date.parse(d.last_event_at) || Date.now(),
      ...(r ? { i: r.i } : {}),
    });
    if (sent) told[stage].add(d.id);
  };

  // 이슈 하나 다시 받아서 지구본·띠에
  const applyIssue = async (id: string) => {
    const d = await getJSON<IssueOut>(`/issues/${encodeURIComponent(id)}`);
    const h = hook();
    // #20 이 사건이 아닌 기사로 판정한 것은 띠·지구본·연출에 올리지 않는다
    if (!d || stopped || d.cause_status === "hide") return;
    const n = Math.max(1, d.independent_sources || 0);
    const ver = verifiedOf(d);
    const r = h ? h.story(d.id, { n, ver, need: ver ? 0 : Math.max(0, 3 - n), t: d.last_event_at }) : null;
    news(d, n, ver, r);
    if (!h) return;
    if (!ver || (r && r.was.ver)) return;
    const title = (ko && d.title_ko ? d.title_ko : d.title).trim();
    h.tk({
      t: Date.parse(d.last_event_at) || Date.now(),
      tg: tag.verified, cls: "", pl: name(d.country_code), tx: verTx(n, title),
      ...(r ? { i: r.i } : { u: `/issues/${encodeURIComponent(d.id)}` }),
    });
  };

  // 띠 항목 다시 받기. quiet = 처음 한 번(반짝이지 않게)
  let firstTicker = true;
  const refreshTicker = async () => {
    const out = await getJSON<TickerOut>(`/live/ticker?lang=${lang}`);
    const h = hook();
    if (!out || !Array.isArray(out.items) || !h || stopped) return;
    const quiet = firstTicker;
    firstTicker = false;
    for (const x of out.items) {
      const t = Date.parse(x.at) || Date.now();
      if (x.kind === "notice") {
        h.tk({ t, tg: tag.notice, cls: "n", tx: x.title, u: communityPostPath(x.id) }, quiet);
        continue;
      }
      const r = h.story(x.id, {});
      const at = r ? { i: r.i } : { u: `/issues/${encodeURIComponent(x.id)}` };
      if (x.kind === "verified") {
        h.tk({ t, tg: tag.verified, cls: "", pl: name(x.country_code), tx: verTx(Math.max(1, x.sources || 1), x.title), ...at }, quiet);
      } else if (x.kind === "correction") {
        const f = FIELD[x.field || "title"]?.[lang] || FIELD.title[lang];
        h.tk({ t, tg: tag.correction, cls: "n", pl: name(x.country_code), tx: ko ? `${f} 정정 · ${x.title}` : `${f} corrected · ${x.title}`, ...at }, quiet);
      }
    }
  };

  const flush = () => {
    batch = null;
    const list = [...ids];
    ids.clear();
    list.forEach((id) => void applyIssue(id));
    if (wantTicker) {
      wantTicker = false;
      void refreshTicker();
    }
  };
  const queue = () => {
    if (!batch) batch = setTimeout(flush, BATCH_MS);
  };

  const onCluster = (e: MessageEvent) => {
    try {
      const d = JSON.parse(e.data) as { id?: string };
      if (d && typeof d.id === "string") ids.add(d.id);
    } catch {
      return;
    }
    queue();
  };
  const onNotice = () => {
    wantTicker = true;
    queue();
  };

  const close = () => {
    es?.close();
    es = null;
  };
  const open = () => {
    if (stopped || es || busyT || typeof EventSource === "undefined" || process.env.NEXT_PUBLIC_LIVE_EVENTS === "0") return;
    es = new EventSource(`${API_BASE}/live/stream`);
    es.addEventListener("cluster", onCluster as EventListener);
    es.addEventListener("notice", onNotice);
    // 서버 연결이 꽉 찼으면 1분 쉬었다가 (그동안은 5분 폴링이 맡는다)
    es.addEventListener("busy", () => {
      close();
      busyT = setTimeout(() => {
        busyT = null;
        if (document.visibilityState === "visible") open();
      }, BUSY_RETRY_MS);
    });
  };
  const onVis = () => {
    if (document.visibilityState === "hidden") {
      if (!hideT) hideT = setTimeout(() => { hideT = null; close(); }, HIDDEN_CLOSE_MS);
    } else {
      if (hideT) { clearTimeout(hideT); hideT = null; }
      open();
    }
  };

  open();
  document.addEventListener("visibilitychange", onVis);
  const first = setTimeout(() => void refreshTicker(), 2500);
  const poll = setInterval(() => { if (document.visibilityState === "visible") void refreshTicker(); }, POLL_MS);

  const stop = () => {
    stopped = true;
    document.removeEventListener("visibilitychange", onVis);
    [batch, hideT, busyT, first].forEach((t) => t && clearTimeout(t));
    clearInterval(poll);
    close();
    if (stopCurrent === stop) stopCurrent = null;
  };
  stopCurrent = stop;
  return stop;
}
