/**
 * 이슈 페이지(/issues/{id})의 검색용 글: 설명 문장, 구조화 데이터(JSON-LD), 스크립트 없이 읽는 로봇용 본문.
 *
 * 12/17 검색 점검에서 고친 것
 * - 발행 시각이 미래로 찍히던 것(일부 매체 시간대 오류) → 지금 시각을 넘지 않게
 * - 설명 "1 reports." 문법, 발행처 로고가 옛 눈 로고(logo-eye.png) → 새 앱 아이콘
 * - <noscript> 안에만 있던 제목·출처 → 화면에는 안 보이고 HTML 에는 있는 블록(wwp-ssr).
 *   ChatGPT·Claude·Perplexity 로봇은 자바스크립트를 안 돌려서 화면이 그려지기 전 HTML 만 읽는다.
 *   새 디자인이 그려지면(#wwpPages 안에 내용이 생기면) 블록을 없애 화면 낭독기에 두 번 읽히지 않게 한다.
 */
import type React from "react";
import type { CountryIssue, IssueServer } from "@/lib/server/issues";
import { LOGO_URL, ORG_ID, SITE, clampToNow } from "./jsonld";

type Issue = IssueServer;

type Source = { name: string; url: string; title: string; time?: string };

/** 매체마다 첫 보도 하나 (화면과 같은 규칙: 같은 매체는 한 번만) */
export function issueSources(issue: Issue, max = 12): Source[] {
  const seen = new Set<string>();
  const out: Source[] = [];
  for (const e of issue.events || []) {
    if (!e.source_name || !e.source_url || seen.has(e.source_name)) continue;
    seen.add(e.source_name);
    out.push({ name: e.source_name, url: e.source_url, title: e.title, time: e.event_time });
    if (out.length >= max) break;
  }
  return out;
}

export function outletCount(issue: Issue): number {
  if (typeof issue.independent_sources === "number") return issue.independent_sources;
  return new Set((issue.events || []).map((e) => e.source_name).filter(Boolean)).size;
}

function placeOf(issue: Issue): string | null {
  if (issue.place_label) return issue.place_label;
  if (!issue.country_code) return null;
  try {
    return new Intl.DisplayNames(["en"], { type: "region" }).of(issue.country_code.toUpperCase()) || null;
  } catch {
    return null;
  }
}

/** "Kharkiv, Ukraine" → "Ukraine" (장소 표기 규칙 "도시, 나라", PR #49) */
const countryPart = (place: string) => {
  const parts = place.split(", ");
  return parts[parts.length - 1];
};

