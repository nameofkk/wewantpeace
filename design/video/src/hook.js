// records every sound the page asks for, on the virtual clock, so the soundtrack can be rendered to match
module.exports = () => { const P = window.WWPSound; if (!P || P.__hooked) return !!(P && P.__hooked);
  P.__hooked = 1; window.__slog = []; const op = P.play, sr = P.setRoom;
  P.play = function (n, o) { window.__slog.push({ n, o: o || null, t: window.__vt.now }); try { return op.call(P, n, o) } catch (e) { } };
  P.setRoom = function (r) { window.__slog.push({ room: r, t: window.__vt.now }); try { return sr.call(P, r) } catch (e) { } };
  return true };
