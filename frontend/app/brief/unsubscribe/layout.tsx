import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo/page-meta";

// 12/17 검색 점검: 메일 해지 링크로만 오는 페이지라 검색에 안 내보낸다 (page.tsx 가 "use client" 라 metadata 를 여기 둔다)
export const metadata: Metadata = pageMeta({ path: "/brief/unsubscribe", title: "Stop the weekly brief", noindex: true });

export default function Layout({ children }: { children: React.ReactNode }) {
  return children;
}
