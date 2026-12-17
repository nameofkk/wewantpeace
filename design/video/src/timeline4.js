/* Fourth cut. 120 BPM, a cut on every bar (2 s), faster in the montage (a beat each).
   Copied from the most-viewed launch films (research 12-17): the product in motion in the first frame, a before/after in one
   shot inside the first 4 s, one idea per shot proven by the real screen, big words built one per beat, UI pieces lifted
   off the screen, a fast montage of the rest, a before/after payoff, the name. No cross-fades, no focus pulls. */
const $ = s => document.querySelector(s);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, u) => a + (b - a) * u;
const out3 = u => 1 - Math.pow(1 - clamp(u), 3);
const in2 = u => clamp(u) * clamp(u);
const io = u => (u = clamp(u), u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const sine = u => (1 - Math.cos(Math.PI * clamp(u))) / 2;
const back = u => { u = clamp(u); const c = 1.4; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2) };
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const FPS = 30, COUNTS = window.COUNTS || {};
const pad = n => String(n).padStart(5, '0');
const frN = (clip, n) => `frames/${clip}/${pad(clamp(n, 0, (COUNTS[clip] || 1) - 1))}.jpg`;
const fr = (clip, cs) => { const n = COUNTS[clip] || 1; return `frames/${clip}/${pad(clamp(Math.round(cs * FPS), 0, n - 1))}.jpg` };
const waits = [];
const img = (el, src) => { if (el.dataset.s !== src) { el.dataset.s = src; el.src = src; waits.push(el.decode().catch(() => { })) } };

/* ---- the plan ---- camera rects are [x, y, width] in 1920x1080 space (height = width * 9/16) */
const F = [0, 0, 1920];
const SEC = { drop: 4, arp: 12, hot: 26, ba: 32, out: 38, total: 42 };
const SH = [
  { k: 'shot', t0: 0, t1: 2, clip: 'war', ci: 1.6, r0: [470, 95, 980], r1: [560, 140, 800], cap: 'The news, on a globe.', hook: 1, capAt: .3 },
  { k: 'ba', t0: 2, t1: 4, old: ['old2-map', .6], neo: ['cab2', .3], w0: .45, w1: 1.3 },
  { k: 'title', t0: 4, t1: 6, clip: 'home', ci: 10.2 },
  { k: 'shot', t0: 6, t1: 8, tin: 'zoom', clip: 'cab2', ci: 1.0, r0: [160, 40, 1600], r1: [260, 60, 1400], cap: 'New reports appear where they happen.',
    pop: { at: .55, r: [668, 66, 584, 66], to: [960, 600, 1.9] } },
  { k: 'shot', t0: 8, t1: 10, tin: 'push', clip: 'war', ci: 1.8, r0: [500, 120, 900], r1: [580, 160, 760], cap: 'Strikes, confirmed or estimated.' },
  { k: 'grid', t0: 10, t1: 12, cap: 'Public data under the news.' },
  { k: 'shot', t0: 12, t1: 13, clip: 'lay', ci: 6.6, r0: [560, 100, 800], r1: [610, 250, 640] },
  { k: 'shot', t0: 13, t1: 15, tin: 'zoom', clip: 'tm', ci: 2.4, r0: [160, 40, 1600], r1: [240, 60, 1440], cap: 'Go back 7, 30 or 90 days.',
    pop: { at: .45, r: [668, 66, 584, 66], to: [960, 600, 1.9] } },
  { k: 'shot', t0: 15, t1: 17, tin: 'push', clip: 'cab2', ci: 0.2, r0: F, r1: [80, 20, 1760], cap: 'Changes and corrections, on a ticker.',
    pop: { at: .2, r: [640, 10, 665, 42], to: [960, 470, 2.5], dim: .4 } },
  { k: 'shot', t0: 17, t1: 19, tin: 'zoom', clip: 'cab2', ci: 7.84, r0: [60, 250, 1180], r1: [110, 290, 1060], cap: 'Verified once 3 outlets agree.', scrim: .95,
    pop: { at: .85, r: [238, 564, 552, 114], to: [960, 480, 2.6] } },
  { k: 'shot', t0: 19, t1: 21, tin: 'push', clip: 'cab3', ci: 3.3, r0: [160, 300, 1040], r1: [230, 370, 840], cap: 'Unconfirmed alerts stay under a cover.' },
  { k: 'shot', t0: 21, t1: 23, tin: 'zoom', clip: 'cab4', ci: 0.4, r0: F, r1: [180, 50, 1520], cap: 'Today\u2019s brief, printed as a newspaper.', scrim: .95,
    pop: { at: 1.2, r: [815, 775, 295, 95], to: [1360, 440, 2.8] } },
  { k: 'shot', t0: 23, t1: 25, tin: 'push', clip: 'cab2', ci: 21.6, r0: [460, 80, 1040], r1: [520, 120, 900], cap: 'A weekly report, printed.' },
  { k: 'shot', t0: 25, t1: 27, tin: 'up', clip: 'tab', ci: 0.2, r0: F, r1: [60, 34, 1800], cap: 'Sign up on a tablet in the cabin.' },
  { k: 'shot', t0: 27, t1: 29, tin: 'zoom', clip: 'home', ci: 13.4, r0: F, r1: [70, 40, 1780], cap: 'A new home page.' },
  // the montage: a beat each, one word each
  { k: 'shot', t0: 29.0, t1: 29.5, clip: 'tour', ci: 1.5, r0: [200, 38, 1300], r1: [240, 60, 1220], cap: 'Shelf', mont: 1 },
  { k: 'shot', t0: 29.5, t1: 30.0, clip: 'tour', ci: 3.6, r0: [310, 108, 1300], r1: [350, 130, 1220], cap: 'Plans', mont: 1 },
  { k: 'shot', t0: 30.0, t1: 30.5, clip: 'tour', ci: 5.6, r0: [340, 118, 1300], r1: [380, 140, 1220], cap: 'Widgets', mont: 1 },
  { k: 'shot', t0: 30.5, t1: 31.0, clip: 'tour', ci: 7.6, r0: [210, 48, 1520], r1: [250, 70, 1440], cap: 'Settings', mont: 1 },
  { k: 'shot', t0: 31.0, t1: 31.5, clip: 'tour', ci: 9.6, r0: [210, 48, 1520], r1: [250, 70, 1440], cap: 'Account', mont: 1 },
  { k: 'shot', t0: 31.5, t1: 32.0, clip: 'tour', ci: 11.9, r0: [0, 228, 1440], r1: [40, 250, 1360], cap: 'Terms', mont: 1 },
  // the payoff: three before/after wipes
  { k: 'ba', t0: 32, t1: 34, old: ['old2-home', .5], neo: ['home', 14.0], w0: .3, w1: 1.05 },
  { k: 'ba', t0: 34, t1: 36, old: ['old2-feed', .5], neo: ['cab4', 3.4], w0: .3, w1: 1.05 },
  { k: 'ba', t0: 36, t1: 38, old: ['old2-tension', .5], neo: ['cab2', 8.4], nr: [[60, 60, 1300], [100, 90, 1220]], w0: .3, w1: 1.05 },
  { k: 'end', t0: 38, t1: 42 }];
