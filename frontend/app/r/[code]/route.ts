import { NextResponse } from "next/server";

// 단축 링크 www.wewantpeace.live/r/<코드> → 서버(/r/<코드>)가 클릭을 세고 원래 주소로 보낸다.
// 관리 콘솔의 단축 링크 화면이 이 주소를 보여 준다. 예전에는 사이트에 이 길이 없어 404 였다.
const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const dynamic = "force-dynamic";

export function GET(_req: Request, { params }: { params: { code: string } }) {
  const code = params.code || "";
  if (!/^[A-Za-z0-9_-]{1,64}$/.test(code)) {
    return new NextResponse("Not found", { status: 404 });
  }
  return NextResponse.redirect(`${API}/r/${encodeURIComponent(code)}`, 307);
}
