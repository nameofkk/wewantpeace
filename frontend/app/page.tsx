"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { V2_HOME } from "@/lib/v2-home";
import { V2App } from "@/components/v2/V2App";

// 토스 미니앱 묶음(build-toss.sh, 정적 파일)은 미들웨어가 없어 / 를 /v2 로 바꿔 보여 줄 수 없다.
// 그래서 / 에서 캐빈을 바로 그린다 (캐빈 안의 / 링크·#창 주소가 웹과 똑같이 동작). 웹 빌드에는 영향 없음
const TOSS_CABIN = V2_HOME && process.env.NEXT_PUBLIC_IS_TOSS_MINIAPP === "true";

/**
 * Root page: client-side redirect.
 * Server-side redirect() returns HTTP 307, which prevents social media
 * crawlers (KakaoTalk, Facebook, etc.) from reading OG meta tags.
 * layout.tsx metadata is served with 200 so OG previews work correctly.
 *
 * SEO: Hidden content for search bots that don't execute JavaScript.
 */
export default function RootPage() {
  return TOSS_CABIN ? <V2App /> : <RedirectRoot />;
}

function RedirectRoot() {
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
