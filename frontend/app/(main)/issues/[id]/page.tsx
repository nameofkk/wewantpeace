import { Metadata } from "next";
import { notFound } from "next/navigation";
import { fetchIssueServer } from "@/lib/server/issues";
import IssueDetailClient from "./client";
import { ldJson } from "@/lib/seo/jsonld";
import { isIndexableIssue } from "@/lib/seo/indexable";
import { issueDescriptionEn, issueDescriptionKo, issueGraph } from "@/lib/seo/issue-seo";

export const revalidate = 3600;
export const dynamicParams = true;

interface Props {
  params: { id: string };
  searchParams: { [key: string]: string | string[] | undefined };
}

const SITE_URL = "https://www.wewantpeace.live";
const SITE_DESC = "오늘 세계에서 달라진 일과 그 일을 보도한 곳";

// 링크 미리보기·검색 메타데이터는 영어가 기본 (2026-09-30).
// 예전엔 ?lang=en 이 없으면 한국어였고, 스레드 답글 링크(?ref=threads)에 lang 이 없어
// 해외 사용자(실방문의 90%)가 한국어 제목·이미지를 봤다. 한국어는 ?lang=ko.
export async function generateMetadata({ params, searchParams }: Props): Promise<Metadata> {
  const issue = await fetchIssueServer(params.id);
  const isKo = searchParams.lang === "ko";

  if (!issue) {
    const d = isKo ? SITE_DESC : "What changed in the world today, and who reported it";
    return {
      title: "WeWantPeace",
      description: d,
      openGraph: {
        title: "WeWantPeace", description: d, type: "website", url: SITE_URL, siteName: "WeWantPeace",
        locale: "en_US", images: [{ url: `${SITE_URL}/og-image.png?v=6`, width: 1200, height: 630 }],
      },
      twitter: { card: "summary_large_image", title: "WeWantPeace", description: d,
        images: [{ url: `${SITE_URL}/og-image.png?v=6` }] },
    };
  }

  const titleEn = issue.title || issue.title_ko || "Conflict update";
  const title = isKo ? (issue.title_ko || titleEn) : titleEn;
  const ogImage = `${SITE_URL}/issues/${issue.id}/og`;
  const canonicalUrl = `${SITE_URL}/issues/${issue.id}`;
  // 12/17 검색 점검: "1 independent sources · 1 reports" 대신 장소·매체 이름이 든 문장 (lib/seo/issue-seo.tsx)
  const descEn = issueDescriptionEn(issue);
  const desc = isKo ? issueDescriptionKo(issue) : descEn;

  return {
    title,
    description: desc,
    // 매체 한 곳뿐인 이슈는 검색에 안 내보낸다(내용이 얇음). 두 번째 매체가 붙으면 다시 색인 (lib/seo/indexable.ts)
    ...(isIndexableIssue(issue) ? {} : { robots: { index: false, follow: true } }),
    alternates: {
      canonical: canonicalUrl,
      languages: { en: canonicalUrl, ko: `${canonicalUrl}?lang=ko`, "x-default": canonicalUrl },
    },
    openGraph: {
      // 미리보기는 공유되는 곳(스레드 등)이 영어권이라 항상 영어
      title: titleEn,
      description: descEn,
      type: "article",
      url: canonicalUrl,
      siteName: "WeWantPeace",
      locale: "en_US",
      images: [{ url: ogImage, width: 1200, height: 630, type: "image/png", alt: titleEn }],
    },
    twitter: {
      card: "summary_large_image",
      title: titleEn,
      description: descEn,
      images: [{ url: ogImage, width: 1200, height: 630 }],
    },
  };
}

export default async function Page({ params }: Props) {
  const issue = await fetchIssueServer(params.id);
  if (!issue) notFound();

  return (
    <>
      {/* SAFE: JSON-LD 구조화 데이터. ldJson 이 < 를 이스케이프해 스크립트를 닫을 수 없다 (lib/seo/issue-seo.tsx, 새 화면과 같은 것) */}
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: ldJson(issueGraph(issue)) }} />
      <IssueDetailClient initialData={issue} />
    </>
  );
}
