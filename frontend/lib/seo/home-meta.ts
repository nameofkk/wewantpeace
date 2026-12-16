/**
 * 첫 화면(/) 검색 봇용 HTML 문구 : 한국어·영어 밖의 8개 언어.
 *
 * 한국어·영어 원문은 middleware.ts 의 META_KO / META_EN 에 있다. 그 문구를 바꾸면 여기 8개도 같이 바꾼다
 * (Claude 번역, 2026-12-13. 2026-12-15 캐빈 첫 화면 기준으로 desc·본문·nav 교체, title·h1 은 그대로. 원어민 검수 전).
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
  /** 지구본, 매일 브리프, 알림, 주간 브리프 메일, 계산법 */
  items: [string, string, string, string, string];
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
    title: "实时战争地图与冲突追踪 | WeWantPeace",
    desc: "追踪全球战争与冲突。地球仪和每日简报只显示 3 家独立媒体确认的变化，并附上各自的来源。",
    h1: "实时战争地图与冲突追踪",
    intro: "查看独立媒体已确认的冲突与安全变化，以及发生在哪里。",
    items: [
      "地球仪：按地点显示已确认的变化，以及报道每条变化的媒体",
      "每日简报：今天已确认的新闻，按报道它的独立媒体数量排序",
      "提醒：你关注的地点有 3 家媒体一致报道时推送提醒。在此之前的快速提醒可自行选择是否开启",
      "每周简报邮件，无需账户",
      "方法：新闻如何核实和排序，所有更正均有记录",
    ],
    nav: ["每周简报", "价格方案", "API", "服务条款", "隐私政策"],
  }),
  es: build("es", {
    title: "Mapa de guerra en vivo y seguimiento de conflictos | WeWantPeace",
    desc: "Sigue guerras y conflictos en todo el mundo. Un globo y un resumen diario muestran solo los cambios que confirman 3 medios independientes, con sus fuentes.",
    h1: "Mapa de guerra en vivo y seguimiento de conflictos",
    intro: "Mira qué cambios de conflicto y seguridad han confirmado medios independientes, y dónde.",
    items: [
      "Globo: cambios confirmados por lugar, con los medios que informaron de cada uno",
      "Resumen diario: las noticias confirmadas de hoy, ordenadas por cuántos medios independientes las publican",
      "Alertas: alertas push de los lugares que sigues, enviadas cuando 3 medios coinciden. Las alertas rápidas previas son opcionales",
      "Resumen semanal por correo, sin necesidad de cuenta",
      "Método: cómo se verifican y ordenan las noticias, con todas las correcciones registradas",
    ],
    nav: ["Resumen semanal", "Planes", "API", "Términos", "Privacidad"],
  }),
  ar: build("ar", {
    title: "خريطة الحروب المباشرة ومتابعة النزاعات | WeWantPeace",
    desc: "تابع الحروب والنزاعات حول العالم. تعرض الكرة الأرضية والموجز اليومي فقط التغييرات التي تؤكدها 3 وسائل إعلام مستقلة، مع مصادر كل منها.",
    h1: "خريطة الحروب المباشرة ومتابعة النزاعات",
    intro: "اطّلع على تغييرات النزاعات والأمن التي أكدتها وسائل إعلام مستقلة، وأين حدثت.",
    items: [
      "الكرة الأرضية: التغييرات المؤكدة حسب المكان، مع وسائل الإعلام التي نقلت كلًا منها",
      "الموجز اليومي: أخبار اليوم المؤكدة، مرتبة حسب عدد وسائل الإعلام المستقلة التي تنقلها",
      "التنبيهات: إشعارات فورية عن الأماكن التي تتابعها، تُرسل عندما تتفق 3 وسائل إعلام. التنبيهات السريعة قبل ذلك اختيارية",
      "الموجز الأسبوعي عبر البريد الإلكتروني، دون الحاجة إلى حساب",
      "المنهجية: كيف يتم التحقق من الأخبار وترتيبها، مع سجل لكل تصحيح",
    ],
    nav: ["الموجز الأسبوعي", "خطط الاشتراك", "API", "الشروط", "الخصوصية"],
  }),
  pt: build("pt", {
    title: "Mapa de guerra ao vivo e monitor de conflitos | WeWantPeace",
    desc: "Acompanhe guerras e conflitos no mundo todo. Um globo e um resumo diário mostram só mudanças confirmadas por 3 veículos independentes, com suas fontes.",
    h1: "Mapa de guerra ao vivo e monitor de conflitos",
    intro: "Veja quais mudanças de conflito e segurança veículos independentes confirmaram, e onde.",
    items: [
      "Globo: mudanças confirmadas por lugar, com os veículos que noticiaram cada uma",
      "Resumo diário: as notícias confirmadas de hoje, ordenadas por quantos veículos independentes as publicam",
      "Alertas: alertas push dos lugares que você segue, enviados quando 3 veículos concordam. Alertas rápidos antes disso são opcionais",
      "Resumo semanal por e-mail, sem precisar de conta",
      "Método: como as notícias são verificadas e ordenadas, com todas as correções registradas",
    ],
    nav: ["Resumo semanal", "Planos", "API", "Termos", "Privacidade"],
  }),
  fr: build("fr", {
    title: "Carte des guerres en direct et suivi des conflits | WeWantPeace",
    desc: "Guerres et conflits dans le monde entier. Un globe et un brief quotidien ne montrent que les changements confirmés par 3 médias indépendants, avec leurs sources.",
    h1: "Carte des guerres en direct et suivi des conflits",
    intro: "Voyez quels changements liés aux conflits et à la sécurité ont été confirmés par des médias indépendants, et où.",
    items: [
      "Globe : changements confirmés par lieu, avec les médias qui ont rapporté chacun d’eux",
      "Brief quotidien : les informations confirmées du jour, classées selon le nombre de médias indépendants qui les rapportent",
      "Alertes : alertes push pour les lieux que vous suivez, envoyées dès que 3 médias concordent. Les alertes rapides avant cela sont facultatives",
      "Brief hebdomadaire par e-mail, sans compte",
      "Méthode : comment les informations sont vérifiées et classées, avec toutes les corrections consignées",
    ],
    nav: ["Brief hebdomadaire", "Formules", "API", "Conditions", "Confidentialité"],
  }),
  ja: build("ja", {
    title: "リアルタイム戦争マップ・紛争トラッカー | WeWantPeace",
    desc: "世界の戦争と紛争を追跡。地球儀と毎日のブリーフィングには、独立したメディア3社が確認した変化だけを出典付きで表示します。",
    h1: "リアルタイム戦争マップ・紛争トラッカー",
    intro: "独立したメディアが確認した紛争・安全保障の変化を、場所ごとに確認できます。",
    items: [
      "地球儀：場所ごとの確認済みの変化と、それぞれを報じたメディア",
      "毎日のブリーフィング：今日確認されたニュースを、報じた独立メディアの数が多い順に",
      "通知：フォローしている場所について、メディア3社の報道が一致した時点でプッシュ通知。それより前の速報通知は任意",
      "週間ブリーフィングをメールで。アカウント不要",
      "方法：ニュースの確認と順位付けの基準、すべての訂正履歴",
    ],
    nav: ["週間ブリーフィング", "料金プラン", "API", "利用規約", "プライバシーポリシー"],
  }),
  ru: build("ru", {
    title: "Карта войн в реальном времени и мониторинг конфликтов | WeWantPeace",
    desc: "Войны и конфликты по всему миру. Глобус и ежедневная сводка показывают только изменения, которые подтвердили 3 независимых СМИ, с источниками.",
    h1: "Карта войн в реальном времени и мониторинг конфликтов",
    intro: "Узнайте, какие изменения в конфликтах и сфере безопасности подтвердили независимые СМИ и где.",
    items: [
      "Глобус: подтверждённые изменения по местам и СМИ, сообщившие о каждом из них",
      "Ежедневная сводка: подтверждённые новости дня в порядке числа независимых СМИ, которые о них сообщают",
      "Оповещения: push-уведомления по местам, за которыми вы следите, когда 3 СМИ сообщают одно и то же. Быстрые оповещения до этого включаются по желанию",
      "Еженедельная сводка по почте, без аккаунта",
      "Метод: как новости проверяются и ранжируются, все исправления сохраняются",
    ],
    nav: ["Еженедельная сводка", "Тарифы", "API", "Условия", "Конфиденциальность"],
  }),
  id: build("id", {
    title: "Peta Perang Langsung &amp; Pemantau Konflik | WeWantPeace",
    desc: "Pantau perang dan konflik di seluruh dunia. Globe dan ringkasan harian hanya menampilkan perubahan yang dikonfirmasi 3 media independen, beserta sumbernya.",
    h1: "Peta Perang Langsung &amp; Pemantau Konflik",
    intro: "Lihat perubahan konflik dan keamanan yang telah dikonfirmasi media independen, dan di mana terjadinya.",
    items: [
      "Globe: perubahan terkonfirmasi per tempat, beserta media yang melaporkan masing-masing",
      "Ringkasan harian: berita terkonfirmasi hari ini, diurutkan menurut jumlah media independen yang melaporkannya",
      "Peringatan: notifikasi push untuk tempat yang Anda ikuti, dikirim setelah 3 media sepakat. Peringatan cepat sebelum itu bersifat opsional",
      "Ringkasan mingguan lewat email, tanpa perlu akun",
      "Metode: cara berita diperiksa dan diurutkan, dengan semua koreksi tercatat",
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
