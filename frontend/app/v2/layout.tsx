import type { Metadata } from "next";

// 개편 화면 미리보기: 확인 전까지 검색에 나오지 않게 한다.
export const metadata: Metadata = {
  title: "WeWantPeace preview",
  robots: { index: false, follow: false, googleBot: { index: false, follow: false } },
};

export default function V2Layout({ children }: { children: React.ReactNode }) {
  return children;
}