const TOTAL = SEC.total;

/* the layer grid: five layers from the layer take, the strikes from the conflict take */
const TILES = [
  ['lay', 1.3, 'Night lights', 'NASA', '#ffc46b'], ['lay', 2.6, 'Damage maps', 'Copernicus', '#f2f5f9'], ['lay', 3.9, 'Displaced people', 'UNHCR', '#c3b1ff'],
  ['lay', 5.2, 'Airspace warnings', 'EASA', '#f2c94c'], ['lay', 6.6, 'Fires', 'NASA FIRMS', '#ff7a3d'], ['war', 2.2, 'Strikes', 'confirmed or estimated', '#ff6b57']];
const TW = 540, TH = 304, GX = 24, GL = (1920 - 3 * TW - 2 * GX) / 2, GT = 232, TCROP = [560, 100, 800];
const tileRect = i => [GL + (i % 3) * (TW + GX), GT + Math.floor(i / 3) * (TH + GX), TW, TH];
{ const g = $('#grid'); g.innerHTML = TILES.map(t => `<div class="tile"><img><img><b><i style="background:${t[4]}"></i>${t[2]} <span>${t[3]}</span></b></div>`).join(''); }

/* film grain */
{ const g = $('#gr'), x = g.getContext('2d'), id = x.createImageData(g.width, g.height); let s = 7;
  for (let i = 0; i < id.data.length; i += 4) { s = s * 16807 % 2147483647; const v = (s / 2147483647) * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255 }
  x.putImageData(id, 0, 0) }

