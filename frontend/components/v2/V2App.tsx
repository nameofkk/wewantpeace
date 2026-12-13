"use client";

/**
 * 개편 화면(/v2) 껍데기.
 *
 * 화면 자체는 개편 시안을 그대로 옮긴 public/v2/app.js·app.css 가 그린다
 * (scripts/sync_v2.py 가 design/prototype/index.html 에서 만든다 — 디자인 수정은 시안에서).
 * 여기서는 순서만 맡는다: 언어 사전(public/v2/i18n) → 3D 라이브러리 → 실제 데이터(lib/v2/brief.ts) → 신문 사진 → 실제 기능(lib/v2/bridge.ts) → 시안 시작.
 */
import { useEffect, useRef, useState } from "react";
import { useAppStore } from "@/lib/store";
import { enrichBrief } from "@/lib/v2/team/enrich";
import { attachTeamFeatures } from "@/lib/v2/team/features";
import { loadBrief, type V2Data, type V2Story } from "@/lib/v2/brief";
import { halftone, loadImage } from "@/lib/v2/halftone";
import { WWP_API, type V2Api } from "@/lib/v2/bridge";
import { withAlerts } from "@/lib/v2/alerts";
import { loadWar } from "@/lib/v2/war";
import { emptyLayers, loadLayers } from "@/lib/v2/layers";
import { startLive } from "@/lib/v2/live";

declare global {
  interface Window {
    WWP?: V2Data;
    /** 캐빈 소리 (public/v2/sound/sound.js) */
    WWPSound?: { bindCabin: (root?: Document | HTMLElement) => void };
    WWPH?: { og: (s: V2Story) => string; ph: (s: V2Story) => string };
    __wwpBoot?: (root: HTMLElement) => void;
    __WWP_FONTS?: string[];
    __wwpStarted?: boolean;
    WWP_API?: V2Api;
    /** 화면 언어. en 이 아니면 /v2/i18n/<언어>.js 사전이 시안의 영어를 바꾼다 (없으면 영어 그대로) */
    WWP_LANG?: string;
  }
}

// 바뀌면 브라우저 캐시를 새로 받도록 (sync_v2.py 로 다시 만들 때 함께 올린다)
const V = "2";

function loadScript(src: string): Promise<void> {
  return new Promise((ok, bad) => {
    const found = document.querySelector<HTMLScriptElement>(`script[data-v2="${src}"]`);
    if (found) {
      if (found.dataset.ready) ok();
      else found.addEventListener("load", () => ok(), { once: true });
      return;
    }
    const el = document.createElement("script");
    el.src = src;
    el.async = false;
    el.dataset.v2 = src;
    el.onload = () => {
      el.dataset.ready = "1";
      ok();
    };
    el.onerror = () => bad(new Error(`load ${src}`));
    document.head.appendChild(el);
  });
}

type Phase = "loading" | "ready" | "error";

// 옛 화면의 로딩 스플래시는 /v2 에서 숨긴다 (개편 화면은 자체 로딩 표시가 있다)
const WAIT_CSS = `html:has(#v2root) #__splash,html:has(#v2root) #react-splash{display:none!important}
.v2-wait{position:fixed;inset:0;display:grid;place-items:center;background:#05070b;color:#c9d3df;font:15px/1.5 Inter,system-ui,sans-serif;z-index:50;padding:0 max(5vw,16px)}
.v2-wait button{font:inherit;color:#05070b;background:#e9eef5;border:0;border-radius:8px;padding:8px 14px;margin-left:8px;cursor:pointer;min-height:40px}`;

