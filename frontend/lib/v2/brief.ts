/**
 * 개편 화면(/v2)용 데이터 — 운영 공개 API를 개편 시안의 데이터 모양(design/prototype/data.sample.js)으로 바꾼다.
 *
 * 시안은 window.WWP 하나만 읽는다. 여기서 그 모양을 그대로 만들어 넣는다.
 * - stories: 오늘 지구 위에 올라갈 이슈 (확인된 것 위주 + 확인 중인 것 몇 개 + 어제 것 조금)
 * - rank: 오늘 확인된 보도가 많은 나라 순위 (+ 7일 긴장도 흐름 선)
 * - fixes / 정정: 운영자가 고친 이슈. 누가 고쳤는지·이전 값은 절대 넣지 않는다.
 * - notices: 고정 공지
 *
 * 기사 본문은 쓰지 않는다 (뉴스 출처 이용 범위: 제목·링크·출처만).
 */
import { API_BASE } from "@/lib/api";
import { ALL_COUNTRIES, getCountryName } from "@/lib/countries";
import type { AppLang } from "@/lib/languages";
import { clusterTitles } from "./translations";

/** 화면 언어 10개 (lib/languages.ts). 이슈 제목은 한국어·영어는 서버 글, 그 밖의 언어는 서버의 기계 번역(lib/v2/translations.ts)이 있으면 그것, 없으면 영어. */
type Lang = AppLang;

/** 서버 데이터에 붙는 짧은 문구. 없는 언어는 영어. 화면의 나머지 글자는 /v2/i18n/<언어>.js 사전이 바꾼다. */
type L10n = Partial<Record<Lang, string>> & { en: string };
const pick = (m: L10n, lang: Lang) => m[lang] ?? m.en;
const fill = (t: string, v: Record<string, string | number>) => t.replace(/\{(\w+)\}/g, (_, k) => String(v[k] ?? ""));
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

