// 메일 시안 캡처: node shot.js <dsf>
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const D = +(process.argv[2] || 1);
  for (const k of ['en', 'ko']) for (const [nm, w, mob] of [['desk', 760, 0], ['phone', 390, 1]]) {
    const p = await b.newPage(mob ? { viewport: { width: w, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: D } : { viewport: { width: w, height: 900 }, deviceScaleFactor: D });
    await p.goto('file://' + __dirname + `/weekly-letter.${k}.html`); await p.waitForTimeout(700);
    await p.screenshot({ path: `shot-${k}-${nm}.png`, fullPage: true }); await p.close();
  }
  await b.close(); console.log('shot');
})();
