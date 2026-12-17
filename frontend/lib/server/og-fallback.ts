/**
 * 공유 이미지(/issues/{id}/og, /issues/country/{cc}/og)를 못 그리면 사이트 대표 공유 이미지로 돌린다.
 *
 * 12/17 검색 점검: 구글 서치 콘솔 "서버 오류(5xx)" 2,905건이 전부 이 이미지 주소였다(12/15 크롤링).
 * 글꼴·위성 사진·서버 API 중 하나라도 늦거나 실패하면 500 이 나갔다. 이제 실패하면 대표 이미지로 307.
 * 짧게만 캐시해서 다음 요청 때 다시 그려 보게 한다.
 */
import { NextResponse } from "next/server";

const FALLBACK = "https://www.wewantpeace.live/og-image.png?v=6";

export async function withOgFallback(name: string, render: () => Promise<Response>): Promise<Response> {
  try {
    const res = await render();
    if (res.ok) {
      // ImageResponse 는 응답을 보내면서 그림을 그려서, 그리다 실패하면 200 뒤에 깨진 이미지가 된다.
      // 다 그린 뒤에 보내서 실패를 여기서 잡는다 (1200x630 PNG 한 장, 수백 KB)
      const body = await res.arrayBuffer();
      return new Response(body, { status: res.status, headers: res.headers });
    }
    console.error(`[og] ${name} → ${res.status}`);
  } catch (e) {
    console.error(`[og] ${name} 실패:`, e instanceof Error ? e.message : e);
  }
  const res = NextResponse.redirect(FALLBACK, 307);
  res.headers.set("Cache-Control", "public, max-age=60, s-maxage=60");
  return res;
}
