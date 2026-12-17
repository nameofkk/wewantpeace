// generic cabin recorder for the fourth cut: PLAN is a list of [seconds, action]; START is the hash to open on
const { open } = require('./rec'), fs = require('fs');
const FPS = +(process.env.FPS || 30), NAME = process.env.NAME || 'cab5', DSF = +(process.env.DSF || 1.5), START = process.env.START || 'window';
const PLAN = JSON.parse(process.env.PLAN);
(async () => {
  const R = await open({ url: 'file://' + __dirname + '/site/index.html#' + START, w: 1920, h: 1080, dsf: DSF });
  const p = R.p;
  await p.waitForTimeout(5000);
  console.log('hook', await p.evaluate(require('./hook')));
  await p.addStyleTag({ content: '#wDemo{visibility:hidden!important}' });
  if (process.env.SIGN) await p.evaluate(pl => window.__au.sign(pl), process.env.SIGN);
  await R.warm(+(process.env.WARM || 4), 100, 80);
  let k = 0;
  await R.shot(NAME, PLAN[PLAN.length - 1][0], async t => {
    while (k < PLAN.length && t >= PLAN[k][0]) {
      const a = PLAN[k++][1];
      try {
        if (a === 'demo') await p.evaluate(() => window.__news.run());
        else if (a.startsWith('key:')) await p.click(`.rail a.key[data-v="${a.slice(4)}"]`, { force: true, timeout: 5000 });
        else if (a.startsWith('click:')) await p.click(a.slice(6), { force: true, timeout: 5000 });
        else if (a.startsWith('js:')) await p.evaluate(a.slice(3));
        else if (a.startsWith('hash:')) await p.evaluate(h => { location.hash = h }, a.slice(5));
        else if (a.startsWith('sign:')) await p.evaluate(pl => window.__au.sign(pl), a.slice(5));
        else if (a === 'toastclear') await p.evaluate(() => document.querySelectorAll('#toast .ti').forEach(e => e.remove()));
        else if (a === 'toastoff') await p.evaluate(() => { let s = document.getElementById('__nt'); if (!s) { s = document.createElement('style'); s.id = '__nt'; document.head.appendChild(s) } s.textContent = '#toast{visibility:hidden!important}' });
        else if (a === 'toaston') await p.evaluate(() => { const s = document.getElementById('__nt'); if (s) s.textContent = ''; document.querySelectorAll('#toast .ti').forEach(e => e.remove()) });
        else if (a === 'end') { }
        else console.log('unknown action', a);
      } catch (e) { console.log('action failed', a, e.message.slice(0, 120)) }
    }
  }, FPS);
  const slog = await p.evaluate(() => window.__slog);
  fs.writeFileSync(`clips/${NAME}.sound.json`, JSON.stringify({ v0: R.v0, log: slog }, null, 1));
  console.log('\nv0', R.v0, 'sounds', (slog || []).map(x => (x.n || 'room:' + x.room) + '@' + ((x.t - R.v0) / 1000).toFixed(2)).join(' '));
  await R.close();
})();
