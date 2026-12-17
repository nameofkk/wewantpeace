/**
 * 화면 언어 목록과 언어 고르는 규칙을 한곳에서 관리한다.
 *
 * 규칙 (2026-12-13 사용자 확정)
 *   1. 사용자가 직접 고른 언어 (쿠키 wwp_lang, 계정 language)
 *   2. 주소에 붙은 언어 (?lang=ja 같은 공유 링크, 검색엔진용 언어별 주소)
 *   3. 기기·브라우저 언어 (navigator.languages) 중 아래 10개에 있는 첫 언어
 *   4. 아무것도 맞지 않으면 영어
 * 접속 나라(IP)는 쓰지 않는다 (사용자 확정. 구글 권고도 같음: 나라와 언어는 다르고 VPN·여행에 틀린다).
 *
 * 서버 쪽 같은 목록: backend/app/core/languages.py SUPPORTED_LANGS (PR #32). 바꿀 때 둘 다 바꾼다.
 * 새 화면(/v2) 문구 사전: design/prototype/i18n/<code>.js (영어 원문이 키, 없는 문장은 영어 그대로).
 * 옛 화면(lib/i18n.ts)은 한국어·영어만 있어서 그 밖의 언어는 영어로 보여 준다 (legacyLang).
 */

export const LANGUAGES = [
  { code: "en", name: "English", english: "English", dir: "ltr", htmlLang: "en" },
  { code: "ko", name: "한국어", english: "Korean", dir: "ltr", htmlLang: "ko" },
  { code: "zh", name: "简体中文", english: "Chinese (Simplified)", dir: "ltr", htmlLang: "zh-Hans" },
  { code: "es", name: "Español", english: "Spanish", dir: "ltr", htmlLang: "es" },
  { code: "ar", name: "العربية", english: "Arabic", dir: "rtl", htmlLang: "ar" },
  { code: "pt", name: "Português", english: "Portuguese", dir: "ltr", htmlLang: "pt-BR" },
  { code: "fr", name: "Français", english: "French", dir: "ltr", htmlLang: "fr" },
  { code: "ja", name: "日本語", english: "Japanese", dir: "ltr", htmlLang: "ja" },
  { code: "ru", name: "Русский", english: "Russian", dir: "ltr", htmlLang: "ru" },
  { code: "id", name: "Bahasa Indonesia", english: "Indonesian", dir: "ltr", htmlLang: "id" },
] as const;

export type AppLang = (typeof LANGUAGES)[number]["code"];
export type LanguageInfo = (typeof LANGUAGES)[number];

/** 메뉴·검색엔진에 내보내는 순서 (영어 먼저). */
export const UI_LANGS: readonly AppLang[] = LANGUAGES.map((l) => l.code);

/** 번역이 없거나 언어를 모를 때 쓰는 언어. */
export const DEFAULT_LANG: AppLang = "en";

/** 사용자가 직접 고른 언어 (1년). */
export const LANG_COOKIE = "wwp_lang";

const BY_CODE = new Map<string, LanguageInfo>(LANGUAGES.map((l) => [l.code, l]));

export function isAppLang(v: unknown): v is AppLang {
  return typeof v === "string" && BY_CODE.has(v);
}

export function languageInfo(code: AppLang): LanguageInfo {
  return BY_CODE.get(code) ?? LANGUAGES[0];
}

export function isRtl(code: string | null | undefined): boolean {
  return !!code && BY_CODE.get(code)?.dir === "rtl";
}

/** <html lang> 에 넣을 값 (중국어는 간체 zh-Hans, 포르투갈어는 브라질 pt-BR 로 번역한다). */
export function htmlLangOf(code: AppLang): string {
  return languageInfo(code).htmlLang;
}

/**
 * 언어 태그 하나("pt-BR", "zh_Hant_TW", "EN-us")를 10개 중 하나로. 없으면 null.
 * 중국어는 번체(대만·홍콩)도 간체로 보여 준다: 영어보다 읽기 쉽다는 판단. 번체판이 생기면 여기서 나눈다.
 */
export function matchLang(tag: string | null | undefined): AppLang | null {
  if (!tag) return null;
  const primary = tag.trim().toLowerCase().split(/[-_]/)[0];
  if (primary === "in") return "id"; // 옛 안드로이드·자바가 인도네시아어를 in 으로 보낸다
  return isAppLang(primary) ? primary : null;
}

/** 선호 순서대로 늘어선 언어 태그 중 10개에 있는 첫 언어. */
export function pickLang(tags: readonly (string | null | undefined)[] | null | undefined): AppLang | null {
  for (const tag of tags ?? []) {
    const hit = matchLang(tag);
    if (hit) return hit;
  }
  return null;
}

export interface LangSignals {
  /** 사용자가 직접 고른 언어 (쿠키·계정) */
  chosen?: string | null;
  /** 주소의 ?lang= */
  urlLang?: string | null;
  /** 기기·브라우저 언어 목록, 선호 순서 */
  browser?: readonly (string | null | undefined)[] | null;
}

