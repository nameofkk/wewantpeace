const { open } = require('./rec'), fs = require('fs');
const FPS = +(process.env.FPS || 30), NAME = process.env.NAME || 'home';
const PLAN = [[16.6, 'enter'], [+(process.env.END || 24), 'end']];
(async () => {
  const R = await open({ url: 'file://' + __dirname + '/site/index.html', w: 1920, h: 1080 });
  const p = R.p;
  await p.addStyleTag({ content: '#inSkip,#inMute{visibility:hidden!important}' }).catch(() => {});
  await p.waitForTimeout(3500);
  await p.addStyleTag({ content: '#inSkip,#inMute{visibility:hidden!important}' });
  console.log('hook', await p.evaluate(require('./hook')), await p.evaluate(() => __in.at()));
  let k = 0;
  await R.shot(NAME, PLAN[PLAN.length - 1][0], async (t, i) => {
    if (i % 30 === 0) { const a = await p.evaluate(() => __in.at()); if (i % 90 === 0) console.log('  t', t.toFixed(1), JSON.stringify(a)) }
    while (k < PLAN.length && t >= PLAN[k][0]) {
      const a = PLAN[k++][1];
      if (a === 'enter') await p.click('a.btn.solid[href="#window"]', { force: true, timeout: 5000 }).catch(e => console.log('enter', e.message.slice(0, 80)));
    }
  }, FPS);
  const slog = await p.evaluate(() => window.__slog);
  fs.writeFileSync(`clips/${NAME}.sound.json`, JSON.stringify({ v0: R.v0, log: slog }, null, 1));
  console.log('v0', R.v0, 'sounds', slog.map(x => (x.n || 'room:' + x.room) + '@' + ((x.t - R.v0) / 1000).toFixed(2)).join(' '));
  await R.close();
})();
