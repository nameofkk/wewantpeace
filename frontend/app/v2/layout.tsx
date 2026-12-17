import type { Metadata } from "next";

import { V2_HOME } from "@/lib/v2-home";

// 개편 화면 미리보기: 확인 전까지 검색에 나오지 않게 한다.
// 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 루트(/)가 이 화면이 되므로 검색 제외를 풀고, 대표 주소를 / 로 둔다.
export const metadata: Metadata = V2_HOME
  ? { alternates: { canonical: "/" } } // 제목은 루트 layout 기본값(검색·공유와 같은 제목). "WeWantPeace" 로 두면 틀(%s | WeWantPeace) 때문에 탭에 두 번 나옴
  : {
      title: "WeWantPeace preview",
      robots: { index: false, follow: false, googleBot: { index: false, follow: false } },
    };

export default function V2Layout({ children }: { children: React.ReactNode }) {
  return children;
}
