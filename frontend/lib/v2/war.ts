/**
 * /v2 지구본의 교전 레이어(Conflict)에 실제 교전 이벤트를 넣는다.
 *
 * - 서버 GET /conflict/events (PR #17). 좌표는 서버가 이미 흐려서 준다(약 55km, 6시간 안은 약 110km).
 *   화면은 받은 좌표를 그대로 쓰고, 정밀 위치처럼 보이지 않게 "약 N km 범위"라고 적는다.
 * - UCDP(사람이 검토한 기록)만 "확인됨". GDELT(기사 자동 분류)는 매체 수와 상관없이 "추정".
 * - 사망자 수는 UCDP 기록에서만 보여 준다.
 * - 발사 지역(origin_*)은 우크라이나 공군·이스라엘군 발표를 옮긴 기사에서 서버가 뽑은 추정값이다
 *   (worker/collector/launch_origin_collector.py). 카드에 "어느 발표로 추정했는지"와 그 기사 링크를 같이 보인다.
 * - 서버에 API 가 없거나 실패하면 빈 목록을 준다. 그러면 시안의 예시 사건 대신 "보여 줄 교전 기록이 없다"가 뜬다.
 *   (window.WWP.war 가 아예 없을 때만 시안이 예시 사건을 그린다: 디자인 검토용)
 */
import { API_BASE } from "@/lib/api";
import { getCountryName } from "@/lib/countries";
import type { AppLang } from "@/lib/languages";
import { fill, pick, type L10n } from "./translations";

/** 화면 언어 10개. 아래 문구는 10개 언어로 들고 있고, 나라 이름은 그 언어로(Intl) 쓴다 */
type Lang = AppLang;