/* camera: a rect of the frame filling the screen; ex zooms about the rect's centre; dx/dy move the whole picture */
function cam(el, src, r, o = {}) {
  img(el, src);
  let [x, y, w] = r; const ex = o.ex || 1;
  if (ex !== 1) { const cx = x + w / 2, cy = y + w * 9 / 32; w /= ex; x = cx - w / 2; y = cy - w * 9 / 32 }
  const S = 1920 / w;
  el.style.transformOrigin = '0 0';
  el.style.transform = `translate(${(o.dx || 0).toFixed(1)}px,${(o.dy || 0).toFixed(1)}px) scale(${S.toFixed(5)}) translate(${(-x).toFixed(2)}px,${(-y).toFixed(2)}px)`;
  el.style.opacity = o.a == null ? 1 : o.a;
  const f = []; if (o.br != null && o.br !== 1) f.push(`brightness(${o.br.toFixed(3)})`); if (o.sat != null) f.push(`saturate(${o.sat})`);
  el.style.filter = f.join(' ') || 'none';
  el.style.clipPath = o.clip || 'none';
  return { x, y, w, S };
}
const rectAt = (s, u) => { const e = sine(u); return [lerp(s.r0[0], s.r1[0], e), lerp(s.r0[1], s.r1[1], e), lerp(s.r0[2], s.r1[2], e)] };

/* the words: each word rises into place, one after another, quickly; they leave with the cut */
let capFor = null;
function caption(s, local) {
  const C = $('#cap');
  if (capFor !== s) { capFor = s; C.className = 'cap' + (s.hook ? ' hook' : '') + (s.capTop ? ' top' : ''); C.innerHTML = s.cap.split(' ').map((w, i) => (i ? '<span class="w"> </span>' : '') + `<span class="w">${w}</span>`).join('') }
  C.style.opacity = 1;
  const at = s.mont ? .02 : (s.capAt ?? .2), step = s.mont ? 0 : .06, dur = s.mont ? .1 : .17;
  let i = 0; for (const w of C.children) { if (w.textContent === ' ') { w.style.opacity = 1; continue } const e = out3((local - at - i * step) / dur); w.style.opacity = e; w.style.transform = `translateY(${((1 - e) * (s.mont ? 16 : 40)).toFixed(1)}px)`; i++ }
  const Sc = $('#scr'); Sc.style.opacity = s.mont ? 1 : out3(ramp(local, .14, .45)).toFixed(3);
  Sc.style.background = `linear-gradient(to top, rgba(4,7,12,${s.scrim || .86}) 0%, rgba(4,7,12,${(s.scrim || .86) * .62}) 24%, rgba(4,7,12,0) 50%)`;
}

/* a shot drawn into a layer at time t (which may run a little past either end, for transitions) */
function drawShot(el, s, t, o = {}) {
  const local = t - s.t0, len = s.t1 - s.t0, u = clamp(local / len);
  const r = rectAt(s, u);
  return cam(el, fr(s.clip, s.ci + clamp(local, -.2, len + .2)), r, o);
}

