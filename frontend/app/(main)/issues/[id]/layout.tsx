import { notFound } from "next/navigation";
import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";
import { fetchIssueServer, type IssueServer } from "@/lib/server/issues";
import type { IssueDetail } from "@/lib/v2/pages-feed";
import { ldJson } from "@/lib/seo/jsonld";
import { IssueSsr, issueGraph } from "@/lib/seo/issue-seo";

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
// 링크 미리보기·검색 제목은 page.tsx 의 generateMetadata 가 그대로 낸다. 구조화 데이터(JSON-LD)는 여기서 낸다(page.tsx 는 스위치가 꺼졌을 때만 그려진다).
// 없는 이슈면 여기서 404 를 내고(옛 page.tsx 는 loading.tsx 때문에 200 으로 나갔다), app/not-found.tsx 가 시안의 "더 없는 이야기" 장을 그린다.
// 꺼져 있으면 옛 페이지 그대로.
export default async function Layout({ children, params }: { children: React.ReactNode; params: { id: string } }) {
  if (!V2_HOME) return children;
  const issue = await fetchIssueServer(params.id);
  if (!issue) notFound();

  // 구조화 데이터·로봇용 본문은 lib/seo/issue-seo.tsx (12/17 검색 점검: 미래 발행 시각·옛 로고·noscript 고침)
  return (
    <>
      {/* SAFE: JSON-LD 구조화 데이터. ldJson 이 < 를 이스케이프해 스크립트를 닫을 수 없다 */}
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: ldJson(issueGraph(issue)) }} />
      <IssueSsr issue={issue} />
      <V2Pages k="issue" a={issue.id} seed={slim(issue)} />
    </>
  );
}
