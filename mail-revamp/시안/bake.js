// 편지 부품을 2배 해상도 투명 PNG로 굽는다: node bake.js
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const lang of ['en', 'ko']) {
    const p = await b.newPage({ viewport: { width: 700, height: 2400 }, deviceScaleFactor: 2 });
    await p.goto('file://' + __dirname + '/assets.html?lang=' + lang);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(1500);
    for (const id of ['strip', 'env', 'dear', 'photo', 'postcard', 'polaIL', 'printTX', 'graph', 'stampv', 'sign', 'ps']) {
      await p.locator('#' + id).screenshot({ path: `img/${id}.${lang}.png`, omitBackground: true });
    }
    await p.close();
  }
  await b.close(); console.log('baked');
})();
