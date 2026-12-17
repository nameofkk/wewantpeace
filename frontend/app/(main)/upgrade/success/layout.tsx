import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo/page-meta";

// 12/17 검색 점검: 결제를 마치고 돌아오는 페이지라 검색에 안 내보낸다 (page.tsx 가 "use client" 라 metadata 를 여기 둔다)
export const metadata: Metadata = pageMeta({ path: "/upgrade/success", title: "Pro is on", noindex: true });

export default function Layout({ children }: { children: React.ReactNode }) {
  return children;
}
