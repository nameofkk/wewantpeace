import type { Metadata } from "next";
import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";
import { pageMeta } from "@/lib/seo/page-meta";

// 12/17 검색 점검: 없으면 첫 화면 제목·대표 주소를 물려받아 구글이 첫 화면 복사본으로 본다 (lib/seo/page-meta.ts)
export const metadata: Metadata = pageMeta({
  path: "/reports/weekly",
  title: "Weekly report",
  description:
    "The Business plan weekly report. Log in to see it.",
  noindex: true,
});

// 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 같은 주소에서 새 디자인(디자인 시안 pages.html#weekly, Business 주간 리포트)으로 그린다 (지시문 5-1).
// 데이터는 서버 GET /impact/weekly-report (로그인 안 하면 401, Business 아니면 403 → 시안이 로그인·잠금 장을 그린다).
// 옛 (main) 틀은 lib/v2/pages-paths.ts 목록으로 끈다. 꺼져 있으면 옛 페이지 그대로.
export default function Layout({ children }: { children: React.ReactNode }) {
  return V2_HOME ? <V2Pages k="weekly" /> : children;
}
