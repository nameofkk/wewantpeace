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
import { loadBrief, loadNotice, loadStory, type V2Data, type V2Story } from "@/lib/v2/brief";
import { halftone, loadImage } from "@/lib/v2/halftone";
import { WWP_API, type V2Api } from "@/lib/v2/bridge";
import { applyDocumentLang, screenLang, UI_LANGS, type AppLang } from "@/lib/languages";
import { appScripts, baseFonts, earlyScript, ensureTypeSheets, fontsReady, loadScript, V2_REV } from "@/lib/v2/boot";
import { CONTENTS, MaintText, siteConfigFirst, useMaintCheck, WAIT_ART_HTML, WAIT_CSS_HTML } from "./maint";
import { withAlerts } from "@/lib/v2/alerts";
import { loadWar } from "@/lib/v2/war";
import { emptyLayers, loadLayers } from "@/lib/v2/layers";
import { startLive } from "@/lib/v2/live";
import { getDaily } from "@/lib/v2/team/api";
import { isTossMiniApp } from "@/lib/platform";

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
    /** 덮개를 걷기 전에 캐빈이 다 준비됐는지 (시안이 정한다: 지구 사진·그래픽 카드 준비) */
    __wwpReady?: () => boolean;
    /** 덮개가 걷힐 때까지 홈 첫 인용 연출을 미뤄 달라는 표시, 그리고 시안이 맡겨 둔 시작 함수 */
    __wwpHold?: boolean;
    __wwpGo?: () => void;
    WWP_API?: V2Api & { story?: (id: string) => Promise<V2Story | null>; notice?: (id: string) => Promise<{ h: string; b: string; t: string } | null> };
    /** 화면 언어. en 이 아니면 /v2/i18n/<언어>.js 사전이 시안의 영어를 바꾼다 (없으면 영어 그대로) */
    WWP_LANG?: string;
  }
}

// 판 번호: public/v2 파일 내용의 해시 (next.config.js). 파일이 바뀔 때만 브라우저가 새로 받는다
const V = V2_REV;

type Phase = "loading" | "ready" | "error";

/**
 * 덮개("불러오는 중")를 걷기 전에 캐빈이 다 준비되기를 기다린다.
 * 12-17 신혁님: "본화면으로 들어가면 너무 뚝 뚝 뚝 끊기면서 천천히 로딩됨".
 * 예전에는 화면을 그리자마자 덮개를 걷어서, 그 뒤 1~2초 동안 첫 3D 그림(셰이더 만들기), 지구 사진 올리기,
 * 새 글꼴 조각으로 글자 다시 그리기가 눈앞에서 하나씩 일어났다. 덮개 밑에서도 캐빈은 그대로 그려지므로 이 일들이 거기서 끝난다.
 * 걷는 때: 지구 사진 다섯 장이 다 오고(시안의 __wwpReady), 글꼴 조각이 다 오고, 그 뒤로 프레임이 연달아 세 번 매끄럽게 그려졌을 때.
 * 매끄럽다 = 그 기기에서 지금까지 가장 빨랐던 한 장의 1.6배(적어도 50ms) 안에 그렸다. 원래 느리게 그리는 기기도 걸림 없이 이어지면 걷는다. 느린 인터넷·느린 기기에서 끝없이 기다리지 않게 capMs 가 지나면 그냥 걷는다 (그때는 예전처럼 나머지가 뒤에 온다).
 */
