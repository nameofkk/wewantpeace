/**
 * 이슈 페이지를 검색 색인에 내보낼지 정하는 규칙 한 곳 (사이트맵·이슈 페이지 robots 가 같이 쓴다).
 *
 * 12/17 검색 점검: 이슈 2,000건 중 1,741건이 매체 한 곳뿐(제목·원문 링크 하나)이라
 * 구글이 내용이 얇은 페이지로 보고 대부분 "크롤링됨 - 색인 안 됨"으로 돌렸다. 얇은 페이지가 많으면 사이트 전체 평가도 깎인다.
 * 확인됨(서로 다른 매체 3곳) 또는 매체 2곳 이상인 이슈만 색인. 기준을 바꾸려면 MIN_SOURCES 만 고친다.
 */
export const MIN_SOURCES = 2;

export function isIndexableIssue(issue: { is_verified?: boolean | null; independent_sources?: number | null }): boolean {
  return Boolean(issue.is_verified) || (issue.independent_sources ?? 0) >= MIN_SOURCES;
}
