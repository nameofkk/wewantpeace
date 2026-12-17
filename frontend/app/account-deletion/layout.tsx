import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";

// 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 같은 주소에서 새 디자인(디자인 시안 pages.html#deletion)으로 그린다 (지시문 5-1).
// 꺼져 있으면 옛 페이지(page.tsx) 그대로.
export default function Layout({ children }: { children: React.ReactNode }) {
  return V2_HOME ? <V2Pages k="deletion" /> : children;
}
