/**
 * 캐빈 밖 페이지(약관·요금제·API 안내 등)의 검색 제목·설명·대표 주소 한 곳 모음.
 *
 * 2026-12-17 검색 노출 점검: 이 페이지들은 metadata 가 없어서 첫 화면 제목("Live War Map ...")과
 * 첫 화면 대표 주소(canonical "/")를 그대로 물려받았다. 구글은 약관·개인정보 페이지를 첫 화면의 복사본으로 보고
 * 색인에서 뺐다(서치 콘솔 "적절한 표준 태그가 포함된 대체 페이지"·"사용자가 선택한 표준이 없는 중복 페이지").
 *
 * 제목은 화면 맨 위 제목(public/v2/pages.html 의 h1·문서 이름)과 같게 둔다. 화면에 없는 말로 꾸미지 않는다.
 * noindex: 로그인해야 보이거나 메일 링크로만 오는 페이지(해지·확인·결제 완료·Business 주간 리포트).
 */
import type { Metadata } from "next";
import { OG_IMAGE_URL, SITE } from "./jsonld";

const OG_ALT = "WeWantPeace: what changed in the world today, and who reported it";

export function pageMeta(opts: {
  path: string;
  title: string;
  description?: string;
  noindex?: boolean;
}): Metadata {
  const url = `${SITE}${opts.path}`;
  const full = `${opts.title} | WeWantPeace`;
  if (opts.noindex) {
    // 대표 주소·공유 카드는 두되 검색에는 안 나오게. 링크는 따라가도 된다(follow)
    return {
      title: opts.title,
      description: opts.description,
      robots: { index: false, follow: true },
      alternates: { canonical: url },
    };
  }
  return {
    title: opts.title,
    description: opts.description,
    alternates: { canonical: url },
    openGraph: {
      title: full,
      description: opts.description,
      type: "website",
      url,
      siteName: "WeWantPeace",
      locale: "en_US",
      images: [{ url: OG_IMAGE_URL, width: 1200, height: 630, alt: OG_ALT }],
    },
    twitter: {
      card: "summary_large_image",
      title: full,
      description: opts.description,
      images: [OG_IMAGE_URL],
    },
  };
}
