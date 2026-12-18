// in-page detector: finds clipped text, text cut by its own box, short labels that wrap, sideways scroll, things off screen
window.__fit = (rootSel) => {
  const out = [], seen = new Set();
  const roots = [...document.querySelectorAll(rootSel)].filter(r => { const b = r.getBoundingClientRect(); return b.width > 0 && b.height > 0 && getComputedStyle(r).visibility !== 'hidden' });
  const name = e => { const p = []; for (let n = e, i = 0; n && n.nodeType === 1 && i < 4; n = n.parentElement, i++) p.unshift(n.tagName.toLowerCase() + (n.id ? '#' + n.id : '') + (n.classList.length ? '.' + [...n.classList].slice(0, 2).join('.') : '')); return p.join('>') };
  const vis = e => { for (let n = e; n && n.nodeType === 1; n = n.parentElement) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false; if (n.hasAttribute('hidden')) return false } const d = e.closest('details:not([open])'); if (d && !(d.querySelector(':scope>summary') || { contains: () => 0 }).contains(e)) return false; return true };
  // Hangul, CJK and full-width letters draw about two Latin letters wide; the 28 and 13 limits below were set for Latin text, so those count as 2
  const wl = t => { let n = 0; for (const ch of t) { const c = ch.codePointAt(0); n += (c >= 0x1100 && c <= 0x115f) || (c >= 0x2e80 && c <= 0xa4cf) || (c >= 0xac00 && c <= 0xd7a3) || (c >= 0xf900 && c <= 0xfaff) || (c >= 0xfe30 && c <= 0xfe4f) || (c >= 0xff00 && c <= 0xff60) || (c >= 0xffe0 && c <= 0xffe6) ? 2 : 1 } return n };
  // the part of the screen an element can show through clip-path insets on it and its ancestors (pages.html hides other leaves this way)
  const cpBox = e => { let c = { left: -1e9, top: -1e9, right: 1e9, bottom: 1e9 };
    for (let n = e; n && n.nodeType === 1; n = n.parentElement) { const cp = getComputedStyle(n).clipPath; const m = /^inset\(([^)]*)\)/.exec(cp || ''); if (!m) continue;
      // insets can be px or % (top/bottom of the box height, left/right of its width): inset(0 -96px 100%) hides the whole box
      const nb = n.getBoundingClientRect(), raw = m[1].replace(/\s+round\s.*$/, '').trim().split(/\s+/);
      const q4 = raw.length === 1 ? [raw[0], raw[0], raw[0], raw[0]] : raw.length === 2 ? [raw[0], raw[1], raw[0], raw[1]] : raw.length === 3 ? [raw[0], raw[1], raw[2], raw[1]] : raw;
      const [t, r, bo, l] = q4.map((x, i) => /%$/.test(x) ? parseFloat(x) / 100 * (i % 2 ? nb.width : nb.height) : parseFloat(x));
      c = { left: Math.max(c.left, nb.left + l), top: Math.max(c.top, nb.top + t), right: Math.min(c.right, nb.right - r), bottom: Math.min(c.bottom, nb.bottom - bo) } }
    return c };
  const shown = (b, c) => Math.min(b.right, c.right) - Math.max(b.left, c.left) > 1 && Math.min(b.bottom, c.bottom) - Math.max(b.top, c.top) > 1;
  const add = (e, kind, info) => { const k = kind + name(e); if (seen.has(k)) return; seen.add(k); out.push({ kind, el: name(e), text: (e.innerText || e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 60), ...info }) };
  for (const root of roots) {
    const rb = root.getBoundingClientRect();
    for (const e of root.querySelectorAll('*')) {
      const tn = [...e.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim());
      if (!tn.length || !vis(e)) continue;
      // marquees run past their edge on purpose; screen-reader-only text is never seen
      if (e.closest('.tkt,.tk,.tkw,.sr,.vh,[aria-hidden=true]')) continue;
      const b = e.getBoundingClientRect(); if (!b.width || !b.height) continue;
      const cb = cpBox(e); if (!shown(b, cb)) continue;
      // the part a clip-path inset leaves showing (the newspaper shows one page of a story this way); what it cuts away is hidden on purpose
      const vb = { left: Math.max(b.left, cb.left), right: Math.min(b.right, cb.right), top: Math.max(b.top, cb.top), bottom: Math.min(b.bottom, cb.bottom) };
      // ...but a page edge must fall between two lines, never through one
      if (cb.top > -1e8 || cb.bottom < 1e8) for (const n of tn) { const r = document.createRange(); r.selectNodeContents(n);
        for (const q of r.getClientRects()) { const cut = y => q.top < y - 3 && q.bottom > y + 3; if (q.height > 1 && (cut(cb.top) || cut(cb.bottom))) { add(e, 'linecut', { at: Math.round(cut(cb.top) ? cb.top : cb.bottom) }); break } } }
      const s = getComputedStyle(e), sc = b.width / (e.offsetWidth || b.width) || 1;
      // 1) text cut by its own box
      if (e.scrollWidth > e.clientWidth + 2 && e.clientWidth > 0 && /hidden|clip/.test(s.overflowX)) add(e, s.textOverflow === 'ellipsis' ? 'ellipsis' : 'cut', { w: e.clientWidth, need: e.scrollWidth });
      // 2) short label wrapping onto two lines
      const txt = tn.map(n => n.textContent).join('').trim();
      // table cells, descriptions and run-in datelines wrap the way print does; labels, buttons and headers must not
      // "short" means the whole visible text (a time or a count in its own span splits the text nodes but not the label); a link inside running text wraps like the text
      if (wl(e.textContent.trim().replace(/\s+/g, ' ')) <= 28 && s.whiteSpace !== 'nowrap' && !/^(p|li|h1|h2|h3|h4|blockquote)$/i.test(e.tagName) && !e.closest('p>a,td,th:not(thead th),.bzkv dd,.per,.skr,.ndl,.nsv,.nbody,.nmeta,.nwho,.dix small,.lnt p,.v2w-d')) {
        const r = document.createRange(); r.selectNodeContents(tn[0]); const tops = new Set([...r.getClientRects()].map(q => Math.round(q.top / (2 * sc))));
        if (tops.size > 1) add(e, 'wrap', { lines: tops.size });
      }
      // 2b) a column so narrow that words stack one or two per line
      if (wl(txt) > 18 && s.whiteSpace !== 'nowrap') {
        const r = document.createRange(); r.selectNodeContents(tn[0]); const tops = new Set([...r.getClientRects()].map(q => Math.round(q.top / (2 * sc))));
        if (tops.size >= 3 && wl(tn[0].textContent.trim()) / tops.size < 13) add(e, 'narrow', { lines: tops.size, perLine: Math.round(wl(tn[0].textContent.trim()) / tops.size) });
      }
      // 3) clipped by an ancestor that hides overflow
      for (let a = e.parentElement; a && a !== root.parentElement; a = a.parentElement) {
        const as = getComputedStyle(a);
        // pages.html: a leaf window shows one slice of a long page; text on the other leaves is hidden on purpose (cuts through text are caught by leafcut)
        if (a.classList.contains('win') && document.documentElement.classList.contains('paged')) { const ab = a.getBoundingClientRect(); if (b.left >= ab.left - 2 && b.right <= ab.right + 2) break }
        if (/hidden|clip/.test(as.overflowX + as.overflowY)) { const ab = a.getBoundingClientRect(), t = 1.5 * sc;
          if ((/hidden|clip/.test(as.overflowX) && (vb.left < ab.left - t || vb.right > ab.right + t)) || (/hidden|clip/.test(as.overflowY) && (vb.top < ab.top - t || vb.bottom > ab.bottom + t))) {
            // a scrolled-away row inside a scroll box is fine; only flag boxes that do not scroll
            add(e, 'clipped', { by: name(a), over: Math.round(Math.max(ab.left - vb.left, vb.right - ab.right, ab.top - vb.top, vb.bottom - ab.bottom) / sc) }); break }
        }
        if (/auto|scroll/.test(as.overflowX) && a.scrollWidth > a.clientWidth + 2) { add(a, 'hscroll', { w: a.clientWidth, need: a.scrollWidth }); break }
        if (/auto|scroll/.test(as.overflowY)) break;
      }
      // 4) outside the screen sideways
      if (b.right > innerWidth + 1 || b.left < -1) add(e, 'offscreen', { l: Math.round(b.left), r: Math.round(b.right) });
    }
  }
  // 5) two different labels drawn on top of each other (an icon or a word spilling into its neighbour)
  const boxes = [];
  for (const root of roots) for (const e of root.querySelectorAll('*')) {
    if (e.closest('.tkt,.tk,.tkw,.sr,[aria-hidden=true]') || !vis(e)) continue;
    const icon = /lockic|(^|\s)ic(\s|$)|icon/.test(e.className && e.className.baseVal === undefined ? e.className : '');
    const tn = [...e.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim());
    if (!tn.length && !icon) continue;
    let rs = [];
    if (icon) { const b = e.getBoundingClientRect(); if (b.width && b.height) rs.push(b) }
    for (const n of tn) { const r = document.createRange(); r.selectNodeContents(n); rs.push(...[...r.getClientRects()].filter(q => q.width > 1 && q.height > 1)) }
    // only the part you can actually see: rows scrolled out of a panel are hidden by it, not overlapping
    // a box that hides its own overflow (a label cut with "…", a two-line clamp) also hides the rest of its own text
    let cl = cpBox(e);
    for (let a = e; a && a !== document.body; a = a.parentElement) { const as = getComputedStyle(a); if (as.overflowX !== 'visible' || as.overflowY !== 'visible') { const ab = a.getBoundingClientRect(); cl = { left: Math.max(cl.left, ab.left), top: Math.max(cl.top, ab.top), right: Math.min(cl.right, ab.right), bottom: Math.min(cl.bottom, ab.bottom) } } }
    for (const q of rs) { const v = { left: Math.max(q.left, cl.left), top: Math.max(q.top, cl.top), right: Math.min(q.right, cl.right), bottom: Math.min(q.bottom, cl.bottom) }; if (v.right - v.left > 1 && v.bottom - v.top > 1) boxes.push({ e, q: v }) }
  }
  // a sticky table header (the plans table's plan names) covers the rows scrolled under it on purpose. Other floating things, such as a
  // sticky close button, still count: they must not sit on a label the reader needs
  const stk = e => { const th = e.closest('thead th'); if (th && getComputedStyle(th).position === 'sticky') return th; const hd = e.closest('thead'); return hd && getComputedStyle(hd).position === 'sticky' ? hd : null }; // phones make the whole thead sticky, wider screens each th
  for (const x of boxes) x.s = stk(x.e);
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const A = boxes[i], B = boxes[j]; if (A.e === B.e || A.e.contains(B.e) || B.e.contains(A.e)) continue;
    if (A.s !== B.s) continue;
    const w = Math.min(A.q.right, B.q.right) - Math.max(A.q.left, B.q.left), h = Math.min(A.q.bottom, B.q.bottom) - Math.max(A.q.top, B.q.top);
    if (w > 2 && h > 3) add(A.e, 'overlap', { with: name(B.e), withText: (B.e.innerText || '').trim().slice(0, 30), w: Math.round(w), h: Math.round(h) });
  }
  return out;
};
