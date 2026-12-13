/**
 * 첫 화면(/) 검색 봇용 HTML 문구 : 한국어·영어 밖의 8개 언어.
 *
 * 한국어·영어 원문은 middleware.ts 의 META_KO / META_EN 에 있다. 그 문구를 바꾸면 여기 8개도 같이 바꾼다
 * (Claude 번역, 2026-12-13. 원어민 검수 전).
 * 언어별 주소는 영어 /, 나머지 /?lang=xx (lib/languages.ts, 이슈 페이지의 ?lang=ko 와 같은 방식).
 * 문자열은 HTML 에 그대로 들어가므로 & < > 는 &amp; 처럼 써야 한다.
 */
import type { AppLang } from "@/lib/languages";

export const SITE = "https://www.wewantpeace.live";

export interface HomeMeta {
  lang: AppLang;
  title: string;
  desc: string;
  ogTitle: string;
  ogDesc: string;
  h1: string;
  body: string;
  nav: string;
}

interface HomeCopy {
  title: string;
  desc: string;
  h1: string;
  intro: string;
  items: [string, string, string, string, string];
  /** 대시보드, 긴장도 순위, 분쟁 피드, 글로벌 지도 */
  nav: [string, string, string, string];
}

const NAV_PATHS = ["/home", "/tension", "/feed", "/map"] as const;

function build(lang: AppLang, c: HomeCopy): HomeMeta {
  return {
    lang,
    title: c.title,
    desc: c.desc,
    ogTitle: c.title,
    ogDesc: c.desc,
    h1: c.h1,
    body: `<p>${c.intro}</p>\n<ul>\n${c.items.map((i) => `<li>${i}</li>`).join("\n")}\n</ul>`,
    nav: NAV_PATHS.map((p, i) => `<a href="${SITE}${p}">${c.nav[i]}</a>`).join(" "),
  };
}

