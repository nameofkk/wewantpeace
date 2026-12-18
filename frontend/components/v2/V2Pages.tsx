"use client";

/**
 * 남는 페이지(약관·개인정보·환불·계정 삭제·404·오류·주간 브리프·메일 해지·지난 메일)를 새 디자인으로 그리는 껍데기 (지시문 5-1).
 *
 * 화면은 디자인 시안 design/prototype/pages.html 을 그대로 옮긴 public/v2/pages.js·pages.css 가 그린다
 * (scripts/sync_v2.py → sync_v2_pages.py 가 만든다. 디자인 수정은 시안에서).
 * 여기서는 어느 페이지인지와 실제 글·연락처(lib/v2/pages-data.ts), 로그인 상태용 WWP_API 를 넘기고 시작만 한다.
 * 사전·화면 스크립트·글씨체 묶음은 HTML 안의 첫 스크립트(lib/v2/boot.ts earlyScript)가 React 보다 먼저 받기 시작한다.
 * 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜졌을 때만 쓰인다. 꺼지면 옛 페이지 그대로.
 */
import { useEffect, useRef, useState } from "react";
import { usePathname } from "next/navigation";
import { WWP_API } from "@/lib/v2/bridge";
import { trackEvent } from "@/lib/analytics";
import { API_BASE } from "@/lib/api";
import { pageInput, type V2PageInput, type V2PageKey } from "@/lib/v2/pages-data";
import { applyDocumentLang, screenLang, type AppLang } from "@/lib/languages";
import { baseFonts, earlyScript, ensureTypeSheets, fontsReady, loadScript, pagesScripts, V2_REV } from "@/lib/v2/boot";
import { useAppStore } from "@/lib/store";
import type { IssueDetail } from "@/lib/v2/pages-feed";
import { MaintCover, siteConfigFirst, useMaintCheck } from "./maint";

declare global {
  interface Window {
    WWP_PAGE?: V2PageInput;
    __wwpPages?: (root: HTMLElement) => void;
    __WWP_PAGES_FONTS?: string[];
    __wwpPagesAt?: string;
  }
}

// 점검 중에도 덮지 않는 페이지: 약관·개인정보처리방침·환불·계정 삭제 (스토어 정책상 언제나 열려 있어야 한다). /admin 은 이 껍데기를 안 쓴다
const ALWAYS_OPEN: ReadonlySet<V2PageKey> = new Set<V2PageKey>(["terms", "privacy", "refund", "deletion"]);

// 옛 화면의 로딩 스플래시는 숨긴다 (시안 페이지는 바로 그려진다)
const WAIT_CSS = "html:has(#wwpPages) #__splash,html:has(#wwpPages) #react-splash{display:none!important}";

/** 로그인한 사람으로 서버 읽기. 로그인 안 했으면 토큰 없이 (서버가 401·403 으로 답하고, 시안은 그 칸을 잠금으로 둔다) */
async function authGet(path: string): Promise<unknown> {
  const { waitForAuth, getIdToken } = await import("@/lib/auth");
  await waitForAuth();
  const token = await getIdToken().catch(() => null);
  const res = await fetch(`${API_BASE}${path}`, { headers: token ? { Authorization: `Bearer ${token}` } : {} });
  if (!res.ok) throw Object.assign(new Error(`${path} ${res.status}`), { status: res.status });
  return res.json();
}

/** 이슈·나라 페이지의 데이터. 화면 스크립트와 함께 받기 시작한다 */
async function feedFor(k: V2PageKey, a: string | undefined, lang: "ko" | "en", seed?: IssueDetail | null) {
  if (k !== "issue" && k !== "country") return undefined;
  const { issueFeed, countryFeed } = await import("@/lib/v2/pages-feed");
  return k === "issue" ? issueFeed(a || "", lang, seed) : countryFeed(a || "", lang);
}

/** 요금제 페이지의 앱·토스 결제와 프로모 코드. 그 페이지에서 누를 때만 불러온다 */
const PAY: NonNullable<V2PageInput["pay"]> = {
  app: (source) => import("@/lib/v2/store-buy").then((m) => m.appBuy(source)),
  toss: (cycle) => import("@/lib/v2/store-buy").then((m) => m.tossBuy(cycle)),
  promo: (code) => import("@/lib/v2/store-buy").then((m) => m.redeemPromo(code)),
};

