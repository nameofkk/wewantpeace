import type { Metadata } from "next";

import { V2_HOME } from "@/lib/v2-home";
import { appGraph, ldJson } from "@/lib/seo/jsonld";

// 개편 화면 미리보기: 확인 전까지 검색에 나오지 않게 한다.
// 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 루트(/)가 이 화면이 되므로 검색 제외를 풀고, 대표 주소를 / 로 둔다.
// 10개 언어 주소(hreflang)는 여기서 못 쓴다: Next 14 가 경로가 / 인 주소의 ?lang= 을 지운다. 검색 봇은 middleware.ts 의 봇 HTML 에서 받는다.
export const metadata: Metadata = V2_HOME
  ? { alternates: { canonical: "/" } } // 제목은 루트 layout 기본값(검색·공유와 같은 제목). "WeWantPeace" 로 두면 틀(%s | WeWantPeace) 때문에 탭에 두 번 나옴
  : {
      title: "WeWantPeace preview",
      robots: { index: false, follow: false, googleBot: { index: false, follow: false } },
    };

export default function V2Layout({ children }: { children: React.ReactNode }) {
  return (
    <>
      {/* SAFE: 첫 화면 구조화 데이터(앱 소개·요금제, 조직·사이트는 루트 layout). 개발자 작성 상수(lib/seo/jsonld.ts), 사용자 입력 없음.
          자주 묻는 질문은 화면 글로 보이는 봇 HTML(middleware.ts)에만 싣는다 */}
      {V2_HOME && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: ldJson(appGraph()) }} />}
      {children}
    </>
  );
}
