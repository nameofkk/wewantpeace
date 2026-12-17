import { notFound } from "next/navigation";
import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";
import { fetchIssueServer, type IssueServer } from "@/lib/server/issues";
import type { IssueDetail } from "@/lib/v2/pages-feed";

const SITE_URL = "https://www.wewantpeace.live";

/** 처음 데이터로 넘길 칸만 (기사 본문 body 는 빼고: 화면은 제목과 링크만 보인다) */
function slim(issue: IssueServer): IssueDetail {
  const { events, ...rest } = issue;
  const logs = (issue as unknown as { change_logs?: IssueDetail["change_logs"] }).change_logs || [];
  return {
    ...(rest as unknown as IssueDetail),
    events: (events || []).map((e) => ({
      title: e.title,
      title_ko: e.title_ko,
      source_tier: e.source_tier,
      source_name: e.source_name,
      source_url: e.source_url,
      event_time: e.event_time,
    })),
    change_logs: logs.map((l) => ({
      field: l.field,
      old_value: l.old_value,
      new_value: l.new_value,
      reason: l.reason,
      created_at: l.created_at,
    })),
  };
}

// 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 같은 주소에서 새 디자인(디자인 시안 pages.html#issue)으로 그린다 (지시문 5-1).
// 링크 미리보기·검색 제목은 page.tsx 의 generateMetadata 가 그대로 낸다. 구조화 데이터(JSON-LD)는 page.tsx 와 같은 것을 여기서 낸다.
// 없는 이슈면 여기서 404 를 내고(옛 page.tsx 는 loading.tsx 때문에 200 으로 나갔다), app/not-found.tsx 가 시안의 "더 없는 이야기" 장을 그린다.
// 꺼져 있으면 옛 페이지 그대로.
export default async function Layout({ children, params }: { children: React.ReactNode; params: { id: string } }) {
  if (!V2_HOME) return children;
  const issue = await fetchIssueServer(params.id);
  if (!issue) notFound();

  const pageUrl = `${SITE_URL}/issues/${issue.id}`;
  const headline = issue.title || issue.title_ko || "Conflict update";
  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "NewsArticle",
        headline,
        alternativeHeadline: issue.title_ko || issue.title,
        datePublished: issue.first_event_at,
        dateModified: issue.last_event_at,
        description: `${issue.event_count} reports. Real-time conflict monitoring by WeWantPeace.`,
        url: pageUrl,
        mainEntityOfPage: pageUrl,
        inLanguage: ["en", "ko"],
        about: { "@type": "Thing", name: issue.topic || "Global Conflict" },
        ...(issue.country_code && { spatialCoverage: { "@type": "Place", name: issue.country_code } }),
        publisher: {
          "@type": "Organization",
          "@id": `${SITE_URL}/#organization`,
          name: "WeWantPeace",
          url: SITE_URL,
          logo: { "@type": "ImageObject", url: `${SITE_URL}/logo-eye.png` },
        },
        image: `${pageUrl}/og`,
        isAccessibleForFree: true,
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Home", item: SITE_URL },
          { "@type": "ListItem", position: 2, name: headline, item: pageUrl },
        ],
      },
    ],
  };
  // 스크립트 없이 여는 검색 로봇용: 제목과 출처 링크 (화면에 보이는 것과 같은 내용)
  const seen = new Set<string>();
  const sources = (issue.events || []).filter((e) => {
    if (!e.source_name || !e.source_url || seen.has(e.source_name)) return false;
    seen.add(e.source_name);
    return true;
  });

  return (
    <>
      {/* SAFE: JSON-LD 구조화 데이터. JSON.stringify로 직렬화되어 XSS 불가 */}
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <noscript>
        <article>
          <h1>{headline}</h1>
          <ul>
            {sources.slice(0, 12).map((e) => (
              <li key={e.source_name}>
                <a href={e.source_url as string} rel="noopener">
                  {e.source_name}: {e.title}
                </a>
              </li>
            ))}
          </ul>
        </article>
      </noscript>
      <V2Pages k="issue" a={issue.id} seed={slim(issue)} />
    </>
  );
}
