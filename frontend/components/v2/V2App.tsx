"use client";

/**
 * 개편 화면(/v2) 껍데기.
 *
 * 화면 자체는 개편 시안을 그대로 옮긴 public/v2/app.js·app.css 가 그린다
 * (scripts/sync_v2.py 가 design/prototype/index.html 에서 만든다 — 디자인 수정은 시안에서).
 * 여기서는 순서만 맡는다: 언어 사전(public/v2/i18n) → 3D 라이브러리 → 실제 데이터(lib/v2/brief.ts) → 글꼴 → 실제 기능(lib/v2/bridge.ts) → 시안 시작.
 * 스크립트·글씨체 묶음은 HTML 안의 첫 스크립트(lib/v2/boot.ts earlyScript)가 React 보다 먼저 한꺼번에 받기 시작한다.
 */
import { useEffect, useRef, useState } from "react";
import { useAppStore } from "@/lib/store";
import { enrichBrief } from "@/lib/v2/team/enrich";
import { attachTeamFeatures } from "@/lib/v2/team/features";
import { loadBrief, type V2Data, type V2Story } from "@/lib/v2/brief";
import { halftone, loadImage } from "@/lib/v2/halftone";
import { WWP_API, type V2Api } from "@/lib/v2/bridge";
import { applyDocumentLang, legacyLang, screenLang, UI_LANGS, type AppLang } from "@/lib/languages";
import { appScripts, baseFonts, earlyScript, ensureTypeSheets, fontsReady, loadScript, V2_REV, waitLangCss } from "@/lib/v2/boot";
import { withAlerts } from "@/lib/v2/alerts";
import { loadWar } from "@/lib/v2/war";
import { emptyLayers, loadLayers } from "@/lib/v2/layers";
import { startLive } from "@/lib/v2/live";
import { getDaily } from "@/lib/v2/team/api";

declare global {
  interface Window {
    WWP?: V2Data;
    /** 캐빈 소리 (public/v2/sound/sound.js) */
    WWPSound?: { bindCabin: (root?: Document | HTMLElement) => void };
    WWPH?: { og: (s: V2Story) => string; ph: (s: V2Story) => string };
    __wwpBoot?: (root: HTMLElement) => void;
    __WWP_FONTS?: string[];
    /** HTML 안 첫 스크립트(lib/v2/boot.ts)가 정한 화면 언어 */
    __wwpLang?: string;
    __wwpStarted?: boolean;
    WWP_API?: V2Api;
    /** 화면 언어. en 이 아니면 /v2/i18n/<언어>.js 사전이 시안의 영어를 바꾼다 (없으면 영어 그대로) */
    WWP_LANG?: string;
  }
}

// 판 번호: public/v2 파일 내용의 해시 (next.config.js). 파일이 바뀔 때만 브라우저가 새로 받는다
const V = V2_REV;

type Phase = "loading" | "ready" | "error";

// 화면이 뜨기 전 잠깐 보이는 안내 (사전보다 먼저라 여기 둔다): 불러오는 중, 실패, 다시 시도
const WAIT_TXT: Record<AppLang, [string, string, string]> = {
  en: ["Loading today's verified reports", "We could not load today's reports. ", "Try again"],
  ko: ["오늘 확인된 소식을 불러오는 중", "소식을 불러오지 못했습니다. ", "다시 시도"],
  zh: ["正在加载今天已确认的报道", "无法加载今天的报道。", "重试"],
  ja: ["今日の確認されたニュースを読み込み中", "今日のニュースを読み込めませんでした。", "もう一度"],
  es: ["Cargando las noticias verificadas de hoy", "No pudimos cargar las noticias de hoy. ", "Reintentar"],
  pt: ["Carregando as notícias verificadas de hoje", "Não foi possível carregar as notícias de hoje. ", "Tentar de novo"],
  fr: ["Chargement des actualités vérifiées du jour", "Impossible de charger les actualités du jour. ", "Réessayer"],
  ru: ["Загружаем проверенные события за сегодня", "Не удалось загрузить события за сегодня. ", "Повторить"],
  ar: ["جارٍ تحميل الأخبار المؤكدة اليوم", "تعذر تحميل أخبار اليوم. ", "أعد المحاولة"],
  id: ["Memuat berita terverifikasi hari ini", "Tidak dapat memuat berita hari ini. ", "Coba lagi"],
};

