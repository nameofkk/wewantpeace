// 지구본의 모양을 정하는 값. 디자인 세션은 이 파일과 theme.css 만 고치면 된다.
// 색 이름과 값은 docs/DESIGN_GUIDE.md 2장과 같다. 빨강·초록은 '변화의 방향'에만 쓴다.
window.WWP_THEME = {
  colors: {
    worse: '#ff6b57', // 나빠진 변화
    ease: '#5fd39a', // 나아진 변화
    flat: '#e9eef5', // 방향 없음, 확인 전 링
    follow: '#e9eef5', // 팔로우한 나라 바깥 링
  },

  // 햇빛: 'view' = /v2 캐빈 창처럼 보는 쪽이 늘 낮, 'real' = 지금 이 시각의 실제 해 위치(밤 쪽은 도시 불빛)
  sun: 'view',
  sunView: [-0.62, 0.36, 0.7], // 'view' 일 때 빛 방향(왼쪽 위 앞)

  tilt: 0.38, // 평소 기울기(라디안). 0.38 = 북반구가 조금 더 보임
  tiltMin: -0.5, // 핀으로 돌릴 때 기울기 한계(남쪽)
  tiltMax: 0.75, // (북쪽)
  spinSpeed: 0.035, // 초당 회전(라디안). 0 이면 멈춤
  tourSec: 12, // 소식 하나를 보여 주는 시간
  focusSec: 1.6, // 다음 핀으로 돌아가는 데 걸리는 시간
  idleResumeSec: 6, // 손으로 돌린 뒤 다시 자동으로 돌기까지
  tourSize: 12, // 돌아가며 보여 줄 소식 수

  globe: {
    fill: 0.94, // 지구(대기 포함)가 자기 자리의 짧은 변에서 차지하는 비율
    cardOverlap: 22, // 지구 아래쪽이 소식 카드 뒤로 들어가는 정도(px)
    wideRatio: 1.25, // 창의 가로/세로가 이보다 크면 지구는 왼쪽, 카드는 오른쪽
    wideSplit: 0.52, // 넓은 창에서 지구가 차지하는 가로 비율
    clouds: true,
    atmosphere: true,
    stars: 0, // 투명 창이라 기본은 별 없음. 'panel' 배경을 쓰면 600 정도
  },

  pin: {
    ring: 0.2, // 바닥 링 지름(지구 반지름 2.9 기준)
    stem: 0.007,
    head: 0.028,
    minH: 0.12, // 확인된 핀의 최소 높이
    maxH: 0.42, // 매체 수가 sourcesForMax 이상일 때 높이
    sourcesForMax: 25,
    levelScale: [0.9, 1, 1.1, 1.25], // 관심·주의·경계·심각 순서로 머리 크기 배율
    followRing: 0.32,
    hit: 0.14, // 마우스로 집는 범위
  },

  ripple: { size: 0.55, sec: 1.6 }, // 새 소식이 들어올 때 퍼지는 물결
  glow: { size: 0.42, period: 2.4 }, // 지금 보여 주는 핀의 반짝임

  maxFps: 30,
  fov: 30,
};
