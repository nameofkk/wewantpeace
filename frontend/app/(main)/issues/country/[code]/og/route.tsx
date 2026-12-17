import { ImageResponse } from "next/og";
import type { NextRequest } from "next/server";
import { API_BASE, COUNTRY_CENTER, OG_SIZE, ShareCard, countryName, earthBackdrop, ogFonts } from "@/lib/server/og-card";
import { withOgFallback } from "@/lib/server/og-fallback";

export const runtime = "nodejs";

// 나라 페이지 링크 미리보기 — 항상 영어 (2026-12-14 개편 디자인, lib/server/og-card.tsx 참고).
// 그 나라의 위성 사진 + 나라 이름 + 순위와 30일 변화 (/tension/rank/{cc}, PR #21). 0~100 점수는 넣지 않는다.
// 순위 API 가 아직 없거나 순위 밖이면 최근 48시간 이야기 수를 쓴다.
export async function GET(_req: NextRequest, { params }: { params: { code: string } }) {
  return withOgFallback(`country ${params.code}`, () => render(params));
}

async function render(params: { code: string }): Promise<Response> {
  const fonts = await ogFonts();
  const cc = (params.code || "").toUpperCase();
  const country = countryName(cc);

  type Rank = { rank: number; rank_change?: number | null };
  const get = async <T,>(path: string): Promise<T | null> => {
    try {
      const res = await fetch(`${API_BASE}${path}`, { next: { revalidate: 900 }, signal: AbortSignal.timeout(8000) });
      return res.ok ? ((await res.json()) as T) : null;
    } catch {
      return null;
    }
  };
  const [rank, board, clusters] = await Promise.all([
    get<Rank>(`/tension/rank/${cc}`),
    get<{ total: number }>(`/tension/rank?limit=1`),
    get<{ lat?: number | null; lon?: number | null }[]>(`/issues?country_code=${cc}&limit=30`),
  ]);

  let footer = "";
  if (rank && board?.total) {
    const ch = rank.rank_change ?? 0;
    footer = `Rank ${rank.rank} of ${board.total}, ${ch > 0 ? `up ${ch} in 30 days` : ch < 0 ? `down ${-ch} in 30 days` : "no change in 30 days"}`;
  } else if (clusters && clusters.length) {
    footer = clusters.length >= 30 ? "30+ stories in the last 48 hours" : `${clusters.length} ${clusters.length === 1 ? "story" : "stories"} in the last 48 hours`;
  } else {
    footer = "Not ranked yet";
  }

  const first = clusters?.find((c) => typeof c.lat === "number" && typeof c.lon === "number");
  const [lat, lon] = COUNTRY_CENTER[cc] || (first ? [first.lat as number, first.lon as number] : [20, 0]);

  return new ImageResponse(
    <ShareCard backdrop={await earthBackdrop(lat, lon)} place="Country file" headline={country || cc} country footer={footer} />,
    {
      ...OG_SIZE,
      fonts,
      headers: { "Cache-Control": "public, max-age=900, s-maxage=3600, stale-while-revalidate=86400" },
    },
  );
}
