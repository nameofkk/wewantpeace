/* Third cut. One function of time draws each frame. No mock browser, no labels, no wipe:
   the old pages full screen, the home page's own opening, the cabin with a focus pull per wall, one match cut, the name.
   Rules applied after research: every line lands and holds at least 1 s before anything moves, 60px lines,
   one motion technique (the focus pull) carried through, real interface sounds only, repeated shots cut. */
const $ = s => document.querySelector(s);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, u) => a + (b - a) * u;
const io = u => (u = clamp(u), u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const sine = u => (1 - Math.cos(Math.PI * clamp(u))) / 2;
const out3 = u => 1 - Math.pow(1 - clamp(u), 3);
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const FPS = 30, COUNTS = window.COUNTS || {};
const pad = n => String(n).padStart(5, '0');
const fr = (clip, cs) => { const n = COUNTS[clip] || 1; return `frames/${clip}/${pad(clamp(Math.round(cs * FPS), 0, n - 1))}.jpg` };
const waits = [];
const img = (el, src) => { if (el.dataset.s !== src) { el.dataset.s = src; el.src = src; waits.push(el.decode().catch(() => { })) } };

/* letters come out of a blur one after another, with the home page's own timing:
   0.019 s a letter, 0.028 s a word, a breath after commas and full stops, each letter 0.55 s */
function setLetters(el, lines, d0, k = 1) {
  let d = d0, h = '';
  lines.forEach(ln => { h += '<span class="ln">'; ln.split(' ').forEach((w, k) => { if (k) h += '<span class="c" data-d="' + d.toFixed(3) + '"> </span>';
    [...w].forEach(ch => { h += '<span class="c" data-d="' + d.toFixed(3) + '">' + ch + '</span>'; d += k * (.019 + (ch === ',' ? .2 : /[.!]/.test(ch) ? .46 : 0)) }); d += k * .028 }); h += '</span>' });
  el.innerHTML = h; el.dataset.end = (d + .55).toFixed(3);
}
const bez = u => 1 - Math.pow(1 - clamp(u), 2.6);   // close to cubic-bezier(.2,.7,.2,1)
function drawLetters(el, local) { for (const c of el.children.length ? el.querySelectorAll('.c') : []) { const u = bez((local - +c.dataset.d) / .55); c.style.opacity = u; c.style.filter = u < 1 ? `blur(${(1 - u) * 6}px)` : 'none' } }

/* ---- the plan ---- */
const CARDS = [ // [start, end, lines]
  [0.0, 4.4, ['Until December 2026,', 'WeWantPeace looked like this.']],
  [14.3, 17.3, ['Now it opens like this.']]];
const OLD = [ // [start, clip, slate, focus x, focus y]
  [4.4, 'old2-home', '', .42, .38], [6.3, 'old2-tension', '', .5, .4],
  [8.2, 'old2-feed', '', .45, .45], [10.1, 'old2-map', '', .55, .5], [12.0, 'old2-landing', '', .62, .5]];
const OLD_END = 14.3, OLD_PUSH = 12.7, OLD_FADE = 13.3;
const HOME = [17.3, 0.4, 21.5];          // video start, clip in, clip out
const HOME_END = HOME[0] + HOME[2] - HOME[1];
/* when the last letter of a line has landed, with the same timing setLetters uses */
const landAt = (lines, d0, k = 1) => { let d = d0, last = d0; for (const ln of lines) for (const w of ln.split(' ')) { for (const ch of w) { last = d; d += k * (.019 + (ch === ',' ? .2 : /[.!]/.test(ch) ? .46 : 0)) } d += k * .028 } return last + .55 };
const CAP_D0 = .15, CAP_K = .62;
/* each wall: the line lands, holds at least 1.1 s, then the focus pulls in (0.8 s) while the line leaves */
const pullOf = cap => { const a = Math.max(landAt([cap], CAP_D0, CAP_K) + 1.1, .15 + cap.length / 17); return [a, a + .8] };   // and never under ~17 characters a second
const WALLS = [ // [clip, clip in, clip out, caption, focus x, focus y, push]
  ['cab2', 0.0, 5.0, 'Each report, placed where it happened.', .5, .42, 1.05],
  ['cab2', 5.0, 10.4, 'Estimated until three outlets agree.', .42, .42, 1.06],
  ['cab3', 0.7, 7.0, 'Unconfirmed alerts stay under a cover.', .36, .56, 1.1],
  ['cab4', 0.3, 5.05, 'Today\u2019s brief, printed as a newspaper.', .45, .3, 1.05]];
const WALL_AT = []; { let t = HOME_END; for (const w of WALLS) { WALL_AT.push(t); t += w[2] - w[1] } }
const WALLS_END = WALL_AT[WALL_AT.length - 1] + WALLS[WALLS.length - 1][2] - WALLS[WALLS.length - 1][1];
const MATCH = [WALLS_END, WALLS_END + 1.45, WALLS_END + 3.75];   // old map, then the globe in the window
const END = [MATCH[2], MATCH[2] + 5.8];
const TOTAL = END[1];

/* film grain: one noise field, moved every frame */
{ const g = $('#gr'), x = g.getContext('2d'), id = x.createImageData(g.width, g.height); let s = 7;
  for (let i = 0; i < id.data.length; i += 4) { s = s * 16807 % 2147483647; const v = (s / 2147483647) * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255 }
  x.putImageData(id, 0, 0) }

let cardBuilt = -1;
function shot(el, src, o) {   // a full-screen shot: slow push toward a point, optional blur and grade
  img(el, src); el.style.opacity = o.a == null ? 1 : o.a;
  el.style.transformOrigin = `${(o.fx ?? .5) * 100}% ${(o.fy ?? .5) * 100}%`;
  el.style.transform = `scale(${o.s || 1})`;
  const f = []; if (o.blur > .05) f.push(`blur(${o.blur.toFixed(2)}px)`); if (o.br != null) f.push(`brightness(${o.br.toFixed(3)})`);
  if (o.sat != null) f.push(`saturate(${o.sat})`); if (o.con != null) f.push(`contrast(${o.con})`);
  el.style.filter = f.join(' ') || 'none';
}
function render(t) {
  waits.length = 0;
  const A = $('#A'), B = $('#B'), K = $('#sk'), P = $('#txp');
  for (const e of [A, B, K]) e.style.opacity = 0;
  $('#tx').style.opacity = 0; $('#sl').style.opacity = 0; $('#end').style.opacity = 0;
  const gr = $('#gr'); gr.style.transform = `translate(${-(Math.floor(t * 977) % 64)}px,${-(Math.floor(t * 613) % 64)}px)`;

  /* cards on the stars */
  CARDS.forEach(([a, b, lines], i) => {
    if (t < a || t >= b) return;
    if (cardBuilt !== i) { setLetters(P, lines, i === 0 ? .45 : .25); cardBuilt = i }
    img(K, fr('home', 0)); K.style.opacity = i === 0 ? ramp(t, 0, .6) : 1; K.style.transform = 'none'; K.style.filter = 'none';
    const T = $('#tx'), o = ramp(t, b - .55, b);
    T.style.opacity = 1 - o; T.style.filter = o > 0 ? `blur(${o * 5}px)` : 'none'; T.style.transform = `translateY(${-10 * sine(o)}px)`;
    drawLetters(P, t - a);
  });

  /* the old site: every page full screen, cooled and a little flat, each with a slow push; the last one's dot map becomes the stars */
  if (t >= OLD[0][0] && t < OLD_END) {
    let k = 0; while (k < OLD.length - 1 && t >= OLD[k + 1][0]) k++;
    const [st, clip, slate, fx, fy] = OLD[k], next = k < OLD.length - 1 ? OLD[k + 1][0] : OLD_END, local = t - st;
    const last = k === OLD.length - 1;
    const s = last ? lerp(1, 1.9, io(ramp(t, OLD_PUSH, OLD_END))) : lerp(1, 1.045, sine(local / (next - st)));
    const a = (k === 0 ? out3(ramp(t, st, st + .4)) : 1) * (last ? 1 - ramp(t, OLD_FADE + .25, OLD_END) : 1);
    shot(A, fr(clip, .5 + local), { s, fx, fy, sat: .74, br: last ? lerp(.9, .55, ramp(t, OLD_PUSH, OLD_END)) : .9, con: .95, a });
    if (last) { img(K, fr('home', 0)); K.style.opacity = ramp(t, OLD_FADE, OLD_END); K.style.transform = 'none'; K.style.filter = 'none' }
  }

  /* the new home page, its own opening and the slow walk into the cabin, untouched */
  if (t >= HOME[0] && t < HOME_END) shot(A, fr('home', HOME[1] + t - HOME[0]), {});

  /* the cabin: each wall arrives out of focus with one line over it, the focus pulls in, then a slow push */
  if (t >= HOME_END && t < WALLS_END) {
    let k = 0; while (k < WALLS.length - 1 && t >= WALL_AT[k + 1]) k++;
    const [clip, ci, co, cap, fx, fy, push] = WALLS[k], len = co - ci, local = t - WALL_AT[k];
    const PULL = pullOf(cap), pull = sine(ramp(local, PULL[0], PULL[1])), away = sine(ramp(local, len - .3, len));
    const blur = k === 0 ? lerp(18, 0, pull) * ramp(local, 0, .45) : lerp(18, 0, pull);
    shot(A, fr(clip, ci + local), { s: lerp(1, push, sine(ramp(local, PULL[0] - .1, len))), fx, fy, blur: Math.max(blur, 16 * away), br: lerp(.42, 1, pull) * lerp(1, .7, away) });
    if (k === 0 && local < .45) shot(B, fr('home', HOME[2] + local), { a: 1 - sine(local / .45) });   // the arrival frame melts into the same view
    if (cardBuilt !== 10 + k) { setLetters(P, [cap], CAP_D0, CAP_K); cardBuilt = 10 + k }
    const T = $('#tx'), o = ramp(local, PULL[0] - .05, PULL[0] + .45);
    T.style.opacity = 1 - o; T.style.filter = o > 0 ? `blur(${o * 5}px)` : 'none'; T.style.transform = `translateY(${-8 * sine(o)}px)`;
    drawLetters(P, local);
  }

  /* one match cut: the old flat map, then the same world in the cabin window */
  if (t >= MATCH[0] && t < MATCH[2]) {
    if (t < MATCH[1]) { const u = ramp(t, MATCH[0], MATCH[1]); shot(A, fr('old2-map', 1.0 + (t - MATCH[0])), { s: lerp(1.02, 1.07, sine(u)), fx: .5, fy: .5, sat: .74, br: .9 * lerp(.6, 1, ramp(t, MATCH[0], MATCH[0] + .25)), con: .95 }) }
    else { const u = ramp(t, MATCH[1], MATCH[2]); shot(A, fr('home', HOME[2] + .1 + (t - MATCH[1])), { s: lerp(1.07, 1.0, sine(u)), fx: .5, fy: .5, br: 1 - .6 * ramp(t, MATCH[2] - .5, MATCH[2]) }) }
  }

  /* the name */
  if (t >= END[0]) {
    const u = t - END[0], fade = 1 - ramp(t, END[1] - .8, END[1]);
    img(K, fr('home', 0)); K.style.opacity = ramp(u, 0, .5) * fade; K.style.transform = 'none'; K.style.filter = 'none';
    const E = $('#end'), H = $('#eh'); E.style.opacity = fade;
    if (!H.dataset.end) setLetters(H, ['WeWantPeace'], .55);
    drawLetters(H, u);
    const mk = E.querySelector('.mk'), m = bez(ramp(u, .3, 1.1)); mk.style.opacity = m; mk.style.filter = `blur(${(1 - m) * 5}px)`; mk.style.transform = `scale(${lerp(.94, 1, m)})`;
    E.querySelector('.tg').style.opacity = out3(ramp(u, 1.35, 2.1)); E.querySelector('.u').style.opacity = out3(ramp(u, 1.7, 2.4));
    E.querySelector('.fn').style.opacity = out3(ramp(u, 2.2, 2.9));
  }
  return Promise.all(waits);
}
window.render = render; window.TOTAL = TOTAL;
window.PLAN = { landAt, pullOf, CARDS, OLD, OLD_END, HOME, HOME_END, WALLS, WALL_AT, WALLS_END, MATCH, END, TOTAL };