function render(t) {
  waits.length = 0;
  const A = $('#A'), B = $('#B'), G = $('#G');
  for (const e of [A, B, G]) { e.style.opacity = 0; e.style.clipPath = 'none' }
  for (const id of ['#cap', '#scr', '#pop', '#grid', '#pills', '#bl', '#ovB', '#ovA', '#ttl', '#end', '#flash']) $(id).style.opacity = 0;
  for (const id of ['#cap', '#scr', '#pop']) $(id).style.translate = '0px 0px';
  $('#cam').style.transform = 'none';
  const gr = $('#gr'); gr.style.transform = `translate(${-(Math.floor(t * 977) % 64)}px,${-(Math.floor(t * 613) % 64)}px)`;

  let k = SH.findIndex(s => t >= s.t0 && t < s.t1); if (k < 0) k = SH.length - 1;
  const s = SH[k], local = t - s.t0, len = s.t1 - s.t0, nx = SH[k + 1];

  if (s.k === 'shot') {
    // transitions: the zoom-through and the pushes are short and sharp, on the cut
    let o = {}, ghost = false;
    if (s.tin === 'zoom' && local < .2) o.ex = 1 + .22 * (1 - out3(local / .2));
    if (nx && nx.tin === 'zoom' && t > s.t1 - .14) { const u = ramp(t, s.t1 - .14, s.t1); o.ex = (o.ex || 1) * (1 + .5 * in2(u)); o.br = 1 + .25 * u; ghost = u }
    if (s.mont) o.ex = (o.ex || 1) * (1 + .05 * (1 - out3(local / .18)));
    let pushIn = null;
    if (s.tin === 'push' || s.tin === 'up') { const PW = .14; if (local < PW) pushIn = { u: io(.5 + local / PW / 2), prev: SH[k - 1], up: s.tin === 'up' } }
    if (nx && (nx.tin === 'push' || nx.tin === 'up') && t > s.t1 - .14) pushIn = { u: io((t - (s.t1 - .14)) / .28), prev: s, next: nx, up: nx.tin === 'up', early: true };
    // the pop: the shot dims under the lifted card
    let popU = 0; if (s.pop) popU = out3(ramp(local, s.pop.at, s.pop.at + .3));
    if (popU) o.br = (o.br || 1) * lerp(1, s.pop.dim ?? .5, popU);
    if (pushIn) {
      const u = pushIn.u, W = pushIn.up ? 1080 : 1920, prev = pushIn.early ? s : pushIn.prev, next = pushIn.early ? pushIn.next : s;
      const d1 = -u * W, d2 = (1 - u) * W;
      const oP = pushIn.up ? { dy: d1 } : { dx: d1 }, pl = t - prev.t0;
      const pu = prev.pop ? out3(ramp(pl, prev.pop.at, prev.pop.at + .3)) : 0;
      if (pu) oP.br = lerp(1, prev.pop.dim ?? .5, pu);
      const cp = drawShot(A, prev, t, oP);
      drawShot(B, next, t, pushIn.up ? { dy: d2 } : { dx: d2 });
      if (pu) pop(prev, cp, pl, oP);
      if (prev.cap) { caption(prev, pl); const tr = `${oP.dx || 0}px ${oP.dy || 0}px`; $('#cap').style.translate = tr; $('#scr').style.translate = tr }
    } else {
      const c = drawShot(A, s, t, o);
      if (s.pop && popU > 0) pop(s, c, local);
    }
    if (s.cap && !pushIn) caption(s, local);
  }

  if (s.k === 'ba') {   // the old page full screen, a hard line wipes the new one over it
    const u = io(ramp(local, s.w0, s.w1)), X = u * 1920;
    // keep the montage's speed into the hold: the push-in starts fast and slows, but never stops (no zoom that reverses)
    const lu = clamp(local / len), du = .4 * lu + .6 * out3(lu);
    const dr = [lerp(0, 140, du), lerp(0, 79, du), lerp(1920, 1640, du)];
    cam(A, fr(s.old[0], s.old[1] + local), dr, { sat: .8, br: .92 });
    const nr = s.nr ? s.nr[0].map((v, j) => lerp(v, s.nr[1][j], du)) : dr;
    cam(B, fr(s.neo[0], s.neo[1] + local), nr, { clip: `inset(0 ${(1920 - X).toFixed(1)}px 0 0)` });
    const L = $('#bl'); L.style.left = X + 'px'; L.style.opacity = u > 0 && u < 1 ? 1 : 0;
    const oB = $('#ovB'), oA = $('#ovA'), cb = $('#cb');
    oB.style.opacity = 1; oB.style.clipPath = `inset(0 0 0 ${X.toFixed(1)}px)`;
    oA.style.opacity = 1; oA.style.clipPath = `inset(0 ${(1920 - X).toFixed(1)}px 0 0)`;
    cb.style.opacity = out3(ramp(local, 0, .1)).toFixed(3); cb.style.transform = `scale(${lerp(.84, 1, back(ramp(local, 0, .22))).toFixed(4)})`;
  }

  if (s.k === 'title') {   // the name, on the beat, with one flash and a short shake
    cam(A, fr(s.clip, s.ci + local), [lerp(0, 120, sine(local / len)), lerp(0, 68, sine(local / len)), lerp(1920, 1680, sine(local / len))], { br: .36 });
    const T = $('#ttl'); T.style.opacity = 1;
    const w = T.querySelectorAll('.w');
    [0, .5].forEach((at, i) => { const e = out3((local - at) / .14); w[i].style.opacity = local >= at ? 1 : 0; w[i].style.transform = `scale(${lerp(1.14, 1, e).toFixed(4)})` });
    const f = $('#flash'); f.style.opacity = (.85 * (1 - out3(local / .28))).toFixed(3);
    const sh = local < .2 ? (1 - local / .2) * 12 : 0; $('#cam').style.transform = `translate(${(Math.sin(local * 90) * sh).toFixed(1)}px,${(Math.cos(local * 70) * sh * .6).toFixed(1)}px)`;
  }

  if (s.k === 'grid') {
    const g = $('#grid'); g.style.opacity = 1;
    const zt = ramp(local, len - .3, len), z = io(zt);   // the last 0.3 s: the fires tile grows to the full frame
    // the whole board drifts in slowly so it never holds still; back to 1:1 as the fires tile fills the frame (matches the next cut)
    g.style.transformOrigin = '960px 540px'; g.style.transform = `scale(${(1 + .04 * sine(local / len) * (1 - z)).toFixed(4)})`;
    [...g.children].forEach((el, i) => {
      const [x, y, w, h] = tileRect(i), T = TILES[i], e = out3((local + .1 - i * .11) / .2);
      let X = x, Y = y, Wd = w, Ht = h, a = e, sc = lerp(.9, 1, e);
      if (i === 4) { X = lerp(x, 0, z); Y = lerp(y, 0, z); Wd = lerp(w, 1920, z); Ht = lerp(h, 1080, z); if (z > 0) sc = 1 }
      else if (z > 0) { a = e * (1 - z); sc = 1 - .05 * z }
      el.style.left = X + 'px'; el.style.top = Y + 'px'; el.style.width = Wd + 'px'; el.style.height = Ht + 'px';
      el.style.opacity = a; el.style.transform = `scale(${sc.toFixed(4)})`; el.style.zIndex = i === 4 ? 2 : 1;
      el.style.borderRadius = (12 * (1 - z * (i === 4))) + 'px';
      const ims = el.querySelectorAll('img'), K = Wd / TCROP[2], f = (T[1] + local * .45) * FPS, f0 = Math.floor(f);
      img(ims[0], frN(T[0], f0)); img(ims[1], frN(T[0], f0 + 1)); ims[1].style.opacity = (f - f0).toFixed(3);
      for (const im of ims) { im.style.width = (1920 * K) + 'px'; im.style.height = (1080 * K) + 'px'; im.style.transform = `translate(${(-TCROP[0] * K).toFixed(1)}px,${(-TCROP[1] * K).toFixed(1)}px)` }
      el.querySelector('b').style.opacity = i === 4 ? 1 - z : 1;
    });
    const P = $('#pills'); P.style.opacity = 1 - z;
    [...P.children].forEach((el, j) => { const e = out3((local - 1.0 - j * .07) / .16); el.style.opacity = e; el.style.transform = `translateY(${((1 - e) * 18).toFixed(1)}px)` });
    const sv = { ...s, capTop: 1, capAt: .1, scrim: 0 }; caption(sv, local); $('#scr').style.opacity = 0; $('#cap').style.opacity = 1 - z;
  }

  if (s.k === 'end') {
    const u = local, fade = 1 - ramp(t, s.t1 - .9, s.t1);
    const E = $('#end'); E.style.opacity = fade;
    const mk = E.querySelector('.mk'), m = out3(ramp(u, .1, .5)); mk.style.opacity = m; mk.style.transform = `scale(${lerp(.86, 1, back(ramp(u, .1, .5))).toFixed(4)})`;
    const h = E.querySelector('h1'), hh = out3(ramp(u, .3, .62)); h.style.opacity = hh; h.style.transform = `translateY(${((1 - hh) * 30).toFixed(1)}px)`;
    E.querySelector('.tg').style.opacity = out3(ramp(u, .8, 1.2)); E.querySelector('.u').style.opacity = out3(ramp(u, 1.1, 1.5));
    E.querySelector('.fn').style.opacity = out3(ramp(u, 1.4, 1.8));
    const f = $('#flash'); f.style.opacity = (.3 * (1 - out3(u / .25))).toFixed(3);
  }
  return Promise.all(waits);
}

