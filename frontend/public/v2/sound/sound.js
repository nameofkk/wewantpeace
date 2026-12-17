/* WeWantPeace cabin sound
 *
 * - On by default (owner's call, 2026-12-14). Nothing plays before a tap or key press (browser autoplay rules).
 * - Two layers of background, both made live in the browser, so there is no music file to download
 *   and the background never repeats:
 *     1. cabin air: ventilation noise shaped to NASA's NC-50 module limit (ISS requirement),
 *        about 8 dB quieter at the window (Cupola 49.2 dBA vs Node 2 57.5 dBA, NASA ICES-2024-354)
 *     2. sparse tones: one soft note per loop, loops of unrelated lengths (Eno's method for
 *        Music for Airports "2/1"), so the pattern does not come back in any listening session
 * - Control sounds are real recordings of the same kind of object as each control in the cabin
 *   design (metal toggle, red safety cover, mechanical key, rotary switch, console fader, plastic
 *   card, newspaper, flight-suit sleeves). Sources: Freesound, CC0 or CC BY only, listed per file in
 *   sfx/credits.json (CC BY ones need the credit line shown on the about page). Each control has
 *   several real takes and a different one plays each time. Screen sounds are synthesized here.
 * - Pauses when the tab is hidden. Every sound has a visible counterpart on screen.
 */
