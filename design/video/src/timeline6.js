/* Sixth cut. Faster, and the change is drawn instead of boxed.
   Each before/after chapter: a white line draws round the old part and a short leader writes its name; a scan line turns the old
   page into a blueprint, the blueprint is redrawn as the new page, a second scan fills the new page in; then the line moves to
   each new part and names it. No cards behind the words, no sound effects, no flashes. Chapters move on with one short push. */
const $ = s => document.querySelector(s);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, u) => a + (b - a) * u;
const out3 = u => 1 - Math.pow(1 - clamp(u), 3);
const out5 = u => 1 - Math.pow(1 - clamp(u), 5);
const io = u => (u = clamp(u), u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const sine = u => (1 - Math.cos(Math.PI * clamp(u))) / 2;
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const lr = (a, b, u) => a.map((v, i) => lerp(v, b[i], u));
const FPS = 30, COUNTS = window.COUNTS || {};
const pad = n => String(n).padStart(5, '0');
const fr = (clip, cs) => { const n = COUNTS[clip] || 1; return `frames/${clip}/${pad(clamp(Math.round(cs * FPS), 0, n - 1))}.jpg` };
const waits = [];
const img = (el, src) => { if (el.dataset.s !== src) { el.dataset.s = src; el.src = src; waits.push(el.decode().catch(() => { })) } };
const words1 = s => s.split(' ').map((w, i) => (i ? '<span class="w"> </span>' : '') + `<span class="w">${w}</span>`).join('');
// a '|' in a note is a line break chosen by hand, so no line ends on a single word
const words = s => s.split('|').map(words1).join('<br>');
const lines = s => s.split('|').map(x => `<div>${x}</div>`).join('');
const rise = (el, local, at, step = .045, dur = .42, dy = 22) => {
  let i = 0; for (const w of el.querySelectorAll('.w')) { if (w.textContent === ' ') continue; const e = out5((local - at - i * step) / dur); w.style.opacity = e.toFixed(3); w.style.transform = `translateY(${((1 - e) * dy).toFixed(1)}px)`; i++ }
};
/* an image showing the source rect c = [x, y, w] (16:9) inside a box of width W */
const place = (im, c, W) => { const K = W / c[2]; im.style.width = (1920 * K) + 'px'; im.style.height = (1080 * K) + 'px'; im.style.transform = `translate(${(-c[0] * K).toFixed(2)}px,${(-c[1] * K).toFixed(2)}px)`; return K };
const box = (el, r) => { el.style.left = r[0] + 'px'; el.style.top = r[1] + 'px'; el.style.width = r[2] + 'px'; el.style.height = r[3] + 'px' };
const F = [0, 0, 1920];
const PB = [64, 262, 864, 486], PA = [992, 262, 864, 486], FULL = [0, 0, 1920, 1080];

/* ---- the plan ---- crops are [x, y, width] of the 1920x1080 recording; marks are [x, y, w, h] in the same space */
const D = window.PLAN6 || {};
const SEG = D.SEG;
const TOTAL = SEG[SEG.length - 1].t1;

/* film grain */
{ const g = $('#gr'), x = g.getContext('2d'), id = x.createImageData(g.width, g.height); let s = 7;
  for (let i = 0; i < id.data.length; i += 4) { s = s * 16807 % 2147483647; const v = (s / 2147483647) * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255 }
  x.putImageData(id, 0, 0) }

/* build each segment's layer once */
const L = $('#layers');
for (const s of SEG) {
  const n = document.createElement('div'); n.className = 'slot'; n.style.display = 'none'; s.n = n; L.appendChild(n);
  if (s.k === 'open') n.innerHTML = `<div id="op"><img id="opi"><div class="scr"></div><p id="opt">${words(s.title)}</p><div id="opk"></div></div>`;
  if (s.k === 'ch') n.innerHTML = `<p class="ttl">${s.title}</p><p class="lab b"><i></i>Before</p><p class="lab a"><i></i>After</p>
    <div class="pane b"><img><div class="mk"></div></div><div class="pane a"><img><div class="mk"></div></div>
    <p class="say b">${words(s.bt)}</p><p class="say a">${words(s.at)}</p><div class="scr"></div><p class="cap">${words(s.cap)}</p>`;
  if (s.k === 'rv') { n.classList.add('ch2'); n.innerHTML = `<div class="fl b"><img></div><div class="fl a"><img></div><div class="lift"><img></div><div class="spot"></div><div class="ring b"></div><div class="ring a"></div>
    <div class="tsc"></div><p class="ttl">${s.title}</p><span class="chip2 b">Before</span><span class="chip2 a">After</span>
    <p class="note b">${words(s.bt)}</p>${(s.marks || []).map(m => `<p class="note a">${words(m.t)}</p>`).join('')}`; }
  if (s.k === 'rv2') { n.classList.add('ch2'); n.innerHTML = `<div class="v o"><img></div><div class="v n"><img></div>
    <div class="bp"><div class="grid"></div><div class="ink"><img class="eo"><img class="en"><div class="tint"></div></div></div><div class="scan"></div>
    <svg class="ann" viewBox="0 0 1920 1080" width="1920" height="1080"><path class="dim" fill-rule="evenodd"/><path class="tr0" pathLength="1"/><path class="tr" pathLength="1"/><path class="ld0" pathLength="1"/><path class="ld" pathLength="1"/><circle class="dot" r="6"/></svg>
    <div class="cap2 b">${lines(s.bt)}</div>${s.notes.map(m => `<div class="cap2 a">${lines(m.t)}</div>`).join('')}
    <div class="tsc"></div><p class="ttl">${s.title}</p><span class="chip2 b">Before</span><span class="chip2 a">After</span>`; }
  if (s.k === 'flip') n.innerHTML = `<div class="tsc"></div><p class="ttl" style="top:52px;font-size:52px">${s.title}</p><span class="chip2 b">Before</span><span class="chip2 a">After</span>
    <div style="position:absolute;inset:0;perspective:2200px">${s.tiles.map(() => '<div class="tile"><img></div>').join('')}</div>`;
  if (s.k === 'grid') n.innerHTML = `<p class="ttl">${s.title}</p><div id="grid">${s.tiles.map(t => `<div class="tile"><img><b><i style="background:${t[4]}"></i>${t[2]} <span>${t[3]}</span></b></div>`).join('')}</div>`;
  if (s.k === 'shot') n.innerHTML = `<div class="shot"><img></div><div class="scr"></div><p class="cap">${words(s.cap)}</p>`;
  if (s.k === 'pro') n.innerHTML = `<div class="shot"><img class="pi"></div><div class="scr pro"></div>
    <div id="pt"><h1>${words(s.title)}</h1><p>${s.sub.split('<br>').map(words).join('<br>')}</p></div><div class="blk"></div>`;
  if (s.k === 'end2') n.innerHTML = `<canvas class="stars" width="1920" height="1080"></canvas><div class="ew"><img></div>
    <div id="e2"><h1>WeWantPeace</h1><p class="tg">What changed in the world today, and who reported it</p><p class="u">wewantpeace.live</p></div>
    <p class="fn">The redesigned screens are shown with sample data.</p><div class="blk"></div>`;
  if (s.k === 'end') n.innerHTML = `<div id="end"><div><svg class="mk" viewBox="0 0 28 28" aria-hidden="true"><path d="M3.92 19.6Q14 11.8 24.08 19.6L18.59 25.09H9.41Z" fill="currentColor" opacity=".2"/><path d="M3.92 19.6Q14 11.8 24.08 19.6" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M9.41 2.91H18.59L25.09 9.41V18.59L18.59 25.09H9.41L2.91 18.59V9.41Z" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="18" cy="9.6" r="1.8" fill="currentColor"/></svg>
    <h1>WeWantPeace</h1><p class="tg">What changed in the world today, and who reported it</p><p class="u">wewantpeace.live</p></div>
    <p class="fn">The redesigned screens are shown with sample data.</p></div>`;
}

/* ---- drawing ---- */
function drawOpen(s, n, local, len) {
  const im = n.querySelector('#opi'), u = clamp(local / len);
  // the camera is already moving on the first frame; the picture comes up out of black under it
  const c = lr(s.r0, s.r1, .35 * u + .65 * sine(u));
  img(im, fr(s.clip, s.ci + local)); place(im, c, 1920);
  n.querySelector('#opk').style.opacity = (1 - out3(local / s.fade)).toFixed(3);
  rise(n.querySelector('#opt'), local, s.tAt, .14, .7, 46);
  n.querySelector('.scr').style.opacity = out3(ramp(local, s.tAt - .3, s.tAt + .5)).toFixed(3);
}

function drawCh(s, n, local, len) {
  const X0 = s.x0 ?? 3.0, e = io(ramp(local, X0, X0 + .8)), gone = 1 - out3(ramp(local, X0, X0 + .4));
  const pb = n.querySelector('.pane.b'), pa = n.querySelector('.pane.a');
  const u = clamp(local / len), tt = clamp(local, -.4, len + .4);
  // the old page: drifts slowly inside its pane, then steps back and fades as the new one opens
  const cb = lr(s.oc[0], s.oc[1], sine(u));
  const ib = pb.querySelector('img'); img(ib, fr(s.old[0], s.old[1] + tt));
  const Kb = place(ib, cb, PB[2]);
  ib.style.filter = 'saturate(.82) brightness(.93)';
  box(pb, PB); pb.style.opacity = gone.toFixed(3); pb.style.transform = `translateX(${(-70 * e).toFixed(1)}px) scale(${(1 - .04 * e).toFixed(4)})`;
  // the new page: same drift, then opens out to the full frame on the same moving clip
  const cn = lr(s.nc[0], s.nc[1], sine(clamp(local / X0)));
  const cf = lr(s.fc[0], s.fc[1], sine(ramp(local, X0, len)));
  const ca = lr(cn, cf, e), ra = lr(PA, FULL, e);
  const ia = pa.querySelector('img'); img(ia, fr(s.neo[0], s.neo[1] + tt));
  const Ka = place(ia, ca, ra[2]);
  box(pa, ra); pa.style.borderRadius = (16 * (1 - e)).toFixed(2) + 'px';
  // the rings: drawn on the changed part, the old one first
  const mark = (pane, m, c, K, at) => {
    const el = pane.querySelector('.mk'); if (!m) { el.style.opacity = 0; return }
    const a = out3(ramp(local, at, at + .4)), sc = lerp(1.1, 1, out5(ramp(local, at, at + .5)));
    const w = m[2] * K, h = m[3] * K, x = (m[0] - c[0]) * K, y = (m[1] - c[1]) * K;
    box(el, [x - 8, y - 8, w + 16, h + 16]); el.style.transform = `scale(${sc.toFixed(4)})`; el.style.opacity = (a * gone).toFixed(3);
  };
  mark(pb, s.bm, cb, Kb, s.mAt ?? .9); mark(pa, s.am, ca, Ka, (s.mAt ?? .9) + .4);
  for (const q of n.querySelectorAll('.ttl,.lab')) q.style.opacity = gone.toFixed(3);
  const sb = n.querySelector('.say.b'), sa = n.querySelector('.say.a');
  rise(sb, local, (s.mAt ?? .9) + .1); rise(sa, local, (s.mAt ?? .9) + .5);
  sb.style.opacity = sa.style.opacity = gone.toFixed(3);
  n.querySelector('.scr').style.opacity = out3(ramp(local, X0 + .5, X0 + 1.1)).toFixed(3);
  rise(n.querySelector('.cap'), local, X0 + .75, .05, .5, 34);
}

function drawGrid(s, n, local, len) {
  const tiles = n.querySelectorAll('.tile');
  const TW = 576, TH = 324, G = 32, X0 = 64, Y0 = 262;
  tiles.forEach((el, i) => {
    const T = s.tiles[i], x = X0 + (i % 3) * (TW + G), y = Y0 + Math.floor(i / 3) * (TH + G);
    // a calm cascade: each tile rises a little and fades in over 0.6 s, overlapping the next; the picture plays at full speed
    const e = out5((local + .25 - i * .07) / .6);
    box(el, [x, y, TW, TH]); el.style.opacity = e.toFixed(3); el.style.transform = `translateY(${((1 - e) * 28).toFixed(1)}px)`;
    const im = el.querySelector('img'); img(im, fr(T[0], T[1] + clamp(local, -.4, len + .3)));
    place(im, lr(T[5] || [560, 100, 800], T[6] || T[5] || [600, 122, 720], sine(local / len)), TW);
  });
  n.querySelector('.ttl').style.opacity = 1;
}

function drawShot(s, n, local, len) {
  const im = n.querySelector('img'); img(im, fr(s.clip, s.ci + clamp(local, -.4, len + .4)));
  place(im, lr(s.r0, s.r1, sine(local / len)), 1920);
  n.querySelector('.scr').style.opacity = out3(ramp(local, 0, .4)).toFixed(3);
  rise(n.querySelector('.cap'), local, .12, .05, .5, 34);
}

function drawEnd(s, n, local, len) {
  const E = n.querySelector('#end'), fade = 1 - ramp(local, len - .9, len);
  E.style.opacity = fade;
  const mk = E.querySelector('.mk'), m = out5(ramp(local, .1, .8)); mk.style.opacity = m; mk.style.transform = `scale(${lerp(.92, 1, m).toFixed(4)})`;
  const h = E.querySelector('h1'), hh = out5(ramp(local, .3, 1.0)); h.style.opacity = hh; h.style.transform = `translateY(${((1 - hh) * 26).toFixed(1)}px)`;
  E.querySelector('.tg').style.opacity = out3(ramp(local, .8, 1.4)); E.querySelector('.u').style.opacity = out3(ramp(local, 1.1, 1.7));
  E.querySelector('.fn').style.opacity = out3(ramp(local, 1.4, 2.0));
}

/* the opening: the homepage's own intro. The quote's three bursts of words come up at twice speed and the still gaps between
   them are skipped (the frames either side are identical, so the jump does not show). The whole quote then holds, and from
   there everything plays at the page's own speed: the quote fades (0.7 s), a short black, the window comes up and the Earth
   brightens. The clip changes from the quote recording to the window recording inside the black, where both are the same
   empty dark sky. Whole-number speeds only while anything moves, so nothing judders. */
const PRO_K = [   // [local time, clip time, speed]; each piece runs until the next starts
  [0, .7, 2], [.85, 2.4, 1], [1.05, 2.95, 2], [2.0, 4.85, 1], [2.15, 5.35, 2], [2.6, 6.25, .6 / .7], [3.3, 6.85, 1],
  [4.3, 8.0, 1]];
const PSW = 4.3, T0 = 5.0;   // clip switch (in the black); title
const proCi = l => { let k = PRO_K[0]; for (const q of PRO_K) if (l >= q[0]) k = q; return k[1] + (l - k[0]) * k[2] };
const HQ = () => (COUNTS.homeq || 0) >= 228 ? 'homeq' : 'home';
function drawPro(s, n, local, len) {
  const im = n.querySelector('.pi'), l = clamp(local, 0, len + .4), ci = proCi(l);
  let c;
  if (l < PSW) { const u = l / PSW; c = lr([351, 182, 1200], [411, 216, 1080], .4 * u + .6 * sine(u)); img(im, fr(HQ(), ci)) }
  else { const u = clamp((l - PSW) / (len - PSW)); c = lr([0, 0, 1920], [150, 46, 1640], .4 * u + .6 * sine(u)); img(im, fr('home', ci)) }
  place(im, c, 1920);
  n.querySelector('.blk').style.opacity = (1 - out3(local / .6)).toFixed(3);
  n.querySelector('.scr.pro').style.opacity = out3(ramp(local, T0 - .4, T0 + .5)).toFixed(3);
  rise(n.querySelector('#pt h1'), local, T0, .07, .6, 40);
  rise(n.querySelector('#pt p'), local, T0 + .35, .035, .5, 20);
}

/* the ending: the same window, pulling away until it is a small lit octagon among stars, then the name */
{ const g = document.createElement('canvas'); g.width = 1920; g.height = 1080; const x = g.getContext('2d'); let r = 11;
  const rnd = () => (r = r * 16807 % 2147483647) / 2147483647;
  for (let i = 0; i < 520; i++) { const a = rnd(), sz = a > .985 ? 1.6 : a > .9 ? 1.1 : .7; x.globalAlpha = .18 + rnd() * .55; x.fillStyle = rnd() > .85 ? '#cfe0ff' : '#ffffff'; x.beginPath(); x.arc(rnd() * 1920, rnd() * 1080, sz, 0, 7); x.fill() }
  window.__stars = g }
function drawEnd2(s, n, local, len) {
  const sc = n.querySelector('.stars'); if (!sc.dataset.d) { sc.getContext('2d').drawImage(window.__stars, 0, 0); sc.dataset.d = 1 }
  const ew = n.querySelector('.ew'), im = ew.querySelector('img'), tt = clamp(local, -.4, len + .4);
  img(im, fr('end-win', clamp(tt, 0, 5.36)));
  const e = io(ramp(local, 0, 2.5));
  const k = lerp(1, .46, e), cy = lerp(540, 410, e);
  im.style.width = (1920 * k) + 'px'; im.style.height = (1080 * k) + 'px';
  im.style.transform = `translate(${(960 - 960 * k).toFixed(2)}px,${(cy - 540 * k).toFixed(2)}px)`;
  // the wall around the window falls away into the dark: a soft round edge that closes in as the window shrinks
  const r0 = lerp(1500, 470 * k, out3(ramp(local, .15, 2.4))), r1 = r0 + lerp(500, 150, e);
  const m = `radial-gradient(circle at 960px ${cy.toFixed(1)}px,#000 ${r0.toFixed(1)}px,transparent ${r1.toFixed(1)}px)`;
  ew.style.webkitMaskImage = ew.style.maskImage = m;
  sc.style.opacity = out3(ramp(local, .4, 1.9)).toFixed(3);
  const E = n.querySelector('#e2'), h = E.querySelector('h1'), hh = out5(ramp(local, 1.6, 2.3));
  h.style.opacity = hh.toFixed(3); h.style.transform = `translateY(${((1 - hh) * 24).toFixed(1)}px)`;
  E.querySelector('.tg').style.opacity = out3(ramp(local, 1.85, 2.4)).toFixed(3);
  E.querySelector('.u').style.opacity = out3(ramp(local, 2.05, 2.6)).toFixed(3);
  n.querySelector('.fn').style.opacity = out3(ramp(local, 2.2, 2.75)).toFixed(3);
  n.querySelector('.blk').style.opacity = ramp(local, len - .6, len).toFixed(3);
}

/* where the old page's content is after its own scroll: the recorder eased the scroller over [a, a+b] seconds */
const scrollAt = (bs, ct) => bs ? bs[0] * io((ct - bs[1]) / bs[2]) : 0;
const toScreen = (m, c, dy = 0) => { const K = 1920 / c[2]; return [(m[0] - c[0]) * K, (m[1] - dy - c[1]) * K, m[2] * K, m[3] * K] };
const padR = (r, p) => [r[0] - p, r[1] - p, r[2] + 2 * p, r[3] + 2 * p];
// which side of its box a note sits on is decided once, from where the box is when the note first shows, so it never jumps
const roomBelow = r => r[1] + r[3] + 170 < 1040;
function placeNote(el, r, below) {
  el.style.left = clamp(r[0], 64, 1920 - 64 - el.offsetWidth) + 'px';
  if (below) { el.style.top = (r[1] + r[3] + 30) + 'px'; el.style.bottom = 'auto' } else { el.style.bottom = (1080 - r[1] + 30) + 'px'; el.style.top = 'auto' }
}
function drawRv(s, n, local, len) {
  const R = s.R ?? 2.3, SA = s.SA ?? .8, REL = s.REL ?? len - 1.05;
  const tt = clamp(local, -.4, len + .4);
  // the old page: plays on (forwards or backwards), greyed a little, the camera easing in
  const ob = n.querySelector('.fl.b img'), oct = s.old[1] + (s.old[2] || 1) * tt;
  const cb = lr(s.ob[0], s.ob[1], sine(clamp(local / (R + .6))));
  img(ob, fr(s.old[0], oct)); place(ob, cb, 1920); ob.style.filter = 'saturate(.5) brightness(.84)';
  n.querySelector('.fl.b').style.opacity = local < R + .75 ? 1 : 0;
  const oR = padR(toScreen(s.bm, cb, scrollAt(s.bs, oct)), 14);
  // the new page: opens out of the changed spot as a circle
  const na = n.querySelector('.fl.a img'), nct = s.neo[1] + tt;
  const cn = lr(s.nb[0], s.nb[1], sine(ramp(local, R, len)));
  img(na, fr(s.neo[0], nct)); place(na, cn, 1920);
  const rv = io(ramp(local, R, R + .75)), fa = n.querySelector('.fl.a');
  const ctr = [oR[0] + oR[2] / 2, oR[1] + oR[3] / 2];
  const rad = rv * 2300;
  fa.style.clipPath = rv <= 0 ? 'circle(0px at 0 0)' : rv >= 1 ? 'none' : `circle(${rad.toFixed(1)}px at ${ctr[0].toFixed(1)}px ${ctr[1].toFixed(1)}px)`;
  // the new marks, in screen space on the moving new page
  const ms = (s.marks || []).map(m => padR(toScreen(m.m, cn, 0), 14));
  // the ring: on the old part, then flies to the new part, then to the second new part if there is one
  const rb = n.querySelector('.ring.b'), ra = n.querySelector('.ring.a'), sp = n.querySelector('.spot');
  const mv = io(ramp(local, R + .12, R + .85));
  let rr = oR;
  if (ms[0]) rr = lr(oR, ms[0], mv);
  const m2 = s.marks && s.marks[1];
  if (m2 && ms[1]) rr = lr(rr, ms[1], io(ramp(local, m2.at, m2.at + .6)));
  const dimIn = out3(ramp(local, SA, SA + .5)), dimOut = 1 - out3(ramp(local, REL, REL + .5));
  box(sp, rr); sp.style.opacity = (dimIn * dimOut).toFixed(3);
  box(rb, rr); box(ra, rr);
  const ringIn = out5(ramp(local, SA + .15, SA + .6));
  rb.style.opacity = (ringIn * (1 - mv) * dimOut).toFixed(3); ra.style.opacity = (mv * dimOut).toFixed(3);
  const sc = lerp(1.12, 1, ringIn); rb.style.transform = `scale(${sc.toFixed(4)})`;
  // the old part lifts off the page just before the change, and sinks into the opening circle
  const lf = n.querySelector('.lift'), lu = io(ramp(local, R - .75, R)), lgo = out3(ramp(local, R, R + .32));
  if (lu > 0 && lgo < 1) {
    const li = lf.querySelector('img'); img(li, fr(s.old[0], oct));
    // the same picture as the page behind it, cut to the marked box
    box(lf, oR); const K = 1920 / cb[2]; li.style.width = (1920 * K) + 'px'; li.style.height = (1080 * K) + 'px';
    li.style.transform = `translate(${(-cb[0] * K - oR[0]).toFixed(2)}px,${(-cb[1] * K - oR[1]).toFixed(2)}px)`;
    li.style.filter = 'saturate(.7) brightness(1)';
    lf.style.opacity = (out3(lu * 2) * (1 - lgo)).toFixed(3);
    lf.style.transform = `scale(${(lerp(1, 1.06, lu) * lerp(1, .82, lgo)).toFixed(4)})`;
  } else lf.style.opacity = 0;
  // the words: the old note fades as the ring flies; each new note rises once the ring lands
  const nb = n.querySelector('.note.b'), ta = SA + .35;
  const oRa = padR(toScreen(s.bm, lr(s.ob[0], s.ob[1], sine(clamp(ta / (R + .6)))), scrollAt(s.bs, s.old[1] + (s.old[2] || 1) * ta)), 14);
  placeNote(nb, oR, roomBelow(oRa)); rise(nb, local, ta, .05, .45, 18);
  nb.style.opacity = (out3(ramp(local, SA + .25, SA + .55)) * (1 - out3(ramp(local, R - .05, R + .2)))).toFixed(3);
  const nas = n.querySelectorAll('.note.a');
  nas.forEach((el, i) => {
    const at = i === 0 ? R + .8 : m2.at + .55, end = i === 0 && m2 ? m2.at : REL;
    const ra = padR(toScreen(s.marks[i].m, lr(s.nb[0], s.nb[1], sine(ramp(at, R, len))), 0), 14);
    placeNote(el, ms[i] || rr, roomBelow(ra)); rise(el, local, at, .05, .45, 18);
    el.style.opacity = (out3(ramp(local, at - .1, at + .2)) * (1 - out3(ramp(local, end, end + .3)))).toFixed(3);
  });
  // labels: before turns into after on the reveal
  const cbp = n.querySelector('.chip2.b'), cap = n.querySelector('.chip2.a'), cu = out5(ramp(local, R + .05, R + .4));
  cbp.style.opacity = (1 - cu).toFixed(3); cap.style.opacity = cu.toFixed(3); cap.style.transform = `scale(${lerp(.86, 1, cu).toFixed(4)})`;
}

/* ---- the drawn before/after ---- */
const rrPath = (r, R = 16) => { const [x, y, w, h] = r; R = Math.min(R, w / 2, h / 2);
  return `M${x + R},${y} H${x + w - R} A${R},${R} 0 0 1 ${x + w},${y + R} V${y + h - R} A${R},${R} 0 0 1 ${x + w - R},${y + h} H${x + R} A${R},${R} 0 0 1 ${x},${y + h - R} V${y + R} A${R},${R} 0 0 1 ${x + R},${y} Z` };
// the blueprint frames match the recording frame for frame; 'home' was traced only round the moment it is used
const edge = (clip, cs) => { const n = COUNTS[clip] || 1; let i = clamp(Math.round(cs * FPS), 0, n - 1); if (clip === 'home') i = clamp(i, 361, 510); return `edges/${clip}/${pad(i)}.jpg` };
const LEAD = 46, GAP = 26;

// the leader runs from the box edge to a dot; the words start a gap past the dot
function leaderFor(r, sd) {
  if (sd.mode === 'right' || sd.mode === 'left') {
    const cy = r[1] + r[3] / 2, x0 = sd.mode === 'right' ? r[0] + r[2] : r[0], x1 = sd.mode === 'right' ? x0 + LEAD : x0 - LEAD;
    return { d: `M${x0.toFixed(1)},${cy.toFixed(1)} H${x1.toFixed(1)}`, dx: x1, dy: cy,
      left: sd.mode === 'right' ? x1 + GAP : x1 - GAP - sd.w, top: cy - sd.h / 2 };
  }
  const lx = sd.flip ? r[0] + r[2] - 34 : r[0] + 34, y0 = sd.below ? r[1] + r[3] : r[1], y1 = sd.below ? y0 + LEAD : y0 - LEAD;
  return { d: `M${lx.toFixed(1)},${y0.toFixed(1)} V${y1.toFixed(1)}`, dx: lx, dy: y1,
    left: sd.flip ? lx - GAP - sd.w : Math.min(lx + GAP, 1856 - sd.w), top: sd.below ? y1 - 26 : y1 - sd.h + 24 };
}
function drawRv2(s, n, l, len) {
  const S1 = s.S1, tt = clamp(l, -.4, len + .4), dir = s.old[2] || 1;
  const ociAt = x => s.old[1] + dir * clamp(x, -.4, len + .4), nciAt = x => s.neo[1] + clamp(x, -.4, len + .4);
  const camO = x => lr(s.ob[0], s.ob[1], sine(clamp((x + .3) / (S1 + .7))));
  const camN = x => lr(s.nb[0], s.nb[1], sine(ramp(x, S1 - .2, len + .3)));
  const oci = ociAt(l), nci = nciAt(l), cbO = camO(l), cbN = camN(l);
  // the two recordings, playing
  const vo = n.querySelector('.v.o'), vn = n.querySelector('.v.n'), io_ = vo.firstElementChild, in_ = vn.firstElementChild;
  const oldOn = l < S1 + .5, neoOn = l >= S1 + .7;
  vo.style.visibility = oldOn ? 'visible' : 'hidden'; vn.style.visibility = neoOn ? 'visible' : 'hidden';
  if (oldOn) { img(io_, fr(s.old[0], oci)); place(io_, cbO, 1920); io_.style.filter = 'saturate(.5) brightness(.84)' }
  if (neoOn) { img(in_, fr(s.neo[0], nci)); place(in_, cbN, 1920) }
  const oRAt = x => padR(toScreen(s.bm, camO(x), scrollAt(s.bs, ociAt(x))), 14);
  const nRAt = (i, x) => padR(toScreen(s.notes[i].m, camN(x), 0), 14);
  const oR = oRAt(l), nR = s.notes.map((_, i) => nRAt(i, l));
  // the blueprint: the first scan turns the old page into lines, the lines are redrawn as the new page from the first changed
  // part outwards, the second scan fills the new page in
  const bp = n.querySelector('.bp'), sc = n.querySelector('.scan');
  const s1 = io(ramp(l, S1, S1 + .45)), s2 = io(ramp(l, S1 + .75, S1 + 1.2)), first = l < S1 + .75;
  const bpOn = l >= S1 && l < S1 + 1.2;
  bp.style.display = bpOn ? 'block' : 'none';
  if (bpOn) {
    const top = first ? 0 : s2 * 1080, bot = first ? s1 * 1080 : 1080;
    bp.style.clipPath = `inset(${top.toFixed(1)}px 0 ${(1080 - bot).toFixed(1)}px 0)`;
    const eo = n.querySelector('.eo'), en = n.querySelector('.en');
    const fo = 1 - sine(ramp(l, S1 + .3, S1 + .62));
    eo.style.opacity = fo.toFixed(3);
    if (fo > 0) { img(eo, edge(s.old[0], oci)); place(eo, cbO, 1920) }
    const gr = sine(ramp(l, S1 + .36, S1 + .88));
    en.style.opacity = gr > 0 ? 1 : 0;
    if (gr > 0) {
      img(en, edge(s.neo[0], nci)); place(en, cbN, 1920);
      const K = 1920 / cbN[2], r = nR[0], cx = r[0] + r[2] / 2 + cbN[0] * K, cy = r[1] + r[3] / 2 + cbN[1] * K, rad = gr * 2400;
      en.style.webkitMaskImage = en.style.maskImage = `radial-gradient(circle at ${cx.toFixed(1)}px ${cy.toFixed(1)}px,#000 ${Math.max(0, rad - 240).toFixed(1)}px,transparent ${rad.toFixed(1)}px)`;
    }
  }
  const scanOn = (l > S1 && l < S1 + .45) || (l > S1 + .75 && l < S1 + 1.2);
  sc.style.display = scanOn ? 'block' : 'none'; sc.style.top = ((first ? s1 : s2) * 1080 - 1).toFixed(1) + 'px';

  // the line, the leader and the words
  const caps = [...n.querySelectorAll('.cap2')];
  if (!s._side) {   // which side of its box each note's words sit on, decided once from where the box is when the note starts
    const sideOf = (r, el) => { const w = el.offsetWidth, h = el.offsetHeight;
      // under the box if there is room, over it if that clears the title, else beside it
      let mode = r[1] + r[3] + LEAD + h + 30 < 1040 ? 'below' : r[1] - LEAD - h > 130 ? 'above' : r[0] + r[2] + LEAD + GAP + w < 1856 ? 'right' : r[0] - LEAD - GAP - w > 64 ? 'left' : 'below';
      const flip = (mode === 'below' || mode === 'above') && r[0] + 34 + GAP + w > 1856 && r[0] + r[2] - 34 - GAP - w >= 64;
      return { mode, below: mode === 'below', flip, w, h } };
    s._side = [sideOf(oRAt(s.oT), caps[0]), ...s.notes.map((m, i) => sideOf(nRAt(i, m.a), caps[i + 1]))];
  }
  const svg = n.querySelector('.ann'), q = c => svg.querySelector(c);
  const tr = q('.tr'), tr0 = q('.tr0'), ld = q('.ld'), ld0 = q('.ld0'), dot = q('.dot'), dim = q('.dim');
  caps.forEach(c => c.style.opacity = 0);
  let st = null;   // {rect, draw, dimA, lead, dotA, alpha, cap, side, wr}
  const NA = s.notes[0].a;
  if (l < S1 + .25) {
    const a = s.oT;
    st = { rect: oR, draw: io(ramp(l, a, a + .3)), dimA: sine(ramp(l, a + .15, a + .6)), lead: io(ramp(l, a + .3, a + .42)), dotA: out3(ramp(l, a + .38, a + .5)),
      alpha: 1 - out3(ramp(l, S1, S1 + .25)), cap: 0, wr: a + .33 };
  } else if (l >= NA - .02) {
    let i = 0; s.notes.forEach((m, j) => { if (l >= m.a) i = j });
    const a = s.notes[i].a;
    if (i === 0) st = { rect: nR[0], draw: io(ramp(l, a, a + .3)), dimA: sine(ramp(l, a + .1, a + .55)), lead: io(ramp(l, a + .3, a + .42)), dotA: out3(ramp(l, a + .38, a + .5)), alpha: 1, cap: 1, wr: a + .33 };
    else {
      const m = io(ramp(l, a, a + .35)), back = l < a + .17;
      st = { rect: lr(nR[i - 1], nR[i], m), draw: 1, dimA: 1, lead: back ? 1 - io(ramp(l, a, a + .15)) : io(ramp(l, a + .35, a + .47)),
        dotA: back ? 1 - out3(ramp(l, a, a + .1)) : out3(ramp(l, a + .43, a + .55)), alpha: 1, cap: i + 1, wr: a + .38, sideFrom: back ? i : i + 1 };
      // the previous words fade where they were
      const pc = caps[i], pL = leaderFor(nR[i - 1], s._side[i]);
      pc.style.left = pL.left.toFixed(1) + 'px'; pc.style.top = pL.top.toFixed(1) + 'px';
      pc.style.opacity = (1 - out3(ramp(l, a, a + .2))).toFixed(3);
      [...pc.children].forEach(d => d.style.webkitMaskImage = d.style.maskImage = 'none');
    }
  }
  const parts = [tr, tr0, ld, ld0, dot, dim];
  if (!st) { parts.forEach(e => e.style.opacity = 0); }
  else {
    const r = st.rect, p = rrPath(r), sd = s._side[st.sideFrom ?? st.cap];
    for (const e of [tr, tr0]) { e.setAttribute('d', p); e.style.strokeDasharray = '1 1'; e.style.strokeDashoffset = (1 - st.draw).toFixed(4); e.style.opacity = st.alpha.toFixed(3) }
    dim.setAttribute('d', `M0,0 H1920 V1080 H0 Z ${p}`); dim.style.opacity = (st.dimA * st.alpha).toFixed(3);
    const L = leaderFor(r, sd);
    for (const e of [ld, ld0]) { e.setAttribute('d', L.d); e.style.strokeDasharray = '1 1'; e.style.strokeDashoffset = (1 - st.lead).toFixed(4); e.style.opacity = st.alpha.toFixed(3) }
    dot.setAttribute('cx', L.dx.toFixed(1)); dot.setAttribute('cy', L.dy.toFixed(1)); dot.style.opacity = (st.dotA * st.alpha).toFixed(3);
    const c = caps[st.cap];
    if (!st.sideFrom || st.sideFrom === st.cap) {
      const C = leaderFor(r, s._side[st.cap]);
      c.style.left = C.left.toFixed(1) + 'px'; c.style.top = C.top.toFixed(1) + 'px';
      c.style.opacity = st.alpha.toFixed(3);
      [...c.children].forEach((d, j) => { const u = io(ramp(l, st.wr + j * .1, st.wr + .3 + j * .1)) * 112; d.style.webkitMaskImage = d.style.maskImage = `linear-gradient(90deg,#000 ${(u - 12).toFixed(1)}%,transparent ${u.toFixed(1)}%)` });
    }
  }
  // labels: Before turns into After as the new page fills in
  const cbp = n.querySelector('.chip2.b'), cap = n.querySelector('.chip2.a'), cu = out5(ramp(l, S1 + .55, S1 + .85));
  cbp.style.opacity = (1 - cu).toFixed(3); cap.style.opacity = cu.toFixed(3); cap.style.transform = `scale(${lerp(.9, 1, cu).toFixed(4)})`;
}

function drawFlip(s, n, local, len) {
  const tiles = n.querySelectorAll('.tile'), TW = 576, TH = 324, G = 32, X0 = 64, Y0 = 262;
  let half = 0;
  tiles.forEach((el, i) => {
    const T = s.tiles[i], x = X0 + (i % 3) * (TW + G), y = Y0 + Math.floor(i / 3) * (TH + G);
    const e = out5((local + .25 - i * .05) / .55);
    const at = s.F + ((i % 3) + Math.floor(i / 3)) * .1, u = io(ramp(local, at, at + .45));
    if (u >= .5) half++;
    box(el, [x, y, TW, TH]);
    const ang = u < .5 ? u * 180 : (u - 1) * 180;
    el.style.transform = `translateY(${((1 - e) * 26).toFixed(1)}px) rotateY(${ang.toFixed(2)}deg)`;
    el.style.opacity = e.toFixed(3);
    const im = el.querySelector('img'), tt = clamp(local, -.4, len + .4);
    if (u < .5) { img(im, fr(T[0], T[1] + tt)); place(im, T[2] || F, TW); im.style.filter = 'saturate(.5) brightness(.84)' }
    else { img(im, fr(T[3], T[4] + tt)); place(im, T[5] || F, TW); im.style.filter = 'none' }
  });
  const cu = out5(ramp(half, 2, 4));
  n.querySelector('.chip2.b').style.opacity = (1 - cu).toFixed(3); const ca = n.querySelector('.chip2.a'); ca.style.opacity = cu.toFixed(3);
}

const DRAW = { pro: drawPro, end2: drawEnd2, rv2: drawRv2, rv: drawRv, flip: drawFlip, open: drawOpen, ch: drawCh, grid: drawGrid, shot: drawShot, end: drawEnd };
const PW = .25;   // half the push: 0.5 s in all, eased in and out

function draw(s, t, dx) {
  s.n.style.display = 'block'; s.n.style.transform = dx ? `translateX(${dx.toFixed(1)}px)` : 'none';
  DRAW[s.k](s, s.n, t - s.t0, s.t1 - s.t0);
}

function render(t) {
  waits.length = 0;
  for (const s of SEG) s.n.style.display = 'none';
  $('#gr').style.transform = `translate(${-(Math.floor(t * 977) % 64)}px,${-(Math.floor(t * 613) % 64)}px)`;
  let k = SEG.findIndex(s => t >= s.t0 && t < s.t1); if (k < 0) k = SEG.length - 1;
  const s = SEG[k], nx = SEG[k + 1], pv = SEG[k - 1];
  if (nx && t > s.t1 - PW && nx.tin !== 'cut') { const u = io((t - (s.t1 - PW)) / (2 * PW)); draw(s, t, -u * 1920); draw(nx, t, (1 - u) * 1920) }
  else if (pv && t < s.t0 + PW && s.tin !== 'cut') { const u = io((t - (s.t0 - PW)) / (2 * PW)); draw(pv, t, -u * 1920); draw(s, t, (1 - u) * 1920) }
  else draw(s, t, 0);
  return Promise.all(waits);
}
window.render = render; window.TOTAL = TOTAL;
