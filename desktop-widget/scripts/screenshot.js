// 예시 데이터로 위젯 화면을 찍는다(디자인 확인용). 실행: node scripts/screenshot.js [저장 폴더]
// Playwright 가 설치돼 있어야 한다(npx playwright install chromium).
'use strict';

const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.join(__dirname, '..', 'renderer');
const OUT = path.resolve(process.argv[2] || path.join(__dirname, '..', 'shots'));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png' };

function serve() {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      const p = path.normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname)).replace(/^([/\\])+/, '');
      const file = path.join(ROOT, p || 'index.html');
      if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
        res.writeHead(404);
        return res.end();
      }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
      fs.createReadStream(file).pipe(res);
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv));
  });
}

const SHOTS = [
  { name: 'ko-default', size: [380, 480], q: 'lang=ko' },
  { name: 'en-default', size: [380, 480], q: 'lang=en' },
  { name: 'ko-new-story', size: [380, 480], q: 'lang=ko&new=UA' },
  { name: 'ko-wide', size: [640, 420], q: 'lang=ko&focus=IL' },
  { name: 'ko-small', size: [260, 300], q: 'lang=ko' },
  { name: 'ko-settings', size: [380, 480], q: 'lang=ko&settings=1' },
  { name: 'ko-offline', size: [380, 480], q: 'lang=ko&offline=1' },
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const srv = await serve();
  const base = `http://127.0.0.1:${srv.address().port}/index.html`;
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const errors = [];
  for (const s of SHOTS) {
    const page = await browser.newPage({ viewport: { width: s.size[0], height: s.size[1] }, deviceScaleFactor: 2 });
    page.on('pageerror', (e) => errors.push(`${s.name}: ${e.message}`));
    page.on('console', (m) => m.type() === 'error' && errors.push(`${s.name}: ${m.text()}`));
    await page.goto(`${base}?${s.q}`);
    await page.waitForFunction(() => document.querySelector('#globe').style.visibility === 'visible', null, { timeout: 30000 });
    await page.waitForTimeout(2500);
    await page.mouse.move(s.size[0] / 2, 4); // 위쪽 띠가 보이게
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(OUT, `${s.name}.png`), omitBackground: true });
    await page.close();
  }
  await browser.close();
  srv.close();
  if (errors.length) {
    console.error(errors.join('\n'));
    process.exit(1);
  }
  console.log(`saved ${SHOTS.length} screenshots to ${OUT}`);
})();