(function (W) {
  'use strict';
  var LS = 'wwp.sound.v1';
  var D = W.document;
  var scriptSrc = (D && D.currentScript && D.currentScript.src) || '';
  var BASE = scriptSrc ? scriptSrc.replace(/[^/]*$/, '') : '/v2/sound/';

  /* ---------- small helpers ---------- */
  function rng(seed) { var a = seed >>> 0; return function () { a = (a + 0x6D2B79F5) >>> 0; var t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function db(x) { return Math.pow(10, x / 20); }

  // in-place iterative radix-2 FFT (re, im: Float64Array, length power of 2); inverse if inv
  function fft(re, im, inv) {
    var n = re.length, i, j, k, l;
    for (i = 1, j = 0; i < n; i++) { var bit = n >> 1; for (; j & bit; bit >>= 1) j ^= bit; j ^= bit; if (i < j) { var t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
    for (l = 2; l <= n; l <<= 1) {
      var ang = (inv ? 2 : -2) * Math.PI / l, wr = Math.cos(ang), wi = Math.sin(ang);
      for (i = 0; i < n; i += l) {
        var cr = 1, ci = 0;
        for (k = 0; k < l / 2; k++) {
          var a = i + k, b = a + l / 2;
          var tr = re[b] * cr - im[b] * ci, ti = re[b] * ci + im[b] * cr;
          re[b] = re[a] - tr; im[b] = im[a] - ti; re[a] += tr; im[a] += ti;
          var nr = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = nr;
        }
      }
    }
    if (inv) for (i = 0; i < n; i++) { re[i] /= n; im[i] /= n; }
  }

  // NC-50 octave band levels (ANSI S12.2), the ISS continuous noise limit for a module
  var NC50 = [[31.5, 77], [63, 71], [125, 64], [250, 58], [500, 54], [1000, 51], [2000, 49], [4000, 48], [8000, 47], [16000, 40]];
  function ncLevel(f) {
    if (f <= NC50[0][0]) return NC50[0][1];
    for (var i = 1; i < NC50.length; i++) if (f <= NC50[i][0]) {
      var a = NC50[i - 1], b = NC50[i], t = Math.log(f / a[0]) / Math.log(b[0] / a[0]);
      return a[1] + (b[1] - a[1]) * t;
    }
    return NC50[NC50.length - 1][1] - 12 * Math.log2(f / 16000);
  }
  // one channel of seamless noise whose octave-band spectrum follows NC-50 (built in the frequency domain, so it loops without a seam)
  function cabinNoise(n, sr, rand) {
    var re = new Float64Array(n), im = new Float64Array(n);
    for (var k = 1; k < n / 2; k++) {
      var f = k * sr / n;
      var lvl = ncLevel(f) - 10 * Math.log10(f);           // octave band level -> level per Hz
      var hp = f < 45 ? Math.pow(f / 45, 4) : 1;            // phones cannot play below ~45 Hz
      var amp = db(lvl) * hp, ph = rand() * 2 * Math.PI;
      re[k] = amp * Math.cos(ph); im[k] = amp * Math.sin(ph);
      re[n - k] = re[k]; im[n - k] = -im[k];
    }
    fft(re, im, true);
    var out = new Float32Array(n), s = 0, i;
    for (i = 0; i < n; i++) s += re[i] * re[i];
    var g = 0.25 / Math.sqrt(s / n);                         // RMS 0.25 (-12 dBFS) before the bus gain
    for (i = 0; i < n; i++) out[i] = re[i] * g;
    return out;
  }
  /* the background made ahead (owner 12-14 night: "fade-in takes too long; when you enter the cabin from the video the music
     has to play properly"). Building the air noise and the room tails took about 150 ms of script, so the background used to wait
     until the first tap and then until the camera stopped, and only then faded in over 7 s. Now the numbers are made while the
     page is idle, a few milliseconds per slice, before anyone taps; the tap only copies them into sound and starts at once */
  var PRE = { sr: 48000, bsr: 48000, n: 1 << 18, bed: null, ir: {}, done: false, jobs: null, run: false, urgent: false, cb: [] };
  // one channel of the NC-50 air as a resumable job: fill the spectrum, bit-reverse, 18 FFT stages, scale
  function noiseJob(n, sr, rand, out) {
    var re = new Float64Array(n), im = new Float64Array(n), ph = 0, k = 1, i = 1, j = 0, l = 2, blk = 0, kk = 0, cr = 1, ci = 0, s = 0;
    return function (budget) {
      var t0 = Date.now();
      while (Date.now() - t0 < budget) {
        if (ph === 0) {        // the spectrum (the same as cabinNoise)
          for (var e = Math.min(n / 2, k + 4096); k < e; k++) {
            var f = k * sr / n, lvl = ncLevel(f) - 10 * Math.log10(f), hp = f < 45 ? Math.pow(f / 45, 4) : 1, amp = db(lvl) * hp, a = rand() * 2 * Math.PI;
            re[k] = amp * Math.cos(a); im[k] = amp * Math.sin(a); re[n - k] = re[k]; im[n - k] = -im[k];
          }
          if (k >= n / 2) ph = 1;
        } else if (ph === 1) { // bit reversal
          for (var e2 = Math.min(n, i + 16384); i < e2; i++) { var bit = n >> 1; for (; j & bit; bit >>= 1) j ^= bit; j ^= bit; if (i < j) { var x = re[i]; re[i] = re[j]; re[j] = x; x = im[i]; im[i] = im[j]; im[j] = x; } }
          if (i >= n) { ph = 2; l = 2; blk = 0; kk = 0; cr = 1; ci = 0; }
        } else if (ph === 2) { // butterflies, inverse transform, resumable inside a stage
          var ang = 2 * Math.PI / l, wr = Math.cos(ang), wi = Math.sin(ang), h = l / 2, cnt = 0;
          while (cnt < 8192 && l <= n) {
            var A = blk + kk, B = A + h, tr = re[B] * cr - im[B] * ci, ti = re[B] * ci + im[B] * cr;
            re[B] = re[A] - tr; im[B] = im[A] - ti; re[A] += tr; im[A] += ti;
            var nr = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = nr; cnt++;
            if (++kk >= h) { kk = 0; cr = 1; ci = 0; blk += l; if (blk >= n) { blk = 0; l <<= 1; if (l > n) break; ang = 2 * Math.PI / l; wr = Math.cos(ang); wi = Math.sin(ang); h = l / 2; } }
          }
          if (l > n) ph = 3;
        } else {               // 1/n of the inverse, then RMS 0.25 (-12 dBFS) as cabinNoise does
          for (var q = 0; q < n; q++) s += (re[q] / n) * (re[q] / n);
          var g = 0.25 / Math.sqrt(s / n);
          for (q = 0; q < n; q++) out[q] = re[q] / n * g;
          return true;
        }
      }
      return false;
    };
  }
  function irJob(secs, sr, rand, d, c) {
    var n = d.length, i = 0;
    return function (budget) { var t0 = Date.now(); while (i < n && Date.now() - t0 < budget) { var e = Math.min(n, i + 8192); irData(secs, sr, rand, c, d, i, e); i = e; } if (i >= n) { delete d.st; return true; } return false; };
  }
  // the two room tails at one rate. A convolver takes only a buffer at its context's own rate, so when the context turns out to run
  // at another rate (44.1 kHz on many computers) the tails are made again at that rate; a tail at the old rate stops where it is
  function irFor(sr) {
    var jobs = [];
    [6, 1.6].forEach(function (secs, k) {
      var old = PRE.ir[secs]; if (old && old.sr === sr) return; if (old) old.dead = true;
      var ch = [new Float32Array(Math.floor(secs * sr)), new Float32Array(Math.floor(secs * sr))], rr = rng(k ? 777 : 4242), o = PRE.ir[secs] = { sr: sr, ch: ch, done: false };
      var j0 = irJob(secs, sr, rr, ch[0], 0), j1 = irJob(secs, sr, rr, ch[1], 1);
      jobs.push(function (b) { return o.dead || j0(b); }, function (b) { return o.dead || j1(b); }, function () { o.done = true; return true; });
    });
    return jobs;
  }
  function prepare() {
    if (PRE.jobs) return;
    var sr = PRE.bsr = PRE.sr, n = PRE.n, r = rng(20261214), bed = [new Float32Array(n), new Float32Array(n)];
    PRE.jobs = [noiseJob(n, sr, r, bed[0]), noiseJob(n, sr, r, bed[1]), function () { PRE.bed = bed; return true; }].concat(irFor(sr));
    run();
  }
  // made ahead in idle moments, a few ms at a time; PRE.done once the air and both tails at the context's rate are ready
  function run() {
    if (PRE.run) return; PRE.run = true; PRE.done = false;
    var ric = function (f) { if (W.requestIdleCallback) W.requestIdleCallback(f, { timeout: 250 }); else setTimeout(f, 30); };
    var step = function (dl) {
      // an idle moment gives up to 8 ms; when the page is never idle the callback comes on its timeout and takes 6 ms anyway
      var budget = PRE.urgent ? 12 : dl && dl.didTimeout ? 6 : Math.max(2, Math.min(8, dl && dl.timeRemaining ? dl.timeRemaining() - 1 : 6));
      while (PRE.jobs.length && budget > 0) { var t0 = Date.now(); if (PRE.jobs[0](budget)) PRE.jobs.shift(); budget -= Date.now() - t0 + 0.5; }
      if (PRE.jobs.length) { if (PRE.urgent) setTimeout(step, 0); else ric(step); return; }
      PRE.run = false; PRE.done = !!PRE.bed; var cb = PRE.cb; PRE.cb = []; cb.forEach(function (f) { try { f(); } catch (e) { } });
    };
    ric(step);
  }
  // the context's real rate, known once it exists (made on the first mouse move or touch, before the tap)
  function rateIs(sr) {
    if (!sr || sr === PRE.sr) return; PRE.sr = sr;
    if (!PRE.jobs) return;                       // not started yet: prepare() makes everything at this rate
    var more = irFor(sr); if (!more.length) return;
    PRE.jobs = PRE.jobs.concat(more); run();
  }
  // a generated room tail for the tones (noise with a falling decay, darker as it fades); ours, no file
  function irData(secs, sr, rand, c, d, from, to) {
    // exp(-t/(secs*0.18)) and exp(-6.9 t/secs) by running products: the same curve, a fraction of the time
    var q1 = Math.exp(-1 / (sr * secs * 0.18)), q2 = Math.exp(-6.9 / (sr * secs)), st = d.st || (d.st = [0, 1, 1]);
    for (var i = from; i < to; i++) {
      var t = i / sr, k = 0.08 + 0.85 * st[1];                            // low-pass coefficient closes as the tail dies
      st[0] += k * ((rand() * 2 - 1) - st[0]);
      d[i] = st[0] * st[2] * (t < 0.03 ? t / 0.03 : 1);
      st[1] *= q1; st[2] *= q2;
    }
  }
  function roomIR(ctx, secs, rand) {
    var sr = ctx.sampleRate, n = Math.floor(secs * sr), b = ctx.createBuffer(2, n, sr), pre = PRE.ir[secs];
    // a convolver needs its own rate, so the copy made ahead counts only when the rates match
    if (pre && pre.sr === sr && pre.done) { b.copyToChannel ? (b.copyToChannel(pre.ch[0], 0), b.copyToChannel(pre.ch[1], 1)) : (b.getChannelData(0).set(pre.ch[0]), b.getChannelData(1).set(pre.ch[1])); return b; }
    for (var c = 0; c < 2; c++) { var d = b.getChannelData(c); irData(secs, sr, rand, c, d, 0, n); delete d.st; }
    return b;
  }

  /* ---------- the engine: works on a live AudioContext or an OfflineAudioContext ---------- */
  // name: [gain dB, pitch spread]. Takes come from BANK; which recording each control uses is PICK.
  var SFX = {
    toggle_on: [-3, 0.02], toggle_off: [-5, 0.02], guard_lift: [-10, 0.02], guard_close: [-4, 0.02],
    key: [-8, 0.03], pushbtn: [-12, 0.03], detent: [-19, 0.03], thunk: [-6, 0.02], fader_slide: [-18, 0.02],
    paper_slide: [-13, 0.02], paper_flap1: [-14, 0.03], paper_flap2: [-16, 0.03],
    card: [-14, 0.03], lift: [-13, 0.02], setdown: [-6, 0.02]
  };
  var MBANK = {"creak":[["m_creak_a1.mp3",0.0],["m_creak_a2.mp3",0.0],["m_creak_a3.mp3",0.0],["m_creak_b1.mp3",0.0],["m_creak_b2.mp3",0.0],["m_creak_b3.mp3",0.0],["m_creak_c1.mp3",0.0]],"valve":[["m_valve_a1.mp3",2.0],["m_valve_b1.mp3",2.0]],"pump":[["m_pump_a1.mp3",0.0]],"relay":[["m_relay_a1.mp3",0.0],["m_relay_a2.mp3",0.0],["m_relay_a3.mp3",0.0],["m_relay_a4.mp3",0.0]],"motor":[["m_motor_a1.mp3",2.0],["m_motor_a2.mp3",2.0],["m_motor_a3.mp3",2.0],["m_motor_b1.mp3",2.0],["m_motor_b2.mp3",2.0]],"fan":[["m_fan_a1.mp3",0.0],["m_fan_b1.mp3",0.0]]};   // station machinery takes: [file, level trim dB]
  var GROUPS = {
    toggle: ['toggle_on', 'toggle_off'], guard: ['guard_lift', 'guard_close'], key: ['key'], pushbtn: ['pushbtn'],
    detent: ['detent'], thunk: ['thunk'], fader: ['fader_slide'], card: ['card'],
    paper: ['paper_slide', 'paper_flap1', 'paper_flap2'], lift: ['lift'], setdown: ['setdown']
  };
  var GROUP_OF = {}; Object.keys(GROUPS).forEach(function (g) { GROUPS[g].forEach(function (n) { GROUP_OF[n] = g; }); });
  // the recording each control uses (chosen on the review page, 2026-12-13)
  var PICK_DEFAULT = { toggle: 'a', guard: 'a', key: 'a', pushbtn: 'a', detent: 'b', thunk: 'a', fader: 'a', card: 'a', paper: 'a', lift: 'a', setdown: 'a' };
  var PICK = {}; for (var pk in PICK_DEFAULT) PICK[pk] = PICK_DEFAULT[pk];
  // sound: { candidate: [[file, level trim dB], ...] } -- generated by the cutting script
  var BANK = {"toggle_on":{"a":[["toggle_on_a1",3.9],["toggle_on_a2",3.9],["toggle_on_a3",3.9]]},"toggle_off":{"a":[["toggle_off_a1",1.9],["toggle_off_a2",1.9],["toggle_off_a3",1.9]]},"guard_lift":{"a":[["guard_lift_a1",0.0]]},"guard_close":{"a":[["guard_close_a1",0.0]]},"key":{"a":[["key_a1",0.0],["key_a21",0.0]]},"pushbtn":{"a":[["pushbtn_a1",0.1],["pushbtn_a2",0.1],["pushbtn_a3",0.1]]},"detent":{"b":[["detent_b1",0.2],["detent_b2",0.2],["detent_b3",0.2]]},"thunk":{"a":[["thunk_a1",0.0],["thunk_a2",0.0],["thunk_a3",0.0]]},"fader_slide":{"a":[["fader_slide_a1",0.5],["fader_slide_a2",0.5],["fader_slide_a3",0.5]]},"card":{"a":[["card_a1",4.8],["card_a2",4.8],["card_a3",4.8]]},"paper_slide":{"a":[["paper_slide_a1",0.8]]},"paper_flap1":{"a":[["paper_flap1_a1",2.2]]},"paper_flap2":{"a":[["paper_flap2_a1",1.8]]},"lift":{"a":[["lift_a1",0.0]]},"setdown":{"a":[["setdown_a1",0.0]]}};
  var SYN = ['glass', 'glass_close', 'confirm', 'zoom_in', 'zoom_out', 'hud_on', 'hud_off', 'fader', 'chime', 'incoming', 'print', 'tear'];

  function createEngine(ctx, opt) {
    opt = opt || {};
    var base = opt.base || BASE, rand = rng(opt.seed || 20261213), E = {}, small = !!opt.small;
    // a last limiter, so nothing reaches the speaker above about -1.5 dBFS (matters on phones, where the clicks go up 9 dB)
    var lim = ctx.createDynamicsCompressor(); lim.threshold.value = -1.5; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.001; lim.release.value = 0.08;
    lim.connect(ctx.destination);
    var out = ctx.createGain(); out.gain.value = 1; out.connect(lim);
    // a gentle limiter so stacked sounds never clip
    var comp = ctx.createDynamicsCompressor(); comp.threshold.value = -10; comp.knee.value = 6; comp.ratio.value = 8; comp.attack.value = 0.003; comp.release.value = 0.15;
    comp.connect(out);
    var sfxBus = ctx.createGain(), bedBus = ctx.createGain(), toneBus = ctx.createGain(), room = ctx.createGain(), machBus = ctx.createGain();
    // Phone and tablet speakers play almost nothing below about 300 Hz and are held at arm's length. Measured 2026-12-14 at the
    // default volume: clicks peaked at -13 to -33 dBFS and the cabin air above 400 Hz sat at -57 dBFS, so on a phone it all
    // sounded like silence. On those screens the clicks go 9 dB hotter into the compressor and the air loses its rumble,
    // keeps its hiss and comes up 10 dB.
    var BED = db(small ? -8 : -18), TONE = db(small ? -2 : -6);
    // the background (cabin air, machinery, tones) passes through its own fader, so it can fade in on its own while clicks stay immediate
    var amb = ctx.createGain(); amb.gain.value = 1; amb.connect(comp);
    sfxBus.connect(comp); bedBus.connect(room); toneBus.connect(amb); machBus.connect(room);
    if (small) {
      var hp = ctx.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 220; hp.Q.value = 0.7;
      var hs = ctx.createBiquadFilter(); hs.type = 'highshelf'; hs.frequency.value = 1500; hs.gain.value = 6;
      room.connect(hp); hp.connect(hs); hs.connect(amb);
      sfxBus.gain.value = db(9);
    } else room.connect(amb);
    machBus.gain.value = 0;
    bedBus.gain.value = BED; toneBus.gain.value = TONE;
    E.ctx = ctx; E.out = out; E.amb = amb; E.buses = { sfx: sfxBus, bed: bedBus, tone: toneBus, room: room, mach: machBus };
    var buf = {}, last = {};
    function load(f) {
      if (buf[f] !== undefined) return buf[f] && buf[f].then ? buf[f] : Promise.resolve();
      return (buf[f] = fetch(base + 'sfx/' + f + (/\.\w+$/.test(f) ? '' : '.wav')).then(function (r) { return r.arrayBuffer(); })
        .then(function (a) { return new Promise(function (ok, no) { ctx.decodeAudioData(a, ok, no); }); })
        .then(function (b) { buf[f] = b; }).catch(function () { buf[f] = null; }));
    }
    function loadPick(group, cand) {
      return Promise.all(GROUPS[group].map(function (n) { return Promise.all((BANK[n][cand] || []).map(function (t) { return load(t[0]); })); }));
    }
    E.loadPick = loadPick;
    E.ready = Promise.all(Object.keys(GROUPS).map(function (g) { return loadPick(g, PICK[g]); }).concat(
      [].concat.apply([], Object.keys(MBANK).map(function (k) { return MBANK[k].map(function (t) { return load(t[0]); }); }))));
    E.readyAll = !opt.allCandidates ? E.ready : E.ready.then(function () {
      return Promise.all([].concat.apply([], Object.keys(GROUPS).map(function (g) { return Object.keys(BANK[GROUPS[g][0]]).map(function (c) { return loadPick(g, c); }); })));
    });

    function play(name, when, o) {
      o = o || {};
      var t = Math.max(when || 0, ctx.currentTime);
      if (SFX[name]) {
        var s = SFX[name], takes = BANK[name][o.cand || PICK[GROUP_OF[name]]] || [];
        if (!takes.length) return;
        // a different real take each time (never the same one twice in a row)
        var i = Math.floor(rand() * takes.length);
        if (takes.length > 1 && i === last[name]) i = (i + 1) % takes.length;
        last[name] = i;
        var tk = takes[i], b = buf[tk[0]];
        if (!b || b.then) { load(tk[0]); return; }
        var src = ctx.createBufferSource(), g = ctx.createGain();
        src.buffer = b;
        src.playbackRate.value = (o.rate || 1) * (1 + (rand() - 0.5) * 2 * s[1]);
        var lv = db(s[0] + tk[1] + (o.db || 0) + (rand() - 0.5) * 1.5);   // small level spread, as hands vary
        src.connect(g); g.connect(sfxBus);
        if (o.dur && o.dur < b.duration / src.playbackRate.value) {   // play only part of a long take (fader travel)
          var off = rand() * Math.max(0, b.duration - o.dur * src.playbackRate.value - 0.02);
          g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(lv, t + 0.015);
          g.gain.setValueAtTime(lv, t + Math.max(0.016, o.dur - 0.05)); g.gain.linearRampToValueAtTime(0.0001, t + o.dur);
          src.start(t, off, o.dur + 0.02);
        } else { g.gain.value = lv; src.start(t); }
        return;
      }
      synth(name, t, o);
    }
    E.play = play;

    function tone(t, f, dur, peak, type, attack, dest) {
      var o = ctx.createOscillator(), g = ctx.createGain();
      o.type = type || 'sine'; o.frequency.value = f;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + (attack || 0.002));
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g); g.connect(dest || sfxBus); o.start(t); o.stop(t + dur + 0.05);
      return o;
    }
    var nbuf = null;
    function noise() {
      if (nbuf) return nbuf;
      var n = ctx.sampleRate, b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0);
      for (var i = 0; i < n; i++) d[i] = rand() * 2 - 1;
      return (nbuf = b);
    }
    function burst(t, dur, peak, type, freq, q, dest) {
      var s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      s.buffer = noise(); s.loop = true; f.type = type; f.frequency.value = freq; f.Q.value = q || 0.7;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + 0.001); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      s.connect(f); f.connect(g); g.connect(dest || sfxBus); s.start(t, rand() * 0.9); s.stop(t + dur + 0.05);
      return { src: s, filter: f, gain: g };
    }
    function synth(name, t, o) {
      var v = db(o.db || 0);
      switch (name) {
        case 'glass':       // a fingertip on the display glass, and the display's own small pip
          burst(t, 0.03, 0.25 * v, 'bandpass', 650 + rand() * 120, 1.1);
          tone(t + 0.004, 2093, 0.035, 0.09 * v);
          break;
        case 'glass_close':
          burst(t, 0.03, 0.22 * v, 'bandpass', 600, 1.1);
          tone(t + 0.004, 1568, 0.04, 0.08 * v);
          break;
        case 'confirm':     // two short pips, a fourth apart
          burst(t, 0.03, 0.22 * v, 'bandpass', 650, 1.1);
          tone(t + 0.01, 1175, 0.07, 0.1 * v); tone(t + 0.085, 1568, 0.11, 0.1 * v);
          break;
        case 'zoom_in': case 'zoom_out':
          burst(t, 0.025, 0.2 * v, 'bandpass', 700, 1.1);
          tone(t + 0.004, name === 'zoom_in' ? 2349 : 1760, 0.03, 0.08 * v);
          break;
        case 'hud_on': case 'hud_off': {   // the window HUD layer: a soft sweep, like a display waking or dimming
          var up = name === 'hud_on', os = ctx.createOscillator(), g = ctx.createGain();
          os.type = 'sine'; os.frequency.setValueAtTime(up ? 900 : 1500, t); os.frequency.exponentialRampToValueAtTime(up ? 1500 : 900, t + 0.09);
          g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.08 * v, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.13);
          os.connect(g); g.connect(sfxBus); os.start(t); os.stop(t + 0.2);
          burst(t, 0.03, 0.2 * v, 'bandpass', 650, 1.1);
          break;
        }
        case 'fader': {    // the fader cap sliding in its slot (a real console fader take), then the stop's detent
          var d = Math.max(0.12, o.dur || 0.28);
          play('fader_slide', t, { dur: d + 0.03, db: o.db || 0, cand: o.cand });
          play('detent', t + d, { db: 3 + (o.db || 0), rate: 0.9 });
          break;
        }
        case 'chime': {    // a new verified change: two soft bar tones falling a fourth (never a siren-like rise and fall)
          [[880, 0], [659.3, 0.17]].forEach(function (p) {
            tone(t + p[1], p[0], 1.4, 0.07 * v, 'sine', 0.006);
            tone(t + p[1], p[0] * 4.0, 0.25, 0.009 * v, 'sine', 0.003);
          });
          break;
        }
        case 'print': {    // the uplink printer: its stepper advances the paper one line at a time (a buzzy step and the
          //               roller's tick), about 14 lines a second, with the head's soft hiss under each line
          var n = Math.max(1, Math.min(40, o.lines || 12)), gap = 1 / 14;
          for (var li = 0; li < n; li++) {
            var tt = t + li * gap * (0.94 + rand() * 0.12);
            burst(tt, 0.018, 0.16 * v, 'bandpass', 2300 + rand() * 300, 2.2);
            tone(tt, 410 + rand() * 20, 0.03, 0.035 * v, 'square', 0.002);
            burst(tt + 0.02, 0.045, 0.03 * v, 'highpass', 5200, 0.7);
          }
          break;
        }
        case 'tear': {     // the printout torn off against the serrated bar: a quick rising rip of paper fibre, then the bar's tick
          var r = burst(t, 0.22, 0.0001, 'bandpass', 1800, 0.6);
          r.gain.gain.cancelScheduledValues(t); r.gain.gain.setValueAtTime(0, t); r.gain.gain.linearRampToValueAtTime(0.22 * v, t + 0.03);
          r.gain.gain.linearRampToValueAtTime(0.12 * v, t + 0.15); r.gain.gain.linearRampToValueAtTime(0, t + 0.22);
          r.filter.frequency.setValueAtTime(1300, t); r.filter.frequency.linearRampToValueAtTime(3400, t + 0.2);
          burst(t + 0.21, 0.02, 0.12 * v, 'bandpass', 2600, 2);
          break;
        }
        case 'incoming': { // a report arriving on the strip: Quindar intro 2525 Hz and outro 2475 Hz (250 ms each),
          //               kept very quiet, with a moment of band-limited line hiss between them
          var q = function (tt, f) { var os = ctx.createOscillator(), g = ctx.createGain(); os.frequency.value = f; g.gain.setValueAtTime(0, tt); g.gain.linearRampToValueAtTime(0.04 * v, tt + 0.005); g.gain.setValueAtTime(0.04 * v, tt + 0.245); g.gain.linearRampToValueAtTime(0, tt + 0.25); os.connect(g); g.connect(sfxBus); os.start(tt); os.stop(tt + 0.3); };
          q(t, 2525);
          var h = burst(t + 0.25, 0.5, 0.0001, 'bandpass', 1200, 0.35); h.gain.gain.cancelScheduledValues(t); h.gain.gain.setValueAtTime(0, t + 0.25); h.gain.gain.linearRampToValueAtTime(0.02 * v, t + 0.3); h.gain.gain.setValueAtTime(0.02 * v, t + 0.68); h.gain.gain.linearRampToValueAtTime(0, t + 0.75);
          q(t + 0.75, 2475);
          break;
        }
      }
    }

    /* ---- cabin air ---- */
    var bedOn = false, bedNodes = [];
    E.startBed = function (when, durHint) {
      if (bedOn) return; bedOn = true;
      var t = Math.max(when || 0, ctx.currentTime), sr = ctx.sampleRate, n = 1 << 18, ready = !durHint && PRE.done && PRE.bed;
      if (ready) { sr = PRE.bsr; n = PRE.n; }
      var b = ctx.createBuffer(2, n, sr), c0 = ready ? PRE.bed[0] : cabinNoise(n, sr, rand), c1 = ready ? PRE.bed[1] : cabinNoise(n, sr, rand);
      b.copyToChannel ? (b.copyToChannel(c0, 0), b.copyToChannel(c1, 1)) : (b.getChannelData(0).set(c0), b.getChannelData(1).set(c1));
      // two copies at slightly different speeds drift against each other, so the ~6 s loop never lines up again
      [[1, 0, 0.75], [0.99731, b.duration * 0.47, 0.6]].forEach(function (L) {
        var s = ctx.createBufferSource(), g = ctx.createGain();
        s.buffer = b; s.loop = true; s.playbackRate.value = L[0]; g.gain.value = L[2];   // L[1] is in seconds of this buffer
        s.connect(g); g.connect(bedBus); s.start(t, L[1]); bedNodes.push(s, g);
      });
      // fans also hum: blade tones near 200 and 400 Hz and a small avionics whine, each drifting a little
      var hum = [[199, 0.031], [398.5, 0.015], [1187, 0.008]];   // amplitudes: each a small peak a few dB under its octave band
      var end = t + (durHint || 3600);
      hum.forEach(function (h) {
        var os = ctx.createOscillator(), g = ctx.createGain();
        os.frequency.setValueAtTime(h[0], t); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(h[1], t + 1.5);
        // a slow random walk in fan speed (well under 1%), scheduled ahead
        var horizon = Math.min(end, t + (durHint ? durHint : 600));
        for (var tt = t + 4 + rand() * 4; tt < horizon; tt += 5 + rand() * 9) os.frequency.setTargetAtTime(h[0] * (1 + (rand() - 0.5) * 0.008), tt, 2.5);
        os.connect(g); g.connect(bedBus); os.start(t); bedNodes.push(os, g);
      });
      bedBus.gain.cancelScheduledValues(t); bedBus.gain.setValueAtTime(0, t); bedBus.gain.linearRampToValueAtTime(BED, t + 1.2);
    };
    E.stopBed = function (when) {
      if (!bedOn) return; bedOn = false;
      var t = Math.max(when || 0, ctx.currentTime);
      bedBus.gain.cancelScheduledValues(t); bedBus.gain.setValueAtTime(bedBus.gain.value, t); bedBus.gain.linearRampToValueAtTime(0, t + 0.8);
      var ns = bedNodes; bedNodes = [];
      ns.forEach(function (x) { if (x.stop) try { x.stop(t + 0.9); } catch (e) { } });
    };
    // NASA ICES-2024-354: Cupola 49.2 dBA, Node 2 57.5 dBA. The window is the Cupola.
    E.setRoom = function (where, when) {
      var t = Math.max(when || 0, ctx.currentTime), g = where === 'window' ? db(-8.3) : where === 'console' ? db(1) : 1;
      room.gain.cancelScheduledValues(t); room.gain.setValueAtTime(room.gain.value, t); room.gain.linearRampToValueAtTime(g, t + 1.4);
    };


    /* ---- station machinery: now and then, somewhere in the cabin ----
       Real recordings of the same kinds of mechanism the ISS crew describe: the hull creaking as it
       heats and cools (16 sunrises a day, ESA), life support valves and pumps cycling, relays, small
       motors, a fan changing speed. One event about every minute, never the same kind twice in a row,
       placed left or right, filtered and given a little room so it sounds behind a panel. */
    var machOn = false, machTimer = null, machUntil = 0, machRand = null, machIn = null, machLast = '', machLive = [];
    var MKINDS = [['creak', 30], ['valve', 20], ['pump', 14], ['relay', 14], ['motor', 12], ['fan', 10]];
    function machNode() {
      if (machIn) return machIn;
      var mrev = ctx.createConvolver(); mrev.buffer = roomIR(ctx, 1.6, rng(777));
      var dry = ctx.createGain(), wet = ctx.createGain(); dry.gain.value = 0.8; wet.gain.value = 0.35;
      machIn = ctx.createGain(); machIn.connect(dry); machIn.connect(mrev); mrev.connect(wet); dry.connect(machBus); wet.connect(machBus);
      return machIn;
    }
    function machHit(t, kind, lvl) {
      var takes = MBANK[kind]; if (!takes || !takes.length) return 0;
      var tk = takes[Math.floor(machRand() * takes.length)], b = buf[tk[0]];
      if (!b || b.then) { load(tk[0]); return 0; }
      var src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(), pan = ctx.createStereoPanner ? ctx.createStereoPanner() : null;
      src.buffer = b; src.playbackRate.value = 1 + (machRand() - 0.5) * 0.06;
      f.type = 'lowpass'; f.frequency.value = 3200 + machRand() * 4000; f.Q.value = 0.5;   // behind a panel
      g.gain.value = db(tk[1] + lvl);
      src.connect(f); f.connect(g);
      if (pan) { pan.pan.value = (machRand() - 0.5) * 1.2; g.connect(pan); pan.connect(machNode()); } else g.connect(machNode());
      src.start(t); machLive.push(src);
      return b.duration / src.playbackRate.value;
    }
    function machEvent(t) {
      var tot = 0, k, r;
      do { r = machRand() * 100; tot = 0; for (var i = 0; i < MKINDS.length; i++) { tot += MKINDS[i][1]; if (r < tot) { k = MKINDS[i][0]; break; } } } while (k === machLast);
      machLast = k;
      var lvl = (machRand() - 0.5) * 6;
      var d = machHit(t, k, lvl);
      if (k === 'creak') {   // the hull often answers itself: a second or third creak a moment later
        var n = machRand() < 0.6 ? 1 + Math.floor(machRand() * 2) : 0, tt = t + d;
        for (var j = 0; j < n; j++) { tt += 0.6 + machRand() * 2.4; machHit(tt, 'creak', lvl - 3 - machRand() * 5); }
      }
    }
    function scheduleMach(from, to) {
      var t = machNext;
      while (t < to) { if (t >= from) machEvent(t); t += 25 + -Math.log(1 - machRand()) * 35; }   // about one a minute, never closer than 25 s
      machNext = t;
    }
    var machNext = 0;
    E.startMach = function (when, durHint) {
      if (machOn) return; machOn = true;
      var t = Math.max(when || 0, ctx.currentTime);
      machRand = rng((opt.seed || 20261213) + 313);
      machNext = t + (opt.machFirst != null ? opt.machFirst : 12 + machRand() * 14);
      machBus.gain.cancelScheduledValues(t); machBus.gain.setValueAtTime(db(-1), t);
      if (durHint) { scheduleMach(t, t + durHint); return; }
      machUntil = t;
      var tick = function () { var now = ctx.currentTime; if (machUntil < now + 8) { scheduleMach(machUntil, now + 15); machUntil = now + 15; } };
      tick(); machTimer = setInterval(tick, 3000);
    };
    E.stopMach = function (when) {
      if (!machOn) return; machOn = false;
      var t = Math.max(when || 0, ctx.currentTime);
      clearInterval(machTimer); machTimer = null;
      machBus.gain.cancelScheduledValues(t); machBus.gain.setValueAtTime(machBus.gain.value, t); machBus.gain.linearRampToValueAtTime(0, t + 0.8);
      var ls = machLive; machLive = []; ls.forEach(function (x) { try { x.stop(t + 0.9); } catch (e) { } });
    };
    // for the review page: one machine sound right now
    E.machDemo = function (kind, when) {
      machNode(); if (!machRand) machRand = rng(5);
      var t = when != null ? when : ctx.currentTime + 0.05;
      if (!machOn) { machBus.gain.cancelScheduledValues(t); machBus.gain.setValueAtTime(db(-1), t); }
      if (kind) { machLast = kind; machHit(t, kind, 0); } else machEvent(t);
    };

    /* ---- sparse tones: one note per loop, loop lengths with no simple ratio ---- */
    var VOICES = [
      // [loop seconds, first entry, frequency Hz, level dB, timbre]; all above 300 Hz so a phone speaker plays them
      [19.7, 3.1, 587.33, -5, 'v'],   // D5
      [23.9, 9.7, 369.99, -2, 'v'],   // F#4
      [27.1, 15.3, 440.00, -2, 'v'],  // A4
      [31.3, 6.9, 493.88, -4, 'v'],   // B4
      [37.1, 21.7, 659.26, -6, 'v'],  // E5
      [43.3, 29.9, 880.00, -15, 'e']  // A5, a soft electric-piano ping
    ];
    var toneOn = false, rev = null, toneIn = null, toneTimer = null, schedUntil = 0, toneT0 = 0, toneRand = null, live = [];
    function voiceNote(t, f, lvl, kind) {
      var g = ctx.createGain(), det = 1 + (toneRand() - 0.5) * 0.004;   // a few cents off, like tape
      var peak = db(lvl) * 0.11;
      if (kind === 'v') {
        // a sung "oo" without vibrato: harmonics under two vowel formants, plus a little breath
        var H = [1, 0.6, 0.3, 0.16, 0.08, 0.04], F1 = 450, F2 = 1000;
        H.forEach(function (a, i) {
          var hf = f * (i + 1) * det, form = Math.exp(-Math.pow(Math.log(hf / F1), 2) / 0.5) + 0.5 * Math.exp(-Math.pow(Math.log(hf / F2), 2) / 0.4);
          var o = ctx.createOscillator(), og = ctx.createGain(); o.frequency.value = hf; og.gain.value = a * (0.35 + form);
          o.connect(og); og.connect(g); o.start(t); o.stop(t + 9); live.push(o);
        });
        var nb = ctx.createBufferSource(), nf = ctx.createBiquadFilter(), ng = ctx.createGain();
        nb.buffer = noise(); nb.loop = true; nf.type = 'bandpass'; nf.frequency.value = f * 2; nf.Q.value = 6; ng.gain.value = 0.25;
        nb.connect(nf); nf.connect(ng); ng.connect(g); nb.start(t, toneRand() * 0.9); nb.stop(t + 9); live.push(nb);
        g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + 2.2); g.gain.setValueAtTime(peak, t + 3.4);
        g.gain.exponentialRampToValueAtTime(peak * 0.25, t + 6.0); g.gain.exponentialRampToValueAtTime(0.00001, t + 8.6);
      } else {
        // electric piano: a 1:1 FM pair whose brightness fades, no hammer click
        var c = ctx.createOscillator(), m = ctx.createOscillator(), mg = ctx.createGain();
        c.frequency.value = f * det; m.frequency.value = f * det; mg.gain.setValueAtTime(f * 1.2, t); mg.gain.exponentialRampToValueAtTime(f * 0.05, t + 2.5);
        m.connect(mg); mg.connect(c.frequency); c.connect(g); c.start(t); m.start(t); c.stop(t + 7); m.stop(t + 7); live.push(c, m);
        g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + 0.012); g.gain.exponentialRampToValueAtTime(0.00001, t + 6.5);
      }
      g.connect(toneIn);
    }
    function scheduleTones(from, to) {
      VOICES.forEach(function (V, vi) {
        var p = V[0], k = Math.ceil((from - toneT0 - V[1]) / p); if (k < 0) k = 0;
        for (var tt = toneT0 + V[1] + k * p; tt < to; tt += p) {
          // the deterministic coin per (voice, cycle) keeps silence at least twice as long as sound on each loop
          var r = rng(((vi + 1) * 7919 + Math.round((tt - toneT0) * 10)) >>> 0)(), first = tt - toneT0 < V[1] + 0.5;
          if (tt >= from && (first || r < 0.78)) voiceNote(tt, V[2], V[3], V[4]);
        }
      });
    }
    function toneChain() {
      if (rev) return;
      rev = ctx.createConvolver(); rev.buffer = roomIR(ctx, 6, rng(4242));
      var dry = ctx.createGain(), wet = ctx.createGain(), hp = ctx.createBiquadFilter();
      hp.type = 'highpass'; hp.frequency.value = 150;          // nothing a phone speaker cannot play
      toneIn = ctx.createGain(); toneIn.connect(hp); hp.connect(dry); hp.connect(rev); rev.connect(wet);
      dry.gain.value = 0.55; wet.gain.value = 0.5; dry.connect(toneBus); wet.connect(toneBus);
    }
    // handing a room tail to a convolver costs about 30 ms (6 s tail) and 9 ms (1.6 s) of script while the browser cuts it into
    // blocks. The live player does it in idle moments before the tap, one tail per moment, so the tap that starts the music does not pay it
    E.warm = function (k) { if (k) machNode(); else toneChain(); };
    E.startTones = function (when, durHint) {
      if (toneOn) return; toneOn = true;
      var t = Math.max(when || 0, ctx.currentTime);
      toneRand = rng((opt.seed || 20261213) + 99);
      toneChain();
      // owner 12-14 night: the music has to be there when you step into the cabin. The loops start 2.9 s in, so the first voice
      // (D5, entering at 3.1 s) sings 0.2 s after the start and the next ones follow at about 4, 7 and 12 s
      toneT0 = durHint ? t : t - 2.9; toneBus.gain.cancelScheduledValues(t); toneBus.gain.setValueAtTime(TONE, t);
      if (durHint) { scheduleTones(t, t + durHint); return; }   // offline render: schedule it all at once
      schedUntil = t;
      var tick = function () { var now = ctx.currentTime; if (schedUntil < now + 8) { scheduleTones(schedUntil, now + 12); schedUntil = now + 12; } };
      tick(); toneTimer = setInterval(tick, 2000);
    };
    E.stopTones = function (when) {
      if (!toneOn) return; toneOn = false;
      var t = Math.max(when || 0, ctx.currentTime);
      clearInterval(toneTimer); toneTimer = null;
      toneBus.gain.cancelScheduledValues(t); toneBus.gain.setValueAtTime(toneBus.gain.value, t); toneBus.gain.linearRampToValueAtTime(0, t + 1.5);
      var ls = live; live = []; ls.forEach(function (x) { try { x.stop(t + 1.6); } catch (e) { } });
    };
    return E;
  }

  /* ---------- the live player ---------- */
  // on by default (owner's call, 12-14); browsers still keep it silent until the first tap or key, then unlock() wakes it
  var S = { on: true, vol: 0.6, bed: true, tones: true, mach: true };
  try { var saved = JSON.parse(W.localStorage.getItem(LS) || 'null'); if (saved) for (var k in S) if (k in saved) S[k] = saved[k]; } catch (e) { }
  function save() { try { W.localStorage.setItem(LS, JSON.stringify(S)); } catch (e) { } }
  var eng = null, room = 'window', listeners = [];
  function emit() { listeners.forEach(function (f) { try { f(S); } catch (e) { } }); }
  // a phone or tablet: touch is the main input and nothing hovers (a laptop with a touch screen still hovers)
  var mq = function (q) { try { return W.matchMedia(q).matches; } catch (e) { return false; } };
  var SMALL = mq('(pointer: coarse)') && !mq('(hover: hover)');
  var NAV = W.navigator || {};
  var IOS = /iP(hone|ad|od)/.test(NAV.userAgent || '') || (NAV.platform === 'MacIntel' && NAV.maxTouchPoints > 1);
  function audioSession(type) { try { if (NAV.audioSession) NAV.audioSession.type = type; } catch (e) { } }
  // iPhone and iPad play Web Audio as "ambient" sound: the silent switch mutes it, and the Audio Session API (Safari 17+) is not
  // honoured in every web view or frame, such as a page shown inside another app. A playing <audio> element moves the page to
  // media playback, which plays with the switch on (the way video on the web does). So on iOS a loop of silence plays while
  // the cabin sound is on, started from the tap. It also pauses music from other apps, as video does.
  var keep = null;
  function silentWav() {
    var n = 800, b = new Uint8Array(44 + n), v = new DataView(b.buffer), w = function (o, t) { for (var i = 0; i < t.length; i++) b[o + i] = t.charCodeAt(i); };
    w(0, 'RIFF'); v.setUint32(4, 36 + n, true); w(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
    v.setUint32(24, 8000, true); v.setUint32(28, 8000, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true); w(36, 'data'); v.setUint32(40, n, true);
    for (var i = 0; i < n; i++) b[44 + i] = 128;
    var s = ''; for (i = 0; i < b.length; i++) s += String.fromCharCode(b[i]);
    return 'data:audio/wav;base64,' + W.btoa(s);
  }
  function keepAlive(on) {
    if (!IOS || !D) return;
    try {
      if (on) {
        if (!keep) { keep = D.createElement('audio'); keep.setAttribute('playsinline', ''); keep.setAttribute('x-webkit-airplay', 'deny'); keep.preload = 'auto'; keep.loop = true; keep.src = silentWav(); }
        if (keep.paused) { var p = keep.play(); if (p && p.catch) p.catch(function () { }); }
      } else if (keep && !keep.paused) keep.pause();
    } catch (e) { }
  }
  function ensure() {
    if (eng) return eng;
    var AC = W.AudioContext || W.webkitAudioContext; if (!AC) return null;
    // "playback" plays with the iPhone silent switch on (Audio Session API, Safari 17+); "ambient" would follow the switch
    audioSession(Player.sessionType || 'playback');
    var ctx = new AC({ latencyHint: 'interactive' });
    eng = createEngine(ctx, { base: BASE, seed: (Date.now() & 0xffffff), allCandidates: !!Player.allCandidates, small: SMALL });
    rateIs(ctx.sampleRate); warmLater();
    eng.out.gain.value = S.on ? Math.min(1, S.vol * S.vol * (SMALL ? 1 / 0.36 : 1)) : 0;   // straight to the level, so the first clicks are not louder than later ones
    if (!faded && eng.amb) eng.amb.gain.value = 0.0001;   // the background waits for fadeIn()
    return eng;
  }
  // phones: the hardware volume keys already set the level, so the default slider position plays at full scale there
  function applyVol(ramp) {
    if (!eng) return; var t = eng.ctx.currentTime, g = S.on ? Math.min(1, S.vol * S.vol * (SMALL ? 1 / 0.36 : 1)) : 0;
    eng.out.gain.cancelScheduledValues(t); eng.out.gain.setValueAtTime(eng.out.gain.value, t); eng.out.gain.linearRampToValueAtTime(g, t + (ramp == null ? 0.25 : ramp));
  }
  function syncLayers() {
    if (!eng) return;
    if (S.on && S.bed && !D.hidden) { eng.startBed(); eng.setRoom(room); } else eng.stopBed();
    if (S.on && S.bed && S.mach && !D.hidden) eng.startMach(); else eng.stopMach();
    if (S.on && S.tones && !D.hidden) eng.startTones(); else eng.stopTones();
  }
  // building the air, machinery and tone buffers takes about 150 ms of script. On the first gesture they start a moment later,
  // one layer per idle moment, so the click that woke the sound (usually a camera move) is not held up (owner 12-14: no lag on screen changes)
  var soft = 0;
  function syncLayersSoon() {
    var id = ++soft, ric = W.requestIdleCallback ? function (f) { W.requestIdleCallback(f, { timeout: 1500 }); } : function (f) { setTimeout(f, 40); };
    var steps = [
      function () { if (S.on && S.bed && !D.hidden) { eng.startBed(); eng.setRoom(room); } },
      function () { if (S.on && S.bed && S.mach && !D.hidden) eng.startMach(); },
      function () { if (S.on && S.tones && !D.hidden) eng.startTones(); }];
    // the page may say it is busy (a camera move in the cabin): wait for it to be still, so the build never lands mid-move
    var next = function () { if (id !== soft || !eng) return; if (W.WWPBusy && W.WWPBusy()) { setTimeout(function () { ric(next); }, 250); return; } var f = steps.shift(); if (!f) { syncLayers(); return; } f(); ric(next); };
    setTimeout(function () { ric(next); }, 700);
  }
  var Player = {
    createEngine: createEngine,
    state: S,
    sessionType: 'playback', small: SMALL, ios: IOS,
    onChange: function (f) { listeners.push(f); },
    // call only from a click or key handler
    setOn: function (on) {
      S.on = !!on; save();
      keepAlive(S.on);
      if (S.on) { var e = ensure(); if (!e) return; if (e.ctx.state !== 'running') e.ctx.resume(); fadeIn(); prepare(); }
      applyVol(); if (S.on && !PRE.done) startLayers(); else syncLayers(); emit();
    },
    toggle: function () { Player.setOn(!S.on); return S.on; },
    setVolume: function (v) { S.vol = Math.max(0, Math.min(1, v)); save(); applyVol(0.1); emit(); },
    setLayer: function (name, on) { S[name] = !!on; save(); syncLayers(); emit(); },
    setRoom: function (r) { room = r; if (eng && S.on) eng.setRoom(r); },
    play: function (name, o) { if (!S.on || !eng || D.hidden) return; if (eng.ctx.state !== 'running') eng.ctx.resume(); eng.play(name, 0, o); },
    // for the review page: one station machinery sound now, even if the cabin sound is off
    machPreview: function (kind) { var e = ensure(); if (!e) return; if (e.ctx.state !== 'running') e.ctx.resume(); if (!S.on) { e.out.gain.cancelScheduledValues(e.ctx.currentTime); e.out.gain.setValueAtTime(S.vol * S.vol, e.ctx.currentTime); } e.machDemo(kind); },
    // for the review page: play one sound even if the cabin sound is off
    preview: function (name, o) { var e = ensure(); if (!e) return; if (e.ctx.state !== 'running') e.ctx.resume(); var was = S.on; if (!was) { e.out.gain.cancelScheduledValues(e.ctx.currentTime); e.out.gain.setValueAtTime(S.vol * S.vol, e.ctx.currentTime); } e.play(name, 0, o); },
    engine: function () { return ensure(); },
    // which real recording each control uses (the review page lets the person compare them)
    groups: GROUPS, bank: BANK, picks: PICK, defaults: PICK_DEFAULT,
    setPick: function (group, cand) {
      if (!GROUPS[group] || !BANK[GROUPS[group][0]][cand]) return;
      PICK[group] = cand; savePicks(); if (eng) eng.loadPick(group, cand); emit();
    }
  };
  var LSP = 'wwp.sound.pick.v1';
  function savePicks() { try { W.localStorage.setItem(LSP, JSON.stringify(PICK)); } catch (e) { } }
  try { var sp = JSON.parse(W.localStorage.getItem(LSP) || 'null'); if (sp) for (var g in sp) if (GROUPS[g] && BANK[GROUPS[g][0]][sp[g]]) PICK[g] = sp[g]; } catch (e) { }
  // on the person's first tap, wake the context if they had sound on last time (browsers block it before a gesture).
  // Only events that count as a gesture start audio: on a phone that is touchend or click, not pointerdown (Chrome and Safari
  // both ignore a touch pointerdown), so a touch pointerdown is skipped here and the context is made inside the real gesture.
  var primed = false;
  function unlock(ev) {
    if (!S.on) return;
    if (ev && ev.type === 'pointerdown' && ev.pointerType !== 'mouse') return;
    if (ev && ev.target && ev.target.closest && ev.target.closest('[data-snd-off]')) return;
    keepAlive(true);
    var e = ensure(); if (!e) return;
    if (!primed) {   // older iPhones open the audio path only once a sound starts inside the gesture: one silent sample
      primed = true;
      try { var b = e.ctx.createBuffer(1, 1, e.ctx.sampleRate), src = e.ctx.createBufferSource(); src.buffer = b; src.connect(e.ctx.destination); src.start(0); } catch (x) { }
    }
    var go = function () { applyVol(1.5); fadeIn(); startLayers(); };
    if (e.ctx.state !== 'running') { var r = e.ctx.resume(); if (r && r.then) r.then(go, function () { }); } else if (!faded) go();
  }
  // once the tails at this context's rate are ready, the convolvers take them in two idle moments (see E.warm)
  var warmed = false;
  function warmLater() {
    if (warmed || !eng || !eng.warm) return;
    if (!PRE.done) { PRE.cb.push(warmLater); return; }
    warmed = true;
    var ric = W.requestIdleCallback ? function (f) { W.requestIdleCallback(f, { timeout: 1200 }); } : function (f) { setTimeout(f, 60); };
    ric(function () { try { eng.warm(0); } catch (e) { } ric(function () { try { eng.warm(1); } catch (e) { } }); });
  }
  // the background starts with the tap when it was made ahead; if the page has not had an idle moment yet, it is finished now
  // (in 12 ms slices) and starts the moment it is done, instead of waiting for the camera to stop
  function startLayers() {
    if (PRE.done) { syncLayers(); return; }
    PRE.urgent = true; prepare(); PRE.cb.push(function () { if (eng && S.on && !D.hidden) syncLayers(); });
  }
  // the audio context is made before the tap that starts it: on the first touchstart on a phone, or the first mouse move on a
  // computer (allowed; it just stays paused), so the tap that follows only wakes it. Making it inside the tap cost about 30 ms
  // before the page could answer the tap
  function early(ev) { if (S.on && !eng && (!ev || ev.type !== 'pointerdown' || ev.pointerType !== 'mouse')) { ensure(); if (eng) D.removeEventListener('pointermove', early, true); } }
  // the first time the background starts on a visit it comes up softly instead of all at once (owner 12-14: sound right on entry
  // startles people), but quickly (owner 12-14 night: the seven-second fade was too slow): full level about 1.2 s after the tap,
  // while the clicks of the controls play at once
  var faded = false;
  function fadeIn() {
    if (faded || !eng || !eng.amb) return; faded = true;
    var g = eng.amb.gain, t = eng.ctx.currentTime, fs = typeof Player.fadeSec === 'function' ? Player.fadeSec() : Player.fadeSec, d = fs > 0 ? fs : 1.2;
    // a curve even in loudness: from -36 dB it rises fast at first and settles softly at full level
    var n = 48, c = new Float32Array(n); for (var i = 0; i < n; i++) { var u = i / (n - 1); c[i] = Math.pow(10, -36 * (1 - u) * (1 - u) / 20); } c[0] = 0.016; c[n - 1] = 1;
    g.cancelScheduledValues(t); g.setValueAtTime(0.016, t);
    try { g.setValueCurveAtTime(c, t + 0.02, d); } catch (x) { g.setTargetAtTime(1, t + 0.02, d * 0.3); }
  }
  if (D) {
    D.addEventListener('touchstart', early, { capture: true, passive: true });
    D.addEventListener('pointerdown', early, true);
    D.addEventListener('pointermove', early, { capture: true, passive: true });
    D.addEventListener('pointerdown', unlock, true);
    D.addEventListener('pointerup', unlock, true);
    D.addEventListener('touchend', unlock, true);
    D.addEventListener('click', unlock, true);
    D.addEventListener('keydown', unlock, true);
    D.addEventListener('visibilitychange', function () {
      if (D.hidden) keepAlive(false); else if (S.on && eng) keepAlive(true);
      if (!eng) return;
      if (D.hidden) { eng.stopBed(); eng.stopTones(); eng.stopMach(); setTimeout(function () { if (D.hidden && eng) eng.ctx.suspend(); }, 900); }
      else if (S.on) eng.ctx.resume().then(syncLayers, function () { });
    });
  }

  /* ---------- the /v2 cabin: map each control to its material, without touching app.js ---------- */
  Player.bindCabin = function (root) {
    root = root || D;
    var lastGesture = -1e9, booted = performance.now();
    var mark = function () { lastGesture = performance.now(); };
    var byHand = function () { return performance.now() - lastGesture < 900; };
    root.addEventListener('pointerdown', mark, true);
    root.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') mark(); }, true);
    var P = function (n, o) { Player.play(n, o); };
    var isFree = function () { return !/pro/i.test((D.body.dataset && D.body.dataset.plan) || ''); };

    root.addEventListener('click', function (e) {
      var el = e.target.closest && e.target.closest('button, a, [role=switch]'); if (!el) return;
      if (el.matches('[data-sound-toggle], [data-snd-off]')) return;
      if (el.matches('.key')) return P('key');
      if (el.matches('.knob')) { if (el.dataset.pro) P('thunk'); else { P('detent'); setTimeout(function () { P('detent'); }, 70); } return; }
      if (el.closest('.tmsl')) {
        var bs = [].slice.call(el.closest('.tmsl').querySelectorAll('button')), from = bs.findIndex(function (b) { return b.getAttribute('aria-pressed') === 'true'; }), to = bs.indexOf(el);
        setTimeout(function () {
          var now = bs.findIndex(function (b) { return b.getAttribute('aria-pressed') === 'true'; });
          if (now === from && to !== from) P('thunk'); else if (now !== from) P('fader', { dur: 0.28 * Math.max(1, Math.abs(now - from)) / 1.6 });
        }, 30);
        return;
      }
      if (el.matches('.cover, [role=switch]')) return;           // handled by the state change below
      if (el.matches('#warBtn')) return;
      if (el.closest('#zoomC')) return P(el.dataset.z === '-1' ? 'zoom_out' : 'zoom_in');
      if (el.matches('.x, [data-close], [data-x], .tback, .p-x')) return P('glass_close');
      if (el.closest('.cons.hw') && el.matches('.chip')) return P('pushbtn');
      if (el.closest('.board') && el.closest('.it, .pn.brief .pb > *')) return P('card');
      if (el.closest('.board') && el.matches('.chip, .uf')) return P('detent', { db: 6 });
      if (el.matches('.tki')) return P('glass');
      if (el.matches('#wDemo')) { P('glass'); return; }
      if (el.closest('#wShelf') && el.matches('.btn')) return P('pushbtn', { db: -2 });
      if (el.matches('[type=submit], .tbtn.solid')) return P('confirm');
      return P('glass');                                          // screens behind glass: the terminal, plans, share sheet, HUD
    }, true);

    // switches, the guard and HUD buttons sound when their state really changes, so a guard closing
    // and pushing its switch off sounds right, and nothing sounds while the page draws itself
    new MutationObserver(function (ms) {
      ms.forEach(function (m) {
        var el = m.target, v = el.getAttribute(m.attributeName); if (v === m.oldValue || !byHand()) return;
        if (m.attributeName === 'aria-checked' && el.matches('.tg, [role=switch]')) {
          if (el.closest('.cons.hw, .cons')) P(v === 'true' ? 'toggle_on' : 'toggle_off');
          else P(v === 'true' ? 'zoom_in' : 'zoom_out');            // on-screen switches (terminal) are glass, not metal
        } else if (m.attributeName === 'aria-expanded' && el.matches('.cover')) {
          P(v === 'true' ? 'guard_lift' : 'guard_close');
        } else if (m.attributeName === 'aria-pressed' && el.matches('#warBtn')) {
          P(v === 'true' ? 'hud_on' : 'hud_off');
        }
      });
    }).observe(root.body || root, { subtree: true, attributes: true, attributeOldValue: true, attributeFilter: ['aria-checked', 'aria-expanded', 'aria-pressed'] });

    // the paper: each fold has its own sound, timed by the paper's own class changes
    var pf = D.getElementById('pfr');
    if (pf) new MutationObserver(function () {
      var c = pf.className, rv = /\brv\b/.test(c), qs = (c.match(/\bq\d\b/g) || []).map(function (x) { return +x.slice(1); }), q = qs.length ? String(Math.max.apply(null, qs)) : undefined;
      if (c === pf._lastC) return; pf._lastC = c;
      if (/\bflat\b/.test(c) && !/settle/.test(c) && byHand()) return P('paper_flap1', { db: -3 });   // reduced motion: it simply appears
      if (!rv && q === '1') P('paper_slide');
      else if (!rv && q === '2') P('paper_flap1');
      else if (!rv && q === '3') P('paper_flap2');
      else if (rv && q === '2') P('paper_flap2', { rate: 1.08 });
      else if (rv && q === '1') P('paper_flap1', { rate: 1.08 });
      else if (rv && q === '0') P('paper_slide', { rate: 1.15, db: -3 });
    }).observe(pf, { attributes: true, attributeFilter: ['class'] });

    // the account tablet: lifted up in both hands (sleeves brush, palms close on the rubber bumpers), set back down
    var tab = D.getElementById('tab');
    if (tab) { var tOn = tab.classList.contains('on'); new MutationObserver(function () { var on = tab.classList.contains('on'); if (on === tOn) return; tOn = on; P(on ? 'lift' : 'setdown'); }).observe(tab, { attributes: true, attributeFilter: ['class'] }); }

    // a new report on the incoming strip, at most once every 20 seconds, never in the first seconds
    var tk = D.getElementById('tk'), lastIn = 0;
    if (tk) new MutationObserver(function (ms) {
      var fresh = ms.some(function (m) { return [].some.call(m.addedNodes, function (n) { return n.nodeType === 1 && (n.matches('.tki.new') || (n.querySelector && n.querySelector('.tki.new'))); }); });
      var now = performance.now();
      if (fresh && now - booted > 6000 && now - lastIn > 20000) { lastIn = now; P('incoming'); }
    }).observe(tk, { childList: true, subtree: true });

    // the camera turning between walls: no whoosh, only the room's own air changes
    var onHash = function () { var h = (location.hash || '#window').slice(1); if (/^(window|board|console|shelf)$/.test(h)) Player.setRoom(h); };
    W.addEventListener('hashchange', onHash); onHash();

    // until the cabin has its own audio control: one key at the foot of the cabin menu (laptops),
    // a small round button in the top bar on phones, where the menu is hidden
    if (!D.querySelector('[data-sound-toggle]')) {
      var ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/><path class="w1" d="M15.5 9.2a4 4 0 0 1 0 5.6"/><path class="w2" d="M18.2 6.8a7.4 7.4 0 0 1 0 10.4"/></svg>';
      var st = D.createElement('style');
      st.textContent = '.key.snd{cursor:pointer;font:inherit;font-size:11px;font-weight:500}.key.snd[aria-pressed=true]{color:var(--ink)}.key.snd[aria-pressed=true] .led{background:var(--ink);box-shadow:0 0 6px 1px rgba(233,238,245,.65)}[data-sound-toggle][aria-pressed=false] .w1,[data-sound-toggle][aria-pressed=false] .w2{opacity:.25}' +
        '.snd-float{display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;padding:0;border-radius:999px;border:1px solid rgba(233,238,245,.26);background:rgba(4,7,12,.5);color:#e9eef5;cursor:pointer;position:relative}' +
        '.snd-float svg,.key.snd svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.4;stroke-linecap:round;stroke-linejoin:round}.snd-float[aria-pressed=true]{border-color:rgba(233,238,245,.6)}' +
        '@media(min-width:900px){body.has-rail .snd-float{display:none}}body:not(.cabin) .snd-float,body.v-access .snd-float{display:none}';
      D.head.appendChild(st);
      var rail = D.querySelector('.rail'), made = [];
      var mk = function (cls, html, parent) {
        var k = D.createElement('button'); k.type = 'button'; k.className = cls; k.setAttribute('data-sound-toggle', ''); k.innerHTML = html;
        k.addEventListener('click', function (e) { e.preventDefault(); var on = Player.toggle(); if (on) setTimeout(function () { Player.play('key'); }, 30); });
        parent.appendChild(k); made.push(k); return k;
      };
      if (rail) { mk('key snd', ICON + 'Sound<i class="led" aria-hidden="true"></i>', rail); D.body.classList.add('has-rail'); }
      var bar = D.querySelector('header.top .r');
      if (bar) { var f = mk('snd-float', ICON, bar); bar.insertBefore(f, bar.querySelector('.btn, .acc')); }
      var sync = function () { made.forEach(function (k) { k.setAttribute('aria-pressed', S.on ? 'true' : 'false'); k.setAttribute('aria-label', S.on ? 'Cabin sound on' : 'Cabin sound off'); k.title = S.on ? 'Turn cabin sound off' : 'Turn cabin sound on'; }); };
      sync(); Player.onChange(sync);
    }
  };

  // the background is made ahead while the page is idle, so the first tap can start it at once
  if (S.on && D) { var pp = function () { setTimeout(prepare, 600); }; if (D.readyState === 'complete') pp(); else W.addEventListener('load', pp); }
  Player.prepared = function () { return PRE.done; };
  /* the opening (owner 12-15: "from the first words, fade in slowly, so the sound is at its normal level when the view comes into the cabin").
     tryStart says, without a tap, whether this browser lets the page start sound now (most keep a page silent until its first tap or key);
     fadeSec, set by the page before the first tap, is the length of the first fade (seconds, or a function giving them at that moment);
     running says whether sound is actually coming out (on, and the browser has let it start); introStart starts the background with that fade (from a tap,
     or when tryStart said yes); fadeSoon brings a long fade still under way up to full level within sec (the opening skipped or ended) */
  Player.fadeSec = 0;
  Player.tryStart = function (cb) {
    if (!S.on || !D || D.hidden) { cb(false); return; }
    var e = ensure(); if (!e) { cb(false); return; }
    if (e.ctx.state === 'running') { cb(true); return; }
    var done = false, end = function () { if (done) return; done = true; cb(e.ctx.state === 'running'); };
    try { var r = e.ctx.resume(); if (r && r.then) r.then(end, function () { }); } catch (x) { }
    setTimeout(end, 400);
  };
  Player.running = function () { return !!(S.on && eng && eng.ctx.state === 'running'); };
  Player.introStart = function (sec) { if (!S.on) return; if (sec > 0) Player.fadeSec = sec; unlock(); };
  Player.fadeSoon = function (sec) {
    Player.fadeSec = 0;
    if (!eng || !eng.amb || !faded) return;
    var g = eng.amb.gain, t = eng.ctx.currentTime, v = g.value;
    if (v >= 0.98) return;
    if (g.cancelAndHoldAtTime) g.cancelAndHoldAtTime(t); else { g.cancelScheduledValues(0); g.setValueAtTime(v, t); }
    g.linearRampToValueAtTime(1, t + (sec || 1.2));
  };
  W.WWPSound = Player;
})(window);
