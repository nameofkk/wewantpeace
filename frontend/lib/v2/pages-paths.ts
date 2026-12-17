/**
 * 옛 (main) 틀 안에 있던 주소 중 새 디자인(디자인 시안 pages.html)으로 옮긴 것 (지시문 5-1).
 *
 * 첫 화면 전환 스위치(NEXT_PUBLIC_V2_HOME=1)가 켜지면 app/(main)/layout.tsx 가 이 주소들에서
 * 옛 틀(하단 탭·새 소식 띠·환영 창·설치 안내·아래 여백)을 그리지 않는다 (지시문 5-4: 옛 부품 은퇴).
 * 페이지를 하나 옮길 때마다 여기에 더한다.
 */
const PREFIXES = ["/api-docs", "/reports/weekly", "/upgrade"];
// 이슈 상세 /issues/{id} 와 나라 /issues/country/{code}. 토스 앱용 /issues/view·/issues/country-view 는 옛 틀 그대로
const PATTERNS = [/^\/issues\/country\/[^/]+\/?$/, /^\/issues\/(?!view\/?$|country-view\/?$|country\/?$)[^/]+\/?$/];

export function v2OwnsPage(path: string | null): boolean {
  if (!path) return false;
  return PREFIXES.some((p) => path === p || path.startsWith(p + "/")) || PATTERNS.some((r) => r.test(path));
}