const NB = "\u00a0"; // 숫자와 km 사이: 줄이 바뀌지 않게
const TX = {
  deathsN: {
    en: "UCDP confirmed this event weeks later, with a best estimate of {n} deaths.",
    ko: "UCDP 가 몇 주 뒤 검토해 확인한 사건입니다. 사망자 추정치(최선값)는 {n}명입니다.",
    zh: "UCDP 在数周后确认了这一事件，最佳估计死亡人数为 {n} 人。",
    ja: "UCDPが数週間後にこの出来事を確認しました。死者数の最良推定は{n}人です。",
    es: "UCDP confirmó este evento semanas después, con una estimación central de {n} muertes.",
    pt: "O UCDP confirmou este evento semanas depois, com estimativa central de {n} mortes.",
    fr: "L’UCDP a confirmé cet événement des semaines plus tard, avec une estimation centrale de {n} morts.",
    ru: "UCDP подтвердила это событие через несколько недель. Лучшая оценка числа погибших: {n}.",
    ar: "أكد UCDP هذا الحدث بعد أسابيع، وأفضل تقدير لعدد القتلى: {n}.",
    id: "UCDP mengonfirmasi peristiwa ini beberapa minggu kemudian, dengan perkiraan terbaik {n} kematian.",
  },
  deaths1: {
    en: "UCDP confirmed this event weeks later, with a best estimate of 1 death.",
    es: "UCDP confirmó este evento semanas después, con una estimación central de 1 muerte.",
    pt: "O UCDP confirmou este evento semanas depois, com estimativa central de 1 morte.",
    fr: "L’UCDP a confirmé cet événement des semaines plus tard, avec une estimation centrale de 1 mort.",
  },
  reviewed: {
    en: "UCDP confirmed this event weeks later.",
    ko: "UCDP 가 몇 주 뒤 검토해 확인한 사건입니다.",
    zh: "UCDP 在数周后确认了这一事件。",
    ja: "UCDPが数週間後にこの出来事を確認しました。",
    es: "UCDP confirmó este evento semanas después.",
    pt: "O UCDP confirmou este evento semanas depois.",
    fr: "L’UCDP a confirmé cet événement des semaines plus tard.",
    ru: "UCDP подтвердила это событие через несколько недель.",
    ar: "أكد UCDP هذا الحدث بعد أسابيع.",
    id: "UCDP mengonfirmasi peristiwa ini beberapa minggu kemudian.",
  },
  estN: {
    en: "Sorted automatically from {n} outlets' reports. It stays estimated until a reviewed record (UCDP) confirms it.",
    ko: "{n}곳의 매체 보도를 기계가 자동으로 분류했습니다. 사람이 검토한 기록(UCDP)이 나오기 전까지는 추정으로 둡니다.",
    zh: "根据 {n} 家媒体的报道自动归类。在经人工审核的记录（UCDP）确认之前，仍为估计。",
    ja: "{n}社の報道から自動で分類しました。研究者が確認した記録（UCDP）が出るまでは推定のままです。",
    es: "Clasificado automáticamente a partir de informes de {n} medios. Sigue siendo una estimación hasta que un registro revisado (UCDP) lo confirme.",
    pt: "Classificado automaticamente a partir de reportagens de {n} veículos. Continua como estimativa até que um registro revisado (UCDP) o confirme.",
    fr: "Classé automatiquement à partir des articles de {n} médias. Reste une estimation jusqu’à ce qu’un relevé vérifié (UCDP) le confirme.",
    ru: "Распознано автоматически по сообщениям СМИ, источников: {n}. Остаётся оценкой, пока его не подтвердит проверенная запись UCDP.",
    ar: "صُنّف تلقائيًا من تقارير {n} وسائل إعلام. يبقى تقديرًا حتى يؤكده سجل خضع للمراجعة (UCDP).",
    id: "Dipilah otomatis dari laporan {n} media. Tetap berupa perkiraan sampai catatan yang ditinjau (UCDP) mengonfirmasinya.",
  },
  est1: {
    en: "Sorted automatically from one outlet's report. It stays estimated until a reviewed record (UCDP) confirms it.",
    ko: "1곳의 매체 보도를 기계가 자동으로 분류했습니다. 사람이 검토한 기록(UCDP)이 나오기 전까지는 추정으로 둡니다.",
    zh: "根据 1 家媒体的报道自动归类。在经人工审核的记录（UCDP）确认之前，仍为估计。",
    ja: "1社の報道から自動で分類しました。研究者が確認した記録（UCDP）が出るまでは推定のままです。",
    es: "Clasificado automáticamente a partir del informe de un medio. Sigue siendo una estimación hasta que un registro revisado (UCDP) lo confirme.",
    pt: "Classificado automaticamente a partir da reportagem de um veículo. Continua como estimativa até que um registro revisado (UCDP) o confirme.",
    fr: "Classé automatiquement à partir de l’article d’un média. Reste une estimation jusqu’à ce qu’un relevé vérifié (UCDP) le confirme.",
    ru: "Распознано автоматически по сообщению одного СМИ. Остаётся оценкой, пока его не подтвердит проверенная запись UCDP.",
    ar: "صُنّف تلقائيًا من تقرير وسيلة إعلام واحدة. يبقى تقديرًا حتى يؤكده سجل خضع للمراجعة (UCDP).",
    id: "Dipilah otomatis dari laporan satu media. Tetap berupa perkiraan sampai catatan yang ditinjau (UCDP) mengonfirmasinya.",
  },
  km: {
    en: `Within about {km}${NB}km, blurred for safety`,
    ko: "약 {km}km 범위 (안전을 위해 흐림)",
    zh: "约 {km} 公里范围内，为安全起见已模糊处理",
    ja: "約{km}kmの範囲（安全のためぼかしています）",
    es: `En un radio de unos {km}${NB}km, difuminado por seguridad`,
    pt: `Num raio de cerca de {km}${NB}km, desfocado por segurança`,
    fr: `Dans un rayon d’environ {km}${NB}km, flouté par sécurité`,
    ru: `В пределах примерно {km}${NB}км, размыто ради безопасности`,
    ar: `في نطاق نحو {km}${NB}كم، مموّه حفاظًا على السلامة`,
    id: `Dalam radius sekitar {km}${NB}km, dikaburkan demi keamanan`,
  },
  city: {
    en: "City-level location", ko: "도시 단위 위치", zh: "城市级位置", ja: "都市レベルの位置", es: "Ubicación a nivel de ciudad",
    pt: "Localização no nível da cidade", fr: "Localisation à l’échelle de la ville", ru: "Местоположение с точностью до города",
    ar: "موقع على مستوى المدينة", id: "Lokasi tingkat kota",
  },
  region: {
    en: "Region only", ko: "지역 단위 위치", zh: "仅地区级", ja: "地域単位のみ", es: "Solo región", pt: "Só região",
    fr: "Région seulement", ru: "Только регион", ar: "المنطقة فقط", id: "Hanya wilayah",
  },
  footR: {
    en: "From a UCDP event record, reviewed by researchers.",
    ko: "UCDP 사건 기록(연구자 검토).",
    zh: "来自 UCDP 事件记录，经研究人员审核。",
    ja: "UCDPの事件記録（研究者が確認）より。",
    es: "De un registro de eventos de UCDP, revisado por investigadores.",
    pt: "De um registro de eventos do UCDP, revisado por pesquisadores.",
    fr: "D’après un relevé d’événements de l’UCDP, vérifié par des chercheurs.",
    ru: "По записи о событии UCDP, проверенной исследователями.",
    ar: "من سجل أحداث UCDP، راجعه باحثون.",
    id: "Dari catatan peristiwa UCDP, ditinjau oleh peneliti.",
  },
  footE: {
    en: "An estimated event, sorted automatically from GDELT news signals.",
    ko: "GDELT 기사 신호를 자동 분류한 추정 사건.",
    zh: "估计事件，由 GDELT 新闻信号自动归类。",
    ja: "GDELTのニュース信号から自動で分類した推定の出来事。",
    es: "Evento estimado, clasificado automáticamente a partir de señales de noticias de GDELT.",
    pt: "Evento estimado, classificado automaticamente a partir de sinais de notícias do GDELT.",
    fr: "Événement estimé, classé automatiquement à partir de signaux d’actualité GDELT.",
    ru: "Предполагаемое событие, автоматически выделенное из новостных сигналов GDELT.",
    ar: "حدث تقديري صُنّف تلقائيًا من إشارات أخبار GDELT.",
    id: "Peristiwa perkiraan, dipilah otomatis dari sinyal berita GDELT.",
  },
  // 발사 지역 밑에 붙는 출처 한 줄 (서버 origin_basis)
  estUaAf: {
    en: "Estimated from a Ukrainian Air Force statement",
    ko: "우크라이나 공군 발표로 추정",
    zh: "据乌克兰空军通报推测",
    ja: "ウクライナ空軍の発表に基づく推定",
    es: "Estimado a partir de un comunicado de la Fuerza Aérea de Ucrania",
    pt: "Estimado com base em comunicado da Força Aérea da Ucrânia",
    fr: "Estimé d’après un communiqué de l’armée de l’air ukrainienne",
    ru: "Оценка по сообщению Воздушных сил Украины",
    ar: "تقدير بناءً على بيان سلاح الجو الأوكراني",
    id: "Perkiraan dari pernyataan Angkatan Udara Ukraina",
  },
  estIdf: {
    en: "Estimated from an Israeli military statement",
    ko: "이스라엘군 발표로 추정",
    zh: "据以色列军方通报推测",
    ja: "イスラエル軍の発表に基づく推定",
    es: "Estimado a partir de un comunicado del ejército israelí",
    pt: "Estimado com base em comunicado do exército israelense",
    fr: "Estimé d’après un communiqué de l’armée israélienne",
    ru: "Оценка по сообщению армии Израиля",
    ar: "تقدير بناءً على بيان الجيش الإسرائيلي",
    id: "Perkiraan dari pernyataan militer Israel",
  },
  estNews: {
    en: "Estimated from news reports",
    ko: "보도 내용으로 추정",
    zh: "据媒体报道推测",
    ja: "報道に基づく推定",
    es: "Estimado a partir de informaciones de prensa",
    pt: "Estimado com base em reportagens",
    fr: "Estimé d’après des articles de presse",
    ru: "Оценка по сообщениям СМИ",
    ar: "تقدير بناءً على تقارير إعلامية",
    id: "Perkiraan dari laporan media",
  },
  unknown: {
    en: "Unknown place", ko: "알 수 없는 곳", zh: "未知地点", ja: "不明な場所", es: "Lugar desconocido", pt: "Local desconhecido",
    fr: "Lieu inconnu", ru: "Неизвестное место", ar: "مكان غير معروف", id: "Lokasi tidak diketahui",
  },
} satisfies Record<string, L10n>;

