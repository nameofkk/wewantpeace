// cabin takes for the film: 1.5x pixels (2880x1620) so slow push-ins stay sharp. NAME names the take, PLAN (JSON) overrides the default actions
const { open } = require('./rec'), fs = require('fs');
const FPS = 30, NAME = process.env.NAME || 'cab2', DSF = +(process.env.DSF || 1.5);
const PLAN = process.env.PLAN ? JSON.parse(process.env.PLAN) : [
  [0.8, 'demo'], [4.5, 'key:board'], [10.6, 'toastclear'], [10.8, 'lamp'], [11.0, 'key:console'], [13.6, 'quiet'],
  [15.4, 'toastclear'], [15.6, 'key:list'], [20.0, 'signbiz'], [20.3, 'weekly'], [25.6, 'end']];
(async () => {
  const R = await open({ url: 'file://' + __dirname + '/site/index.html#window', w: 1920, h: 1080, dsf: DSF });
  const p = R.p;
  await p.waitForTimeout(5000);
  console.log('hook', await p.evaluate(require('./hook')));
  await p.addStyleTag({ content: '#wDemo{visibility:hidden!important}' });
  await R.warm(4, 100, 80);
  let k = 0;
  await R.shot(NAME, PLAN[PLAN.length - 1][0], async t => {
    while (k < PLAN.length && t >= PLAN[k][0]) {
      const a = PLAN[k++][1];
      if (a === 'demo') await p.evaluate(() => window.__news.run());
      else if (a.startsWith('key:')) await p.click(`.rail a.key[data-v="${a.slice(4)}"]`, { force: true, timeout: 5000 });
      else if (a === 'lamp') await p.evaluate(() => { const c = document.querySelector('#cw'); if (c && !c.hidden) document.querySelector('#alLamp').click() });
      else if (a === 'toastclear') await p.evaluate(() => document.querySelectorAll('#toast .ti').forEach(e => e.remove()));
      else if (a === 'quiet') await p.evaluate(() => { const b = [...document.querySelectorAll('button.tg[aria-label="Quiet hours"]')].find(x => x.offsetParent); if (b) b.click() });
      else if (a === 'cover') await p.evaluate(() => { const b = [...document.querySelectorAll('#alerts .cover')].find(x => x.offsetParent); if (b) b.click() });
      else if (a === 'fast') await p.evaluate(() => { const b = [...document.querySelectorAll('#alerts button.tg[aria-label="Fast alerts"]')].find(x => x.offsetParent); if (b) b.click() });
      else if (a === 'toastoff') await p.evaluate(() => { let s = document.getElementById('__nt'); if (!s) { s = document.createElement('style'); s.id = '__nt'; document.head.appendChild(s) } s.textContent = '#toast{visibility:hidden!important}' });
      else if (a === 'toaston') await p.evaluate(() => { const s = document.getElementById('__nt'); if (s) s.textContent = ''; document.querySelectorAll('#toast .ti').forEach(e => e.remove()) });
      else if (a === 'signbiz') await p.evaluate(() => window.__au.sign('business'));
      else if (a === 'weekly') await p.evaluate(() => { location.hash = 'weekly-report' });
    }
  }, FPS);
  const slog = await p.evaluate(() => window.__slog);
  fs.writeFileSync(`clips/${NAME}.sound.json`, JSON.stringify({ v0: R.v0, log: slog }, null, 1));
  console.log('\nv0', R.v0, 'sounds', slog.map(x => (x.n || 'room:' + x.room) + '@' + ((x.t - R.v0) / 1000).toFixed(2)).join(' '));
  await R.close();
})();