/* the lifted card: starts exactly over its place on screen, rises to its spot with a small overshoot */
function pop(s, c, local, off = {}) {
  const P = s.pop, u = ramp(local, P.at, P.at + .32), e = back(u), [x, y, w, h] = P.r;
  const sx = (x - c.x) * c.S, sy = (y - c.y) * c.S, sw = w * c.S;
  const tw = w * P.to[2], tx = P.to[0] - tw / 2, ty = P.to[1] - h * P.to[2] / 2;
  const W = lerp(sw, tw, e), X = lerp(sx, tx, e), Y = lerp(sy, ty, e), K = W / w;
  const el = $('#pop'), im = $('#popi');
  img(im, fr(s.clip, s.ci + local));
  el.style.opacity = 1; el.style.left = (X + (off.dx || 0)) + 'px'; el.style.top = (Y + (off.dy || 0)) + 'px'; el.style.width = W + 'px'; el.style.height = (h * K) + 'px';
  im.style.width = (1920 * K) + 'px'; im.style.height = (1080 * K) + 'px'; im.style.transform = `translate(${(-x * K).toFixed(2)}px,${(-y * K).toFixed(2)}px)`;
  el.style.borderRadius = lerp(4, 14, out3(u)) + 'px';
}

window.render = render; window.TOTAL = TOTAL;
window.PLAN = { SH, SEC, TOTAL, TILES };