function sceneReady(capMs: number): Promise<void> {
  return new Promise((done) => {
    const end = performance.now() + capMs;
    let calm = 0;
    let last = 0;
    let best = Infinity;
    let over = false;
    const finish = () => {
      if (over) return;
      over = true;
      done();
    };
    // 탭이 가려져 있으면 그리기가 멈춘다: 그때도 시간이 지나면 걷는다
    const timer = setTimeout(finish, capMs);
    const tick = (t: number) => {
      if (over) return;
      const scene = !window.__wwpReady || window.__wwpReady();
      const fonts = !document.fonts || document.fonts.status === "loaded";
      const dt = last > 0 ? t - last : Infinity;
      last = t;
      const smooth = best < Infinity && dt < Math.max(50, best * 1.6);
      best = Math.min(best, dt);
      calm = scene && fonts && smooth ? calm + 1 : 0;
      if (calm >= 3 || performance.now() >= end) {
        clearTimeout(timer);
        finish();
        return;
      }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
}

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

// 첫 진입 덮개: 셔터가 닫힌 캐빈 창 + 준비 단계 표시등 네 칸(소식·지도·캐빈·지구, data-stage 를 따라 켜짐). 디자인 12-17,
// 시안 design/prototype/wait.html → waitCover.ts (scripts/sync_v2_wait.py). 옛 화면의 로딩 스플래시는 /v2 에서 숨긴다.
// 안내 글·표시등 글자는 10개 언어를 다 넣어 두고 첫 스크립트가 정한 <html data-lang> 것만 보인다: 영어로 먼저 떴다가 바뀌지 않게.
// CSS·그림 객체(WAIT_CSS_HTML, WAIT_ART_HTML)와 점검 안내(#178)는 ./maint.tsx 에 있다 (남는 페이지도 같은 덮개를 쓴다)
// 걷힘: 네 칸 모두 초록(done)을 잠깐 보인 뒤 out 클래스(셔터 열림 0.55초, 창을 지나 들어가기 0.5~1.28초). 창이 다 사라지면
// (창 opacity 의 transitionend) 덮개를 없앤다. 느린 기기에서 시계로 1.3초에 없애면 창이 커지던 중에 뚝 사라져서 끝 신호를 쓴다.
// 끝 신호가 오지 않을 때(창이 안 그려진 경우 등)를 위해 3초 뒤엔 무조건 없앤다
const LIFT_GREEN_MS = 180;
const LIFT_MAX_MS = 3000;
// EARLY_HTML 도 모듈 상수: 렌더마다 새 객체를 넘기면 React 가 같은 글이어도 다시 넣는다
const EARLY_HTML = { __html: earlyScript("app") };

export function V2App() {
  const root = useRef<HTMLDivElement>(null);
  // 덮개가 지금 어느 단계를 기다리는지 (data-stage): start → data(소식·화면 스크립트 받음) → build(캐빈 짓는 중, 이때 약 1초 동안
  // 페이지가 멈춘다) → scene(지구 사진·그래픽 카드 준비). 로딩 화면 디자인이 진행 표시에 쓴다. 다시 그리지 않게 속성만 바꾼다
  const wait = useRef<HTMLDivElement>(null);
  const stage = (s: string) => wait.current?.setAttribute("data-stage", s);
  const storeLang = useAppStore((s) => s.lang);
  // 언어 10개 중 하나 (lib/languages.ts): 직접 고른 언어 > 주소의 ?lang= > 기기·브라우저 언어 > 영어.
  // 서버 렌더와 첫 그림이 어긋나지 않게 브라우저에서 정한다 (정하기 전에는 영어 안내)
  // 첫 스크립트(lib/v2/boot.ts)가 같은 규칙으로 이미 정해 두었으면 그 언어 (사전·글씨체를 그 언어로 받기 시작했다)
  const [lang, setLang] = useState<AppLang | null>(null);
  useEffect(() => setLang((cur) => cur ?? ((window.__wwpLang as AppLang | undefined) || screenLang(storeLang))), [storeLang]);
  const [phase, setPhase] = useState<Phase>("loading");
  const [attempt, setAttempt] = useState(0);
  // 덮개가 열리는 연출까지 끝나 없앴는지 (phase 가 ready 가 된 뒤 약 1.5초)
  const [lifted, setLifted] = useState(false);
  // 점검 중이면 관리자 공지 글(없으면 ""), 아니면 null. 점검 중에는 덮개가 걷히지 않고 다른 것은 불러오지 않는다 (#178)
  const [mt, setMt] = useState<string | null>(null);
  // 처음 읽은 사이트 설정 (공지 띠·가입 중단). 캐빈이 뜬 뒤 1분마다 다시 읽어 바뀌었으면 캐빈에 알린다
  const cfgKey = useRef<string | null>(null);
  // 점검이 끝났으면 덮개를 그대로 둔 채 평소 불러오기(표시등 네 칸)를 처음부터
  const maint = useMaintCheck(
    mt !== null,
    () => {
      setMt(null);
      setAttempt((a) => a + 1);
    },
    (note) => setMt(note),
  );

  useEffect(() => {
    // 시안 스크립트는 페이지당 한 번만 시작할 수 있다 (전역 이벤트·렌더 루프를 붙인다)
    if (!lang) return;
    // 브리프·교전·실시간 반영·지도 레이어(lib/v2/brief·war·live·layers)는 10개 언어를 그대로 받는다
    // (이슈 제목은 서버 기계 번역이 있으면 그것, 없으면 영어: lib/v2/translations.ts. 레이어는 나라 이름만 그 언어로).
    // 팀원 기능(lib/v2/team)도 10개 언어 문구를 쓴다(서버 API 만 ko·en).
    // 화면에 고정된 영어 문구는 언어 사전이 바꿔 준다.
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
        // 다시 시도면 표시등을 첫 칸부터 (data-stage 는 ref 로 바꾸는 속성이라 React 가 되돌려 주지 않는다)
        stage("start");
        // 시안 원문은 영어. 다른 언어는 사전 엔진 + 그 언어 사전을 먼저 읽어 두면, 시안이 그린 화면을 바로 바꾼다.
        // 사전 파일이 없거나 못 읽으면 영어로 보인다 (대체 언어 = 영어)
        applyDocumentLang(lang);
        window.WWP_LANG = lang;
        // 맨 먼저 사이트 설정(점검 모드)을 묻는다. 화면 스크립트·글씨체·지구 사진(서버를 거치지 않는 파일)은 그동안 같이 받고,
        // 서버에 묻는 것(브리핑·교전·레이어·매일판)은 점검이 아닌 걸 안 뒤에 시작한다. 4초 안에 답이 없으면 점검이 아닌 것으로 본다
        const cfgP = siteConfigFirst();
        // 다섯 파일을 한꺼번에 받고 순서대로 실행한다 (첫 스크립트가 이미 붙였으면 그것을 기다린다)
        const libs = Promise.all(
          appScripts(lang).map((src) =>
            src.includes(`/i18n/${lang}.js`) ? loadScript(src).catch((e) => console.warn("[v2] 사전 없음, 영어로 보입니다", e)) : loadScript(src),
          ),
        );
        ensureTypeSheets(lang, "app");
        // 신문 사진(위성 하프톤)용 지구 사진: 화면 시작을 붙잡지 않는다. 신문을 펼 때 그 기사 사진만 만든다
        const earth = loadImage("/v2/tex/earth-blue-marble.jpg").catch(() => null);
        const cfg = await cfgP;
        if (cancelled) return;
        if (cfg?.maintenance_mode) {
          // 점검 중: 덮개에 점검 안내를 그리고 여기서 멈춘다 (다시 확인·1분마다 확인은 useMaintCheck)
          libs.catch(() => {});
          setMt(cfg.notice_banner || "");
          return;
        }
        cfgKey.current = cfg ? JSON.stringify([cfg.allow_signup, cfg.notice_banner]) : null;
        const war = loadWar(lang); // 교전 이벤트 (lib/v2/war.ts, 실패해도 빈 목록)
        const layers = loadLayers(lang); // 지도 레이어 (lib/v2/layers.ts, 실패한 레이어는 빈 목록)
        // 매일판 받는 시각: 켜 두었고 시간대를 모르면 11:00 UTC, 그 밖에는 내 시간 07:00 (시안이 D.daily 를 본다).
        // 로그인 확인이 늦어도 화면을 붙잡지 않게 4초까지만 기다린다
        const daily = Promise.race([
          getDaily().then((r) => (r.ok && r.data.enabled ? r.data : null)),
          new Promise<null>((r) => setTimeout(() => r(null), 4000)),
        ]).catch(() => null);
        const [data] = await Promise.all([loadBrief(lang), libs]);
        stage("data");
        // 팀원 서버 기능(순위·정정·좌표 흐림·독자 제보)을 시안 데이터에 채운다. 서버에 없으면 그대로.
        // 이 기능들의 문구는 10개 언어 (lib/v2/team/strings.ts, strings.l10n.ts). 서버 API 는 ko·en 만 받아 apiLang 으로 묻는다
        // 화면을 보이기 전에 쓰는 글꼴이 다 왔는지 (최대 1.5초). 다 뜬 뒤 글꼴이 바뀌며 글자가 깜빡이지 않게
        const [team] = await Promise.all([enrichBrief(data, lang), fontsReady(lang, "app", 1500)]);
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
          // 토스 묶음은 정적 파일이라 공유 미리보기 그림(서버 라우트)이 없다: 웹사이트의 그림을 쓴다
          og: (s) => `${isTossMiniApp() ? process.env.NEXT_PUBLIC_SITE_URL || "https://www.wewantpeace.live" : ""}/issues/${encodeURIComponent(s.id)}/og`,
          ph: photo,
        };
        // 실제 로그인·팔로우·결제·신고 (없으면 시안은 예시 동작)
        // + 지구본에 없는 이야기·고정 공지를 캐빈 태블릿에 열 때 받아 오기 (위 띠·알림 줄·보드 새 줄을 눌렀을 때. 예전엔 따로 페이지)
        window.WWP_API = { ...withAlerts(WWP_API), story: (id: string) => loadStory(id, lang), notice: (id: string) => loadNotice(id, lang) };
        stage("build");
        // 바뀐 단계가 화면에 한 번 그려진 뒤 짓기 시작한다 (짓는 동안은 페이지가 멈춘다)
        await new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0)));
        if (cancelled || !root.current) return;
        // 토스 미니앱이면 토스 규칙(토스 로그인만, 결제·앱 설치 권유·공유 숨김, 확대 막기)을 캐빈보다 먼저 건다 (lib/v2/toss.ts)
        if (isTossMiniApp()) (await import("@/lib/v2/toss")).tossMode(lang);
        if (cancelled || !root.current) return;
        window.__wwpStarted = true;
        // 홈 첫 인용 연출은 덮개가 걷힌 뒤에 시작한다 (덮개 밑에서 글자가 지나가 버리지 않게)
        window.__wwpHold = true;
        window.__wwpBoot(root.current);
        // 팀원 서버 기능을 시안이 그린 화면에 붙인다 (lib/v2/team/features.ts)
        attachTeamFeatures(data, team);
        stage("scene");
        // 덮개 밑에서 캐빈을 다 준비한 뒤 걷는다 (최대 3.5초 더)
        await sceneReady(3500);
        if (cancelled) return;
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

  // 다 준비되면 덮개를 연다: 네 칸 모두 초록 → 셔터가 열리고 창을 지나 들어간다. out 이 붙는 순간 바탕이 투명해지고
  // 누르기가 통과해서(pointer-events:none) 홈이 바로 반응한다. 움직임 줄이기 사용자는 CSS 가 0.2초 사라지기로 줄인다
  useEffect(() => {
    if (phase !== "ready") return;
    const el = wait.current;
    if (!el) {
      setLifted(true);
      return;
    }
    el.setAttribute("data-stage", "done");
    // 없애는 시계는 out 을 붙인 뒤부터 잰다: 준비 직후 페이지가 바빠 out 이 늦게 붙어도 열리는 연출을 끝까지 보인다
    const end = (e: TransitionEvent) => {
      const t = e.target as Element | null;
      if (e.propertyName === "opacity" && t && t.classList.contains("v2w-win")) setLifted(true);
    };
    let t2: ReturnType<typeof setTimeout> | undefined;
    const t1 = setTimeout(() => {
      el.addEventListener("transitionend", end);
      el.classList.add("out");
      t2 = setTimeout(() => setLifted(true), LIFT_MAX_MS);
    }, LIFT_GREEN_MS);
    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      el.removeEventListener("transitionend", end);
    };
  }, [phase]);

  // 덮개가 열리기 시작하면 미뤄 둔 홈 첫 인용 연출을 시작한다 (열리는 창 너머로 인용이 시작되는 게 보인다)
  useEffect(() => {
    if (phase !== "ready") return;
    window.__wwpHold = false;
    const go = window.__wwpGo;
    window.__wwpGo = undefined;
    go?.();
  }, [phase]);

  // 캐빈이 뜬 뒤: 화면이 보이는 동안 1분마다(다시 보이게 될 때도) 사이트 설정을 다시 읽어, 공지 글이나 새 가입 받기가 바뀌었으면
  // 캐빈의 공지 띠·가입 화면을 바로 바꾼다 (window.__site, 시안 index.html). bridge 가 30초 들고 있으니 요청은 1분에 한 번 이하.
  // 쓰는 중에 점검이 켜져도 덮개를 다시 내리지는 않는다 (읽던 화면을 갑자기 막지 않게. 새로 들어오는 사람부터 점검 안내)
  useEffect(() => {
    if (phase !== "ready") return;
    let off = false;
    const look = () => {
      if (document.visibilityState !== "visible") return;
      void WWP_API.siteConfig().then((r) => {
        if (off || !r.ok) return;
        const key = JSON.stringify([r.data.allow_signup, r.data.notice_banner]);
        if (key === cfgKey.current) return;
        cfgKey.current = key;
        window.__site?.({ allow_signup: r.data.allow_signup, notice_banner: r.data.notice_banner });
      });
    };
    const iv = setInterval(look, 60_000);
    document.addEventListener("visibilitychange", look);
    return () => {
      off = true;
      clearInterval(iv);
      document.removeEventListener("visibilitychange", look);
    };
  }, [phase]);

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
      <script dangerouslySetInnerHTML={EARLY_HTML} suppressHydrationWarning />
      {/* 글자 그대로 넣는다: <style>{...}</style> 는 서버가 " 와 > 를 &quot; &gt; 로 바꿔 규칙이 깨지고 첫 그림이 어긋났다 */}
      <style dangerouslySetInnerHTML={WAIT_CSS_HTML} />
      {!lifted && (
        <div
          ref={wait}
          className={`v2-wait${phase === "error" ? " err" : ""}${mt !== null ? ` mt${maint.chk ? " chk" : ""}` : ""}`}
          role="status"
          aria-live="polite"
          data-stage="start"
        >
          {/* 창 묶음과 표시등 판: 사용자 데이터가 없는 고정 그림(SVG). 화면 낭독에서는 빠지고(aria-hidden) 아래 문구 한 줄만 읽힌다 */}
          <div style={CONTENTS} dangerouslySetInnerHTML={WAIT_ART_HTML} />
          <p className="v2w-t">
            {mt !== null ? (
              <MaintText note={mt} chk={maint.chk} last={maint.last} onCheck={maint.check} />
            ) : (
              UI_LANGS.map((l) => (
                <span key={l} data-l={l} lang={l}>
                  {WAIT_TXT[l][T]}
                  {T === 1 && (
                    <button type="button" onClick={() => setAttempt((a) => a + 1)}>
                      {WAIT_TXT[l][2]}
                    </button>
                  )}
                </span>
              ))
            )}
          </p>
          <i className="v2w-sw" aria-hidden="true" />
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