const plural = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`;

/** 검색 결과·링크 미리보기 설명 (영어). 화면에 있는 사실만 */
export function issueDescriptionEn(issue: Issue): string {
  const n = outletCount(issue);
  const names = issueSources(issue, 3).map((s) => s.name);
  const place = placeOf(issue);
  const list = names.length > 1 ? `${names.slice(0, -1).join(", ")} and ${names[names.length - 1]}` : names[0];
  const who =
    n <= 1
      ? `Reported by one outlet so far${list ? `: ${list}` : ""}.`
      : `Reported by ${n} independent outlets${list ? `, including ${list}` : ""}.`;
  const status = issue.is_verified ? "Marked verified." : "Not yet verified.";
  return `${place ? `${place}. ` : ""}${who} ${status} Each outlet is listed with its report time and a link to the original.`;
}

export function issueDescriptionKo(issue: Issue): string {
  const n = outletCount(issue);
  const who = n <= 1 ? "아직 매체 한 곳만 보도." : `서로 다른 매체 ${n}곳이 보도.`;
  const status = issue.is_verified ? "확인됨." : "아직 확인 전.";
  return `${who} ${status} 매체마다 보도 시각과 원문 링크를 보여 줍니다. 위원트피스 실시간 세계 분쟁 트래커.`;
}

export function issueGraph(issue: Issue) {
  const now = new Date();
  const pageUrl = `${SITE}/issues/${issue.id}`;
  const headline = issue.title || issue.title_ko || "Conflict update";
  const published = clampToNow(issue.first_event_at, now);
  const modified = clampToNow(issue.last_event_at, now) || published;
  const place = placeOf(issue);
  const cc = issue.country_code?.toLowerCase();
  return {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "NewsArticle",
        headline: headline.slice(0, 110),
        datePublished: published,
        dateModified: modified && published && modified < published ? published : modified,
        description: issueDescriptionEn(issue),
        url: pageUrl,
        mainEntityOfPage: pageUrl,
        inLanguage: "en",
        ...(place && { contentLocation: { "@type": "Place", name: place } }),
        author: { "@type": "Organization", "@id": ORG_ID, name: "WeWantPeace", url: SITE },
        publisher: {
          "@type": "Organization",
          "@id": ORG_ID,
          name: "WeWantPeace",
          url: SITE,
          logo: { "@type": "ImageObject", url: LOGO_URL, width: 512, height: 512 },
        },
        image: [`${pageUrl}/og`],
        isAccessibleForFree: true,
        // 이 페이지가 근거로 삼은 원문들 (AI 답변이 출처를 따라가게)
        citation: issueSources(issue, 8).map((s) => ({
          "@type": "NewsArticle",
          headline: s.title,
          url: s.url,
          publisher: { "@type": "Organization", name: s.name },
        })),
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Home", item: SITE },
          ...(cc && place
            ? [{ "@type": "ListItem", position: 2, name: countryPart(place), item: `${SITE}/issues/country/${cc}` }]
            : []),
          { "@type": "ListItem", position: cc && place ? 3 : 2, name: headline, item: pageUrl },
        ],
      },
    ],
  };
}

/** 화면 밖 글을 담는 블록의 모양: 눈에 안 보이고 자리도 안 차지함 (화면 낭독기·로봇은 읽음) */
export const SR_ONLY: React.CSSProperties = {
  position: "absolute",
  width: 1,
  height: 1,
  padding: 0,
  margin: -1,
  overflow: "hidden",
  clip: "rect(0 0 0 0)",
  whiteSpace: "nowrap",
  border: 0,
};

/** 새 디자인이 그려지면 로봇용 블록을 없앤다 */
export const SSR_HIDE_CSS = "html:has(#wwpPages > *) .wwp-ssr{display:none!important}";

const fmt = (iso?: string) => {
  const t = clampToNow(iso);
  return t ? `${t.slice(0, 10)} ${t.slice(11, 16)} UTC` : "";
};

export function IssueSsr({ issue }: { issue: Issue }) {
  const headline = issue.title || issue.title_ko || "Conflict update";
  const place = placeOf(issue);
  const n = outletCount(issue);
  const cc = issue.country_code?.toLowerCase();
  return (
    <div className="wwp-ssr" style={SR_ONLY}>
      {/* SAFE: 고정 CSS 상수. 글자로 넣으면 > 가 &gt; 로 바뀌어 선택자가 깨진다 */}
      <style dangerouslySetInnerHTML={{ __html: SSR_HIDE_CSS }} />
      <article>
        <h1>{headline}</h1>
        <p>
          {[place, `Reported by ${plural(n, "independent outlet", "independent outlets")}`, issue.is_verified ? "Verified" : null]
            .filter(Boolean)
            .join(" · ")}
        </p>
        <p>
          First reported {fmt(issue.first_event_at)}. Last update {fmt(issue.last_event_at)}.
        </p>
        <h2>Who reported it</h2>
        <ul>
          {issueSources(issue).map((s) => (
            <li key={s.name}>
              <a href={s.url} rel="noopener nofollow">
                {s.name}: {s.title}
              </a>{" "}
              {fmt(s.time)}
            </li>
          ))}
        </ul>
        <p>
          A change is marked verified when three independent outlets report it.{" "}
          {cc && place ? (
            <a href={`/issues/country/${cc}`}>More from {countryPart(place)}</a>
          ) : null}{" "}
          <a href="/">Live war map and conflict tracker</a>
        </p>
      </article>
    </div>
  );
}

/** 나라 코드가 진짜 나라·지역인지 (zz, qq 같은 주소는 404). 영어 이름도 같이 돌려준다 */
export function countryNameEn(code: string): string | null {
  if (!/^[A-Za-z]{2}$/.test(code)) return null;
  const cc = code.toUpperCase();
  try {
    const name = new Intl.DisplayNames(["en"], { type: "region" }).of(cc);
    if (!name || name === cc || name === "Unknown Region") return null;
    return name;
  } catch {
    return null;
  }
}

export function CountrySsr({ name, issues }: { name: string; issues: CountryIssue[] }) {
  // 확인됨·매체 많은 것 먼저, 그다음 최근 순. 화면(나라 파일)과 같은 사실만
  const list = [...issues]
    .filter((i) => i.topic !== "unknown")
    .sort(
      (a, b) =>
        Number(b.is_verified) - Number(a.is_verified) ||
        (b.independent_sources ?? 0) - (a.independent_sources ?? 0) ||
        (b.last_event_at || "").localeCompare(a.last_event_at || ""),
    )
    .slice(0, 15);
  return (
    <div className="wwp-ssr" style={SR_ONLY}>
      {/* SAFE: 고정 CSS 상수 (위와 같음) */}
      <style dangerouslySetInnerHTML={{ __html: SSR_HIDE_CSS }} />
      <article>
        <h1>{name}: live conflict tracker</h1>
        <p>
          What changed in {name} in the last 48 hours, and which outlets reported it. A change is marked verified when
          three independent outlets report it.
        </p>
        {list.length ? (
          <ul>
            {list.map((i) => (
              <li key={i.id}>
                <a href={`/issues/${i.id}`}>{i.title}</a>{" "}
                {[
                  i.place_label,
                  plural(i.independent_sources ?? 1, "outlet", "outlets"),
                  i.is_verified ? "verified" : null,
                  fmt(i.last_event_at),
                ]
                  .filter(Boolean)
                  .join(" · ")}
              </li>
            ))}
          </ul>
        ) : (
          <p>No changes reported for {name} in the last 48 hours.</p>
        )}
        <p>
          <a href="/brief">Get a weekly email brief about {name}</a> · <a href="/">Live war map and conflict tracker</a>
        </p>
      </article>
    </div>
  );
}
