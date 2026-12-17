import type { Metadata } from "next";
import { Suspense } from "react";
import UpgradeClient from "./client";

const SITE_URL = "https://www.wewantpeace.live";

export const metadata: Metadata = {
  title: "Upgrade to Pro",
  description:
    "WeWantPeace plans. Free: 2 places, 5 alerts a day, 7 days of history. Pro: $6.99 a month after a 7-day free trial, 10 places, up to 50 alerts a day, 30 days of history. Travel pass: $5.99 for 30 days of Pro. Business: from $49 a month for 3 people.",
  alternates: {
    canonical: `${SITE_URL}/upgrade`,
    languages: {
      ko: `${SITE_URL}/upgrade`,
      en: `${SITE_URL}/upgrade?lang=en`,
      "x-default": `${SITE_URL}/upgrade`,
    },
  },
  openGraph: {
    title: "Upgrade to Pro | WeWantPeace",
    description: "Free, Pro, travel pass and Business plans, with their limits and prices.",
    type: "website",
    url: `${SITE_URL}/upgrade`,
    siteName: "WeWantPeace",
    locale: "en_US",
    // openGraph 를 페이지에서 새로 적으면 루트의 이미지가 통째로 사라진다 — 여기서도 넣는다
    images: [{ url: `${SITE_URL}/og-image.png?v=6`, width: 1200, height: 630 }],
  },
  twitter: { card: "summary_large_image", images: [`${SITE_URL}/og-image.png?v=6`] },
};

export default function Page() {
  return (
    <Suspense fallback={null}>
      <UpgradeClient />
    </Suspense>
  );
}