interface ConflictEventOut {
  id: string;
  source: string; // ucdp | gdelt
  event_type: string; // battle | air_strike | shelling | bombing | unconventional | violence_civilians
  occurred_at: string;
  country_code: string | null;
  place_name: string | null;
  lat: number;
  lon: number;
  geo_precision: number; // 1 도시, 2 주·도, 3 나라
  precision_km: number | null;
  origin_lat: number | null;
  origin_lon: number | null;
  origin_estimated: boolean;
  origin_name?: string | null;
  origin_cc?: string | null;
  origin_km?: number | null;
  origin_basis?: string | null; // ua_af | idf | news
  origin_url?: string | null;
  fatalities: number | null;
  source_count: number;
  confidence: number;
  is_estimated: boolean;
  url: string | null;
}

/** 시안 교전 레이어(WE)가 읽는 모양 */
export interface V2WarEvent {
  id: string;
  place: string;
  cc: string;
  area: string;
  prec: "city" | "town" | "region";
  lat: number;
  lon: number;
  t: number;
  ty: string;
  c: boolean;
  basis: "ucdp" | "outlets";
  n: number;
  deaths: number | null;
  src: string;
  why: string;
  tk?: string;
  loc: string;
  foot: string;
  url?: string;
  /** 발사 지역(추정). 있으면 시안이 공격 경로와 발사 지역 원을 그린다. est 는 출처 한 줄(그 언어), url 은 발표를 옮긴 기사 */
  from?: { lat: number; lon: number; r: number; name: string; est?: string; url?: string };
}

