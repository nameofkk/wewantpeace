import type { Metadata } from "next";
import { V2_HOME } from "@/lib/v2-home";
import { V2PagesByPath } from "@/components/v2/V2Pages";

export const metadata: Metadata = {
  title: "Weekly country brief",
  description:
    "One calm email a week about the countries you follow: what happened, why it matters and what to watch, with the number of independent sources behind each point.",
  alternates: { canonical: "https://www.wewantpeace.live/brief" },
  // 루트 openGraph(사이트 제목)를 물려받지 않도록 이 페이지 것을 따로 적는다
  openGraph: {
    title: "Weekly country brief | WeWantPeace",
    description: "One calm email a week about the countries you follow, checked against multiple independent sources.",
    type: "website",
    url: "https://www.wewantpeace.live/brief",
    siteName: "WeWantPeace",
    locale: "en_US",
    images: [{ url: "https://www.wewantpeace.live/og-image.png?v=6", width: 1200, height: 630 }],
  },
  twitter: {
    card: "summary_large_image",
    title: "Weekly country brief | WeWantPeace",
    images: ["https://www.wewantpeace.live/og-image.png?v=6"],
  },
};

// 첫 화면 전환 스위치가 켜지면 새 디자인(디자인 시안 pages.html #brief, #brief-ok, #brief-off)으로 (지시문 5-1).
// 이 layout 이 /brief/confirm, /brief/unsubscribe 도 감싸서 주소로 고른다. 신청·확인·해지는 옛 페이지와 같은 서버 주소(briefs.py)
const BRIEF_PAGES = { "/brief": "brief", "/brief/confirm": "brief-ok", "/brief/unsubscribe": "brief-off" } as const;

export default function BriefLayout({ children }: { children: React.ReactNode }) {
  return V2_HOME ? <V2PagesByPath map={BRIEF_PAGES} fallback="brief" /> : children;
}
