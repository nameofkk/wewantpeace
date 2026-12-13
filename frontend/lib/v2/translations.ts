/**
 * 이슈 제목의 기계 번역 읽기 (서버 GET /translations/clusters, PR #32).
 *
 * - 한국어·영어 화면은 서버 글(title_ko·title)을 그대로 쓰므로 부르지 않는다.
 * - 그 밖의 8개 언어(zh ja es pt fr ru ar id): 번역이 저장된 이슈만 돌려받는다.
 *   번역이 없거나, 서버에 이 API가 아직 없거나(404), 실패하면 빈 결과가 되고 화면은 영어 제목을 쓴다.
 * - 번역은 worker 가 30분마다 Claude 배치로 만든다(worker/translate_tasks.py). 배포 때
 *   TRANSLATION_TARGET_LANGS 에 언어를 넣어야 켜진다. 넣지 않으면 늘 빈 결과 → 영어 제목.
 * - 번역을 보여 줄 때는 "AI 기계 번역" 표시와 영어 원문을 같이 보여 줘야 한다(EU AI법 50조).
 *   그래서 번역을 쓴 이야기에는 h0(영어 원문)을 함께 넣고, 시안의 이야기 카드가 그걸 보고 표시한다.
 * - 받은 결과는 잠깐 기억한다. 실시간 반영이 같은 이슈를 여러 번 받을 때 요청을 줄이려는 것.
 *   번역이 없다는 답은 5분, 있는 번역은 30분 뒤에 다시 묻는다(그사이 새 번역이 생기거나 원문이 바뀔 수 있음).
 */
import { API_BASE } from "@/lib/api";
import type { AppLang } from "@/lib/languages";

/** 데이터 모듈(war·live)의 짧은 문구. 없는 언어는 영어 */
export type L10n = Partial<Record<AppLang, string>> & { en: string };
export const pick = (m: L10n, lang: AppLang) => m[lang] ?? m.en;
export const fill = (t: string, v: Record<string, string | number>) => t.replace(/\{(\w+)\}/g, (_, k) => String(v[k] ?? ""));

/** 서버가 한 번에 받는 id 수 (backend/app/routers/translations.py _MAX_IDS) */
const MAX_IDS = 100;
const MAX_LEN = 300;
const HIT_TTL = 30 * 60_000;
const MISS_TTL = 5 * 60_000;

const cache = new Map<string, { v: string | null; at: number }>();
/** 서버에 API 가 없으면(404) 이 페이지에서는 다시 묻지 않는다 */
let unavailable = false;

/** 서버 기계 번역이 필요한 화면 언어인지 */
export const usesMachineTitles = (lang: AppLang) => lang !== "en" && lang !== "ko";

async function fetchPart(ids: string[], lang: AppLang, timeoutMs: number): Promise<Record<string, string> | null> {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const q = `ids=${ids.map(encodeURIComponent).join(",")}&lang=${encodeURIComponent(lang)}`;
    const res = await fetch(`${API_BASE}/translations/clusters?${q}`, { signal: ctl.signal });
    if (res.status === 404) {
      unavailable = true;
      return null;
    }
    if (!res.ok) return null;
    const body = (await res.json()) as { items?: Record<string, { title?: unknown } | undefined> } | null;
    const items = body && typeof body.items === "object" && body.items ? body.items : {};
    const out: Record<string, string> = {};
    for (const id of ids) {
      const t = items[id]?.title;
      const s = typeof t === "string" ? t.trim() : "";
      if (s && s.length <= MAX_LEN) out[id] = s;
    }
    return out;
  } catch {
    return null;
  } finally {
    clearTimeout(timer);
  }
}

/**
 * 이슈 id 들의 번역 제목. 번역이 있는 것만 담긴다(나머지는 영어 제목을 쓰면 된다).
 * 실패해도 예외를 내지 않는다.
 */
export async function clusterTitles(ids: readonly string[], lang: AppLang, timeoutMs = 6000): Promise<Map<string, string>> {
  const out = new Map<string, string>();
  if (!usesMachineTitles(lang) || unavailable) return out;
  const now = Date.now();
  const want: string[] = [];
  for (const id of new Set(ids)) {
    if (!id) continue;
    const c = cache.get(`${lang}:${id}`);
    if (c && now - c.at < (c.v ? HIT_TTL : MISS_TTL)) {
      if (c.v) out.set(id, c.v);
    } else want.push(id);
  }
  const parts: string[][] = [];
  for (let i = 0; i < want.length; i += MAX_IDS) parts.push(want.slice(i, i + MAX_IDS));
  const got = await Promise.all(parts.map((p) => fetchPart(p, lang, timeoutMs)));
  parts.forEach((p, k) => {
    const r = got[k];
    if (!r) return; // 실패한 묶음은 기억하지 않는다(다음에 다시 묻는다)
    for (const id of p) {
      const v = r[id] ?? null;
      cache.set(`${lang}:${id}`, { v, at: now });
      if (v) out.set(id, v);
    }
  });
  return out;
}
