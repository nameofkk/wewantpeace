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
      <h1>WeWantPeace: what changed in the world today, and who reported it</h1>
      <p>
        A change is marked verified when three independent outlets report the same event.
        Each story lists those outlets with their report times and links.
      </p>
      <ul>
        <li>Verification: three independent outlets; wire copy repeated by several outlets counts once</li>
        <li>Sources: every story lists its outlets, report times and links to the original articles</li>
        <li>Views: a globe, a board and a newspaper page</li>
        <li>Country ranking: by verified reporting over the last 7 days, updated every 15 minutes</li>
        <li>Alerts: push notifications for verified changes in the places you follow</li>
      </ul>
    </div>
  );
}
