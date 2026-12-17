// 옛 사이트(운영 중) 보기만 녹화: 클릭·입력·가입 없음. 첫 방문 팝업은 내 브라우저 저장값으로만 건너뜀
const { open } = require('./rec');
const SKIP = () => { try { localStorage.setItem('onboarding_done', 'true'); localStorage.setItem('wwp_welcome_seen', String(Date.now())); localStorage.setItem('fomo_banner_dismissed', '1'); localStorage.setItem('heatmap_discovered', '1') } catch (e) {} };
const LIST = (process.env.ONLY || 'landing,home,tension,feed,map').split(',');
(async () => {
  for (const name of LIST) {
    const fresh = name === 'landing';
    const R = await open({ url: 'https://www.wewantpeace.live' + (fresh ? '/' : '/' + name), w: 1920, h: 1080, dsf: +(process.env.DSF || 1), waitUntil: 'domcontentloaded',
      cookies: fresh ? null : [{ name: 'onboarding_done', value: 'true', domain: 'www.wewantpeace.live', path: '/' }], init: fresh ? [] : [SKIP] });
    // real time for the data to arrive, virtual time for the page's own timers
    for (let i = 0; i < 40; i++) { await R.adv(100); await R.p.waitForTimeout(150) }
    await R.shot((process.env.PFX || 'old-') + name, fresh ? 4.5 : 3.5, null, 30);
    await R.close();
  }
})();
