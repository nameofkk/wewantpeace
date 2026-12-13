// 확대 캡처: node zoom.js <lang> <x> <y> <w> <h> <out>  (PC 760폭, 3배)
const { chromium } = require('playwright');
(async () => {
  const [k, x, y, w, h, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 760, height: 900 }, deviceScaleFactor: 3 });
  await p.goto('file://' + __dirname + `/weekly-letter.${k}.html`); await p.waitForTimeout(700);
  await p.screenshot({ path: out, clip: { x: +x, y: +y, width: +w, height: +h }, fullPage: true });
  await b.close();
})();