// 시안 WTY 의 열쇠로 (없는 유형은 시안에 같이 넣은 bomb·civ·other)
const TYPE: Record<string, string> = {
  battle: "clash",
  air_strike: "air",
  shelling: "shell",
  bombing: "bomb",
  violence_civilians: "civ",
  unconventional: "other",
};

const DAYS = 90;
// 사건 하나마다 지구본 물체를 4개씩 만든다. 휴대폰에서도 버티는 개수로 자른다(가장 최근 것부터).
const LIMIT = 600;

function mapEvent(e: ConflictEventOut, lang: Lang): V2WarEvent | null {
  const t = Date.parse(e.occurred_at);
  if (!Number.isFinite(t) || !Number.isFinite(e.lat) || !Number.isFinite(e.lon)) return null;
  const cc = (e.country_code || "").toUpperCase();
  const country = (cc && getCountryName(cc, lang)) || cc || pick(TX.unknown, lang);
  const reviewed = e.source === "ucdp" && !e.is_estimated;
  const n = Math.max(1, e.source_count || 1);
  const km = e.precision_km ? Math.round(e.precision_km) : 0;
  const deaths = reviewed && e.fatalities != null ? e.fatalities : null;

  const why = reviewed
    ? deaths != null
      ? fill(pick(deaths === 1 ? { ...TX.deathsN, ...TX.deaths1 } : TX.deathsN, lang), { n: deaths })
      : pick(TX.reviewed, lang)
    : n === 1
      ? pick(TX.est1, lang)
      : fill(pick(TX.estN, lang), { n });

  const loc = km ? fill(pick(TX.km, lang), { km }) : pick(e.geo_precision <= 1 ? TX.city : TX.region, lang);
  const foot = pick(reviewed ? TX.footR : TX.footE, lang);

  return {
    id: e.id,
    place: (e.place_name || "").trim() || country,
    cc,
    area: country,
    prec: e.geo_precision <= 1 ? "city" : "region",
    lat: e.lat,
    lon: e.lon,
    t,
    ty: TYPE[e.event_type] || "clash",
    c: reviewed,
    basis: reviewed ? "ucdp" : "outlets",
    n,
    deaths,
    src: "",
    why,
    loc,
    foot,
    url: e.url && /^https?:\/\//i.test(e.url) ? e.url : undefined,
    from:
      e.origin_lat != null && e.origin_lon != null && Number.isFinite(e.origin_lat) && Number.isFinite(e.origin_lon)
        ? originOf(e, lang, km)
        : undefined,
  };
}

const EST: Record<string, L10n> = { ua_af: TX.estUaAf, idf: TX.estIdf, news: TX.estNews };

/** 발사 지역: "Bryansk, 러시아" 처럼 지명(영어) + 그 언어의 나라 이름. 나라 단위(예멘)면 나라 이름만, 바다는 지명만 */
function originOf(e: ConflictEventOut, lang: Lang, km: number): NonNullable<V2WarEvent["from"]> {
  const occ = (e.origin_cc || "").toUpperCase();
  const country = occ ? getCountryName(occ, lang) || occ : "";
  const label = (e.origin_name || "").trim();
  const name = label && country ? `${label}, ${country}` : label || country;
  const url = e.origin_url && /^https?:\/\//i.test(e.origin_url) ? e.origin_url : undefined;
  return {
    lat: e.origin_lat as number,
    lon: e.origin_lon as number,
    r: Math.max(55, e.origin_km || 0, km || 0),
    name,
    est: pick(EST[e.origin_basis || ""] || TX.estNews, lang),
    url,
  };
}

/** 실패해도 화면은 떠야 하므로 예외를 밖으로 내지 않는다 */
export async function loadWar(lang: Lang, timeoutMs = 12000): Promise<V2WarEvent[]> {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_BASE}/conflict/events?days=${DAYS}&limit=${LIMIT}`, { signal: ctl.signal });
    if (!res.ok) return [];
    const rows = (await res.json()) as ConflictEventOut[];
    if (!Array.isArray(rows)) return [];
    return rows.map((e) => mapEvent(e, lang)).filter((e): e is V2WarEvent => !!e);
  } catch {
    return [];
  } finally {
    clearTimeout(timer);
  }
}
