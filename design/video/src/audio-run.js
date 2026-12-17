const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const q = await b.newPage(); await q.goto('file://' + path.join(__dirname, 'edit.html')); const L = await q.evaluate(() => window.PLAN); await q.close();
  const ev = [];
  const home = JSON.parse(fs.readFileSync('clips/home.sound.json'));
  for (const e of home.log) { const c = (e.t - home.v0) / 1000; if (c < L.HOME[1] || c > L.HOME[2]) continue; ev.push({ ...e, t: L.HOME[0] + c - L.HOME[1] }); }
  /* interface sounds from the cabin takes, placed where each wall uses its clip */
  const takes = { cab2: JSON.parse(fs.readFileSync('clips/cab2.sound.json')), cab3: JSON.parse(fs.readFileSync('clips/cab3.sound.json')), cab4: JSON.parse(fs.readFileSync('clips/cab4.sound.json')) };
  /* the cover's lift and the switch play inside sound.js without going through WWPSound.play, so they were not logged: added at the clicks */
  takes.cab3.log.push({ n: 'guard_lift', t: takes.cab3.v0 + 3800 }, { n: 'toggle_on', t: takes.cab3.v0 + 4800 });
  for (const [name, tk] of Object.entries(takes)) for (const e of tk.log) {
    const c = (e.t - tk.v0) / 1000;
    let k = L.WALLS.findIndex(w => w[0] === name && c >= w[1] && c < w[2]);
    if (k >= 0) { ev.push({ ...e, t: L.WALL_AT[k] + c - L.WALLS[k][1] }); continue; }
    k = L.WALLS.findIndex(w => w[0] === name && c >= w[1] - .4 && c < w[1]);   // a key pressed just before a wall's shot starts
    if (k >= 0) ev.push({ ...e, t: L.WALL_AT[k] });
  }
  ev.sort((a, b) => a.t - b.t);
  console.log(ev.map(e => (e.n || 'room:' + e.room) + '@' + e.t.toFixed(2)).join(' '));
  const H0 = L.HOME[0], T = L.TOTAL, O = L.OLD;
  const P = { total: T, machFirst: 9, events: ev, cues: {
    swells: [[0, 2.8, 260, 900, -38, 1.3]],               // room air under the first line, nothing else
    drones: [[O[0][0] - .3, L.OLD_END + .1, .6, 1.4, -31], [L.MATCH[0], L.MATCH[1] + .05, .25, .2, -31]],   // the old site's low hum, and again for the old map
    bed: H0, tones: H0 - 2.4, ambIn: [H0 - .2, H0 + 5.3], mach: ev.find(e => e.room === 'window')?.t || H0 + 16, fade: [T - 2.2, T] } };
  /* each old page arrives with a real button click (tape deck, CC0), a different take each time, each one a little quieter */
  O.slice(1).forEach((o, i) => ev.push({ n: 'pushbtn', t: o[0], o: { db: -7 - i * 1.5 } }));
  ev.push({ n: 'pushbtn', t: L.MATCH[0], o: { db: -9 } });
  ev.sort((a, b) => a.t - b.t);
  const p = await b.newPage(); p.on('console', m => m.type() === 'error' && console.log('page:', m.text()));
  await p.goto('http://127.0.0.1:8765/audio.html');
  const r = await p.evaluate(P => window.renderSound(P), P); console.log('rendered', r);
  const parts = []; for (let i = 0; i < r.bytes; i += 4 << 20) parts.push(Buffer.from(await p.evaluate(([i, n]) => window.wavChunk(i, n), [i, 4 << 20]), 'base64'));
  fs.writeFileSync('audio.wav', Buffer.concat(parts)); console.log('wrote audio.wav'); await b.close();
})();