const TXT = {
  reason: { en: "a change reported", ko: "변화 보도", zh: "有变化报道", ja: "変化の報道", es: "se informa un cambio", pt: "mudança relatada", fr: "changement signalé", ru: "сообщение об изменении", ar: "أنباء عن تغيير", id: "perubahan dilaporkan" },
  loc: { en: "Shown for the country.", ko: "나라 단위로 표시합니다.", zh: "按国家显示。", ja: "国単位で表示しています。", es: "Se muestra a nivel de país.", pt: "Exibido em nível de país.", fr: "Affiché à l’échelle du pays.", ru: "Показано на уровне страны.", ar: "معروض على مستوى الدولة.", id: "Ditampilkan di tingkat negara." },
  waiting: { en: "Waiting for a second outlet.", ko: "다른 매체의 보도를 기다리는 중입니다.", zh: "正在等待第二家媒体报道。", ja: "2社目の報道を待っています。", es: "Esperando a un segundo medio.", pt: "Aguardando um segundo veículo.", fr: "En attente d’un deuxième média.", ru: "Ждём второе СМИ.", ar: "في انتظار وسيلة إعلام ثانية.", id: "Menunggu media kedua." },
  others1: { en: "1 other outlet has reported it.", ko: "다른 매체 1곳이 보도했습니다.", zh: "另有 1 家媒体报道了此事。", ja: "ほかに1社が報じています。", es: "Otro medio lo ha informado.", pt: "Outro veículo relatou.", fr: "Un autre média l’a signalé.", ru: "Об этом сообщило ещё одно СМИ.", ar: "نقلته وسيلة إعلام أخرى.", id: "1 media lain telah melaporkannya." },
  othersN: { en: "{n} other outlets have reported it.", ko: "다른 매체 {n}곳이 보도했습니다.", zh: "另有 {n} 家媒体报道了此事。", ja: "ほかに{n}社が報じています。", es: "Otros {n} medios lo han informado.", pt: "Outros {n} veículos relataram.", fr: "{n} autres médias l’ont signalé.", ru: "Об этом сообщили ещё {n} СМИ.", ar: "نقلته {n} وسائل إعلام أخرى.", id: "{n} media lain telah melaporkannya." },
  fix: { en: "Corrected {hm} UTC: the {what} was fixed after review.", ko: "{hm} UTC 정정: 검토 후 {what}을(를) 고쳤습니다.", zh: "{hm} UTC 更正：经核查后修改了{what}。", ja: "{hm} UTC 訂正：確認のうえ{what}を修正しました。", es: "Corregido a las {hm} UTC tras revisión: {what}.", pt: "Corrigido às {hm} UTC após revisão: {what}.", fr: "Corrigé à {hm} UTC après vérification\u00a0: {what}.", ru: "Исправлено в {hm} UTC после проверки: {what}.", ar: "تصحيح {hm} UTC: صُحّح {what} بعد المراجعة.", id: "Dikoreksi {hm} UTC: {what} diperbaiki setelah ditinjau." },
  fixTk: { en: "{what} corrected", ko: "{what} 정정", zh: "{what}已更正", ja: "{what}を訂正", es: "{What}: corregido", pt: "{What}: corrigido", fr: "{What}\u00a0: corrigé", ru: "{What}: исправлено", ar: "تصحيح {what}", id: "{What} dikoreksi" },
  fixLine: { en: "{place}: {title}. The {what} was corrected after review.", ko: "{place}: {title}. {what} 정정.", zh: "{place}：{title}。经核查后更正了{what}。", ja: "{place}：{title}。確認のうえ{what}を訂正しました。", es: "{place}: {title}. Corregido tras revisión: {what}.", pt: "{place}: {title}. Corrigido após revisão: {what}.", fr: "{place}\u00a0: {title}. Corrigé après vérification\u00a0: {what}.", ru: "{place}: {title}. Исправлено после проверки: {what}.", ar: "{place}: {title}. صُحّح {what} بعد المراجعة.", id: "{place}: {title}. {What} dikoreksi setelah ditinjau." },
  excerpt: { en: "excerpt", ko: "발췌", zh: "摘录", ja: "抜粋", es: "extracto", pt: "excerto", fr: "extrait", ru: "отрывок", ar: "مقتطف", id: "kutipan" },
  translated: { en: "translated from {lang}", ko: "번역 · 원문 {lang}", zh: "译自{lang}", ja: "{lang}から翻訳", es: "traducido del {lang}", pt: "traduzido do {lang}", fr: "traduit du {lang}", ru: "перевод с языка: {lang}", ar: "مترجم من {lang}", id: "diterjemahkan dari bahasa {lang}" },
  pass: { en: "about {n} min", ko: "약 {n}분", zh: "约 {n} 分钟", ja: "約{n}分", es: "unos {n} min", pt: "cerca de {n} min", fr: "environ {n} min", ru: "около {n} мин", ar: "نحو {n} دقيقة", id: "sekitar {n} mnt" },
} satisfies Record<string, L10n>;

interface ClusterOut {
  id: string;
  topic: string;
  title: string;
  title_ko?: string | null;
  lat: number | null;
  lon: number | null;
  country_code: string | null;
  severity: number;
  /** 피해 단계 1~4 (서버 services/severity_level.py) */
  level?: number;
  is_verified: boolean;
  /** PR #20 판정. hide = 사건이 아닌 기사(개인 비극·정책 논평·오락), unverified = 근거가 약함. #20 배포 전엔 없음 */
  cause_status?: "show" | "unverified" | "hide" | null;
  kscore: number;
  independent_sources: number;
  event_count: number;
  first_event_at: string;
  last_event_at: string;
  /** 군사 위치를 흐렸으면 그 범위(km). PR #20 배포 전·흐리지 않았으면 없음 */
  location_precision_km?: number | null;
}

interface EventOut {
  title: string;
  title_ko?: string | null;
  source_tier: string | null;
  source_name: string | null;
  source_url: string | null;
  event_time: string;
  /** 출처 약관 표시 조건 (서버 services/source_terms.display_terms). 표에 없는 출처면 null */
  terms?: { id: string; excerpt: boolean; translated_from: string | null; link_required: boolean; paid_ok: boolean } | null;
}

