import type { Metadata } from "next";
import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";
import { pageMeta } from "@/lib/seo/page-meta";

// 12/17 검색 점검: 없으면 첫 화면 제목·대표 주소를 물려받아 구글이 첫 화면 복사본으로 본다 (lib/seo/page-meta.ts)
export const metadata: Metadata = pageMeta({
  path: "/privacy",
  title: "Privacy policy",
  description:
    "What personal information WeWantPeace collects, why, how long it is kept, who processes it, cookies, your rights and how to reach the privacy officer.",
});

// 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 같은 주소에서 새 디자인(디자인 시안 pages.html#privacy)으로 그린다 (지시문 5-1).
// 꺼져 있으면 옛 페이지(page.tsx) 그대로.
export default function Layout({ children }: { children: React.ReactNode }) {
  return V2_HOME ? <V2Pages k="privacy" /> : children;
}
