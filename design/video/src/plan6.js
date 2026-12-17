/* Sixth cut (the 5th-cut feedback applied): faster, notes drawn with a line instead of cards, and the old page redrawn as a
   blueprint into the new one. Crops are [x, y, width] of the 1920x1080 recording; marks are [x, y, w, h] in the same space.
   Pace, from what short-form and ad editors report: something changes on screen every 2 to 4 seconds, and a note stays up
   about as long as it takes to read at 22 characters a second. Music runs at 120 BPM; every chapter edge and every
   "After" lands on a beat. */
(() => {
  const B = .5, CPS = 22;
  const hold = (s, min) => Math.max(min, s.replace(/\|/g, '').length / CPS - .25);
  const onBeat = x => Math.ceil(x / B - 1e-6) * B;
  const segs = [
    { k: 'pro', len: 6.5, title: 'WeWantPeace, redesigned.',
      sub: 'A cabin in orbit. You watch the Earth,<br>and the news appears where it happens.' },

    { k: 'rv2', title: 'Home page',
      old: ['o5-landing', .6, 1], ob: [[0, 200, 1100], [20, 215, 1040]], bm: [36, 415, 330, 230],
      bt: 'A headline about real-time monitoring',
      neo: ['home'], nb: [[0, 100, 1400], [30, 120, 1320]], align: [0, 14.0],
      notes: [{ m: [118, 305, 410, 410], t: 'What changed today, and who reported it' }] },

    { k: 'rv2', title: 'Issue page',
      old: ['o5-issue', 1.4, -1], ob: [[0, -120, 1920], [40, -96, 1840]], bm: [30, 85, 1860, 190], bs: [900, .5, 4.9],
      bt: 'Numbers only',
      neo: ['n6-issue'], nb: [[260, 40, 1400], [300, 60, 1320]], align: [1, 3.5],    // the tab switches as the line moves
      notes: [{ m: [680, 335, 900, 225], t: 'Verified by 17 outlets, in plain words' },
              { m: [680, 235, 900, 470], t: 'Every outlet, earliest first' }] },

    { k: 'rv2', title: 'News list',
      old: ['o5-feed', 1.4, -1], ob: [[0, -120, 1920], [40, -96, 1840]], bm: [70, 340, 1815, 90], bs: [1100, .5, 4.9],
      bt: 'A list ranked by score',
      neo: ['cab4'], nb: [[120, 40, 1680], [160, 60, 1600]], align: [1, 3.1],
      notes: [{ m: [500, 320, 925, 200], t: 'A printed daily brief' },
              { m: [810, 770, 300, 105], t: 'Who reported it, in order' }] },

    { k: 'rv2', title: 'Dashboard',
      old: ['o5-home', 1.4, -1], ob: [[0, -120, 1920], [40, -96, 1840]], bm: [30, 85, 1720, 110], bs: [700, .5, 4.9],
      bt: 'One impact score',
      neo: ['n6-board'], nb: [[0, 0, 1920], [40, 22, 1840]], align: [0, 1.2],
      notes: [{ m: [225, 265, 590, 410], t: 'What changed since you last looked' }] },

    { k: 'rv2', title: 'Country page',
      old: ['o5-tension', 1.4, -1], ob: [[400, 60, 1200], [425, 75, 1150]], bm: [880, 232, 160, 90], bs: [1100, .5, 4.9],
      bt: 'Tension score: 100, Extreme',
      neo: ['n6-country'], nb: [[200, 0, 1520], [240, 20, 1440]], align: [0, 2.7],
      notes: [{ m: [470, 235, 660, 100], t: 'Its rank, from verified reporting' }] },

    { k: 'rv2', title: 'Plans',
      old: ['o5-upgrade', 1.4, -1], ob: [[200, 150, 1520], [230, 170, 1460]], bm: [722, 292, 477, 700], bs: [520, .5, 4.9],
      bt: 'Three cards:|Free, Pro, Pro+',
      neo: ['n6-plans'], nb: [[240, 80, 1440], [280, 100, 1360]], align: [0, 3.1],
      notes: [{ m: [410, 425, 1100, 320], t: 'One table: Free and Pro, row by row' }] },

    { k: 'flip', len: 2.0, F: .35, title: 'Six screens, before and after',
      tiles: [
        ['o5-landing', .3, [0, 150, 1300], 'home', 14.0, [0, 100, 1400]],
        ['o5-issue', .2, [0, 0, 1920], 'n6-issue', 2.0, [260, 40, 1400]],
        ['o5-feed', .2, [0, 0, 1920], 'cab4', 3.0, [120, 40, 1680]],
        ['o5-home', .2, [0, 0, 1920], 'n6-board', 3.0, [0, 0, 1920]],
        ['o5-tension', .2, [0, 0, 1920], 'n6-country', 1.0, [200, 0, 1520]],
        ['o5-upgrade', .2, [0, 0, 1920], 'n6-plans', 1.0, [240, 80, 1440]]] },

    { k: 'grid', len: 2.0, title: 'Map layers, each with its source',
      tiles: [
        ['n6-lay2', 1.02, 'Night lights', 'NASA', '#ffc46b', [560, 140, 860], [600, 162, 790]],
        ['n6-lay2', 4.42, 'Damage maps', 'Copernicus', '#f2f5f9', [550, 140, 900], [590, 162, 830]],
        ['n6-lay2', 7.82, 'Displaced people', 'UNHCR', '#c3b1ff', [500, 210, 960], [540, 232, 890]],
        ['n6-lay2', 11.22, 'Airspace warnings', 'EASA', '#f2c94c', [630, 150, 820], [665, 170, 755]],
        ['n6-lay2', 14.62, 'Fires', 'NASA FIRMS', '#ff7a3d', [510, 187, 900], [550, 209, 830]],
        ['war', 2.2, 'Strikes', 'confirmed or estimated', '#ff6b57', [560, 100, 800], [600, 122, 720]]] },

    { k: 'shot', len: 1.5, clip: 'tm', ci: 2.4, r0: [160, 40, 1600], r1: [220, 55, 1480], cap: 'Go back 7, 30 or 90 days.' },
    { k: 'shot', len: 2.0, clip: 'cab3', ci: 3.3, r0: [160, 300, 1040], r1: [220, 360, 880], cap: 'Unconfirmed alerts stay under a cover.' },

    { k: 'end2', len: 4.0 }
  ];

  /* each before/after chapter: the old part is marked and named, the page is redrawn, then each new part is marked and named.
     Times are seconds from the start of the chapter. */
  for (const s of segs) {
    if (s.k !== 'rv2') continue;
    s.oT = .3;                                   // the line starts round the old part, once the push in has settled
    let S1 = s.oT + .5 + hold(s.bt, .35);        // the first sweep starts when the old words have been up long enough to read
    S1 = onBeat(S1 + .75) - .75;                 // ...moved so the new page fills in on a beat
    s.S1 = S1;
    let t = S1 + .95;                            // the first new line starts while the second sweep finishes
    s.notes.forEach((n, i) => { n.a = t; n.z = t + (i ? .4 : .45) + hold(n.t, .5); t = n.z; });
    s.len = onBeat(t + .2);
    s.neo[1] = s.align[1] - s.notes[s.align[0]].a;   // the new recording plays so its key moment meets its note
  }
  let t = 0; for (const s of segs) { s.t0 = t; t += s.len; s.t1 = t }
  window.PLAN6 = { SEG: segs, B };
})();
