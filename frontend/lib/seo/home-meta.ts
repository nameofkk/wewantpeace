/**
 * 첫 화면(/) 검색 봇용 HTML 문구 : 한국어·영어 밖의 8개 언어.
 *
 * 한국어·영어 원문은 middleware.ts 의 META_KO / META_EN 에 있다. 그 문구를 바꾸면 여기 8개도 같이 바꾼다
 * (Claude 번역, 2026-12-13. 2026-12-18 대표 문구(평화를 바라는 사람을 위한 세계 분쟁 브리핑)로 desc·intro 교체. 2026-12-15 캐빈 첫 화면 기준으로 nav 교체, 2026-12-17 최종 통합의 새 META_EN 에 맞춰 desc·본문(6줄) 교체.
 *  title·h1 은 그대로(영어 검색어 기준). 한국어만 12/18 제목·h1 을 대표 문구로 바꿈, 이유는 middleware.ts META_KO 주석. 원어민 검수 전).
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
  /** 확인 기준, 출처, 보는 방법, 나라별 순위, 알림, 수집 (middleware.ts META_EN 의 <li> 6개와 같은 순서) */
  items: [string, string, string, string, string, string];
  /** 주간 브리프, 요금제, API, 이용약관, 개인정보처리방침 */
  nav: [string, string, string, string, string];
}

