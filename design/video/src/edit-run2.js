// draws every frame of the edit and encodes it. usage: node edit-run.js [from] [to] [step]   (seconds; step>1 for a quick preview)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const DIR = __dirname, FPS = 30;
const from = +(process.argv[2] || 0), to = process.argv[3] ? +process.argv[3] : null, step = +(process.argv[4] || 1);
const OUT = path.join(DIR, (process.env.OUT || 'edit') + (step > 1 ? '-preview' : '-frames'));
(async () => {
  const counts = {}; for (const d of fs.readdirSync(path.join(DIR, 'frames'))) counts[d] = fs.readdirSync(path.join(DIR, 'frames', d)).length;
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.log('pageerror', e.message));
  await p.addInitScript(c => { window.COUNTS = c }, counts);
  await p.goto('file://' + path.join(DIR, process.env.PAGE || 'edit.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const total = await p.evaluate(() => window.TOTAL);
  const N = Math.round((to ?? total) * FPS);
  if (from === 0 && step === 1) fs.rmSync(OUT, { recursive: true, force: true });
  fs.mkdirSync(OUT, { recursive: true });
  const t0 = Date.now();
  for (let i = Math.round(from * FPS); i < N; i += step) {
    await p.evaluate(t => window.render(t), i / FPS);
    await p.screenshot({ path: path.join(OUT, String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 95 });
    if (i % 150 === 0) process.stdout.write(`  ${(i / FPS).toFixed(1)}s ${((Date.now() - t0) / 1000).toFixed(0)}s elapsed\r`);
  }
  console.log('\nframes done', ((Date.now() - t0) / 1000).toFixed(0) + 's');
  await b.close();
})();
