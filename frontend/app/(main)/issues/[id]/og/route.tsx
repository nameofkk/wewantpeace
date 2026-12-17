import { ImageResponse } from "next/og";
import type { NextRequest } from "next/server";
import {
  API_BASE, OG_SIZE, ShareCard, cleanHeadline, countryName, earthBackdrop, isTemplateTitle, ogFonts, sourceCount,
} from "@/lib/server/og-card";
import { withOgFallback } from "@/lib/server/og-fallback";

export const runtime = "nodejs";

// 이슈 링크 미리보기 — 항상 영어 (2026-12-14 개편 디자인, lib/server/og-card.tsx 참고).
// 그 장소의 위성 사진 + 제목 + 확인 표시 + 독립 매체 수. 기사 사진과 점수는 넣지 않는다.
export async function GET(_req: NextRequest, { params }: { params: { id: string } }) {
  return withOgFallback(`issue ${params.id}`, () => render(params));
}

async function render(params: { id: string }): Promise<Response> {
  const fonts = await ogFonts();

  type Issue = {
    title: string; title_ko?: string | null; country_code?: string | null;
    lat?: number | null; lon?: number | null; is_verified?: boolean; independent_sources?: number;
    last_event_at?: string; events?: { title: string; source_tier?: string | null; source_name?: string | null }[];
  };
  let issue: Issue | null = null;
  try {
    const res = await fetch(`${API_BASE}/issues/${params.id}`, {
      next: { revalidate: 600 },
      signal: AbortSignal.timeout(10000),
    });
    if (res.ok) issue = await res.json();
    else console.error(`[OG] issue ${params.id} → ${res.status}`);
  } catch (e) {
    console.error("[OG] fetch error:", e instanceof Error ? e.message : e);
  }

  if (!issue) {
    return new ImageResponse(
      <ShareCard backdrop={await earthBackdrop(30, 30)} place="Today's brief"
        headline="Today's verified changes, each with the outlets that reported it" />,
      { ...OG_SIZE, fonts },
    );
  }

  const events = issue.events || [];
  const country = countryName(issue.country_code);
  // 자동 템플릿 제목("Palestine Conflict")이면 가장 믿을 만한 출처 기사 제목으로 대신한다
  const rank: Record<string, number> = { A: 0, B: 1, C: 2 };
  const bestEvent = [...events]
    .filter((e) => (e.source_tier || "D") !== "D" && e.title)
    .sort((a, b) => (rank[a.source_tier || ""] ?? 3) - (rank[b.source_tier || ""] ?? 3))[0];
  const rawTitle = isTemplateTitle(issue.title) && bestEvent ? bestEvent.title : issue.title;
  const headline = cleanHeadline(rawTitle || issue.title_ko || "Conflict update", 90);
  const n = issue.independent_sources || sourceCount(events);
  const date = issue.last_event_at
    ? new Date(issue.last_event_at).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" })
    : "";
  const hasPos = typeof issue.lat === "number" && typeof issue.lon === "number";

  return new ImageResponse(
    <ShareCard
      backdrop={await earthBackdrop(hasPos ? (issue.lat as number) : 30, hasPos ? (issue.lon as number) : 30)}
      place={[country, date].filter(Boolean).join(", ")}
      headline={headline}
      label={issue.is_verified ? "verified" : "unconfirmed"}
      outlets={n > 0 ? n : undefined}
    />,
    {
      ...OG_SIZE,
      fonts,
      headers: { "Cache-Control": "public, max-age=600, s-maxage=3600, stale-while-revalidate=86400" },
    },
  );
}