interface ChangeLogOut {
  field: string;
  reason: string;
  created_at: string;
}

interface ClusterDetailOut extends ClusterOut {
  events: EventOut[];
  change_logs: ChangeLogOut[];
}

interface TensionAllItem {
  country_code: string;
  raw_score: number;
  anomaly_z?: number | null;
}

interface NoticeOut {
  id: string;
  title: string;
  title_en?: string | null;
  content?: string | null;
  content_en?: string | null;
  created_at: string;
}

/** x: 이 매체 제목을 보여 줄 때 "발췌" 표시가 필요(RFE/RL 등), tl: 기계 번역한 제목이면 원문 언어 코드 */
export interface V2Outlet { n: string; t: string; u: string; tier: string; h: string; x?: boolean; tl?: string }

export interface V2Story {
  id: string; cc: string; place: string; region: string; lb: string; loc: string;
  h: string; why: string; short: string; lat: number; lon: number; topic: string;
  n: number; ver: boolean; need: number; outlets: V2Outlet[]; more: number;
  t: string; first: string; dir: "worse" | "ease" | "flat"; k: number;
  sev: { l: number; r: string }; key?: boolean; alt?: boolean;
  fix?: string; fixTk?: string; fixT?: string;
  /** 위치 흐림 범위(km), lib/v2/team/enrich.ts 가 위치 설명(loc)을 바꿀 때 쓴다 */
  prec?: number | null;
  /** 제목(h)이 AI 기계 번역일 때만: 영어 원문. 시안 카드가 "AI 기계 번역" 표시와 원문을 보여 준다(EU AI법 50조) */
  h0?: string;
}

export interface V2Data {
  captured: string;
  checked: number;
  events24: number;
  stories: V2Story[];
  fixes: { t: string; what: string }[];
  held: { h: string; why: string }[];
  rank: { cc: string; place: string; n: number; spark: number[]; chg: number }[];
  /** 고정 공지. n = 글 번호: 누르면 캐빈 태블릿이 공지를 연다(loadNotice) */
  notices: { tx: string; n?: string; u?: string; h?: string }[];
  names: Record<string, string>;
  /** 보드의 "수집 상태" 칸: 공개 /health 응답. feeds·pass 는 워커가 지난 RSS 회차에 실제로 돈 값, last 는 가장 최근 이야기의 마지막 기사 시각(ISO) */
  health: { feeds: number | string; pass: string; api: boolean; beat: boolean; last: string | null };
  /**
   * 로그인한 사람의 매일판 상태(GET /me/daily-edition). 켜 둔 사람만 채우고, 그 밖에는 null.
   * timezone_known 이 false 면 시간대를 몰라 11:00 UTC 에 보낸다. 켜지 않은 사람은 켤 때 기기 시간대를 저장하므로
   * 화면 기본값(내 시간 07:00)이 맞다. V2App 이 loadBrief 뒤에 채운다.
   */
  daily?: { enabled: boolean; timezone?: string; local_hour?: number; timezone_known?: boolean } | null;
}

interface HealthOut {
  api?: string;
  db?: string;
  redis?: string;
  worker_heartbeat?: string;
  events_24h?: number;
  stories_24h?: number;
  last_story_at?: string | null;
  collection?: { feeds: number; feeds_ok?: number; last_pass_at?: string | null; last_pass_seconds?: number; interval_seconds?: number | null } | null;
}

const H24 = 24 * 3600e3;
const MAX_STORIES = 12;
const MAX_PER_COUNTRY = 2;
const MAX_OUTLETS = 12;

