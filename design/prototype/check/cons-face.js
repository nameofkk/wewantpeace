// 창문 아래 콘솔 앞면 그림(tex/cons-face*.webp)을 언어마다 찍는 도구
//
// 캐빈에서 콘솔을 마주 보지 않을 때(창문 보기, 첫 화면 시작 연출) 콘솔 자리에는 실제 콘솔 대신 그 앞면을 찍은 그림을 붙입니다
// (index.html 의 CFACE, 2026-12-14 신혁님 요청: 스크롤바 대신 입체감 있는 그림). 그림이 영어 한 장뿐이라
// 한국어 화면에서도 시작 연출 동안 콘솔 글자가 영어로 보였다가, 콘솔을 마주 보면 그제야 한국어로 바뀌었습니다 (12-17 운영 점검).
// 이 도구는 시안을 언어마다 열어 콘솔 벽을 평면으로 띄운 뒤 같은 크기(2048×1176)로 찍습니다.
//
// 사용법 (저장소 맨 위에서):  node design/prototype/check/cons-face.js [언어들, 기본 ko,zh,es,ar,pt,fr,ja,ru,id] [--en]
//   결과: frontend/public/v2/tex/cons-face-<언어>.webp   (--en 을 주면 영어 원본 cons-face.webp 도 다시 찍음)
// 필요한 것: playwright (chromium), python3 + Pillow (webp 로 줄여 저장)
// 시안 콘솔 디자인을 바꾸면 이 도구를 다시 돌려 그림도 같이 바꿔 주세요.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os'), { execFileSync } = require('child_process');
const ROOT_DIR = path.resolve(__dirname, '..', '..', '..');
const args = process.argv.slice(2);
const langs = (args.find(a => !a.startsWith('--')) || 'ko,zh,es,ar,pt,fr,ja,ru,id').split(',').concat(args.includes('--en') ? ['en'] : []);
const TEX = path.join(ROOT_DIR, 'frontend/public/v2/tex');
const site = fs.mkdtempSync(path.join(os.tmpdir(), 'wwp-cface-'));
fs.copyFileSync(path.join(ROOT_DIR, 'design/prototype/index.html'), path.join(site, 'index.html'));
fs.copyFileSync(path.join(ROOT_DIR, 'design/prototype/data.sample.js'), path.join(site, 'data.js'));
for (const d of ['i18n', 'type']) fs.cpSync(path.join(ROOT_DIR, 'design/prototype', d), path.join(site, d), { recursive: true });
fs.cpSync(TEX, path.join(site, 'tex'), { recursive: true });
const W = 2048, H = 1176;
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] });
  for (const lang of langs) {
    // 넓은 PC 화면에서 콘솔을 마주 본 상태 (원본 그림도 PC 크기 실제 콘솔에서 찍음). 2배로 찍어 2048 폭으로 줄인다
    const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
    const q = lang === 'en' ? '' : '?lang=' + lang;
    await p.goto('file://' + site + '/index.html' + q + '#console');
    await p.waitForFunction(() => document.querySelector('#flat>#wCons'), null, { timeout: 30000 });
    await p.waitForTimeout(3500);
    await p.evaluate(() => document.fonts.ready);
    // 움직이는 것(초 단위 시계, 스캔 줄)을 멈추고 숫자를 원본 그림과 같게
    await p.addStyleTag({ content: '*,*::before,*::after{transition:none!important;animation-play-state:paused!important}' });
    await p.waitForTimeout(500);
    const r = await p.evaluate(() => { const e = document.getElementById('wCons').getBoundingClientRect(); return { x: e.x, y: e.y, w: e.width, h: e.height } });
    const png = path.join(site, `cface-${lang}.png`);
    await p.screenshot({ path: png, clip: { x: r.x, y: r.y, width: r.w, height: r.h } });
    const out = path.join(process.env.OUT_DIR || TEX, lang === 'en' ? 'cons-face.webp' : `cons-face-${lang}.webp`);
    execFileSync('python3', ['-c', `import sys\nfrom PIL import Image\nim=Image.open(sys.argv[1]).convert('RGB').resize((${W},${H}),Image.LANCZOS)\nim.save(sys.argv[2],'WEBP',quality=82,method=6)`, png, out]);
    console.log(lang, `${Math.round(r.w)}×${Math.round(r.h)} →`, path.relative(ROOT_DIR, out), Math.round(fs.statSync(out).size / 1024) + 'KB');
    await p.close();
  }
  await b.close();
})();