/** 옛 /home /tension /feed /map 은 캐빈 창으로 리다이렉트되므로(lib/v2-retired.ts) 봇에게는 따로 있는 페이지만 알린다 */
const NAV_PATHS = ["/brief", "/upgrade", "/api-docs", "/terms", "/privacy"] as const;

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
    title: "实时战争地图与全球冲突追踪 | WeWantPeace",
    desc: "为渴望和平的人准备的全球冲突简报。实时战争地图，每天最多五项变化，每项都经三家不同媒体证实。",
    h1: "实时战争地图与冲突追踪",
    intro: "为渴望和平的人准备的全球冲突简报。每天从世界各地的战事中整理出最多五项变化，每一项都经三家不同媒体证实。读完，今天就到这里。",
    items: [
      "核实标准：三家独立媒体报道同一事件时，标记为已确认。多家媒体转载的同一篇通讯社稿件只算一家。",
      "来源：每条新闻都列出报道媒体、报道时间和原文链接。",
      "查看方式：地球仪、公告板和报纸版面",
      "国家排名：按最近 7 天内已确认的报道数量排序，每 15 分钟更新",
      "提醒：你关注的地点出现已确认的变化时推送通知",
      "采集：新闻 RSS 和 Telegram 每 10 分钟一次，GDELT 每 15 分钟一次，以及 ReliefWeb、USGS",
    ],
    nav: ["每周简报", "价格方案", "API", "服务条款", "隐私政策"],
  }),
  es: build("es", {
    title: "Mapa de guerra en vivo y seguimiento de conflictos en el mundo | WeWantPeace",
    desc: "Un resumen de los conflictos del mundo para quienes quieren la paz. Mapa de guerras en vivo con hasta cinco cambios al día, cada uno confirmado por tres medios distintos.",
    h1: "Mapa de guerra en vivo y seguimiento de conflictos en el mundo",
    intro: "Un resumen de los conflictos del mundo para quienes quieren la paz. Hasta cinco cambios al día en las guerras del mundo, cada uno confirmado por tres medios distintos. Cuando los leas, ya estás al día.",
    items: [
      "Verificación: un cambio se marca como verificado cuando tres medios independientes informan del mismo hecho. Un despacho de agencia que repiten varios medios cuenta una sola vez.",
      "Fuentes: cada noticia indica los medios que la publicaron, con la hora de cada publicación y enlaces a los artículos originales.",
      "Vistas: un globo, un tablón y una página de periódico",
      "Clasificación de países: según las noticias verificadas de los últimos 7 días, actualizada cada 15 minutos",
      "Alertas: notificaciones push de los cambios verificados en los lugares que sigues",
      "Recopilación: canales RSS de noticias y Telegram cada 10 minutos, GDELT cada 15 minutos, ReliefWeb, USGS",
    ],
    nav: ["Resumen semanal", "Planes", "API", "Términos", "Privacidad"],
  }),
  ar: build("ar", {
    title: "خريطة مباشرة للحروب ومتابعة النزاعات في العالم | WeWantPeace",
    desc: "موجز نزاعات العالم لمن يريد السلام. خريطة حروب مباشرة تعرض حتى خمسة تغييرات في اليوم، أكّدت كلًّا منها ثلاث وسائل إعلام مختلفة.",
    h1: "خريطة مباشرة للحروب ومتابعة النزاعات في العالم",
    intro: "موجز نزاعات العالم لمن يريد السلام. كل يوم حتى خمسة تغييرات في حروب العالم، أكّدت كلًّا منها ثلاث وسائل إعلام مختلفة. بعد قراءتها تكون قد عرفت ما يلزم لهذا اليوم.",
    items: [
      "التحقق: نعتبر التغيير مؤكدًا عندما تنقل ثلاث وسائل إعلام مستقلة الحدث نفسه، ونحتسب خبر الوكالة الذي تكرره عدة وسائل مرة واحدة.",
      "المصادر: يذكر كل خبر وسائل الإعلام التي نقلته، مع وقت النشر وروابط المقالات الأصلية.",
      "طرق العرض: كرة أرضية ولوحة وصفحة جريدة",
      "ترتيب الدول: حسب التقارير المؤكدة خلال آخر 7 أيام، ويُحدَّث كل 15 دقيقة",
      "التنبيهات: إشعارات فورية عن التغييرات المؤكدة في الأماكن التي تتابعها",
      "الجمع: خلاصات RSS الإخبارية وتيليغرام كل 10 دقائق، وGDELT كل 15 دقيقة، وReliefWeb، وUSGS",
    ],
    nav: ["الموجز الأسبوعي", "خطط الاشتراك", "API", "الشروط", "الخصوصية"],
  }),
  pt: build("pt", {
    title: "Mapa de guerra ao vivo e monitor de conflitos no mundo | WeWantPeace",
    desc: "Um resumo dos conflitos do mundo para quem quer paz. Mapa de guerras ao vivo com até cinco mudanças por dia, cada uma confirmada por três veículos diferentes.",
    h1: "Mapa de guerra ao vivo e monitor de conflitos no mundo",
    intro: "Um resumo dos conflitos do mundo para quem quer paz. Até cinco mudanças por dia nas guerras do mundo, cada uma confirmada por três veículos diferentes. Depois de ler, você já está em dia.",
    items: [
      "Verificação: uma mudança é marcada como verificada quando três veículos independentes noticiam o mesmo fato. Um despacho de agência repetido por vários veículos conta uma vez só.",
      "Fontes: cada notícia lista os veículos que a publicaram, com o horário de cada publicação e links para as matérias originais.",
      "Visualizações: um globo, um mural e uma página de jornal",
      "Ranking de países: pelas notícias verificadas dos últimos 7 dias, atualizado a cada 15 minutos",
      "Alertas: notificações push sobre mudanças verificadas nos lugares que você segue",
      "Coleta: feeds RSS de notícias e Telegram a cada 10 minutos, GDELT a cada 15 minutos, ReliefWeb, USGS",
    ],
    nav: ["Resumo semanal", "Planos", "API", "Termos", "Privacidade"],
  }),
  fr: build("fr", {
    title: "Carte des guerres en direct et suivi des conflits mondiaux | WeWantPeace",
    desc: "Le point quotidien sur les conflits du monde, pour ceux qui veulent la paix. Carte des guerres en direct : jusqu’à cinq changements par jour, chacun confirmé par trois médias différents.",
    h1: "Carte des guerres en direct et suivi des conflits mondiaux",
    intro: "Le point quotidien sur les conflits du monde, pour ceux qui veulent la paix. Jusqu’à cinq changements par jour dans les guerres du monde, chacun confirmé par trois médias différents. Une fois lus, vous êtes à jour.",
    items: [
      "Vérification : un changement est marqué vérifié quand trois médias indépendants rapportent le même événement. Une dépêche d’agence reprise par plusieurs médias compte une seule fois.",
      "Sources : chaque information indique les médias qui l’ont rapportée, avec l’heure de publication et des liens vers les articles d’origine.",
      "Vues : un globe, un tableau de bord et une page de journal",
      "Classement des pays : selon les informations vérifiées des 7 derniers jours, mis à jour toutes les 15 minutes",
      "Alertes : notifications push pour les changements vérifiés dans les lieux que vous suivez",
      "Collecte : flux RSS d’actualité et Telegram toutes les 10 minutes, GDELT toutes les 15 minutes, ReliefWeb, USGS",
    ],
    nav: ["Brief hebdomadaire", "Formules", "API", "Conditions", "Confidentialité"],
  }),
  ja: build("ja", {
    title: "リアルタイム戦争マップ・世界の紛争トラッカー | WeWantPeace",
    desc: "平和を願う人のための世界紛争ブリーフィング。リアルタイムの戦争マップで、別々のメディア3社が確認した変化を1日5件まで伝えます。",
    h1: "リアルタイム戦争マップ・世界の紛争トラッカー",
    intro: "平和を願う人のための世界紛争ブリーフィング。世界の紛争で起きた変化を、1日5件までにまとめます。別々のメディア3社が確認したものだけを載せ、読み終えたら今日はおしまいです。",
    items: [
      "確認の基準：独立したメディア3社が同じ出来事を報じると「確認済み」と表示します。複数のメディアが転載した通信社の記事は1社と数えます。",
      "出典：記事ごとに、報じたメディア、報道時刻、元記事へのリンクを載せます。",
      "表示：地球儀、掲示板、新聞紙面の3つの画面",
      "国別ランキング：直近7日間の確認済み報道の数で順位付け、15分ごとに更新",
      "通知：フォローしている場所で確認済みの変化があるとプッシュ通知",
      "収集：ニュースのRSSとTelegramは10分ごと、GDELTは15分ごと、ReliefWeb、USGS",
    ],
    nav: ["週間ブリーフィング", "料金プラン", "API", "利用規約", "プライバシーポリシー"],
  }),
  ru: build("ru", {
    title: "Карта войн онлайн и мониторинг конфликтов в мире | WeWantPeace",
    desc: "Сводка о конфликтах в мире для тех, кто хочет мира. Карта войн в реальном времени: до пяти изменений в день, и каждое подтвердили три разных СМИ.",
    h1: "Карта войн онлайн и мониторинг конфликтов в мире",
    intro: "Сводка о конфликтах в мире для тех, кто хочет мира. Каждый день до пяти изменений в войнах по всему миру, и каждое подтвердили три разных СМИ. Прочитали, и на сегодня всё.",
    items: [
      "Проверка: изменение отмечается как подтверждённое, когда о том же событии сообщают три независимых СМИ. Сообщение агентства, которое перепечатали несколько СМИ, считается один раз.",
      "Источники: у каждого сюжета указаны СМИ, которые о нём сообщили, время публикации и ссылки на исходные статьи.",
      "Режимы просмотра: глобус, доска и газетная полоса",
      "Рейтинг стран: по подтверждённым сообщениям за последние 7 дней, обновляется каждые 15 минут",
      "Оповещения: push-уведомления о подтверждённых изменениях в местах из ваших подписок",
      "Сбор: RSS-ленты новостей и Telegram каждые 10 минут, GDELT каждые 15 минут, ReliefWeb, USGS",
    ],
    nav: ["Еженедельная сводка", "Тарифы", "API", "Условия", "Конфиденциальность"],
  }),
  id: build("id", {
    title: "Peta Perang Terkini &amp; Pemantau Konflik Dunia | WeWantPeace",
    desc: "Ringkasan konflik dunia untuk Anda yang menginginkan perdamaian. Peta perang langsung dengan paling banyak lima perubahan sehari, masing-masing dikonfirmasi tiga media berbeda.",
    h1: "Peta Perang Terkini &amp; Pemantau Konflik",
    intro: "Ringkasan konflik dunia untuk Anda yang menginginkan perdamaian. Paling banyak lima perubahan sehari dari perang di seluruh dunia, masing-masing dikonfirmasi tiga media berbeda. Setelah dibaca, Anda sudah tahu semuanya untuk hari ini.",
    items: [
      "Verifikasi: perubahan ditandai terverifikasi bila tiga media independen melaporkan peristiwa yang sama. Naskah kantor berita yang dimuat ulang beberapa media dihitung satu kali.",
      "Sumber: setiap berita mencantumkan media yang melaporkannya, beserta waktu laporan dan tautan ke artikel aslinya.",
      "Tampilan: globe, papan, dan halaman koran",
      "Peringkat negara: menurut pemberitaan terverifikasi dalam 7 hari terakhir, diperbarui setiap 15 menit",
      "Peringatan: notifikasi push untuk perubahan terverifikasi di tempat yang Anda ikuti",
      "Pengumpulan: feed RSS berita dan Telegram setiap 10 menit, GDELT setiap 15 menit, ReliefWeb, USGS",
    ],
    nav: ["Ringkasan mingguan", "Paket", "API", "Ketentuan", "Privasi"],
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
