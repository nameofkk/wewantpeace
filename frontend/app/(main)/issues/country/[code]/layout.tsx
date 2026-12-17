import { V2_HOME } from "@/lib/v2-home";
import { V2Pages } from "@/components/v2/V2Pages";

const SITE_URL = "https://www.wewantpeace.live";

function nameOf(code: string): string {
  try {
    return new Intl.DisplayNames(["en"], { type: "region" }).of(code) || code;
  } catch {
    return code;
  }
}

// 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 같은 주소에서 새 디자인(디자인 시안 pages.html#country)으로 그린다 (지시문 5-1).
// 링크 미리보기·검색 제목은 page.tsx 의 generateMetadata 가 그대로 낸다. 구조화 데이터는 점수 말("Tension Index", KScore) 없이 여기서 낸다 (점수 숨김 결정 12/13).
// 꺼져 있으면 옛 페이지 그대로.
export default function Layout({ children, params }: { children: React.ReactNode; params: { code: string } }) {
  if (!V2_HOME) return children;
  const code = params.code.toUpperCase();
  const name = nameOf(code);
  const url = `${SITE_URL}/issues/country/${code.toLowerCase()}`;
  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "WebPage",
        name: `${name}: live conflict tracker and weekly brief`,
        url,
        description: `What is happening in ${name} right now, checked against multiple independent sources. Free weekly email brief.`,
        inLanguage: ["en"],
        about: { "@type": "Place", name },
        isPartOf: { "@id": `${SITE_URL}/#website` },
        publisher: { "@id": `${SITE_URL}/#organization` },
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Home", item: SITE_URL },
          { "@type": "ListItem", position: 2, name, item: url },
        ],
      },
    ],
  };
  return (
    <>
      {/* SAFE: JSON-LD 구조화 데이터. JSON.stringify로 직렬화되어 XSS 불가 */}
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <V2Pages k="country" a={code} />
    </>
  );
}
