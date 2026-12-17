import { notFound } from "next/navigation";
import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";
import { fetchCountryIssuesServer } from "@/lib/server/issues";
import { ORG_ID, SITE, WEBSITE_ID, ldJson } from "@/lib/seo/jsonld";
import { CountrySsr, countryNameEn } from "@/lib/seo/issue-seo";

// 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 같은 주소에서 새 디자인(디자인 시안 pages.html#country)으로 그린다 (지시문 5-1).
// 링크 미리보기·검색 제목은 page.tsx 의 generateMetadata 가 그대로 낸다. 구조화 데이터는 점수 말("Tension Index", KScore) 없이 여기서 낸다 (점수 숨김 결정 12/13).
// 12/17 검색 점검: 없는 나라 코드(zz 등)도 200 으로 나가던 것 → 404. 화면이 그려지기 전 HTML 에 그 나라 최근 이슈 목록을 넣는다
// (자바스크립트를 안 돌리는 AI 로봇용, 화면에는 안 보임. lib/seo/issue-seo.tsx).
// 꺼져 있으면 옛 페이지 그대로.
export default async function Layout({ children, params }: { children: React.ReactNode; params: { code: string } }) {
  const name = countryNameEn(params.code);
  if (!name) notFound();
  if (!V2_HOME) return children;
  const code = params.code.toUpperCase();
  const url = `${SITE}/issues/country/${code.toLowerCase()}`;
  const issues = await fetchCountryIssuesServer(code);
  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "CollectionPage",
        name: `${name}: live conflict tracker and weekly brief`,
        url,
        description: `What is happening in ${name} right now, checked against multiple independent sources. Free weekly email brief.`,
        inLanguage: "en",
        about: { "@type": "Place", name },
        isPartOf: { "@id": WEBSITE_ID },
        publisher: { "@id": ORG_ID },
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Home", item: SITE },
          { "@type": "ListItem", position: 2, name, item: url },
        ],
      },
    ],
  };
  return (
    <>
      {/* SAFE: JSON-LD 구조화 데이터. ldJson 이 < 를 이스케이프해 스크립트를 닫을 수 없다 */}
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: ldJson(jsonLd) }} />
      <CountrySsr name={name} issues={issues} />
      <V2Pages k="country" a={code} />
    </>
  );
}
