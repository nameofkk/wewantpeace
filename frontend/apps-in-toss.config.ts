import { defineConfig } from '@apps-in-toss/web-framework/config';

// 토스 미니앱(앱인토스) 설정. SDK 3.x 부터 granite.config.ts 대신 이 파일을 읽는다.
// 토스 서버가 웹 묶음은 SDK 3.1 이상만 받는다 (2026-12-18 업로드 거절 사유).
// 앱 이름·아이콘은 이제 설정 파일이 아니라 토스 콘솔 > 앱 정보에서 정한다.
// 웹 빌드(next build)는 build-toss.sh 가 먼저 돌리고, ait build 는 webBundleDir 을 그대로 묶기만 한다.
export default defineConfig({
  appName: 'wewantpeace',
  // 토스 내비게이션 바의 뒤로가기는 끈다: 캐빈은 창마다 자기 Back 이 있어서 둘이 같이 보이면 반려된다
  // (2026-03-28 반려·노출 중단 사유 1). 휴대폰 뒤로가기는 캐빈 주소의 # 기록으로 창을 닫는다.
  navigationBar: {
    withBackButton: false,
    withHomeButton: false,
  },
  // 캐빈은 화면 전체가 고정된 한 장이라 바깥 스크롤이 없다. 지구본을 아래로 끌다가 새로고침되거나
  // 화면 전체가 출렁이지 않게 당겨서 새로고침·튕김을 끈다. 안쪽 표·목록 스크롤은 그대로다.
  webView: {
    pullToRefreshEnabled: false,
    bounces: false,
    overScrollMode: 'never',
  },
  permissions: [],
  webBundleDir: '.next-toss',
});
