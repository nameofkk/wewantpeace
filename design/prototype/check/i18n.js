// 번역 빠진 문장 찾기: 시안을 그 언어로 열어 화면을 돌아다니며, 보였는데 사전에 없는 영어 문장을 모읍니다.
// 사용법 (저장소 맨 위에서):  node design/prototype/check/i18n.js ko
// 결과: design/prototype/check/out/i18n-<언어>.json  { 빠진 문장: 본 횟수 } 와 화면별 캡처 png
// 사전에 넣었는데 시안·예시 데이터에서 사라진 문장(안 쓰는 번역)도 함께 적습니다: unused (시안 문장이 바뀌었으면 사전도 고칩니다).
// 숫자·시각이 바뀌는 문장은 사전의 patterns 로 잡습니다. 데이터(기사 제목·매체 이름·나라 이름)는 운영에서 서버가 그 언어로 주므로
// 여기서는 예시 데이터의 제목·매체 이름을 빼고 봅니다.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const ROOT_DIR = path.resolve(__dirname, '..', '..', '..');
const lang = process.argv[2] || 'ko';
const OUT = path.join(__dirname, 'out');
const site = fs.mkdtempSync(path.join(os.tmpdir(), 'wwp-i18n-'));
fs.copyFileSync(process.env.SRC || path.join(ROOT_DIR, 'design/prototype/index.html'), path.join(site, 'index.html'));
fs.copyFileSync(path.join(ROOT_DIR, 'design/prototype/data.sample.js'), path.join(site, 'data.js'));
fs.cpSync(path.join(ROOT_DIR, 'design/prototype/i18n'), path.join(site, 'i18n'), { recursive: true });
fs.cpSync(path.join(ROOT_DIR, 'frontend/public/v2/tex'), path.join(site, 'tex'), { recursive: true });
fs.mkdirSync(OUT, { recursive: true });
const SIZES = (process.env.SIZES || '1440x900,390x844').split(',').map(s => s.split('x').map(Number));
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] });
  const all = {}, errs = [];
  for (const [w, h] of SIZES) {
    const mob = w < 700;
    const p = await b.newPage(mob ? { viewport: { width: w, height: h }, isMobile: true, hasTouch: true } : { viewport: { width: w, height: h } });
    p.on('pageerror', e => errs.push(`${w}: ${e.message}`));
    if (process.env.CSS3D) await p.route('**/CSS3DRenderer.js', r => r.fulfill({ path: process.env.CSS3D }));
    const shot = n => p.screenshot({ path: path.join(OUT, `i18n-${lang}-${w}-${n}.png`) }).catch(() => {});
    const go = async (hash, ms) => { await p.evaluate(h => { location.hash = h }, hash); await p.waitForTimeout(ms) };
    const click = async (sel, ms = 900) => { const ok = await p.evaluate(s => { const e = document.querySelector(s); if (!e) return false; e.click(); return true }, sel); if (ok) await p.waitForTimeout(ms); return ok };
    await p.goto('file://' + site + '/index.html?lang=' + lang + '#home'); await p.waitForTimeout(5000);
    // 첫 화면은 내려 가며 글이 바뀝니다
    for (let i = 1; i <= 8; i++) { await p.evaluate(i => scrollTo(0, (document.documentElement.scrollHeight - innerHeight) * i / 8), i); await p.waitForTimeout(700) }
    await shot('home');
    for (const v of ['window', 'board', 'console', 'shelf', 'list', 'plans', 'method']) {
      await go(v, v === 'list' ? 3000 : 2300); await shot(v);
      if (v === 'plans') for (const bb of ['y', 'l', 'm']) await click(`#ovPlans .bill button[data-b="${bb}"]`, 700);
      if (v === 'window') { await click('#brief .it', 1500); await shot('card'); }
    }
    // 신문
    await go('window', 1500); await click('#pBack', 300); await click('[href="#paper"],[data-paper]', 2500); await shot('paper');
    // 가입·로그인 (예시 동작: 아무 값이나 통과)
    await go('signup', 4000); await shot('signup');
    const act = (fn) => p.evaluate(fn).catch(() => {});
    await act(() => { const q = s => document.querySelector('#wAuth ' + s); q('#tForm [type=submit]').click() }); await p.waitForTimeout(800);
    await act(() => { const q = s => document.querySelector('#wAuth ' + s); q('#tEmail').value = 'mina.park@example.com'; q('#tPw').value = 'short'; q('#tForm [type=submit]').click() }); await p.waitForTimeout(800);
    await act(() => { const q = s => document.querySelector('#wAuth ' + s); q('#tEmail').value = 'mina.park@example.com'; q('#tPw').value = 'correct horse'; q('#tForm [type=submit]').click() });
    await p.waitForTimeout(1500);
    await act(() => { const n = document.querySelector('#tNick'); n.value = 'admin'; n.dispatchEvent(new Event('input', { bubbles: true })) }); await p.waitForTimeout(1200);
    await act(() => { const n = document.querySelector('#tNick'); n.value = 'mina_park'; n.dispatchEvent(new Event('input', { bubbles: true })) }); await p.waitForTimeout(1200);
    await act(() => document.querySelector('#tProf [type=submit]').click()); await p.waitForTimeout(800);
    await act(() => { document.querySelector('#tYear').value = '1994'; document.querySelector('#wAuth [data-all]').click(); document.querySelector('#tProf [type=submit]').click() });
    await p.waitForTimeout(1500); await shot('signup-countries');
    await act(() => document.querySelector('#wAuth [data-next]').click()); await p.waitForTimeout(1200); await shot('signup-alerts');
    await go('login', 3000); await shot('login');
    await click('#wAuth [data-forgot]', 1200); await shot('reset');
    await act(() => { const q = s => document.querySelector('#wAuth ' + s); q('#tEmail').value = 'mina.park@example.com'; q('form [type=submit]').click() }); await p.waitForTimeout(1500); await shot('reset-sent');
    await go('window', 2500);
    // 열고 닫는 창들: 버튼을 눌러 보고, 열린 창(.ov.on)을 찍은 뒤 닫습니다
    const opens = await p.evaluate(() => [...document.querySelectorAll('[data-sh],[data-fb],[data-buy],[data-follow],[data-war],#warBtn,[data-tour],[data-labels]')].map((e, i) => { e.dataset.l10nProbe = i; return i }));
    for (const i of opens) {
      await p.evaluate(i => { const e = document.querySelector(`[data-l10n-probe="${i}"]`); e && e.click() }, i); await p.waitForTimeout(900);
      await shot('ov-' + i);
      await p.evaluate(() => { const o = document.querySelector('.ov.on:not(#ovPlans):not(#ovMethod)'); const x = o && o.querySelector('[data-x],[data-close]'); x && x.click() }); await p.waitForTimeout(400);
    }
    const m = await p.evaluate(() => window.WWPL10N ? window.WWPL10N.missing : {});
    for (const [k, n] of Object.entries(m)) all[k] = (all[k] || 0) + n;
    await p.close();
  }
  await b.close();
  // 예시 데이터의 제목·매체 이름·나라 이름은 운영에서 서버가 그 언어로 주므로 뺍니다
  global.window = {}; eval(fs.readFileSync(path.join(ROOT_DIR, 'design/prototype/data.sample.js'), 'utf8'));
  const D = window.WWP, data = new Set();
  const N = s => String(s).replace(/\s+/g, ' ').trim();
  for (const s of D.stories || []) { [s.h, s.why, s.place, s.region, s.short, s.lb, s.loc].forEach(x => x && data.add(N(x))); (s.outlets || []).forEach(o => { data.add(N(o.n)); data.add(N(o.h)) }) }
  Object.values(D.names || {}).forEach(x => data.add(N(x)));
  for (const x of D.held || []) [x.h, x.why].forEach(y => y && data.add(N(y)));
  for (const x of D.fixes || []) x.what && data.add(N(x.what));
  for (const x of D.rank || []) x.place && data.add(N(x.place));
  // 데이터(제목·장소)에 문장 부호만 붙은 조각도 뺍니다: 데이터 글자를 지우고 영어 낱말이 안 남으면 데이터입니다
  const dl = [...data].filter(x => x.length > 2).sort((a, b) => b.length - a.length);
  const isData = k => { if (data.has(k)) return true; let r = k; for (const x of dl) if (r.includes(x)) r = r.split(x).join(' '); return !/[A-Za-z]{2,}/.test(r) };
  const missing = Object.fromEntries(Object.entries(all).filter(([k]) => !isData(k) && !/^[A-D]$|^Y$/.test(k) && !/^[\d:.,\- –]*UTC$/.test(k)).sort((a, b) => a[0].localeCompare(b[0])));
  // 안 쓰는 번역: 사전의 원문이 시안 파일 어디에도 없으면 (문장이 고쳐졌거나 지워짐)
  const src = (fs.readFileSync(process.env.SRC || path.join(ROOT_DIR, 'design/prototype/index.html'), 'utf8') + fs.readFileSync(path.join(ROOT_DIR, 'design/prototype/data.sample.js'), 'utf8')).replace(/\s+/g, ' ');
  const dictTxt = fs.readFileSync(path.join(ROOT_DIR, `design/prototype/i18n/${lang}.js`), 'utf8');
  const body = dictTxt.slice(dictTxt.indexOf('WWPL10N.add('));
  const dict = JSON.parse(body.slice(body.indexOf('{'), body.lastIndexOf('}') + 1));
  // 한두 낱말(요일·달 이름 등)은 patterns 의 $t 로 쓰일 수 있어 뺍니다
  const unused = Object.keys(dict.text || {}).filter(k => k.split(' ').length > 2 && !src.includes(k) && !src.includes(k.replace(/&/g, '&amp;')) && !src.includes(k.replace(/'/g, "\\'")));
  fs.writeFileSync(path.join(OUT, `i18n-${lang}.json`), JSON.stringify({ missing, unused, errors: errs }, null, 1));
  console.log(`[i18n ${lang}] 번역 빠진 문장 ${Object.keys(missing).length}개, 안 쓰는 번역 ${unused.length}개, 페이지 오류 ${errs.length}개 → check/out/i18n-${lang}.json`);
})();