/** 위 규칙 순서대로 언어를 정한다. 항상 10개 중 하나를 돌려준다. */
export function resolveLang(s: LangSignals): AppLang {
  return (
    matchLang(s.chosen) ??
    matchLang(s.urlLang) ??
    pickLang(s.browser) ??
    DEFAULT_LANG
  );
}

/** 옛 화면(lib/i18n.ts, 한국어·영어 사전)에 넘길 언어. 한국어가 아니면 영어. */
export function legacyLang(code: string | null | undefined): "ko" | "en" {
  return matchLang(code) === "ko" ? "ko" : "en";
}

// ── 브라우저 전용 ─────────────────────────────────────────────────────────

function readCookie(name: string): string | null {
  if (typeof document === "undefined") return null;
  const m = document.cookie.match(new RegExp(`(?:^|; )${name}=([^;]*)`));
  if (!m) return null;
  try {
    return decodeURIComponent(m[1]);
  } catch {
    return m[1];
  }
}

/** 기기·브라우저 언어 목록 (선호 순서). 서버에서는 빈 배열. */
export function browserLanguages(): string[] {
  if (typeof navigator === "undefined") return [];
  const list = Array.isArray(navigator.languages) && navigator.languages.length ? navigator.languages : [navigator.language];
  return list.filter(Boolean) as string[];
}

/** 사용자가 직접 고른 언어. 고른 적 없으면 null. */
export function getLangChoice(): AppLang | null {
  return matchLang(readCookie(LANG_COOKIE));
}

/**
 * 사용자가 언어를 직접 골랐을 때 부른다. 쿠키에 1년 저장 (옛 화면·새 화면이 같이 본다).
 * 계정 저장은 부르는 쪽이 PATCH /me/preferences {language, language_source: "chosen"} 로 한다.
 */
export function setLangChoice(code: AppLang): void {
  if (typeof document === "undefined" || !isAppLang(code)) return;
  const secure = typeof location !== "undefined" && location.protocol === "https:" ? "; Secure" : "";
  document.cookie = `${LANG_COOKIE}=${code}; Path=/; Max-Age=31536000; SameSite=Lax${secure}`;
}

/** 기기 언어만으로 정한 언어 (직접 고른 언어·주소 무시). 첫 로그인 때 계정에 "device" 로 저장하는 값. */
export function detectDeviceLang(): AppLang {
  return resolveLang({ browser: browserLanguages() });
}

/** 지금 화면에 보여 줄 언어. 서버 렌더 중에는 영어. */
export function detectClientLang(): AppLang {
  if (typeof window === "undefined") return DEFAULT_LANG;
  let urlLang: string | null = null;
  try {
    urlLang = new URLSearchParams(window.location.search).get("lang");
  } catch {}
  return resolveLang({
    chosen: readCookie(LANG_COOKIE),
    urlLang,
    browser: browserLanguages(),
  });
}

/**
 * 새 화면(/v2)에 보여 줄 언어. detectClientLang 과 같은 순서에, 쿠키가 생기기 전에
 * 옛 설정 화면에서 기기와 다르게 골라 둔 한국어·영어(storeLang)를 "직접 고른 언어"로 더한다.
 */
export function screenLang(storeLang?: string | null): AppLang {
  if (typeof window === "undefined") return DEFAULT_LANG;
  let urlLang: string | null = null;
  try {
    urlLang = new URLSearchParams(window.location.search).get("lang");
  } catch {}
  const stored = matchLang(storeLang);
  const oldChoice = stored && stored !== legacyLang(detectDeviceLang()) ? stored : null;
  return resolveLang({ chosen: getLangChoice() ?? oldChoice, urlLang, browser: browserLanguages() });
}

/**
 * 계정(user_preferences)에 저장할 언어와 근거. 메일·푸시가 이 값을 쓴다.
 * - 직접 고른 언어(쿠키)가 있으면 chosen
 * - 옛 설정 화면에서 기기와 다르게 골라 둔 한국어·영어(storeLang)도 chosen
 * - 아니면 기기 언어 device (서버는 device 가 chosen 을 덮어쓰지 않게 한다)
 */
export function accountLang(storeLang?: string | null): { language: AppLang; language_source: "chosen" | "device" } {
  const chosen = getLangChoice();
  if (chosen) return { language: chosen, language_source: "chosen" };
  const device = detectDeviceLang();
  const stored = matchLang(storeLang);
  if (stored && stored !== legacyLang(device)) return { language: stored, language_source: "chosen" };
  return { language: device, language_source: "device" };
}

/**
 * 문서 전체의 언어 표시를 맞춘다 (<html lang>, data-lang, data-dir).
 * dir 속성은 일부러 바꾸지 않는다: 새 화면은 우주선 실내라 배치를 좌우로 뒤집지 않고,
 * 아랍어는 글 상자 안에서만 오른쪽부터 쓴다 (사전의 css 와 [data-dir="rtl"] 로).
 */
export function applyDocumentLang(code: AppLang): void {
  if (typeof document === "undefined") return;
  const el = document.documentElement;
  el.lang = htmlLangOf(code);
  el.dataset.lang = code;
  el.dataset.dir = languageInfo(code).dir;
}