export function V2Pages({
  k,
  a,
  errRef,
  retry,
  seed,
}: {
  k: V2PageKey;
  a?: string;
  errRef?: string;
  retry?: () => void;
  /** 이슈 페이지: 서버가 이미 받아 둔 그 이슈 (새로 받기에 실패해도 그린다) */
  seed?: IssueDetail | null;
}) {
  const root = useRef<HTMLDivElement>(null);
  // 점검 중이면 관리자 공지 글(없으면 ""), 아니면 null (#178). 점검 중에는 페이지를 그리지 않고 캐빈과 같은 점검 덮개를 보인다
  const [mt, setMt] = useState<string | null>(null);
  const draw = useRef<() => void>(() => {});
  const maint = useMaintCheck(
    mt !== null,
    () => {
      setMt(null);
      draw.current();
    },
    (note) => setMt(note),
  );

  useEffect(() => {
    // 시안 스크립트는 문서마다 한 번만 시작한다 (전역 이벤트를 붙인다)
    if (window.__wwpPagesAt) return;
    window.__wwpPagesAt = location.pathname;
    // 언어는 캐빈(V2App)과 같은 규칙으로 정한다: 직접 고른 언어 > ?lang= > 기기·브라우저 언어 > 영어.
    // (루트 layout 의 첫 스크립트는 옛 화면용이라 data-lang 을 ko·en 둘로만 넣어, 그걸 읽으면 8개 언어가 영어로 남았음)
    const lang = (window.__wwpLang as AppLang | undefined) || screenLang(useAppStore.getState().lang);
    applyDocumentLang(lang);
    // 이야기 제목·나라 이름 언어는 캐빈(V2App)과 같은 규칙
    const feed = feedFor(k, a, lang === "ko" ? "ko" : "en", seed);
    feed?.catch((e) => console.error("[v2 pages] feed", e));
    window.WWP_PAGE = pageInput(k, lang, {
      a,
      ref: errRef,
      retry,
      track: (name, props) => void trackEvent(name, props),
      feed,
      get: authGet,
      pay: k === "upgrade" ? PAY : undefined,
    });
    window.WWP_API = WWP_API;
    // 화면 글자: 시안은 영어로만 쓴다. 다른 언어는 사전 엔진 + 그 언어 사전을 pages.js 보다 먼저 읽어 두면
    // pages.js 가 그리는 글자를 바로 바꾼다. 사전에 없는 문장(약관 영어 본문, 기사 제목 같은 데이터)은 그대로.
    // 사전을 못 읽으면 영어로 보인다 (대체 언어 = 영어). 세 파일은 한꺼번에 받고 순서대로 실행한다
    if (lang !== "en") window.WWP_LANG = lang;
    ensureTypeSheets(lang, "pages");
    const scripts = pagesScripts(lang).map((src) =>
      src.includes("/i18n/") ? loadScript(src).catch((e) => console.warn("[v2 pages] 사전 없음, 영어로 보입니다", e)) : loadScript(src),
    );
    // 점검 모드인지 같이 묻는다 (4초 안에 답이 없으면 점검이 아닌 것으로 본다). 언제나 열리는 페이지는 묻지 않는다
    const cfg = ALWAYS_OPEN.has(k) ? Promise.resolve(null) : siteConfigFirst();
    draw.current = () => {
      if (root.current && window.__wwpPages) window.__wwpPages(root.current);
    };
    // 글꼴은 최대 1.2초까지 기다렸다가 그린다 (다 그린 뒤 글꼴이 바뀌며 글자가 깜빡이지 않게)
    Promise.all([cfg, fontsReady(lang, "pages", 1200), ...scripts])
      .then(([c]) => {
        // 점검 중: 그리지 않고 덮개를 보인다. 점검이 끝나면(다시 확인) 그때 그린다
        if (c?.maintenance_mode) setMt(c.notice_banner || "");
        else draw.current();
      })
      .catch((e) => console.error("[v2 pages]", e));
  }, [k, a, errRef, retry, seed]);

  // 다른 화면으로 옮겨 가면(앱 안 이동) 시안이 붙인 전역 이벤트가 남지 않게 그 주소를 새로 연다
  useEffect(
    () => () => {
      const at = window.__wwpPagesAt;
      setTimeout(() => {
        if (at && location.pathname !== at) location.reload();
      }, 0);
    },
    [],
  );

  // 첫 스크립트 → 옛 로딩 화면 숨김 → (pages.css 를 받을 때까지 그리기 멈춤) → 화면. 숨김 스타일이 먼저 와야 옛 화면이 안 보인다
  return (
    <>
      <script dangerouslySetInnerHTML={{ __html: earlyScript("pages") }} suppressHydrationWarning />
      <style>{WAIT_CSS}</style>
      {/* eslint-disable-next-line @next/next/no-css-tags */}
      <link rel="stylesheet" href={`/v2/pages.css?v=${V2_REV}`} />
      {baseFonts("pages").map((f) => (
        // eslint-disable-next-line @next/next/no-page-custom-font
        <link key={f} rel="stylesheet" href={f} />
      ))}
      <div ref={root} id="wwpPages" />
      {mt !== null && <MaintCover note={mt} chk={maint.chk} last={maint.last} onCheck={maint.check} />}
    </>
  );
}

/** layout 이 맡은 주소 중 그 주소 하나만 새 디자인으로, 아래 주소는 원래 페이지로 (/upgrade 는 새 디자인, /upgrade/success 는 결제 복귀 처리) */
export function V2PageAt({ path, k, children }: { path: string; k: V2PageKey; children: React.ReactNode }) {
  const at = (usePathname() || "/").replace(/\/+$/, "") || "/";
  return at === path ? <V2Pages k={k} /> : <>{children}</>;
}

/** 한 layout 이 여러 주소를 맡을 때(/brief, /brief/confirm, /brief/unsubscribe) 주소로 페이지를 고른다 */
export function V2PagesByPath({ map, fallback }: { map: Record<string, V2PageKey>; fallback: V2PageKey }) {
  const path = (usePathname() || "/").replace(/\/+$/, "") || "/";
  return <V2Pages k={map[path] ?? fallback} />;
}
