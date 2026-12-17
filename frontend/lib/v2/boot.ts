/**
 * 새 화면(/v2 캐빈 V2App, 남는 페이지 V2Pages)의 첫 로딩을 앞당기는 도구.
 *
 * 1. 첫 스크립트(earlyScript): 서버가 보낸 HTML 안에서 React 보다 먼저 돈다.
 *    - 화면 언어를 정해 <html lang>·data-lang 에 넣는다 (lib/languages.ts screenLang 과 같은 규칙).
 *      그래서 "불러오는 중" 안내가 처음부터 그 언어로 보이고, 언어별 CSS 도 첫 그림부터 맞는다.
 *    - 언어 사전·3D 라이브러리·화면 스크립트를 한꺼번에 받기 시작한다 (예전에는 하나 다 받고 다음 것을 받는 줄서기였다).
 *    - 그 언어의 글씨체 묶음(public/v2/type, design/prototype/type/build.py)과 구글 글꼴 CSS 를 바로 붙인다.
 *    - 캐빈: 지구 사진 다섯 장과 콘솔 앞면 그림도 낮은 순위로 미리 받아 둔다 (브라우저 저장소에 들어가서, 화면이
 *      그 그림을 부를 때 바로 꺼내 쓴다). 고르는 규칙(작은 화면이면 2048 판)은 시안 index.html 의 small 과 같다.
 *      예전에는 화면을 다 그린 뒤에야 받기 시작해서, 덮개가 걷힌 뒤 지구가 늦게 채워졌다 (12-17).
 * 2. fontsReady: 화면을 보이기 직전에 쓰는 글꼴이 다 왔는지 기다린다 (최대 몇 초). 다 뜬 뒤에 글꼴이 바뀌며 깜빡이지 않게.
 * 3. V2_REV: public/v2 파일 내용으로 만든 판 번호 (next.config.js). 파일이 바뀔 때만 브라우저가 새로 받고,
 *    그 사이에는 저장해 둔 것을 바로 쓴다 (?v=판번호 주소는 1년 캐시).
 */
import manifest from "@/public/v2/type/manifest.json";

/** public/v2 파일 내용의 짧은 해시 (next.config.js 가 빌드 때 넣는다) */
export const V2_REV = process.env.NEXT_PUBLIC_V2_REV || "dev";

export type V2Kind = "app" | "pages";

type TypeLang = { google: string; preload: string[] };
const TYPE: Record<string, TypeLang> = manifest.langs;

/** 시안 원문(영어) 글꼴: 구글 글꼴 CSS 주소 (시안 head 의 링크 그대로) */
export function baseFonts(kind: V2Kind): string[] {
  return kind === "app" ? manifest.app : manifest.pages;
}

/** 그 언어 글씨체 묶음 CSS·구글 글꼴 CSS. 영어 글꼴로 다 그려지는 언어(en es pt fr id)는 빈 목록 */
export function typeSheets(lang: string, kind: V2Kind): string[] {
  const t = TYPE[lang];
  return t ? [`/v2/type/${lang}${kind === "pages" ? ".pages" : ""}.css?v=${V2_REV}`, t.google] : [];
}

/** 화면 스크립트 순서 (캐빈). 사전 엔진 → 그 언어 사전 → 3D 라이브러리 → 화면 */
export function appScripts(lang: string): string[] {
  return [
    `/v2/i18n/l10n.js?v=${V2_REV}`,
    ...(lang !== "en" ? [`/v2/i18n/${lang}.js?v=${V2_REV}`] : []),
    `/v2/vendor/three-r128.min.js?v=${V2_REV}`,
    `/v2/vendor/CSS3DRenderer-r128.js?v=${V2_REV}`,
    `/v2/app.js?v=${V2_REV}`,
  ];
}

/** 화면 스크립트 순서 (남는 페이지). 영어는 사전 없이 바로 화면 */
export function pagesScripts(lang: string): string[] {
  return [...(lang !== "en" ? [`/v2/i18n/l10n.js?v=${V2_REV}`, `/v2/i18n/${lang}.js?v=${V2_REV}`] : []), `/v2/pages.js?v=${V2_REV}`];
}

/**
 * 스크립트 하나 읽기. 첫 스크립트가 이미 붙여 둔 것(data-v2)이 있으면 그것이 끝나기를 기다린다.
 * async=false 라 한꺼번에 붙여도 받기는 동시에, 실행은 붙인 순서대로.
 */
