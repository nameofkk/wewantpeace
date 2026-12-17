import type { Metadata } from "next";
import { Suspense } from "react";
import UpgradeClient from "./client";
import { pageMeta } from "@/lib/seo/page-meta";

// 12/17 검색 점검: 예전 hreflang(ko=/upgrade, en=?lang=en)은 옛 한국어 기본 시절 것이라 뺐다.
// 지금은 한 주소가 방문자 언어로 그려지므로 대표 주소 하나만 둔다. 가격은 lib/seo/jsonld.ts·public/llms.txt 와 같게.
export const metadata: Metadata = pageMeta({
  path: "/upgrade",
  title: "Plans: Free, Pro, travel pass and Business",
  description:
    "WeWantPeace plans. Free: 2 places, 5 alerts a day, 7 days of history. Pro: $6.99 a month after a 7-day free trial, 10 places, up to 50 alerts a day, 30 days of history. Travel pass: $5.99 for 30 days of Pro. Business: from $49 a month for 3 people.",
});

export default function Page() {
  return (
    <Suspense fallback={null}>
      <UpgradeClient />
    </Suspense>
  );
}
