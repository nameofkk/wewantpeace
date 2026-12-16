import { V2_HOME } from "@/lib/v2-home";
import { V2PageAt } from "@/components/v2/V2Pages";

// 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 /upgrade 를 새 디자인(디자인 시안 pages.html#upgrade)으로 그린다 (지시문 5-1).
// 웹 결제·체험·여행 패스·구매 복원은 캐빈과 같은 bridge(window.WWP_API), 앱·토스 결제와 프로모 코드는 lib/v2/store-buy.ts(옛 화면 그대로).
// /upgrade/success(결제 복귀)는 이 layout 아래에 있어도 원래 페이지 그대로. 스위치가 꺼져 있으면 옛 화면 그대로.
export default function UpgradeLayout({ children }: { children: React.ReactNode }) {
  return V2_HOME ? <V2PageAt path="/upgrade" k="upgrade">{children}</V2PageAt> : children;
}
