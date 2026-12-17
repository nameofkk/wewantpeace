import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";

// 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 같은 주소에서 새 디자인(디자인 시안 pages.html#trip)으로 그린다 (지시문 5-1).
// 내용은 시안이 서버 GET /share/trips/{slug} 에서 읽는다(로그인 없이, 장소 중심 좌표는 서버가 주지 않음). 검색 제외는 page.tsx 의 metadata 그대로.
// 꺼져 있으면 옛 페이지 그대로.
export default function Layout({ children, params }: { children: React.ReactNode; params: { slug: string } }) {
  return V2_HOME ? <V2Pages k="trip" a={params.slug} /> : children;
}
