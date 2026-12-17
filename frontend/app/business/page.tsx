import type { Metadata } from "next";
import BusinessClient from "./client";
import { pageMeta } from "@/lib/seo/page-meta";

// 12/17: openGraph 를 안 적으면 첫 화면 공유 제목을 물려받아서 같이 적는다 (lib/seo/page-meta.ts)
export const metadata: Metadata = pageMeta({
  path: "/business",
  title: "WeWantPeace for teams",
  description: "Place alerts for teams, Slack and Teams webhooks, CSV export and API. Contact us for pricing.",
});

export default function BusinessPage() {
  return <BusinessClient />;
}
