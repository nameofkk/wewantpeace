import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";

// 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 같은 주소에서 새 디자인(디자인 시안 pages.html#business)으로 그린다 (지시문 5-1).
// 문의는 서버 POST /business/inquiries, 어디서 왔는지(?from=)는 시안이 주소에서 읽는다. 검색 제목·설명은 page.tsx 의 metadata 그대로.
// 꺼져 있으면 옛 페이지 그대로.
export default function Layout({ children }: { children: React.ReactNode }) {
  return V2_HOME ? <V2Pages k="business" /> : children;
}
