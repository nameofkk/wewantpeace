import type { Metadata, Viewport } from "next";
import { AdminShell } from "./admin-shell";

// 관리 콘솔은 검색에 나오면 안 된다
export const metadata: Metadata = {
  title: "관리 콘솔",
  robots: { index: false, follow: false, googleBot: { index: false, follow: false } },
};

// 휴대폰 노치·홈 막대 쪽까지 콘솔을 채운다 (시안과 같은 viewport-fit=cover)
export const viewport: Viewport = {
  themeColor: "#151b24",
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
  userScalable: true,
  viewportFit: "cover",
};

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  return <AdminShell>{children}</AdminShell>;
}