async function getJSON<T>(path: string, timeoutMs = 12000): Promise<T> {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_BASE}${path}`, { signal: ctl.signal });
    if (!res.ok) throw new Error(`${path} ${res.status}`);
    return (await res.json()) as T;
  } finally {
    clearTimeout(t);
  }
}

/** 실패해도 화면은 떠야 하는 보조 데이터용 */
async function tryJSON<T>(path: string, fallback: T): Promise<T> {
  try {
    return await getJSON<T>(path);
  } catch {
    return fallback;
  }
}

/** 심각도 4단계: 운영 심각도(0~100)를 시안의 Watch/Serious/Severe/Critical 로. 제재·외교는 사람이 다치지 않으니 1단계. */
const TOPIC_REASON: Record<string, L10n> = {
  conflict: { en: "armed clashes reported", ko: "무력 충돌 보도", zh: "有武装冲突报道", ja: "武力衝突の報道", es: "se informan enfrentamientos armados", pt: "confrontos armados relatados", fr: "affrontements armés signalés", ru: "сообщения о вооружённых столкновениях", ar: "أنباء عن اشتباكات مسلحة", id: "bentrokan bersenjata dilaporkan" },
  terror: { en: "an attack reported", ko: "공격 보도", zh: "有袭击报道", ja: "攻撃の報道", es: "se informa de un ataque", pt: "ataque relatado", fr: "attaque signalée", ru: "сообщение о нападении", ar: "أنباء عن هجوم", id: "serangan dilaporkan" },
  coup: { en: "a challenge to the government", ko: "정부를 겨냥한 움직임", zh: "针对政府的行动", ja: "政府に対する動き", es: "un desafío al gobierno", pt: "um desafio ao governo", fr: "une contestation du gouvernement", ru: "выступление против правительства", ar: "تحدٍّ للحكومة", id: "tantangan terhadap pemerintah" },
  protest: { en: "protests reported", ko: "시위 보도", zh: "有抗议报道", ja: "抗議の報道", es: "se informan protestas", pt: "protestos relatados", fr: "manifestations signalées", ru: "сообщения о протестах", ar: "أنباء عن احتجاجات", id: "protes dilaporkan" },
  disaster: { en: "a natural hazard", ko: "자연재해", zh: "自然灾害", ja: "自然災害", es: "un desastre natural", pt: "um desastre natural", fr: "un aléa naturel", ru: "стихийное бедствие", ar: "خطر طبيعي", id: "bencana alam" },
  maritime: { en: "an incident at sea", ko: "해상 사건", zh: "海上事件", ja: "海上での事案", es: "un incidente en el mar", pt: "um incidente no mar", fr: "un incident en mer", ru: "инцидент на море", ar: "حادث في البحر", id: "insiden di laut" },
  cyber: { en: "a cyber incident", ko: "사이버 사건", zh: "网络安全事件", ja: "サイバー事案", es: "un incidente cibernético", pt: "um incidente cibernético", fr: "un incident cyber", ru: "киберинцидент", ar: "حادث سيبراني", id: "insiden siber" },
  health: { en: "a health emergency", ko: "보건 위기", zh: "卫生紧急事件", ja: "保健上の緊急事態", es: "una emergencia sanitaria", pt: "uma emergência de saúde", fr: "une urgence sanitaire", ru: "чрезвычайная ситуация в здравоохранении", ar: "طارئ صحي", id: "darurat kesehatan" },
  sanctions: { en: "a sanctions step, no one hurt", ko: "제재 조치, 인명 피해 없음", zh: "制裁措施，无人员伤亡", ja: "制裁措置、人的被害なし", es: "una medida de sanciones, sin heridos", pt: "uma medida de sanções, ninguém ferido", fr: "une mesure de sanctions, aucun blessé", ru: "санкционная мера, без пострадавших", ar: "إجراء عقوبات، دون إصابات", id: "langkah sanksi, tidak ada korban" },
  diplomacy: { en: "a diplomatic step, no one hurt", ko: "외교 조치, 인명 피해 없음", zh: "外交举措，无人员伤亡", ja: "外交上の動き、人的被害なし", es: "un paso diplomático, sin heridos", pt: "um passo diplomático, ninguém ferido", fr: "une démarche diplomatique, aucun blessé", ru: "дипломатический шаг, без пострадавших", ar: "خطوة دبلوماسية، دون إصابات", id: "langkah diplomatik, tidak ada korban" },
};

function sevOf(c: ClusterOut, lang: Lang): { l: number; r: string } {
  // 서버가 준 피해 단계(AI 가 화면 정의대로 매김). 예전 서버면 점수로 어림.
  const calm = c.topic === "sanctions" || c.topic === "diplomacy";
  const guess = calm ? 1 : c.severity >= 85 ? 4 : c.severity >= 65 ? 3 : c.severity >= 35 ? 2 : 1;
  const l = c.level && c.level >= 1 && c.level <= 4 ? c.level : guess;
  const r = pick(TOPIC_REASON[c.topic] ?? TXT.reason, lang);
  return { l, r };
}

const titleOf = (x: { title: string; title_ko?: string | null }, lang: Lang) =>
  (lang === "ko" && x.title_ko ? x.title_ko : x.title).trim();

const shorten = (s: string, max = 52) => {
  if (s.length <= max) return s;
  const cut = s.slice(0, max);
  const sp = cut.lastIndexOf(" ");
  return (sp > max * 0.6 ? cut.slice(0, sp) : cut) + "…";
};

const hm = (iso: string) => new Date(iso).toISOString().slice(11, 16);

/** 출처별 첫 보도만 남긴다 (같은 매체의 후속 기사는 한 번으로) */
function outletsOf(events: EventOut[], lang: Lang): V2Outlet[] {
  const seen = new Map<string, V2Outlet>();
  const asc = [...events].sort((a, b) => +new Date(a.event_time) - +new Date(b.event_time));
  for (const e of asc) {
    const name = (e.source_name || "").trim();
    if (!name || !e.source_url || seen.has(name)) continue;
    const o: V2Outlet = { n: name, t: e.event_time, u: e.source_url, tier: e.source_tier || "C", h: titleOf(e, lang) };
    if (e.terms?.excerpt) o.x = true;
    if (e.terms?.translated_from) o.tl = e.terms.translated_from;
    seen.set(name, o);
  }
  return [...seen.values()];
}

const HANGUL = /[\uac00-\ud7a3]/;

/** 카드 둘째 줄: 다른 매체의 실제 제목 하나 (A급 우선). 본문은 쓰지 않는다. */
function whyOf(h: string, outlets: V2Outlet[], lang: Lang): string {
  const named = outlets.filter((o) => o.h && o.h !== h);
  // 영어 화면에는 한국어 매체의 한국어 제목을 쓰지 않는다
  const other = lang === "ko" ? named : named.filter((o) => !HANGUL.test(o.h));
  // 발췌 표시가 필요한 매체(RFE/RL 등, 약관)는 다른 매체가 없을 때만 고르고, 고르면 표시를 붙인다
  const free = other.filter((o) => !o.x);
  const pool = free.length ? free : other;
  const best = pool.find((o) => o.tier === "A") || pool[pool.length - 1];
  if (!best && named.length) return named.length === 1 ? pick(TXT.others1, lang) : fill(pick(TXT.othersN, lang), { n: named.length });
  if (!best) return pick(TXT.waiting, lang);
  return `${best.n}${termsNote(best, lang)}: “${shorten(best.h, 140)}”`;
}

/** 약관 표시: " (발췌, 번역 · 원문 페르시아어)" 처럼. 필요 없으면 빈 문자열 */
export function termsNote(o: V2Outlet, lang: Lang): string {
  const bits: string[] = [];
  if (o.x) bits.push(pick(TXT.excerpt, lang));
  if (o.tl) {
    let name = o.tl;
    try {
      name = new Intl.DisplayNames([lang], { type: "language" }).of(o.tl) || o.tl;
    } catch {
      /* 언어 이름을 못 구하면 코드 그대로 */
    }
    bits.push(fill(pick(TXT.translated, lang), { lang: name }));
  }
  return bits.length ? ` (${bits.join(", ")})` : "";
}

const HEADLINE: L10n = { en: "headline", ko: "제목", zh: "标题", ja: "見出し", es: "titular", pt: "manchete", fr: "titre", ru: "заголовок", ar: "العنوان", id: "judul" };
const FIELD_LABEL: Record<string, L10n> = {
  title: HEADLINE,
  title_ko: HEADLINE,
  topic: { en: "topic", ko: "주제", zh: "主题", ja: "トピック", es: "tema", pt: "tema", fr: "sujet", ru: "тема", ar: "الموضوع", id: "topik" },
  severity: { en: "severity", ko: "심각도", zh: "严重程度", ja: "深刻度", es: "gravedad", pt: "gravidade", fr: "gravité", ru: "серьёзность", ar: "درجة الخطورة", id: "tingkat keparahan" },
};

/** 확인됨으로 보여도 되는지: 서버가 확인했고, #20 판정이 "미확인"이 아님. 미확인이면 화면에는 "확인 중"으로 나간다 */
export const verifiedOf = (c: { is_verified: boolean; cause_status?: string | null }) => c.is_verified && c.cause_status !== "unverified";

function choose(clusters: ClusterOut[], now: number): ClusterOut[] {
  // #20 이 "hide"로 판정한 기사(사건이 아닌 것)는 브리프에 올리지 않는다
  const placed = clusters.filter((c) => c.lat != null && c.lon != null && c.country_code && c.severity > 0 && c.topic !== "unknown" && c.cause_status !== "hide");
  const recent = (c: ClusterOut) => now - +new Date(c.last_event_at) < H24;
  const byN = (a: ClusterOut, b: ClusterOut) => b.independent_sources - a.independent_sources || b.kscore - a.kscore;
  const picked: ClusterOut[] = [];
  const perCc = new Map<string, number>();
  const take = (list: ClusterOut[], max: number) => {
    let k = 0;
    for (const c of list) {
      if (k >= max || picked.length >= MAX_STORIES) break;
      const cc = c.country_code as string;
      if (picked.includes(c) || (perCc.get(cc) || 0) >= MAX_PER_COUNTRY) continue;
      picked.push(c);
      perCc.set(cc, (perCc.get(cc) || 0) + 1);
      k++;
    }
  };
  take(placed.filter((c) => verifiedOf(c) && recent(c)).sort(byN), 7); // 오늘의 브리프
  take(placed.filter((c) => !verifiedOf(c) && recent(c)).sort((a, b) => b.kscore - a.kscore), 3); // 확인 중
  take(placed.filter((c) => verifiedOf(c) && !recent(c)).sort(byN), 2); // 어제 (타임머신에서만)
  if (picked.length < 4) take(placed.filter(recent).sort(byN), MAX_STORIES); // 확인된 게 적은 날
  return picked;
}

/** 지난 RSS 회차가 걸린 시간 → "약 N분". 기록이 없으면 "--" */
function passText(seconds: number | undefined, lang: Lang): string {
  if (!seconds || seconds <= 0) return "--";
  const n = Math.max(1, Math.round(seconds / 60));
  return pick(TXT.pass, lang).replace("{n}", String(n));
}

/** 묶음 하나(+ 상세 d, 기계 번역 제목 mt)를 시안의 이야기 모양으로. z = 그 나라 긴장도 이상치(위·아래 화살표) */
function buildStory(c: ClusterOut, d: ClusterDetailOut | null, mt: string | undefined, lang: Lang, z: number, now: number): { s: V2Story; fix?: V2Data["fixes"][number] } {
  const cc = c.country_code || "";
  const name = cc ? getCountryName(cc, lang) || cc : "";
  const h0 = titleOf(c, lang);
  const h = mt || h0;
  const all = d ? outletsOf(d.events, lang) : [];
  const outlets = all.slice(0, MAX_OUTLETS);
  const n = Math.max(c.independent_sources || 0, outlets.length);
  const s: V2Story = {
    id: c.id, cc, place: name, region: name, lb: name,
    loc: pick(TXT.loc, lang),
    h, why: whyOf(h0, outlets, lang), short: shorten(h, 44),
    lat: c.lat as number, lon: c.lon as number, topic: c.topic,
    n, ver: verifiedOf(c), need: verifiedOf(c) ? 0 : Math.max(0, 3 - n),
    outlets, more: Math.max(0, n - outlets.length),
    t: c.last_event_at, first: c.first_event_at,
    dir: z >= 1.5 ? "worse" : z <= -1.5 ? "ease" : "flat",
    k: c.kscore, sev: sevOf(c, lang),
    prec: c.location_precision_km ?? null,
    ...(mt ? { h0 } : {}),
  };
  // 정정: 운영자가 48시간 안에 고친 것. 무엇을 고쳤는지만 넣고, 누가 고쳤는지·이전 값은 넣지 않는다.
  const log = d?.change_logs?.find((l) => now - +new Date(l.created_at) < 2 * H24 && FIELD_LABEL[l.field]);
  if (!log) return { s };
  const what = pick(FIELD_LABEL[log.field], lang);
  const v = { hm: hm(log.created_at), what, What: cap(what), place: s.place, title: shorten(h, 60) };
  s.fixT = log.created_at;
  s.fix = fill(pick(TXT.fix, lang), v);
  s.fixTk = fill(pick(TXT.fixTk, lang), v);
  return { s, fix: { t: log.created_at, what: fill(pick(TXT.fixLine, lang), v) } };
}

/**
 * 지구본에 없는 이야기 하나를 시안의 이야기 모양으로 (위 띠·알림·보드 새 줄을 누르면 캐빈 태블릿의 사건 파일로 연다).
 * 예전에는 /issues/{id} 따로 페이지로 넘어갔다(신혁님 12/17: 새 페이지로 넘어가지 말 것). 못 받으면 null.
 */
export async function loadStory(id: string, lang: Lang): Promise<V2Story | null> {
  const [d, machine] = await Promise.all([
    tryJSON<ClusterDetailOut | null>(`/issues/${encodeURIComponent(id)}`, null),
    clusterTitles([id], lang).catch(() => new Map<string, string>()),
  ]);
  if (!d || !d.id) return null;
  return buildStory(d, d, machine.get(d.id), lang, 0, Date.now()).s;
}

/** 위 띠의 고정 공지 하나: 제목·날짜·본문 (한국어 화면은 한국어 글, 그 밖은 영어 글이 있으면 그것). 못 받으면 null */
export async function loadNotice(id: string, lang: Lang): Promise<{ h: string; b: string; t: string } | null> {
  const p = await tryJSON<NoticeOut | null>(`/community/posts/${encodeURIComponent(id)}`, null);
  if (!p || !p.title) return null;
  const en = lang !== "ko" && p.title_en;
  return { h: (en ? p.title_en : p.title) as string, b: (en ? p.content_en || p.content : p.content) || "", t: p.created_at };
}

export async function loadBrief(lang: Lang): Promise<V2Data> {
  const now = Date.now();
  const nowIso = new Date(now).toISOString();
  const [clusters, health, tension, notices] = await Promise.all([
    getJSON<ClusterOut[]>("/issues?sort_by=kscore&limit=400"),
    tryJSON<HealthOut>("/health", {}),
    tryJSON<TensionAllItem[]>("/tension/all", []),
    tryJSON<NoticeOut[]>("/community/pinned-notices", []),
  ]);

  const picked = choose(clusters, now);
  if (!picked.length) throw new Error("no stories");
  const [details, machine] = await Promise.all([
    Promise.all(picked.map((c) => tryJSON<ClusterDetailOut | null>(`/issues/${c.id}`, null))),
    clusterTitles(picked.map((c) => c.id), lang), // 8개 언어: 서버 기계 번역 제목(없으면 빈 결과 → 영어)
  ]);
  const zOf = new Map(tension.map((t) => [t.country_code, t.anomaly_z ?? 0]));
  const name = (cc: string) => getCountryName(cc, lang) || cc;

  const fixOf = new Map<V2Story, V2Data["fixes"][number]>();
  const built: V2Story[] = picked.map((c, i) => {
    const { s, fix } = buildStory(c, details[i], machine.get(c.id), lang, zOf.get(c.country_code as string) ?? 0, now);
    if (fix) fixOf.set(s, fix);
    return s;
  });
  // 보도 매체를 하나도 못 받은 이야기(상세 조회 실패·출처 주소 없음)는 뺀다.
  // 화면이 "모든 이야기에 보도한 매체 이름을 단다"고 약속하고, 시안의 신문·알림 미리보기는 첫 매체가 있다고 보고 그린다.
  const stories = built.filter((s) => s.outlets.length > 0);
  if (!stories.length) throw new Error("no stories with outlets");
  const fixes: V2Data["fixes"] = stories.flatMap((s) => (fixOf.has(s) ? [fixOf.get(s)!] : []));

  // 홈 화면·기기 목업에 크게 쓰는 대표 이슈 둘: 오늘 확인된 것 중 보도가 가장 많은 것
  const lead = [...stories].filter((s) => s.ver && now - +new Date(s.t) < H24).sort((a, b) => b.n - a.n);
  const keyS = lead[0] || stories[0];
  keyS.key = true;
  const altS = lead.find((s) => s !== keyS) || stories.find((s) => s !== keyS);
  if (altS) altS.alt = true;

  // 순위 칸의 임시 값: 받아 온 묶음 중 지난 7일 확인된 이야기의 독립 매체 수를 나라별로 더한 값.
  // 서버 순위(/tension/rank, 같은 기준으로 7일 하루 값·30일 범위까지 줌)가 오면 team/enrich.ts 가 덮어쓴다.
  // 점수(0~100) 선은 그리지 않는다: 화면이 "나라에 점수를 매기지 않는다"고 약속한다.
  const recent = clusters.filter((c) => c.country_code && now - +new Date(c.last_event_at) < H24);
  const tally = new Map<string, number>();
  for (const c of clusters)
    if (c.country_code && now - +new Date(c.last_event_at) < 7 * H24 && verifiedOf(c) && c.cause_status !== "hide")
      tally.set(c.country_code, (tally.get(c.country_code) || 0) + (c.independent_sources || 0));
  const rank = [...tally.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 6)
    .map(([cc, n]) => ({ cc, place: name(cc), n, spark: [] as number[], chg: 0 }));

  const names: Record<string, string> = {};
  for (const c of ALL_COUNTRIES) names[c.code] = getCountryName(c.code, lang);

  return {
    captured: nowIso,
    // 서버가 센 지난 24시간 묶음 수(목록 API 는 400개까지만 주므로 그 수로 세면 모자랄 수 있다)
    checked: health.stories_24h != null && health.stories_24h >= 0 ? health.stories_24h : recent.length,
    events24: health.events_24h ?? recent.reduce((a, c) => a + (c.event_count || 0), 0),
    stories,
    fixes,
    held: [],
    rank,
    notices: notices
      .filter((x) => lang === "ko" || x.title_en)
      .slice(0, 2)
      .map((x) => ({ tx: lang === "ko" ? x.title : (x.title_en as string), n: x.id })),
    names,
    health: {
      // 워커가 지난 RSS 회차에 실제로 읽은 피드 수. 기록이 아직 없으면(배포 직후 첫 회차 전) 지어낸 숫자 대신 "--"
      feeds: health.collection?.feeds || "--",
      pass: passText(health.collection?.last_pass_seconds, lang),
      last: health.last_story_at || null,
      api: health.api === "ok" && health.db === "ok",
      beat: health.worker_heartbeat === "alive" || health.worker_heartbeat === "ok",
    },
  };
}

/* 남는 페이지(이슈 상세·나라, lib/v2/pages-feed.ts)도 브리프와 같은 규칙으로 이슈를 만든다 */
export { titleOf, outletsOf, sevOf, shorten };
