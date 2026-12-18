// builds the event list for the fourth cut and renders audio4.wav through site/audio4.html
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const q = await b.newPage(); await q.goto('file://' + path.join(__dirname, 'edit4.html')); const L = await q.evaluate(() => window.PLAN); await q.close();
  const takes = {};
  for (const n of ['cab2', 'cab3', 'cab4', 'war', 'lay', 'tm', 'tab', 'tour', 'home']) { const f = `clips/${n}.sound.json`; if (fs.existsSync(f)) takes[n] = JSON.parse(fs.readFileSync(f)); }
  // the cover's lift and the switch play inside sound.js without going through WWPSound.play, so they were not logged
  takes.cab3.log.push({ n: 'guard_lift', t: takes.cab3.v0 + 3800 }, { n: 'toggle_on', t: takes.cab3.v0 + 4800 });
  const ev = [];
  for (const s of L.SH) {
    if (s.k !== 'shot' || !takes[s.clip]) continue;
    const tk = takes[s.clip], len = s.t1 - s.t0;
    for (const e of tk.log || []) {
      if (!e.n || e.room) continue;
      const c = (e.t - tk.v0) / 1000;
      if (c >= s.ci - .05 && c < s.ci + len) ev.push({ n: e.n, t: s.t0 + Math.max(0, c - s.ci), o: { db: s.mont ? -8 : 2 } });
    }
  }
  // a quiet tick on every montage cut, a pass of air on every zoom and push
  const wh = [];
  L.SH.forEach(s => { if (s.tin === 'zoom') wh.push([s.t0, -24, 0]); if (s.tin === 'push' || s.tin === 'up') wh.push([s.t0, -26, 1]); if (s.k === 'ba') wh.push([s.t0 + (s.w0 + s.w1) / 2, -23, 1]); });
  L.SH.filter(s => s.mont).forEach(s => ev.push({ n: 'key', t: s.t0, o: { db: -10 } }));
  ev.sort((a, b) => a.t - b.t);
  console.log(ev.map(e => e.n + '@' + e.t.toFixed(2)).join(' '));
  const P = { total: L.TOTAL, sec: L.SEC, events: ev, whooshes: wh, bells: [[L.SEC.out + .35, 880, -20], [L.SEC.out + .62, 659.25, -23], [L.SEC.out + 1.1, 1318.5, -30]] };
  const p = await b.newPage(); p.on('console', m => m.type() === 'error' && console.log('page:', m.text()));
  await p.goto('http://127.0.0.1:8765/audio4.html');
  const r = await p.evaluate(P => window.renderSound(P), P); console.log('rendered', r);
  const parts = []; for (let i = 0; i < r.bytes; i += 4 << 20) parts.push(Buffer.from(await p.evaluate(([i, n]) => window.wavChunk(i, n), [i, 4 << 20]), 'base64'));
  fs.writeFileSync('audio4.wav', Buffer.concat(parts)); console.log('wrote audio4.wav'); await b.close();
})();
