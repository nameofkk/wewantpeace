import { defineConfig } from '@apps-in-toss/web-framework/config';

export default defineConfig({
  appName: 'wewantpeace',
  brand: {
    displayName: '위원트피스',
    primaryColor: '#1A1A2E',
    // NOTE: 로고 미표시 시 토스 콘솔 > 앱 정보에서 이미지 우클릭 → 링크 복사한 URL로 교체
    icon: 'https://www.wewantpeace.live/toss-logo.png',
  },
  web: {
    host: 'localhost',
    port: 3000,
    commands: {
      dev: 'next dev',
      build: 'next build',
    },
  },
  webViewProps: {
    type: 'partner',
  },
  // 토스 내비게이션 바의 뒤로가기는 끈다: 캐빈은 창마다 자기 Back 이 있어서 둘이 같이 보이면 반려된다
  // (2026-03-28 반려·노출 중단 사유 1). 휴대폰 뒤로가기는 캐빈 주소의 # 기록으로 창을 닫는다.
  navigationBar: {
    withBackButton: false,
    withHomeButton: false,
  },
  permissions: [],
  outdir: '.next-toss',
});
