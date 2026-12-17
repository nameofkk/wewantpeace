// Frame-exact recorder on top of vt-init.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const DIR = __dirname;
const ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'];

async function open(o) {
  const b = await chromium.launch({ args: ARGS });
  const ctxOpt = o.mobile ? { viewport: { width: o.w, height: o.h }, deviceScaleFactor: o.dsf || 3, isMobile: true, hasTouch: true } : { viewport: { width: o.w, height: o.h }, deviceScaleFactor: o.dsf || 1 };
  if (o.ua) ctxOpt.userAgent = o.ua;
  const ctx = await b.newContext(ctxOpt);
  if (o.cookies) await ctx.addCookies(o.cookies);
  const p = await ctx.newPage();
  p.on('pageerror', e => console.log('  pageerror:', e.message.slice(0, 160)));
  p.on('console', m => { if (m.type() === 'error' && /^vt /.test(m.text())) console.log('  ', m.text().slice(0, 200)) });
  if (o.init) for (const s of [].concat(o.init)) await p.addInitScript(s);
  if (o.virtual !== false) await p.addInitScript({ path: path.join(DIR, 'vt-init.js') });
  if (o.routes) for (const [pat, fn] of o.routes) await p.route(pat, fn);
  await p.goto(o.url, { waitUntil: o.waitUntil || 'load', timeout: 90000 }).catch(e => console.log('  goto:', e.message.slice(0, 100)));
  const R = { b, ctx, p, t: 0, marks: [],
    adv: ms => p.evaluate(ms => window.__vt.advance(ms), ms),
    // let the page settle: virtual time in coarse steps while real loads finish
    async warm(sec, step = 100, realPause = 30) { for (let t = 0; t < sec * 1000; t += step) { await R.adv(step); if (realPause) await p.waitForTimeout(realPause) } },
    // record `sec` seconds at `fps`; act(t, i) runs before each frame is drawn (t = seconds into the shot)
    async shot(name, sec, act, fps = 30, quality = 95) {
      const out = path.join(DIR, 'frames', name); fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
      const N = Math.round(sec * fps), t0 = Date.now(); R.v0 = await p.evaluate(() => window.__vt.now);
      for (let i = 0; i < N; i++) {
        const t = i / fps;
        if (act) await act(t, i);
        await R.adv(1000 / fps);
        await p.screenshot({ path: path.join(out, String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality, animations: 'allow', caret: 'initial' });
        if (i % 30 === 29) process.stdout.write(`  ${name} ${i + 1}/${N} ${((Date.now() - t0) / (i + 1)).toFixed(0)}ms/f\r`);
      }
      console.log(`  ${name}: ${N} frames in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
      execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', path.join(out, '%05d.jpg'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', path.join(DIR, 'clips', name + '.mp4')]);
      return out;
    },
    mark(kind, what, t) { R.marks.push({ kind, what, t }) },
    close: () => b.close() };
  fs.mkdirSync(path.join(DIR, 'clips'), { recursive: true });
  return R;
}
module.exports = { open, DIR };
