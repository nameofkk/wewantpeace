"use client";

/**
 * 관리 콘솔 (/admin) 껍데기.
 * 로그인·관리자 확인만 React 로 하고, 확인되면 디자인 시안(design/prototype/admin.html)의 뼈대를 그린 뒤
 * 화면 엔진(public/adm/admin.js)을 붙인다. 화면 24개는 전부 엔진이 서버(/admin/*)에서 읽어 그린다.
 * 관리자만 보는 화면이라 한국어만 쓴다 (12-17 신혁님 지시. lib/i18n.ts 에 영어 키를 새로 만들지 않는다).
 */
import { useEffect, useState } from "react";
import { useAuth, signOut, getIdToken, waitForAuth } from "@/lib/auth";
import { API_BASE } from "@/lib/admin-utils";

// public/adm 파일을 바꾸면 이 값도 올린다 (브라우저 캐시 끊기)
const ASSET_V = "20261218b";

// 뼈대: 시안의 #app·겹 화면 자리. 엔진이 안을 채운다. 정적 문자열이라 React 가 다시 그려도 엔진 DOM 을 지우지 않는다.
// SAFE: 개발자가 쓴 고정 HTML. 사용자 입력 없음
const SKEL = `<div id="app">
 <header id="tb">
  <span class="scw" style="left:5px;top:5px;--r:32deg" aria-hidden="true"></span>
  <a class="plate" href="/admin" aria-label="관리 콘솔 대시보드로"><i class="pm" id="pmark"></i><span><b>관리 콘솔</b><small>WEWANTPEACE</small></span></a>
  <button class="srch" id="srch" data-act="cmd" aria-label="찾기"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM16 16l4.5 4.5"/></svg><span>페이지·사용자·소스 찾기</span><kbd>Ctrl K</kbd></button>
  <div class="ann" id="ann" role="group" aria-label="서비스 상태 경고등"></div>
  <div class="clk" aria-label="시계"><span class="cw"><small>UTC</small><b id="cU">00:00</b></span><span class="cw"><small>KST</small><b id="cK">00:00</b></span></div>
  <button class="who" id="who" data-act="who" aria-haspopup="menu"><i aria-hidden="true">운</i><span><b>운영팀</b><small>관리자</small></span><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button>
  <span class="scw" style="right:5px;bottom:5px;--r:-14deg" aria-hidden="true"></span>
 </header>
 <nav id="rail" aria-label="관리 메뉴"></nav>
 <div id="mon"><div class="bez"><div class="scr" id="scr"></div></div></div>
 <nav id="tabs" aria-label="빠른 이동"></nav>
</div>
<div id="scrim" data-act="close"></div>
<div id="pop" role="menu"></div>
<aside id="drw" aria-hidden="true" aria-label="자세히"></aside>
<div id="dlg"></div>
<div id="cmd"></div>
<div id="sheet" aria-hidden="true"></div>
<div id="toasts" aria-live="polite"></div>`;

const IS_PROD = process.env.NODE_ENV === "production";

/** 개발 환경에서만 X-Dev-UID 로 들어간다. 운영 빌드에서는 절대 쓰지 않는다. */
function devUid(): string | null {
  if (IS_PROD) return null;
  try {
    return localStorage.getItem("dev_uid");
  } catch {
    return null;
  }
}

async function authHeaders(force = false): Promise<Record<string, string>> {
  const d = devUid();
  if (d) return { "X-Dev-UID": d };
  await waitForAuth();
  const t = await getIdToken(force);
  return t ? { Authorization: `Bearer ${t}` } : {};
}

type ApiOpts = { method?: string; body?: unknown; raw?: boolean };
type ApiError = Error & { status?: number; detail?: unknown };

/** 엔진이 쓰는 서버 호출. 실패하면 status·detail 이 붙은 Error 를 던진다. */
async function adminApi(path: string, o: ApiOpts = {}): Promise<unknown> {
  const send = async (force: boolean) => {
    const headers = await authHeaders(force);
    const init: RequestInit = { method: o.method || "GET", headers };
    if (o.body !== undefined) {
      headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(o.body);
    }
    return fetch(`${API_BASE}${path}`, init);
  };
  let res = await send(false);
  // 토큰이 막 만료됐으면 한 번만 새로 받아 다시 보낸다
  if (res.status === 401 && !devUid()) res = await send(true);
  if (!res.ok) {
    let detail: unknown;
    try {
      detail = (await res.json()).detail;
    } catch {
      /* 본문 없음 */
    }
    const e: ApiError = new Error(typeof detail === "string" ? detail : `서버 오류 ${res.status}`);
    e.status = res.status;
    e.detail = detail;
    throw e;
  }
  if (o.raw) return res;
  if (res.status === 204) return null;
  const text = await res.text();
  return text ? JSON.parse(text) : null;
}

declare global {
  interface Window {
    WWP_ADMIN?: { api: typeof adminApi; logout: () => Promise<void> };
    __adMount?: () => void;
  }
}

type Gate = "loading" | "ok" | "login" | "denied" | "error";

