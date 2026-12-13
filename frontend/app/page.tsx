"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { V2_HOME } from "@/lib/v2-home";

/**
 * Root page: client-side redirect.
 * Server-side redirect() returns HTTP 307, which prevents social media
 * crawlers (KakaoTalk, Facebook, etc.) from reading OG meta tags.
 * layout.tsx metadata is served with 200 so OG previews work correctly.
 *
 * SEO: Hidden content for search bots that don't execute JavaScript.
 */
export default function RootPage() {
  const router = useRouter();

  useEffect(() => {
    if (V2_HOME) {
      router.replace("/v2");
      return;
    }
    const done = localStorage.getItem("onboarding_done");
    router.replace(done ? "/home" : "/onboarding");
  }, [router]);

  return (
    <div className="sr-only" aria-hidden="true">
      <h1>WeWantPeace: Real-time War &amp; Conflict Tracker</h1>
      <p>
        Track how war and conflict impact your daily life in real time:
        country tension ranking, alerts for the countries you follow, and a global conflict map.
      </p>
      <ul>
        <li>Tension ranking: countries ranked by tension, updated every 15 minutes</li>
        <li>Risk Radar: Military, Energy, Trade, Food, Finance, a 5-axis risk assessment</li>
        <li>Market Snapshot: Oil, gold, gas prices &amp; exchange rates linked to conflicts</li>
        <li>Global Conflict Map: Heatmap + real-time markers</li>
        <li>Alerts: push notifications for the countries you follow</li>
      </ul>
    </div>
  );
}