// 옛 화면의 로딩 스플래시는 /v2 에서 숨긴다 (개편 화면은 자체 로딩 표시가 있다. 전환 스위치가 켜진 빌드는 아예 그리지 않음)
// 안내 글은 10개 언어를 다 넣어 두고 첫 스크립트가 정한 <html data-lang> 것만 보인다: 영어로 먼저 떴다가 바뀌지 않게
const WAIT_CSS = `html:has(#v2root) #__splash,html:has(#v2root) #react-splash{display:none!important}
.v2-wait{position:fixed;inset:0;display:grid;place-items:center;background:#05070b;color:#c9d3df;font:15px/1.5 Inter,system-ui,-apple-system,"Segoe UI",sans-serif;z-index:50;padding:0 max(5vw,16px);text-align:center}
.v2-wait button{font:inherit;color:#05070b;background:#e9eef5;border:0;border-radius:8px;padding:8px 14px;margin-left:8px;cursor:pointer;min-height:40px}
html[data-lang="ar"] .v2-wait>span{direction:rtl}
${waitLangCss(UI_LANGS, "v2-wait")}`;

export function V2App() {
  const root = useRef<HTMLDivElement>(null);
  const storeLang = useAppStore((s) => s.lang);
  // 언어 10개 중 하나 (lib/languages.ts): 직접 고른 언어 > 주소의 ?lang= > 기기·브라우저 언어 > 영어.
  // 서버 렌더와 첫 그림이 어긋나지 않게 브라우저에서 정한다 (정하기 전에는 영어 안내)
  // 첫 스크립트(lib/v2/boot.ts)가 같은 규칙으로 이미 정해 두었으면 그 언어 (사전·글씨체를 그 언어로 받기 시작했다)
  const [lang, setLang] = useState<AppLang | null>(null);
  useEffect(() => setLang((cur) => cur ?? ((window.__wwpLang as AppLang | undefined) || screenLang(storeLang))), [storeLang]);
  const [phase, setPhase] = useState<Phase>("loading");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    // 시안 스크립트는 페이지당 한 번만 시작할 수 있다 (전역 이벤트·렌더 루프를 붙인다)
    if (!lang) return;
    // 브리프·교전·실시간 반영·지도 레이어(lib/v2/brief·war·live·layers)는 10개 언어를 그대로 받는다
    // (이슈 제목은 서버 기계 번역이 있으면 그것, 없으면 영어: lib/v2/translations.ts. 레이어는 나라 이름만 그 언어로).
    // 팀원 기능(lib/v2/team)은 자체 문구가 아직 한국어·영어뿐이라 그 밖의 언어는 영어로 넘긴다.
    // 화면에 고정된 영어 문구는 언어 사전이 바꿔 준다.
    const lg = legacyLang(lang);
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
        applyDocumentLang(lang);
        window.WWP_LANG = lang;
        // 다섯 파일을 한꺼번에 받고 순서대로 실행한다 (첫 스크립트가 이미 붙였으면 그것을 기다린다)
        const libs = Promise.all(
          appScripts(lang).map((src) =>
            src.includes(`/i18n/${lang}.js`) ? loadScript(src).catch((e) => console.warn("[v2] 사전 없음, 영어로 보입니다", e)) : loadScript(src),
          ),
        );
        ensureTypeSheets(lang, "app");
        // 신문 사진(위성 하프톤)용 지구 사진: 화면 시작을 붙잡지 않는다. 신문을 펼 때 그 기사 사진만 만든다
        const earth = loadImage("/v2/tex/earth-blue-marble.jpg").catch(() => null);
        const war = loadWar(lang); // 교전 이벤트 (lib/v2/war.ts, 실패해도 빈 목록)
        const layers = loadLayers(lang); // 지도 레이어 (lib/v2/layers.ts, 실패한 레이어는 빈 목록)
        // 매일판 받는 시각: 켜 두었고 시간대를 모르면 11:00 UTC, 그 밖에는 내 시간 07:00 (시안이 D.daily 를 본다).
        // 로그인 확인이 늦어도 화면을 붙잡지 않게 4초까지만 기다린다
        const daily = Promise.race([
          getDaily().then((r) => (r.ok && r.data.enabled ? r.data : null)),
          new Promise<null>((r) => setTimeout(() => r(null), 4000)),
        ]).catch(() => null);
        const [data] = await Promise.all([loadBrief(lang), libs]);
        // 팀원 서버 기능(순위·정정·좌표 흐림·독자 제보)을 시안 데이터에 채운다. 서버에 없으면 그대로.
        // 이 기능들의 문구는 아직 한국어·영어뿐이라 그 밖의 언어는 영어로 넘긴다 (lib/v2/team/strings.ts)
        // 화면을 보이기 전에 쓰는 글꼴이 다 왔는지 (최대 1.5초). 다 뜬 뒤 글꼴이 바뀌며 글자가 깜빡이지 않게
        const [team] = await Promise.all([enrichBrief(data, lg), fontsReady(lang, "app", 1500)]);
        if (cancelled || !root.current || !window.__wwpBoot) return;
        // 신문 사진: 예전에는 시작 전에 기사 수만큼 미리 만들어(약 3초) 화면을 붙잡았다. 이제 처음 부를 때 만들고,
        // 화면이 뜬 뒤 쉬는 틈에 하나씩 미리 만들어 둔다
        const photos = new Map<string, string>();
        let img: HTMLImageElement | null = null;
        const photo = (s: V2Story) => {
          let u = photos.get(s.id);
          if (!u && img) photos.set(s.id, (u = halftone(img, s.lat, s.lon)));
          return u || "";
        };
        earth.then((im) => {
          img = im;
          const idle = (f: () => void) => ("requestIdleCallback" in window ? window.requestIdleCallback(f, { timeout: 4000 }) : setTimeout(f, 200));
          const queue = data.stories.slice();
          const next = () => {
            const s = queue.shift();
            if (!s || cancelled) return;
            photo(s);
            idle(next);
          };
          setTimeout(() => idle(next), 3000);
        });
        // 레이어는 브리핑이 다 온 뒤 4초까지만 더 기다린다. 늦으면 빈 레이어로 시작(견본 숫자를 오늘 것처럼 보이지 않게)
        const lay = await Promise.race([layers, new Promise<ReturnType<typeof emptyLayers>>((r) => setTimeout(() => r(emptyLayers()), 4000))]);
        window.WWP = Object.assign(data, { war: await war, layers: lay, daily: await daily });
        window.WWPH = {
          og: (s) => `/issues/${encodeURIComponent(s.id)}/og`,
          ph: photo,
        };
        // 실제 로그인·팔로우·결제·신고 (없으면 시안은 예시 동작)
        window.WWP_API = withAlerts(WWP_API); // + 콘솔 알림·메일 설정 (lib/v2/alerts.ts)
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
  // 기본은 켜짐(12-14 신혁님 결정). 브라우저 규칙상 첫 터치·클릭·키 입력 뒤부터 소리가 나고, 못 불러와도 화면에는 영향 없음
  useEffect(() => {
    if (phase !== "ready" || window.WWPSound) return;
    loadScript(`/v2/sound/sound.js?v=${V}`)
      .then(() => window.WWPSound?.bindCabin())
      .catch(() => {});
  }, [phase]);

  // 그리는 순서가 중요하다: 첫 스크립트 → 안내 스타일·안내 → (여기서부터 app.css 를 다 받을 때까지 그리기가 멈춤) → 화면.
  // 예전에는 app.css 가 맨 앞이라, 받는 동안 옛 로딩 화면(파란 눈 로고)이 잠깐 보였다
  const T = phase === "error" ? 1 : 0;
  return (
    <>
      <script dangerouslySetInnerHTML={{ __html: earlyScript("app") }} suppressHydrationWarning />
      {/* 글자 그대로 넣는다: <style>{...}</style> 는 서버가 " 와 > 를 &quot; &gt; 로 바꿔 규칙이 깨지고 첫 그림이 어긋났다 */}
      <style dangerouslySetInnerHTML={{ __html: WAIT_CSS }} />
      {phase !== "ready" && (
        <div className="v2-wait" role="status" aria-live="polite">
          {UI_LANGS.map((l) => (
            <span key={l} data-l={l} lang={l}>
              {WAIT_TXT[l][T]}
              {T === 1 && (
                <button type="button" onClick={() => setAttempt((a) => a + 1)}>
                  {WAIT_TXT[l][2]}
                </button>
              )}
            </span>
          ))}
        </div>
      )}
      {/* eslint-disable-next-line @next/next/no-css-tags */}
      <link rel="stylesheet" href={`/v2/app.css?v=${V}`} />
      {baseFonts("app").map((f) => (
        // eslint-disable-next-line @next/next/no-page-custom-font
        <link key={f} rel="stylesheet" href={f} />
      ))}
      <div ref={root} id="v2root" />
    </>
  );
}