export function V2App() {
  const root = useRef<HTMLDivElement>(null);
  const storeLang = useAppStore((s) => s.lang);
  // 언어: 루트 레이아웃의 인라인 스크립트가 html 에 미리 적어 둔 값이 가장 정확하다 (저장소 복원 전에도)
  const lang: "ko" | "en" =
    (typeof document !== "undefined" ? document.documentElement.dataset.lang : storeLang) === "ko" ? "ko" : "en";
  const [phase, setPhase] = useState<Phase>("loading");
  const [fonts, setFonts] = useState<string[]>([]);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    // 시안 스크립트는 페이지당 한 번만 시작할 수 있다 (전역 이벤트·렌더 루프를 붙인다)
    if (window.__wwpStarted) {
      // 다른 화면에 갔다 돌아온 경우: 실시간 반영만 다시 켠다
      if (window.__live) return startLive(lang);
      return;
    }
    let stopLive: (() => void) | null = null;
    let cancelled = false;
    (async () => {
      try {
        setPhase("loading");
        // 시안 원문은 영어. 다른 언어는 사전 엔진 + 그 언어 사전을 먼저 읽어 두면, 시안이 그린 화면을 바로 바꾼다.
        // 사전 파일이 없거나 못 읽으면 영어로 보인다 (대체 언어 = 영어)
        window.WWP_LANG = lang;
        const libs = (async () => {
          await loadScript(`/v2/i18n/l10n.js?v=${V}`);
          if (lang !== "en") await loadScript(`/v2/i18n/${lang}.js?v=${V}`).catch((e) => console.warn("[v2] 사전 없음, 영어로 보입니다", e));
          await loadScript(`/v2/vendor/three-r128.min.js`);
          await loadScript(`/v2/vendor/CSS3DRenderer-r128.js`);
          await loadScript(`/v2/app.js?v=${V}`);
        })();
        const earth = loadImage("/v2/tex/earth-blue-marble.jpg").catch(() => null);
        const war = loadWar(lang); // 교전 이벤트 (lib/v2/war.ts, 실패해도 빈 목록)
        const layers = loadLayers(lang); // 지도 레이어 (lib/v2/layers.ts, 실패한 레이어는 빈 목록)
        const [data] = await Promise.all([loadBrief(lang), libs]);
        // 팀원 서버 기능(순위·정정·좌표 흐림·독자 제보)을 시안 데이터에 채운다. 서버에 없으면 그대로.
        const [img, team] = await Promise.all([earth, enrichBrief(data, lang)]);
        if (cancelled || !root.current || !window.__wwpBoot) return;
        const photos = new Map<string, string>();
        if (img) for (const s of data.stories) photos.set(s.id, halftone(img, s.lat, s.lon));
        // 레이어는 브리핑이 다 온 뒤 4초까지만 더 기다린다. 늦으면 빈 레이어로 시작(견본 숫자를 오늘 것처럼 보이지 않게)
        const lay = await Promise.race([layers, new Promise<ReturnType<typeof emptyLayers>>((r) => setTimeout(() => r(emptyLayers()), 4000))]);
        window.WWP = Object.assign(data, { war: await war, layers: lay });
        window.WWPH = {
          og: (s) => `/issues/${encodeURIComponent(s.id)}/og`,
          ph: (s) => photos.get(s.id) || "",
        };
        // 실제 로그인·팔로우·결제·신고 (없으면 시안은 예시 동작)
        window.WWP_API = withAlerts(WWP_API); // + 콘솔 알림·메일 설정 (lib/v2/alerts.ts)
        setFonts(window.__WWP_FONTS || []);
        window.__wwpStarted = true;
        window.__wwpBoot(root.current);
        // 팀원 서버 기능을 시안이 그린 화면에 붙인다 (lib/v2/team/features.ts)
        attachTeamFeatures(data, team);
        setPhase("ready");
        stopLive = startLive(lang); // 실시간 반영 (lib/v2/live.ts)
      } catch (e) {
        console.error("[v2]", e);
        if (!cancelled) setPhase("error");
      }
    })();
    return () => {
      cancelled = true;
      stopLive?.();
    };
  }, [lang, attempt]);

  // 캐빈 소리(효과음·배경음·기계음): 화면이 다 뜬 뒤 따로 불러 한 번만 연결한다.
  // 기본은 꺼짐이라 사용자가 켜야 소리가 나고, 못 불러와도 화면에는 영향 없음
  useEffect(() => {
    if (phase !== "ready" || window.WWPSound) return;
    loadScript(`/v2/sound/sound.js?v=${V}`)
      .then(() => window.WWPSound?.bindCabin())
      .catch(() => {});
  }, [phase]);

  return (
    <>
      {/* eslint-disable-next-line @next/next/no-css-tags */}
      <link rel="stylesheet" href={`/v2/app.css?v=${V}`} />
      {fonts.map((f) => (
        // eslint-disable-next-line @next/next/no-page-custom-font
        <link key={f} rel="stylesheet" href={f} />
      ))}
      <style>{WAIT_CSS}</style>
      <div ref={root} id="v2root" />
      {phase !== "ready" && (
        <div className="v2-wait" role="status" aria-live="polite">
          {phase === "loading" ? (
            <span>{lang === "ko" ? "오늘 확인된 소식을 불러오는 중" : "Loading today's verified reports"}</span>
          ) : (
            <span>
              {lang === "ko" ? "소식을 불러오지 못했습니다. " : "We could not load today's reports. "}
              <button type="button" onClick={() => setAttempt((a) => a + 1)}>
                {lang === "ko" ? "다시 시도" : "Try again"}
              </button>
            </span>
          )}
        </div>
      )}
    </>
  );
}