export const HOME_META_EXTRA: Record<Exclude<AppLang, "en" | "ko">, HomeMeta> = {
  zh: build("zh", {
    title: "实时战争地图与冲突追踪 | WeWantPeace",
    desc: "实时追踪全球战争与冲突。实时地图、各国紧张局势排名、AI 分析与提醒",
    h1: "实时战争地图与冲突追踪",
    intro: "实时追踪战争与冲突对你日常生活的影响。",
    items: [
      "紧张局势排名：按紧张程度为各国排名，每 15 分钟更新",
      "风险雷达：从军事、能源、贸易、粮食、金融五个维度评估风险",
      "市场快照：与冲突相关的石油、黄金、天然气价格和汇率",
      "全球冲突地图：热力图与实时标记",
      "提醒：你关注的国家有新动态时推送通知",
    ],
    nav: ["仪表板", "紧张局势排名", "冲突动态", "全球地图"],
  }),
  es: build("es", {
    title: "Mapa de guerra en vivo y seguimiento de conflictos | WeWantPeace",
    desc: "Sigue guerras y conflictos de todo el mundo en tiempo real. Mapa en vivo, ranking de tensión por país, análisis con IA y alertas",
    h1: "Mapa de guerra en vivo y seguimiento de conflictos",
    intro: "Sigue en tiempo real cómo la guerra y los conflictos afectan tu vida diaria.",
    items: [
      "Ranking de tensión: países ordenados por nivel de tensión, actualizado cada 15 minutos",
      "Radar de riesgo: evaluación en 5 ejes (militar, energía, comercio, alimentos y finanzas)",
      "Resumen de mercados: precios del petróleo, el oro y el gas, y tipos de cambio vinculados a los conflictos",
      "Mapa global de conflictos: mapa de calor y marcadores en tiempo real",
      "Alertas: notificaciones push de los países que sigues",
    ],
    nav: ["Panel", "Ranking de tensión", "Noticias de conflictos", "Mapa global"],
  }),
  ar: build("ar", {
    title: "خريطة الحروب المباشرة ومتابعة النزاعات | WeWantPeace",
    desc: "تابع الحروب والنزاعات حول العالم لحظة بلحظة. خريطة مباشرة، وترتيب الدول حسب التوتر، وتحليل بالذكاء الاصطناعي، وتنبيهات",
    h1: "خريطة الحروب المباشرة ومتابعة النزاعات",
    intro: "تابع لحظة بلحظة كيف تؤثر الحروب والنزاعات في حياتك اليومية.",
    items: [
      "ترتيب التوتر: الدول مرتبة حسب مستوى التوتر، ويُحدَّث كل 15 دقيقة",
      "رادار المخاطر: تقييم المخاطر على 5 محاور هي العسكري والطاقة والتجارة والغذاء والمال",
      "لمحة عن الأسواق: أسعار النفط والذهب والغاز وأسعار الصرف المرتبطة بالنزاعات",
      "خريطة النزاعات العالمية: خريطة حرارية وعلامات مباشرة",
      "التنبيهات: إشعارات فورية عن الدول التي تتابعها",
    ],
    nav: ["لوحة المعلومات", "ترتيب التوتر", "أخبار النزاعات", "الخريطة العالمية"],
  }),
  pt: build("pt", {
    title: "Mapa de guerra ao vivo e monitor de conflitos | WeWantPeace",
    desc: "Acompanhe guerras e conflitos no mundo todo em tempo real. Mapa ao vivo, ranking de tensão por país, análise com IA e alertas",
    h1: "Mapa de guerra ao vivo e monitor de conflitos",
    intro: "Acompanhe em tempo real como guerras e conflitos afetam o seu dia a dia.",
    items: [
      "Ranking de tensão: países classificados pelo nível de tensão, atualizado a cada 15 minutos",
      "Radar de risco: avaliação em 5 eixos (militar, energia, comércio, alimentos e finanças)",
      "Panorama do mercado: preços de petróleo, ouro e gás e câmbio ligados aos conflitos",
      "Mapa global de conflitos: mapa de calor e marcadores em tempo real",
      "Alertas: notificações push dos países que você segue",
    ],
    nav: ["Painel", "Ranking de tensão", "Feed de conflitos", "Mapa global"],
  }),
  fr: build("fr", {
    title: "Carte des guerres en direct et suivi des conflits | WeWantPeace",
    desc: "Suivez les guerres et les conflits du monde entier en temps réel. Carte en direct, classement des pays par tension, analyse par IA et alertes",
    h1: "Carte des guerres en direct et suivi des conflits",
    intro: "Suivez en temps réel l’impact des guerres et des conflits sur votre quotidien.",
    items: [
      "Classement des tensions : pays classés selon leur niveau de tension, mis à jour toutes les 15 minutes",
      "Radar des risques : évaluation sur 5 axes (militaire, énergie, commerce, alimentation, finance)",
      "Aperçu des marchés : prix du pétrole, de l’or et du gaz, et taux de change liés aux conflits",
      "Carte mondiale des conflits : carte de chaleur et marqueurs en temps réel",
      "Alertes : notifications push pour les pays que vous suivez",
    ],
    nav: ["Tableau de bord", "Classement des tensions", "Fil des conflits", "Carte mondiale"],
  }),
  ja: build("ja", {
    title: "リアルタイム戦争マップ・紛争トラッカー | WeWantPeace",
    desc: "世界の戦争と紛争をリアルタイムで追跡。ライブマップ、国別の緊張度ランキング、AI 分析、通知",
    h1: "リアルタイム戦争マップ・紛争トラッカー",
    intro: "戦争や紛争が日々の暮らしにどう影響するかをリアルタイムで追跡します。",
    items: [
      "緊張度ランキング：緊張度の高い順に国を並べ、15 分ごとに更新",
      "リスクレーダー：軍事・エネルギー・貿易・食料・金融の 5 軸でリスクを評価",
      "マーケット概況：紛争に関連する原油・金・ガス価格と為替レート",
      "世界の紛争マップ：ヒートマップとリアルタイムのマーカー",
      "通知：フォローしている国の新しい動きをプッシュ通知でお知らせ",
    ],
    nav: ["ダッシュボード", "緊張度ランキング", "紛争フィード", "世界地図"],
  }),
  ru: build("ru", {
    title: "Карта войн в реальном времени и мониторинг конфликтов | WeWantPeace",
    desc: "Следите за войнами и конфликтами по всему миру в реальном времени. Живая карта, рейтинг стран по напряжённости, ИИ-анализ и оповещения",
    h1: "Карта войн в реальном времени и мониторинг конфликтов",
    intro: "Следите в реальном времени за тем, как войны и конфликты влияют на вашу повседневную жизнь.",
    items: [
      "Рейтинг напряжённости: страны по уровню напряжённости, обновление каждые 15 минут",
      "Радар рисков: оценка по 5 направлениям (военное, энергетика, торговля, продовольствие, финансы)",
      "Обзор рынков: цены на нефть, золото и газ и валютные курсы в связи с конфликтами",
      "Глобальная карта конфликтов: тепловая карта и метки в реальном времени",
      "Оповещения: push-уведомления по странам, за которыми вы следите",
    ],
    nav: ["Панель", "Рейтинг напряжённости", "Лента конфликтов", "Карта мира"],
  }),
  id: build("id", {
    title: "Peta Perang Langsung &amp; Pemantau Konflik | WeWantPeace",
    desc: "Pantau perang dan konflik di seluruh dunia secara real time. Peta langsung, peringkat ketegangan negara, analisis AI, dan peringatan",
    h1: "Peta Perang Langsung &amp; Pemantau Konflik",
    intro: "Pantau secara real time bagaimana perang dan konflik memengaruhi kehidupan sehari-hari Anda.",
    items: [
      "Peringkat ketegangan: negara diurutkan berdasarkan tingkat ketegangan, diperbarui setiap 15 menit",
      "Radar risiko: penilaian risiko pada 5 sumbu (militer, energi, perdagangan, pangan, keuangan)",
      "Ringkasan pasar: harga minyak, emas, gas, dan nilai tukar yang terkait dengan konflik",
      "Peta konflik global: peta panas dan penanda real time",
      "Peringatan: notifikasi push untuk negara yang Anda ikuti",
    ],
    nav: ["Dasbor", "Peringkat Ketegangan", "Berita Konflik", "Peta Global"],
  }),
};

/** og:locale 값 */
export const OG_LOCALE: Record<AppLang, string> = {
  en: "en_US", ko: "ko_KR", zh: "zh_CN", es: "es_ES", ar: "ar_AR",
  pt: "pt_BR", fr: "fr_FR", ja: "ja_JP", ru: "ru_RU", id: "id_ID",
};

/** 언어별 첫 화면 주소. 영어는 / (대표 주소), 나머지는 /?lang=xx */
export function homeUrl(lang: AppLang): string {
  return lang === "en" ? SITE : `${SITE}/?lang=${lang}`;
}
