'use strict';

const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { Feed, sanitize, globeUrl, safeIssueUrl, retryDelaySec } = require('../src/feed');
const settings = require('../src/settings');

const demo = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'renderer', 'demo', 'globe-ko.json'), 'utf8'));
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'wwp-'));

test('globeUrl puts language and countries in the query', () => {
  assert.strictEqual(globeUrl('https://api.example', { lang: 'ko', countries: ['UA', 'KR'] }), 'https://api.example/widget/globe?lang=ko&countries=UA%2CKR');
  assert.strictEqual(globeUrl('https://api.example', { lang: 'fr', countries: [] }), 'https://api.example/widget/globe?lang=en');
});

test('sanitize keeps known fields and drops broken pins', () => {
  const raw = {
    ...demo,
    pins: [demo.pins[0], { code: 'XX' }, { code: 'YY', anchor: ['a', 'b'] }, { ...demo.pins[1], level: 9, dir: 'up', extra: 1 }],
  };
  const d = sanitize(raw);
  assert.strictEqual(d.pins.length, 2);
  assert.strictEqual(d.pins[1].level, 4);
  assert.strictEqual(d.pins[1].dir, 'flat');
  assert.ok(!('extra' in d.pins[1]));
  assert.ok(!('score' in d.pins[0]) && !('tension' in d.pins[0]));
  assert.strictEqual(d.headline_id, demo.headline.id);
  assert.throws(() => sanitize({}), /bad response/);
});

test('only our own issue pages can be opened', () => {
  assert.ok(safeIssueUrl('https://www.wewantpeace.live/issues/0020ea94-59a8-4d7d-884d-9812d0f83409'));
  assert.strictEqual(safeIssueUrl('https://evil.example/issues/1'), null);
  assert.strictEqual(safeIssueUrl('https://www.wewantpeace.live/admin'), null);
  assert.strictEqual(safeIssueUrl('javascript:alert(1)'), null);
  assert.strictEqual(safeIssueUrl('https://www.wewantpeace.live.evil.example/issues/1'), null);
});

test('retry waits longer after each failure, up to 15 minutes', () => {
  assert.deepStrictEqual([1, 2, 3, 4, 5, 9].map(retryDelaySec), [60, 120, 240, 480, 900, 900]);
});

test('load caches a good answer and falls back to it when offline', async () => {
  const dir = tmp();
  let ok = true;
  const fetchImpl = async () => {
    if (!ok) throw new Error('offline');
    return { ok: true, status: 200, json: async () => demo };
  };
  const feed = new Feed({ cacheDir: dir, fetchImpl });
  const a = await feed.load({ lang: 'ko', countries: [] });
  assert.strictEqual(a.offline, false);
  assert.strictEqual(a.data.pins.length, demo.pins.length);
  ok = false;
  const b = await feed.load({ lang: 'ko', countries: [] });
  assert.strictEqual(b.offline, true);
  assert.strictEqual(b.data.pins.length, demo.pins.length);
  assert.strictEqual(b.nextSec, 60);
});

test('load reports an HTTP error as offline with no data on first run', async () => {
  const feed = new Feed({ cacheDir: tmp(), fetchImpl: async () => ({ ok: false, status: 503 }) });
  const r = await feed.load({ lang: 'en', countries: [] });
  assert.strictEqual(r.offline, true);
  assert.strictEqual(r.data, null);
  assert.match(r.error, /503/);
});

test('demo mode reads the sample file and marks highlighted countries', async () => {
  const feed = new Feed({ cacheDir: tmp(), fetchImpl: null, demoDir: path.join(__dirname, '..', 'renderer', 'demo') });
  const r = await feed.load({ lang: 'ko', countries: ['LB'] });
  assert.deepStrictEqual(r.data.followed, ['LB']);
  assert.ok(r.data.pins.find((p) => p.code === 'LB').followed);
});

test('settings are cleaned and saved', () => {
  const dir = tmp();
  settings.save(dir, { lang: 'xx', countries: ['ua', 'KR', 'kr', 'nope', 3], alwaysOnTop: 'yes', bounds: { x: 1, y: 2, width: 3 } });
  const s = settings.load(dir);
  assert.strictEqual(s.lang, 'auto');
  assert.deepStrictEqual(s.countries, ['UA', 'KR']);
  assert.strictEqual(s.alwaysOnTop, false);
  assert.strictEqual(s.bounds, null);
  assert.strictEqual(settings.resolveLang('auto', 'ko-KR'), 'ko');
  assert.strictEqual(settings.resolveLang('auto', 'en-US'), 'en');
  assert.strictEqual(settings.resolveLang('en', 'ko-KR'), 'en');
});
