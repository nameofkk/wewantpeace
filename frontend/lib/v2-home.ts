/**
 * 전환 스위치: 루트 주소(/)에 새 화면(/v2)을 보여 줄지.
 *
 * 빌드할 때 NEXT_PUBLIC_V2_HOME=1 이면 켜진다 (Railway frontend 서비스 변수 + infra/Dockerfile.frontend ARG).
 * 기본은 꺼짐: 지금처럼 / 는 /home 또는 /onboarding 으로 간다.
 * 켜면: / 는 주소를 그대로 둔 채 /v2 화면을 보여 주고(middleware rewrite), /v2 의 검색 제외(noindex)도 풀린다.
 * 전환 배포 때 변수 하나만 바꾸면 되도록 미리 넣어 둔 것 (12/13 코디네이터 요청).
 */
export const V2_HOME = process.env.NEXT_PUBLIC_V2_HOME === "1";
