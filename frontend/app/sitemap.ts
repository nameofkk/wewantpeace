import { MetadataRoute } from "next";
import { UI_LANGS } from "@/lib/languages";
import { isIndexableIssue } from "@/lib/seo/indexable";

// 2026-11-09: ISR(revalidate=120)로 두었더니 빌드 때 API 를 못 불러 만든 빈 결과(정적 18개)가 계속 나갔다
// (서치 콘솔: 이슈 페이지 전부 "Google에 알려지지 않은 URL"). 요청마다 만들고, API 응답은 10분 메모리 캐시.
export const dynamic = "force-dynamic";

let _issuesCache: { at: number; data: Issue[] } | null = null;
const ISSUES_TTL_MS = 10 * 60 * 1000;

const BASE_URL = "https://www.wewantpeace.live";

// 첫 화면 전환(NEXT_PUBLIC_V2_HOME=1, 캐빈이 /) 뒤에는 옛 화면 /home /feed /map /tension 이 캐빈 창으로 옮겨 가므로
// (middleware → lib/v2-retired.ts) 사이트맵에서 뺀다. 디자인 이식 지시문 5-2
import { V2_HOME } from "@/lib/v2-home";

interface Issue {
  id: string;
  slug?: string;
  severity: number;
  topic?: string;
  country_code?: string;
  updated_at?: string;
  last_event_at?: string;
  is_verified?: boolean;
  independent_sources?: number;
}

async function fetchIssues(): Promise<Issue[]> {
  if (_issuesCache && Date.now() - _issuesCache.at < ISSUES_TTL_MS) return _issuesCache.data;
  const apiUrl =
    process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
  try {
    const res = await fetch(`${apiUrl}/issues?limit=2000`, { cache: "no-store" });
    if (!res.ok) {
      console.error(`sitemap: /issues ${res.status}`);
      return _issuesCache?.data ?? [];
    }
    const data = await res.json();
    const list: Issue[] = Array.isArray(data) ? data : (data.items ?? data.results ?? []);
    if (list.length) _issuesCache = { at: Date.now(), data: list };
    return list;
  } catch (e) {
    console.error("sitemap: /issues 실패", e);
    return _issuesCache?.data ?? [];
  }
}

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const now = new Date();
  const corePaths = [
    { path: "/", freq: "always" as const, pri: 1.0 },
    ...(V2_HOME
      ? []
      : [
          { path: "/home", freq: "always" as const, pri: 0.9 },
          { path: "/feed", freq: "always" as const, pri: 0.9 },
          { path: "/map", freq: "always" as const, pri: 0.9 },
          { path: "/tension", freq: "daily" as const, pri: 0.8 },
          { path: "/search", freq: "daily" as const, pri: 0.6 },
        ]),
    { path: "/upgrade", freq: "weekly" as const, pri: 0.5 },
    { path: "/brief", freq: "weekly" as const, pri: 0.5 },
    { path: "/business", freq: "monthly" as const, pri: 0.5 },
    { path: "/api-docs", freq: "monthly" as const, pri: 0.4 },
    { path: "/newsletter", freq: "weekly" as const, pri: 0.3 },
    { path: "/terms", freq: "monthly" as const, pri: 0.3 },
    { path: "/privacy", freq: "monthly" as const, pri: 0.3 },
    { path: "/refund", freq: "monthly" as const, pri: 0.3 },
    { path: "/account-deletion", freq: "monthly" as const, pri: 0.3 },
  ];

  // 12/17 검색 점검: 다른 화면의 ?lang=en 주소는 뺐다. 그 페이지들은 대표 주소가 ?lang 없는 주소라서
  // 구글이 "적절한 표준 태그가 포함된 대체 페이지"로 세어 색인 안 된 페이지만 늘렸다.
  // 첫 화면만 10개 언어 주소(영어 /, 나머지 /?lang=xx, middleware.ts 의 hreflang 과 같음)를 남긴다.
  const staticPages: MetadataRoute.Sitemap = corePaths.flatMap(({ path, freq, pri }) => [
    {
      url: `${BASE_URL}${path}`,
      lastModified: now,
      changeFrequency: freq,
      priority: pri,
    },
    ...(path === "/" ? UI_LANGS.filter((l) => l !== "en").map((l) => `${BASE_URL}/?lang=${l}`) : []).map((url) => ({
      url,
      lastModified: now,
      changeFrequency: freq,
      priority: pri * 0.9,
    })),
  ]);

  const issues = await fetchIssues();

  // 색인할 만한 이슈(확인됨 또는 매체 2곳 이상)가 있는 나라만 country 페이지 포함 (12/17: 매체 한 곳짜리만 있는 나라는 페이지가 얇다)
  const countriesWithIssues = new Set<string>();
  for (const issue of issues) {
    const cc = issue.country_code?.toUpperCase();
    if (cc && issue.topic !== "unknown" && isIndexableIssue(issue)) countriesWithIssues.add(cc);
  }

  const countryPages: MetadataRoute.Sitemap = Array.from(countriesWithIssues).map((code) => ({
    url: `${BASE_URL}/issues/country/${code.toLowerCase()}`,
    lastModified: now,
    changeFrequency: "daily" as const,
    priority: 0.7,
  }));

  // severity 20 이상, 분류된 이슈 중 확인됐거나 서로 다른 매체 2곳 이상이 보도한 것만 (lib/seo/indexable.ts).
  // 매체 한 곳뿐인 이슈는 제목·링크 하나라 구글이 "크롤링됨 - 색인 안 됨"으로 돌린다(12/17 서치 콘솔 1,309건).
  // 그 페이지는 noindex 로 두고(이슈 페이지 generateMetadata), 두 번째 매체가 붙으면 자동으로 다시 들어온다.
  const issuePages: MetadataRoute.Sitemap = issues
    .filter((issue) => issue.severity >= 20 && issue.topic !== "unknown" && isIndexableIssue(issue))
    .map((issue) => {
      const modRaw = issue.updated_at || issue.last_event_at;
      // 일부 매체가 시간대를 틀리게 줘 미래 시각이 들어온다 — 사이트맵 lastmod 는 지금 이후일 수 없다
      const mod = modRaw ? new Date(Math.min(new Date(modRaw).getTime(), now.getTime())) : undefined;
      const priority = issue.severity >= 70 ? 0.9 : issue.severity >= 50 ? 0.8 : 0.7;
      return {
        url: `${BASE_URL}/issues/${issue.slug ?? issue.id}`,
        lastModified: mod,
        changeFrequency: (issue.severity >= 60 ? "hourly" : "daily") as "hourly" | "daily",
        priority,
      };
    });

  return [...staticPages, ...countryPages, ...issuePages];
}
