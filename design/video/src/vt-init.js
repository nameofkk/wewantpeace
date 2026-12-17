// Virtual clock for frame-exact capture. Page time only moves when the recorder calls __vt.advance(ms).
// performance.now, Date, setTimeout/setInterval and requestAnimationFrame follow the virtual clock;
// CSS animations, transitions and element.animate() are paused and seeked to the same clock by __vt.sync().
(() => {
  if (window.__vt) return;
  let now = 0;
  const RD = Date, d0 = RD.now();
  const perf = window.performance;
  try { Object.defineProperty(perf, 'now', { value: () => now, configurable: true, writable: true }) } catch (e) { perf.now = () => now }
  function FD(...a) { if (!(this instanceof FD)) return new RD(d0 + now).toString(); return a.length ? new RD(...a) : new RD(d0 + now) }
  FD.prototype = RD.prototype; FD.now = () => d0 + now; FD.parse = RD.parse; FD.UTC = RD.UTC;
  window.Date = FD;
  const timers = new Map(); let tid = 1;
  const add = (fn, d, args, every) => { const id = tid++; if (typeof fn !== 'function') return id; d = Math.max(0, +d || 0); timers.set(id, { fn, at: now + (every ? Math.max(1, d) : d), args, every: every ? Math.max(1, d) : 0, seq: id }); return id };
  window.setTimeout = (fn, d, ...a) => add(fn, d, a, false);
  window.setInterval = (fn, d, ...a) => add(fn, d, a, true);
  window.clearTimeout = window.clearInterval = id => { timers.delete(id) };
  const rafs = new Map(); let rid = 1;
  window.requestAnimationFrame = fn => { const id = rid++; rafs.set(id, fn); return id };
  window.cancelAnimationFrame = id => { rafs.delete(id) };
  const seen = new WeakSet();
  const sync = () => {
    let n = 0;
    for (const a of document.getAnimations()) {
      n++;
      if (!seen.has(a)) {
        seen.add(a);
        // left alone if the page itself holds it paused (animation-play-state: paused)
        if (a.playState === 'paused') { a.__skip = 1; continue }
        a.__vs = now; try { a.pause() } catch (e) { }
      }
      if (a.__skip) continue;
      let end = Infinity; try { end = a.effect ? a.effect.getComputedTiming().endTime : Infinity } catch (e) { }
      const ct = (now - a.__vs) * (a.playbackRate || 1);
      try { if (isFinite(end) && ct >= end) a.finish(); else a.currentTime = ct } catch (e) { }
    }
    return n;
  };
  const advance = ms => {
    const target = now + ms; let guard = 0;
    for (; ;) {
      let nx = null;
      for (const t of timers.values()) if (t.at <= target && (!nx || t.at < nx.at || (t.at === nx.at && t.seq < nx.seq))) nx = t;
      if (!nx || ++guard > 20000) break;
      if (nx.at > now) now = nx.at;
      const id = [...timers.entries()].find(e => e[1] === nx)[0];
      if (nx.every) nx.at += nx.every; else timers.delete(id);
      try { nx.fn(...(nx.args || [])) } catch (e) { console.error('vt timer', e) }
    }
    now = target;
    const cbs = [...rafs.values()]; rafs.clear();
    for (const f of cbs) { try { f(now) } catch (e) { console.error('vt raf', e) } }
    return sync();
  };
  window.__vt = { advance, sync, get now() { return now } };
})();