export function loadScript(src: string): Promise<void> {
  return new Promise((ok, bad) => {
    const found = document.querySelector<HTMLScriptElement>(`script[data-v2="${src}"]`);
    if (found) {
      if (found.dataset.ready === "1") ok();
      else if (found.dataset.ready === "0") bad(new Error(`load ${src}`));
      else {
        found.addEventListener("load", () => ok(), { once: true });
        found.addEventListener("error", () => bad(new Error(`load ${src}`)), { once: true });
      }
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
    el.onerror = () => {
      el.dataset.ready = "0";
      bad(new Error(`load ${src}`));
    };
    document.head.appendChild(el);
  });
}

/** 그 언어 글씨체 묶음을 붙인다 (첫 스크립트가 붙였으면 그대로, 캐빈↔남는 페이지로 옮겨 왔으면 바꿔 끼움) */
export function ensureTypeSheets(lang: string, kind: V2Kind): HTMLLinkElement[] {
  const want = typeSheets(lang, kind);
  const have = Array.from(document.querySelectorAll<HTMLLinkElement>("link[data-v2type]"));
  for (const l of have) if (!want.includes(l.getAttribute("href") || "")) l.remove();
  return want.map((href) => {
    const found = document.querySelector<HTMLLinkElement>(`link[data-v2type][href="${href}"]`);
    if (found) return found;
    const l = document.createElement("link");
    l.rel = "stylesheet";
    l.href = href;
    l.dataset.v2type = "1";
    document.head.appendChild(l);
    return l;
  });
}

function sheetLoaded(l: HTMLLinkElement): Promise<void> {
  if (l.sheet) return Promise.resolve();
  return new Promise((ok) => {
    l.addEventListener("load", () => ok(), { once: true });
    l.addEventListener("error", () => ok(), { once: true });
  });
}

// 첫 화면에 바로 보이는 글꼴. 영어 글꼴은 모든 언어에서 숫자·로마자에 쓰인다
const BASE_FACES: Record<V2Kind, string[]> = {
  app: ['400 16px "Inter"', '500 16px "Inter"', '600 16px "Inter"', '400 32px "Newsreader"', '500 16px "JetBrains Mono"'],
  pages: ['400 16px "Inter"', '500 16px "Inter"', '400 32px "Newsreader"', '500 32px "Newsreader"', '500 16px "JetBrains Mono"', '700 12px "B612"'],
};
// 그 언어 글꼴: 첫 화면 제목(명조)과 글(고딕). 한글·한자는 글자 묶음(조각)마다 파일이 따로라 대표 글자로 부른다
const LANG_FACES: Record<string, [string, string][]> = {
  ko: [['400 16px "Pretendard Variable"', "오늘 확인된 소식을 불러오는 중 세계 보도 알림"], ['400 32px "Noto Serif KR"', "오늘 세계에서 무엇이 바뀌었고 누가 보도했는지"]],
  ja: [['400 16px "Noto Sans JP"', "今日の確認されたニュースを読み込み中"], ['400 32px "Noto Serif JP"', "今日、世界で何が変わり、誰が報じたか"]],
  zh: [['400 16px "Noto Sans SC"', "正在加载今天已确认的报道"], ['400 32px "Noto Serif SC"', "今天世界上发生了什么变化，由谁报道"]],
  ar: [['400 16px "Noto Sans Arabic"', "جارٍ تحميل الأخبار المؤكدة اليوم"], ['400 32px "Noto Naskh Arabic"', "ما الذي تغيّر في العالم اليوم، ومن نقله"]],
  ru: [['400 32px "Source Serif 4"', "Что изменилось в мире сегодня"]],
};

/**
 * 화면을 보이기 전에 글꼴을 기다린다. 다 오면 바로, 늦으면 capMs 뒤에 그냥 넘어간다 (느린 망에서 화면을 붙잡지 않게).
 * 기기에 이미 있는 글꼴(예: Mac 의 Hiragino)을 먼저 쓰는 언어는 웹 글꼴이 안 쓰이므로 받지 않는다:
 * document.fonts.check 로 이미 그려질 수 있으면 건너뛴다.
 */
export async function fontsReady(lang: string, kind: V2Kind, capMs: number): Promise<void> {
  if (typeof document === "undefined" || !document.fonts) return;
  const cap = new Promise<void>((ok) => setTimeout(ok, capMs));
  const work = (async () => {
    const links = [
      ...baseFonts(kind).map((h) => document.querySelector<HTMLLinkElement>(`link[href="${h}"]`)),
      ...ensureTypeSheets(lang, kind),
    ].filter((l): l is HTMLLinkElement => !!l);
    await Promise.all(links.map(sheetLoaded));
    const jobs: Promise<unknown>[] = BASE_FACES[kind].map((f) => document.fonts.load(f, "Aa1"));
    for (const [f, text] of LANG_FACES[lang] || []) jobs.push(document.fonts.load(f, text));
    await Promise.allSettled(jobs);
  })();
  await Promise.race([work, cap]);
}

/**
 * React 보다 먼저 도는 첫 스크립트 (SSR HTML 안에 그대로 들어간다).
 * 언어 규칙은 lib/languages.ts screenLang 과 같다: 직접 고른 언어(쿠키 wwp_lang) > 옛 설정 화면에서 기기와 다르게 고른 한국어·영어
 * (localStorage wwp-store) > 주소의 ?lang= > 기기·브라우저 언어 > 영어.
 */
export function earlyScript(kind: V2Kind): string {
  const type: Record<string, [string, string[]]> = {};
  for (const [k, v] of Object.entries(TYPE)) type[k] = [v.google, v.preload];
  const cfg = JSON.stringify({ r: V2_REV, k: kind, t: type });
  return `(function(){try{var G=${cfg},C=["en","ko","zh","es","ar","pt","fr","ja","ru","id"],H={zh:"zh-Hans",pt:"pt-BR"};
function m(t){if(!t)return null;var p=String(t).trim().toLowerCase().split(/[-_]/)[0];if(p==="in")p="id";return C.indexOf(p)>=0?p:null}
var ck=(document.cookie.match(/(?:^|; )wwp_lang=([^;]*)/)||[])[1],u=null;try{u=new URLSearchParams(location.search).get("lang")}catch(e){}
var nl=navigator.languages&&navigator.languages.length?navigator.languages:[navigator.language],dev=null;for(var i=0;i<nl.length&&!dev;i++)dev=m(nl[i]);dev=dev||"en";
var st=null;try{st=m(JSON.parse(localStorage.getItem("wwp-store")||"{}").state.lang)}catch(e){}
var L=m(ck)||(st&&st!==(dev==="ko"?"ko":"en")?st:null)||m(u)||dev,d=document.documentElement,h=document.head,R=G.r;
d.lang=H[L]||L;d.setAttribute("data-lang",L);d.setAttribute("data-dir",L==="ar"?"rtl":"ltr");window.__wwpLang=L;if(L!=="en")window.WWP_LANG=L;
function lk(rel,href,as,x){var l=document.createElement("link");l.rel=rel;l.href=href;if(as)l.as=as;if(as==="font")l.crossOrigin="anonymous";if(x)l.setAttribute(x,"1");h.appendChild(l)}
var T=G.t[L];if(T){lk("stylesheet","/v2/type/"+L+(G.k==="pages"?".pages":"")+".css?v="+R,"","data-v2type");lk("stylesheet",T[0],"","data-v2type");for(i=0;i<T[1].length;i++)lk("preload","/v2/type/"+T[1][i],"font")}
var S=G.k==="app"?["i18n/l10n.js"].concat(L!=="en"?["i18n/"+L+".js"]:[],["vendor/three-r128.min.js","vendor/CSS3DRenderer-r128.js","app.js"]):(L!=="en"?["i18n/l10n.js","i18n/"+L+".js"]:[]).concat(["pages.js"]);
S.forEach(function(s){var e=document.createElement("script"),src="/v2/"+s+"?v="+R;e.src=src;e.async=false;e.setAttribute("data-v2",src);e.onload=function(){e.setAttribute("data-ready","1")};e.onerror=function(){e.setAttribute("data-ready","0")};h.appendChild(e)});
if(G.k==="app"&&window.fetch){var sm=Math.min(screen.width,screen.height)<700||devicePixelRatio>2.5&&innerWidth<900;
(sm?["earth_atmos_2048.jpg","earth_lights_2048.png","clouds-2048.jpg"]:["earth-blue-marble.jpg","earth-night.jpg","clouds-4096.jpg"]).concat(["earth-topology.png","earth-water.png","cons-face"+(L!=="en"?"-"+L:"")+".webp"]).forEach(function(f){fetch("/v2/tex/"+f,{priority:"low"}).then(function(r){return r.blob()}).catch(function(){})})}
}catch(e){}})();`;
}

/** "불러오는 중" 안내: 10개 언어를 다 넣어 두고 <html data-lang> 에 맞는 것만 보인다 (첫 스크립트가 정한 언어) */
export function waitLangCss(langs: readonly string[], cls: string): string {
  const others = langs.filter((l) => l !== "en");
  return (
    `.${cls} [data-l]{display:none}` +
    others.map((l) => `html[data-lang="${l}"] .${cls} [data-l="${l}"]`).join(",") +
    "{display:inline}" +
    `html${others.map((l) => `:not([data-lang="${l}"])`).join("")} .${cls} [data-l="en"]{display:inline}`
  );
}
