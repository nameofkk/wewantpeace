// builds the timing for the sixth cut from plan6.js and renders the music through site/audio6.html
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
global.window = {}; require('./plan6.js'); const SEG = window.PLAN6.SEG, TOTAL = SEG[SEG.length - 1].t1;
const take = n => { const f = `clips/${n}.sound.json`; return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f)) : null };
const ev = [], wh = [], reveals = [];
const fromTake = (clip, ci, t0, a, b, db, extra = []) => {
  const tk = take(clip); if (!tk) return;
  for (const e of [...(tk.log || []), ...extra.map(([n, c]) => ({ n, t: tk.v0 + c * 1000 }))]) {
    if (!e.n || e.room) continue; const loc = (e.t - tk.v0) / 1000 - ci;
    if (loc >= a && loc < b) ev.push({ n: e.n, t: t0 + loc, o: { db } });
  }
};
const lifts = [];
for (const s of SEG) {
  const len = s.t1 - s.t0;
  if (s.k === 'rv2') { reveals.push(s.t0 + s.S1 + .75); lifts.push(s.t0 + s.S1 + .75) }
  if (s.k === 'flip') lifts.push(Math.round((s.t0 + s.F + .42) / window.PLAN6.B) * window.PLAN6.B);
  if (s.t1 < TOTAL - .01) wh.push([s.t1, -27, 1]);
}
ev.sort((a, b) => a.t - b.t);
const end = SEG.find(s => s.k === 'end2'), go = SEG[1].t0, nameAt = end.t0 + 1.6;
const P = { musicOnly: !!process.env.MUSIC_ONLY, total: TOTAL, B: window.PLAN6.B, lifts, sec: { win: 2.9, title: 3.5, go, end: end.t0 }, events: ev, whooshes: wh, reveals,
  bells: [[nameAt + .05, 880, -22], [nameAt + .38, 1174.66, -25], [nameAt + .86, 1479.98, -33]] };
console.log('total', TOTAL.toFixed(2), 'reveals', reveals.map(x => x.toFixed(2)).join(' '));
console.log(ev.map(e => e.n + '@' + e.t.toFixed(2)).join(' '));
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); p.on('console', m => m.type() === 'error' && console.log('page:', m.text()));
  await p.goto('http://127.0.0.1:8765/audio6.html');
  const r = await p.evaluate(P => window.renderSound(P), P); console.log('rendered', r);
  const parts = []; for (let i = 0; i < r.bytes; i += 4 << 20) parts.push(Buffer.from(await p.evaluate(([i, n]) => window.wavChunk(i, n), [i, 4 << 20]), 'base64'));
  const OUTW = process.env.MUSIC_ONLY ? 'audio6m.wav' : 'audio6.wav'; fs.writeFileSync(OUTW, Buffer.concat(parts)); console.log('wrote', OUTW); await b.close();
})();