function GatePanel({ state, onRetry }: { state: Exclude<Gate, "ok">; onRetry: () => void }) {
  const msg = {
    loading: ["관리자 확인 중", "로그인 상태와 관리자 권한을 확인하고 있습니다."],
    login: ["로그인이 필요합니다", "관리자 계정으로 로그인한 뒤 다시 들어와 주세요."],
    denied: ["관리자 권한이 없습니다", "이 계정은 관리 콘솔을 열 수 없습니다. 다른 계정으로 로그인하거나 운영팀에 권한을 요청해 주세요."],
    error: ["서버에 연결하지 못했습니다", "잠시 뒤 다시 시도해 주세요. 계속 안 되면 서버 상태를 확인해 주세요."],
  }[state];
  return (
    <div className="gate" role={state === "loading" ? "status" : "alert"} aria-live="polite">
      <div className="gp">
        <span className="scw" style={{ left: 7, top: 7, ["--r" as string]: "32deg" }} aria-hidden="true" />
        <span className="scw" style={{ right: 7, bottom: 7, ["--r" as string]: "-14deg" }} aria-hidden="true" />
        <div className="plate" aria-hidden="true">
          <span>
            <b>관리 콘솔</b>
            <small>WEWANTPEACE</small>
          </span>
        </div>
        <i className={`glamp ${state === "loading" ? "wait" : "bad"}`} aria-hidden="true" />
        <h1>{msg[0]}</h1>
        <p>{msg[1]}</p>
        {state !== "loading" && (
          <div className="gact">
            {state === "login" && (
              <a className="bt pri" href="/login?returnUrl=%2Fadmin">로그인</a>
            )}
            {state === "error" && (
              <button type="button" className="bt pri" onClick={onRetry}>다시 시도</button>
            )}
            {state === "denied" && (
              <button type="button" className="bt" onClick={() => signOut().then(() => { window.location.href = "/login?returnUrl=%2Fadmin"; })}>
                다른 계정으로 로그인
              </button>
            )}
            <a className="bt ghost" href="/">사이트로 돌아가기</a>
          </div>
        )}
      </div>
    </div>
  );
}

export function AdminShell({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  // 토큰이 갱신될 때마다 다시 확인하면 열린 화면이 지워진다. 계정(uid)이 바뀔 때만 다시 확인한다.
  const uid = user?.uid ?? null;
  const [gate, setGate] = useState<Gate>("loading");
  const [tries, setTries] = useState(0);

  // 관리 콘솔 전용 스타일 범위(html.adm)와 한국어 표시. 나가면 원래대로 돌린다.
  useEffect(() => {
    const html = document.documentElement;
    const lang = html.lang;
    html.classList.add("adm");
    html.lang = "ko";
    return () => {
      html.classList.remove("adm");
      html.lang = lang;
    };
  }, []);

  // 로그인 + 관리자 권한 확인 (/admin/ping). 토큰이 늦게 준비되는 경우를 위해 한 번 강제 갱신해 다시 묻는다.
  useEffect(() => {
    const dev = devUid();
    if (!dev && loading) return;
    if (!dev && !uid) {
      setGate("login");
      return;
    }
    let cancelled = false;
    setGate("loading");
    const overall = setTimeout(() => {
      if (!cancelled) setGate("error");
    }, 15_000);
    const ping = async (retry: boolean): Promise<void> => {
      try {
        const res = await fetch(`${API_BASE}/admin/ping`, {
          headers: await authHeaders(retry),
          signal: AbortSignal.timeout(5_000),
        });
        if (cancelled) return;
        if (res.ok) setGate("ok");
        else if ((res.status === 401 || res.status === 403) && !retry) {
          await new Promise((r) => setTimeout(r, 1000));
          if (!cancelled) await ping(true);
        } else setGate(res.status === 401 || res.status === 403 ? "denied" : "error");
      } catch {
        if (cancelled) return;
        if (!retry) {
          await new Promise((r) => setTimeout(r, 1000));
          if (!cancelled) await ping(true);
        } else setGate("error");
      }
    };
    ping(false).finally(() => clearTimeout(overall));
    return () => {
      cancelled = true;
      clearTimeout(overall);
    };
  }, [uid, loading, tries]);

  // 확인되면 엔진을 붙인다. 엔진은 한 번만 불러오고, 다시 들어오면 뼈대만 새로 채운다.
  useEffect(() => {
    if (gate !== "ok") return;
    window.WWP_ADMIN = {
      api: adminApi,
      logout: async () => {
        await signOut();
        window.location.href = "/login?returnUrl=%2Fadmin";
      },
    };
    if (window.__adMount) {
      window.__adMount();
      return;
    }
    const id = "adm-engine";
    if (document.getElementById(id)) return;
    const s = document.createElement("script");
    s.id = id;
    s.src = `/adm/admin.js?v=${ASSET_V}`;
    s.async = true;
    s.onload = () => window.__adMount && window.__adMount();
    s.onerror = () => setGate("error");
    document.body.appendChild(s);
  }, [gate]);

  return (
    <>
      <link rel="preconnect" href="https://fonts.googleapis.com" />
      <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
      {/* 관리 콘솔에서만 쓰는 글꼴이라 여기서 부른다 (시안과 같은 IBM Plex Sans KR, JetBrains Mono) */}
      {/* eslint-disable-next-line @next/next/no-page-custom-font */}
      <link
        rel="stylesheet"
        href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap"
      />
      <link rel="stylesheet" href={`/adm/admin.css?v=${ASSET_V}`} />
      {gate === "ok" ? (
        <div id="adm-root" dangerouslySetInnerHTML={{ __html: SKEL }} />
      ) : (
        <GatePanel state={gate} onRetry={() => setTries((t) => t + 1)} />
      )}
      {/* 주소별 페이지(app/admin/[[...slug]])는 아무것도 그리지 않는다. 화면은 엔진이 주소를 보고 고른다 */}
      <div hidden>{children}</div>
    </>
  );
}
