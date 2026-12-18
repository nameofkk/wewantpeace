// 모든 폼팩터 줄바뀜·넘침·겹침 검사
// 사용법 (저장소 맨 위에서):  node design/prototype/check/run.js <이름> [크기들] [화면들]
//   예) node design/prototype/check/run.js before
//       node design/prototype/check/run.js after t1024,l1280 console,board
//       L10N=ko node design/prototype/check/run.js ko  → 그 언어 사전(i18n)과 글씨체 묶음(type)으로 열어 검사 (en ko zh es ar pt fr ja ru id)
// 결과: design/prototype/check/out/<이름>.json (문제 목록, 크기마다 저장) + 크기·화면별 캡처 png
// 끊겼을 때: RESUME=1 node design/prototype/check/run.js <같은 이름>  → 끝난 크기는 건너뛰고 이어서 검사
// 지도 레이어(layers)는 6개 층 모두 켬 → Conflict 켬 → 조작판 내려 넣기까지 봅니다.
// 가입(signup)은 계정 → 프로필 → 나라 → 알림, 로그인 → 비밀번호 찾기 → 보낸 뒤까지 단계별로 봅니다.
// 계정(account)은 로그인한 상태(Pro, Google Play 결제)로 계정 화면 → 삭제 1단계 → 2단계 → 삭제 완료까지 보고, 웹 결제 구독자의 삭제 1단계도 봅니다.
// 홈(home)은 0~8단계를 하나씩 스크롤해 그 단계 글을 보고, 5단계 기기 목업·6단계 편지(봉투 때와 다 쓴 종이 때)가 글과 겹치는지(stage)도 봅니다.
// 인트로(intro)는 가가린 인용문과 출처가 다 나온 순간을 보고, 줄 끝에 짧은 낱말(I, a, the …)이 혼자 남거나 줄 첫머리에 is. it! 같은 꼬리가 오거나 마지막 줄에 낱말 하나만 남으면 badbreak 로 잡습니다.
// 캐빈 태블릿(story, place)은 이야기 파일의 요약·출처·헤드라인·정정 탭, 나라 파일의 요약·이야기·정정 탭을 봅니다.
// story 는 지구본에 없는 이야기(#issue-, 서버에서 받아 온 것)·공지(#notice-)·받지 못한 모습도 봅니다 (xstory-*, notice, xfail).
// 남는 페이지(pages)는 pages.html 의 모든 화면을 열고, 장으로 나뉜 화면은 장마다 넘겨 가며 봅니다.
//   장 경계에서 글이 잘리거나 사라지면 leafcut 으로 잡습니다(다른 장에 있어서 안 보이는 글은 문제가 아님).
// 필요한 것: playwright (chromium). 시안 폴더를 임시 폴더에 꾸려서(index.html + data.sample.js → data.js + 지구 텍스처) 엽니다.
// 문제 종류:
//   cut / ellipsis  글자가 자기 칸에서 잘림        clipped   부모 칸 밖으로 나가 가려짐
//   wrap            짧은 라벨·버튼·제목이 두 줄로    narrow    칸이 좁아 한 줄에 단어 한두 개씩 쌓임
//   hscroll         옆으로 스크롤이 생김           offscreen 화면 밖으로 나감
//   overlap         두 글자(또는 아이콘)가 겹쳐 그려짐
//   leafcut         (pages) 장 경계에 걸려 글이 반쯤 잘리거나 어느 장에도 안 나옴
//   linecut         장 경계(clip-path)가 글줄 한가운데를 지나감. 장 밖으로 넘어간 나머지 글은 다음 장에 있으니 문제가 아님
//   badbreak        (intro) 인용문 줄이 짧은 낱말 하나에서 끊기거나 마지막 줄이 낱말 하나
//   stage           (home) 무대 물건(기기 목업·편지)이 그 단계 글과 겹침
//   vscroll         (pages·admin) 화면이 창보다 길어 아래로 스크롤이 생김. 규칙: 세로로 늘이지 말고 장을 나눠 번호를 단다
//   emptyleaf       (admin) 장으로 나눴는데 그 장이 40% 도 안 차서 아래가 텅 빔
// 첫 진입 덮개(wait)는 wait.html 을 10개 언어 × 단계 5개 + 실패로 열어, 표시등 칸 글자 잘림(cut)·창 묶음 가운데 어긋남(offcenter)·화면 밖·옆 스크롤·단추 크기를 봅니다.
// 사이트 설정(site, #178): 공지 종이(notice_banner 120자, 영어·한국어·아랍어)가 화면 밖으로 나가는지·휴대폰에서 LED 전광판을 가리는지·닫기 단추 크기,
// 닫은 뒤 같은 공지가 다시 뜨지 않는지, 가입 닫힘(allow_signup false, Google 로그인 뒤 403 포함)과 그때의 로그인 화면을 봅니다.
// 덮개(wait)는 점검 중(mt), 점검 중 + 운영팀 공지(mtn), 다시 확인한 뒤(mtc)도 10개 언어로 봅니다. 점검 꼬리표가 화면 밖으로 나가는지도 봅니다.
// 관리 콘솔(admin)은 admin.html 의 모든 화면을 열고, 탭마다·목록 쪽(첫 장·둘째 장·마지막 장)·패널 장마다, 서랍(drawer)·확인 창(confirm)까지 봅니다.
//   휴대폰 크기에서는 전체 메뉴(아래에서 올라오는 시트)와 찾기(Ctrl K)도 봅니다. ADMIN=users,logs 로 화면을 골라 볼 수 있습니다.
//   ADMIN_URL=http://localhost:3000/admin 을 주면 시안 대신 실제 운영 화면(next dev + 가짜 서버)을 검사합니다.
//   개발 모드라 X-Dev-UID(localStorage dev_uid)로 들어가고, 사이트 보안 정책(CSP)은 검사 중에만 끕니다.
// 일부러 넘치게 만든 흐르는 띠(티커)와 화면 낭독용 숨김 글자는 빼고 봅니다.
// 표 칸·설명문·신문 본문은 인쇄물처럼 줄이 바뀌는 게 정상이라 wrap 에서 뺍니다(narrow 는 그대로 봅니다).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const ROOT_DIR = path.resolve(__dirname, '..', '..', '..');
const tag = process.argv[2] || 'fit';
const SIZES = { p360: [360, 740, 1], s375: [375, 667, 1], p390: [390, 844, 1], p412: [412, 915, 1], t768: [768, 1024, 1], t1024: [1024, 768, 0], l1280: [1280, 720, 0], l1366: [1366, 768, 0], l1440: [1440, 900, 0], l1536: [1536, 864, 0], d1920: [1920, 1080, 0], d2560: [2560, 1440, 0] };
const sizes = (process.argv[3] || Object.keys(SIZES).join(',')).split(',');
const views = (process.argv[4] || 'home,intro,window,layers,board,console,shelf,list,plans,biz,method,widgets,signup,account,settings,paid,inbox,weekly,docs,story,place,range,site,pages,admin,wait').split(',');
const PAGES = (process.env.PAGES || ',issue,issue@business,issue/7,issue/x,country/UA,country/UA!submit,upgrade,upgrade-done,settings,inbox,weekly,terms,privacy,refund,deletion,brief,brief!full,brief!submit,brief-ok,brief-ok!empty,brief-off,unsub,unsub!empty,archive,weekly-web,daily-off,notfound,error,offline,og,api,moment/k7q2,trip/r8m3,business/plans,bizset,bizset@business,upgrade@pro,settings@business,weekly@business,adminbiz,adminbiz@admin').split(',');
const ROOT = { window: '#hudT,#tabs,.top', layers: '#hudT,#tabs,.top,#layCred', board: '#flat>.wall', console: '#flat>.wall', shelf: '#flat>.wall', list: '.pfr .paper', plans: '#ovPlans.on .ovp,#ovPlans.on', method: '#ovMethod.on', widgets: '#ovWidgets.on', signup: '#tab.on #wAuth', account: '#tab.on #wAuth', settings: '#tab.on #wAuth', inbox: '#cw,.top', weekly: '#ovInbox.on .ibprn', docs: '#ovDocs.on .fdbx', biz: '#ovPlans.on', paid: '#tab.on #wAuth', story: '#tab.on #wIssue', place: '#tab.on #wIssue' };
const OUT = path.join(__dirname, 'out');
const site = fs.mkdtempSync(path.join(os.tmpdir(), 'wwp-fit-'));
fs.copyFileSync(process.env.SRC || path.join(ROOT_DIR, 'design/prototype/index.html'), path.join(site, 'index.html'));
fs.copyFileSync(path.join(ROOT_DIR, 'design/prototype/data.sample.js'), path.join(site, 'data.js'));
fs.copyFileSync(path.join(ROOT_DIR, 'design/prototype/pages.html'), path.join(site, 'pages.html'));
fs.copyFileSync(path.join(ROOT_DIR, 'design/prototype/admin.html'), path.join(site, 'admin.html'));
fs.copyFileSync(path.join(ROOT_DIR, 'design/prototype/wait.html'), path.join(site, 'wait.html'));
fs.cpSync(path.join(ROOT_DIR, 'frontend/public/v2/tex'), path.join(site, 'tex'), { recursive: true });
fs.mkdirSync(OUT, { recursive: true });
for (const d of ['i18n', 'type']) if (fs.existsSync(path.join(ROOT_DIR, 'design/prototype', d))) fs.cpSync(path.join(ROOT_DIR, 'design/prototype', d), path.join(site, d), { recursive: true });
const Q = process.env.L10N ? '?lang=' + process.env.L10N : '';
(async () => {
  // 소프트웨어 그래픽(swiftshader)으로도 3D 가 그려지게
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] });
  // 크기 하나 끝날 때마다 결과를 저장합니다. 끊겼으면 RESUME=1 로 같은 이름을 다시 돌리면 끝난 크기는 건너뛰고 이어서 합칩니다
  const JSONP = path.join(OUT, `${tag}.json`);
  const rep = process.env.RESUME && fs.existsSync(JSONP) ? JSON.parse(fs.readFileSync(JSONP, 'utf8')) : {};
  rep._done = rep._done || [];
  for (const sz of sizes) {
    if (rep._done.includes(sz)) { console.log(sz, '이미 끝남, 건너뜀'); continue }
    const [w, h, mob] = SIZES[sz];
    const PO = process.env.ADMIN_URL ? { bypassCSP: true } : {};
    const p = await b.newPage(mob ? { ...PO, viewport: { width: w, height: h }, isMobile: true, hasTouch: true } : { ...PO, viewport: { width: w, height: h } });
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    const iv = views.filter(v => v !== 'pages' && v !== 'admin' && v !== 'wait');
    if (iv.length) {
    // CDN 이 막힌 곳에서는 CSS3D=<로컬 CSS3DRenderer.js 경로> 로 대신 줍니다
    if (process.env.CSS3D) await p.route('**/CSS3DRenderer.js', r => r.fulfill({ path: process.env.CSS3D }));
    await p.addInitScript({ path: path.join(__dirname, 'fitcheck.js') });
    await p.goto('file://' + site + '/index.html' + Q + '#window'); await p.waitForTimeout(4500);
    // 선반의 휴대폰·노트북 알림 목업은 몇 초마다 들어왔다 나간다. 검사 때는 늘 보이는 상태(가장 큰 상태)로 고정
    await p.addStyleTag({ content: '.dnt,.dix{opacity:1!important;transform:none!important;transition:none!important}#tHold,#tab .tdim,#tab{transition:none!important}#hL,#hR{animation:none!important}' });
    for (const v of iv) {
      if (v === 'home') {
        await p.evaluate(() => { location.hash = 'home' }); await p.waitForTimeout(2500);
        const NS = await p.evaluate(() => document.querySelectorAll('#home .st').length);
        // 무대 물건(보이는 것만)과 그 단계 글 상자가 겹치면 stage
        const stageHit = k => p.evaluate(k => {
          const st = document.querySelector('#home .st[data-k="' + k + '"]'), out = [];
          const vis = e => { let o = 1; for (let n = e; n && n !== document.body; n = n.parentElement) o *= +getComputedStyle(n).opacity; return o > .05 && e.getBoundingClientRect().width > 0 };
          const props = k === 5 ? [...document.querySelectorAll('#wf > *')] : k === 6 ? [...document.querySelectorAll('#lf .lsh,#lf .lenv')] : [];
          const txt = [...st.children].filter(e => e.offsetWidth && getComputedStyle(e).visibility !== 'hidden');
          for (const a of props.filter(vis)) { const ra = a.getBoundingClientRect();
            for (const t of txt) { const rt = t.getBoundingClientRect(), w = Math.min(ra.right, rt.right) - Math.max(ra.left, rt.left), h = Math.min(ra.bottom, rt.bottom) - Math.max(ra.top, rt.top);
              if (w > 2 && h > 2) out.push({ kind: 'stage', el: (a.id || a.className) + ' × ' + t.tagName.toLowerCase() + (t.className ? '.' + t.className : ''), text: Math.round(w) + '×' + Math.round(h) + 'px' }) } }
          return out }, k);
        for (let k = 0; k < NS; k++) {
          await p.evaluate(([k, NS]) => { const H = document.querySelector('#home').offsetHeight - innerHeight; scrollTo(0, Math.round(k / (NS - 1) * H)) }, [k, NS]);
          await p.waitForTimeout(k === 5 ? 2200 : 1400);
          const frames = k === 6 ? [8.2, 12] : [null];
          for (const t of frames) {
            if (t !== null) { await p.evaluate(t => window.__lf && window.__lf(t), t); await p.waitForTimeout(150) }
            const key = sz + ' home:' + k + (t !== null ? ' t' + t : '');
            const r = (await p.evaluate(() => window.__fit('#home .st.act,.top'))).filter(x => x.kind !== 'ellipsis');
            rep[key] = r.concat(await stageHit(k));
            await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-home${k}${t !== null ? '-' + t : ''}.png`) });
          }
        }
        await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(400);
        continue;
      }
      if (v === 'intro') {
        await p.evaluate(() => { location.hash = 'home' }); await p.waitForTimeout(1500);
        await p.evaluate(() => { scrollTo(0, 0); window.__in.start() });
        for (let i = 0; i < 400; i++) { const a = await p.evaluate(() => window.__in.at()); if (a.ph !== 1 || a.e > a.qe + .45) break; await p.waitForTimeout(50) }
        const r = (await p.evaluate(() => window.__fit('#intro'))).filter(x => x.kind !== 'ellipsis');
        const bb = await p.evaluate(() => {
          const out = [], lines = [];
          for (const w of document.querySelectorAll('#inQ .w')) { const t = w.getClientRects()[0].top, L = lines.find(l => Math.abs(l.t - t) < 4); L ? L.w.push(w.textContent) : lines.push({ t, w: [w.textContent] }) }
          lines.sort((a, b) => a.t - b.t);
          const bare = x => x.replace(/[\u201C\u201D\u00AB\u00BB\u300C\u300D.,!?;:\u3001\u3002\uFF01\uFF0C]/g, '').replace(/\u00A0/g, ' ');
          // 다른 언어는 사전의 인용문 한 문장을 문장마다 줄로 나눠 흐르게 둔다(시안 inStart). 짧은 낱말 규칙은 영어 기준이라 영어에만,
          // 중국어·일본어는 낱말(Intl.Segmenter)이 한두 글자라 마지막 줄이 4글자 미만인지만 본다
          const en = !document.documentElement.lang || /^en/.test(document.documentElement.lang), cjk = /^(zh|ja)/.test(document.documentElement.lang);
          lines.forEach((l, k) => {
            const last = bare(l.w[l.w.length - 1]), first = l.w[0];
            if (en && k < lines.length - 1 && (last.length <= 2 || /^(the|our|and|let|how)$/i.test(last))) out.push({ kind: 'badbreak', el: '#inQ line ' + (k + 1), text: 'ends on "' + last + '"' });
            if (en && k && /^(is|it)[.!]/.test(first)) out.push({ kind: 'badbreak', el: '#inQ line ' + (k + 1), text: 'starts with "' + first + '"' });
          });
          const lastL = lines[lines.length - 1];
          if (lines.length > 1 && (cjk ? bare(lastL.w.join('')).length < 4 : lastL.w.length < 2)) out.push({ kind: 'badbreak', el: '#inQ last line', text: 'too short: ' + lastL.w.join(cjk ? '' : ' ') });
          const ir = document.querySelector('#intro .iq').getBoundingClientRect();
          if (ir.top < 0 || ir.bottom > innerHeight) out.push({ kind: 'offscreen', el: '#intro .iq', text: Math.round(ir.top) + '..' + Math.round(ir.bottom) + ' of ' + innerHeight });
          return out });
        rep[sz + ' intro'] = r.concat(bb);
        await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-intro.png`) });
        await p.evaluate(() => window.__in.end()); await p.waitForTimeout(1300);
        continue;
      }
      // 문서 바인더(약관·개인정보·환불·탈퇴): 주소를 바꾸지 않고 링크에서 바로 열리므로 __fd 로 엽니다.
      // 문서마다·언어마다·장마다 글자 검사, 장 밖으로 넘친 곳(pagecut), 40%도 안 찬 장(emptypage)을 봅니다
      // 요금제 창 Business 칸 (2026-12-14): 펼친 모습, 좁은 화면의 두 탭, 문의 1·2단계, 접수 확인, 알림 링크(#business-places)로 바로 여는 길
      if (v === 'biz') {
        await p.evaluate(() => { location.hash = 'window' }); await p.waitForTimeout(1500);
        await p.evaluate(() => { location.hash = 'plans' }); await p.waitForTimeout(1200);
        // the redraw sweep runs .36s; on the slow software renderer it can still be mid-sweep, so finish it before measuring
        const chk = async nm => { await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish() } catch (e) {} })); const r = (await p.evaluate(sel => window.__fit(sel), ROOT.biz)).filter(x => x.kind !== 'ellipsis'); rep[sz + ' biz ' + nm] = r; if (r.length || nm === 'open') await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-biz-${nm}.png`) }) };
        await p.evaluate(() => document.querySelector('#bizCta').click()); await p.waitForTimeout(1300);
        await chk('open');
        if (w < 900) { await p.evaluate(() => document.querySelector('#bzP [data-bzt=info]').click()); await p.waitForTimeout(700); await chk('info'); await p.evaluate(() => document.querySelector('#bzP [data-bzt=ask]').click()); await p.waitForTimeout(500) }
        await p.evaluate(() => { const f = document.querySelector('#bzP form'); f.querySelector('[name=em]').value = 'ops@harbor.example'; f.querySelector('[name=co]').value = 'Harbor Freight Ltd'; f.requestSubmit() }); await p.waitForTimeout(800);
        await chk('step2');
        await p.evaluate(() => { const f = document.querySelector('#bzP form'); f.querySelector('[name=int][value=team_alerts]').checked = true; f.querySelector('[name=need]').value = '40 staff travelling in East Africa, alerts to our security channel.'; f.requestSubmit() }); await p.waitForTimeout(2200);
        await chk('sent');
        await p.evaluate(() => { location.hash = 'window' }); await p.waitForTimeout(1500);
        await p.evaluate(() => { location.hash = 'business-places' }); await p.waitForTimeout(1500);
        await chk('from-limit');
        await p.evaluate(() => { const o = document.querySelector('#ovPlans [data-close]'); o && o.click() }); await p.waitForTimeout(800);
        continue;
      }
      // 창문 조작판의 날짜 칸 (2026-12-16, 신혁님 휴대폰 캡처): 기간을 7·30·90일로 바꾸면 글자가 길어져서, 휴대폰에서 Layers·Time machine 버튼이
      // 화면 밖으로 밀렸습니다. 기간마다 조작판을 봅니다 (Business 로 로그인해야 90일까지 고를 수 있습니다)
      if (v === 'range') {
        await p.evaluate(() => { window.__au.sign('business'); location.hash = 'window' }); await p.waitForTimeout(2300);
        for (const d of ['7', '30', '90', '0']) {
          await p.evaluate(d => document.querySelector('#tm button[data-r="' + d + '"]').click(), d); await p.waitForTimeout(900);
          const r = (await p.evaluate(sel => window.__fit(sel), ROOT.window)).filter(x => x.kind !== 'ellipsis');
          rep[sz + ' range-' + d] = r;
          if (r.length || d === '30') await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-range-${d}.png`) });
        }
        continue;
      }
      if (v === 'docs') {
        await p.evaluate(() => { location.hash = 'home' }); await p.waitForTimeout(1500);
        for (const lg of ['en', 'ko']) for (const k of ['terms', 'privacy', 'refund', 'deletion']) {
          await p.evaluate(([k, lg]) => window.__fd.open(k, lg), [k, lg]); await p.waitForTimeout(700);
          const n = await p.evaluate(() => window.__fd.st.P.length);
          for (let i = 0; i < n; i++) {
            if (i) { await p.evaluate(() => window.__fd.go(1, 'swipe')); await p.waitForTimeout(1200) }
            const pk = await p.evaluate(([i, n, k, lg]) => {
              const out = [], el = '#ovDocs ' + k + ' ' + lg + ' page ' + (i + 1) + '/' + n, tx = document.querySelector('#fdTx'), o = tx.scrollHeight - tx.clientHeight;
              if (o > 2) out.push({ kind: 'pagecut', el, text: 'runs ' + o + 'px past the page' });
              const kids = [...tx.children].filter(e => !e.hidden), last = kids[kids.length - 1], fill = last ? (last.getBoundingClientRect().bottom - tx.getBoundingClientRect().top) / tx.clientHeight : 0;
              if (n > 1 && fill < .4) out.push({ kind: 'emptypage', el, text: Math.round(fill * 100) + '% filled' });
              return out }, [i, n, k, lg]);
            const r = (await p.evaluate(sel => window.__fit(sel), ROOT[v])).filter(x => x.kind !== 'ellipsis');
            rep[sz + ' docs ' + k + ' ' + lg + ' page ' + (i + 1) + '/' + n] = r.concat(pk);
            if (r.length || pk.length || (!i && k === 'terms')) await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-docs-${k}-${lg}-p${i + 1}.png`) });
          }
        }
        await p.evaluate(() => window.__fd.close()); await p.waitForTimeout(500);
        continue;
      }
      // 사이트 설정 (#178): 공지 종이와 가입 닫힘
      if (v === 'site') {
        const NOTES = { en: 'Scheduled work on Saturday 21 December, 02:00 to 04:00 UTC. Alerts and the weekly email may arrive up to an hour late.', ko: '12월 21일 토요일 오전 11시부터 오후 1시(한국 시간)까지 서버 작업이 있습니다. 그동안 알림과 주간 메일이 한 시간쯤 늦게 갈 수 있습니다.', ar: 'صيانة مجدولة يوم السبت 21 ديسمبر من 02:00 إلى 04:00 بالتوقيت العالمي. قد تتأخر التنبيهات والرسالة الأسبوعية حتى ساعة.' };
        const fin = () => p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish() } catch (e) {} }));
        for (const lg in NOTES) {
          await p.evaluate(t => { try { localStorage.removeItem('wwp-ntc') } catch (e) {} location.hash = 'window'; window.__site({ notice_banner: t }) }, NOTES[lg]); await p.waitForTimeout(1300); await fin();
          const own = await p.evaluate(() => {
            const out = [], el = document.querySelector('#ntc'); if (el.hidden) return [{ kind: 'hidden', el: '#ntc', text: 'the notice did not show' }];
            const r = el.querySelector('.ntp').getBoundingClientRect(), vw = innerWidth, vh = innerHeight;
            if (r.left < 4 || r.right > vw - 4 || r.bottom > vh) out.push({ kind: 'offscreen', el: '#ntc', text: [r.left, r.top, r.right, r.bottom].map(Math.round).join(',') + ' of ' + vw });
            const k = document.querySelector('#tkx').getBoundingClientRect();
            if (k.height && k.bottom > r.top + 1 && k.top < r.bottom - 1 && k.right > r.left && k.left < r.right) out.push({ kind: 'covers', el: '#ntc', text: 'the slip covers the LED ticker' });
            const z = document.querySelector('#ntz').getBoundingClientRect(); if (z.width < 44 || z.height < 44) out.push({ kind: 'target', el: '#ntz', text: Math.round(z.width) + 'x' + Math.round(z.height) });
            return out });
          const r = (await p.evaluate(() => window.__fit('#ntc'))).filter(x => x.kind !== 'ellipsis');
          rep[sz + ' site notice ' + lg] = r.concat(own);
          await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-site-notice-${lg}.png`) });
        }
        await p.evaluate(() => document.querySelector('#ntz').click()); await p.waitForTimeout(500);
        const back = await p.evaluate(() => { window.__site({}); return !document.querySelector('#ntc').hidden });
        rep[sz + ' site notice dismissed'] = back ? [{ kind: 'dismiss', el: '#ntz', text: 'the same notice came back after closing it' }] : [];
        await p.evaluate(() => { try { localStorage.removeItem('wwp-ntc') } catch (e) {} window.__site({ notice_banner: '' }) });
        for (const via of ['', 'Google']) {
          await p.evaluate(via => { location.hash = 'window'; window.__site({ allow_signup: false, _via: via }) }, via); await p.waitForTimeout(1200);
          await p.evaluate(() => { location.hash = 'signup' }); await p.waitForTimeout(3000); await fin();
          const nm = 'site-closed' + (via ? '-' + via.toLowerCase() : '');
          const own = await p.evaluate(() => document.querySelector('#wAuth .shut') ? [] : [{ kind: 'missing', el: '#wAuth', text: 'the paused sign-up screen did not show' }]);
          rep[sz + ' ' + nm] = (await p.evaluate(sel => window.__fit(sel), ROOT.signup)).filter(x => x.kind !== 'ellipsis').concat(own);
          await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-${nm}.png`) });
        }
        await p.evaluate(() => { location.hash = 'login' }); await p.waitForTimeout(3000); await fin();
        rep[sz + ' site-closed-login'] = (await p.evaluate(sel => window.__fit(sel), ROOT.signup)).filter(x => x.kind !== 'ellipsis');
        await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-site-closed-login.png`) });
        await p.evaluate(() => { window.__site({ allow_signup: true, _via: '' }); location.hash = 'window' }); await p.waitForTimeout(1500);
        continue;
      }
      // 주간 리포트 (2026-12-16 신혁님 "1 ㄱㄱ": 업링크 프린터 = 주간 리포트 출력). Pro 는 Business 안내 종이 한 장, Business 는 리포트를 장마다
      // 넘기며 글자 검사, 종이 밖으로 넘쳐 잘리는 곳(pagecut), 40%도 안 찬 장(emptypage)을 봅니다. 종이가 슬롯에서 다 나온 뒤에 잽니다
      if (v === 'weekly') {
        const fin = async () => { await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish() } catch (e) {} }));
          await p.waitForFunction(() => !window.__ib.st().busy, null, { timeout: 7000 }).catch(() => {}); await p.waitForTimeout(150) };
        for (const pl of ['pro', 'business']) {
          await p.evaluate(pl => { location.hash = 'window'; window.__au.sign(pl, pl === 'pro' ? 'play' : undefined) }, pl); await p.waitForTimeout(1500);
          await p.evaluate(() => { location.hash = 'weekly-report' }); await p.waitForTimeout(1200); await fin();
          const n = await p.evaluate(() => window.__ib.st().P.length);
          for (let k = 0; k < n; k++) {
            if (k) { await p.evaluate(() => document.querySelector('[data-ibpg="1"]').click()); await p.waitForTimeout(450); await fin() }
            const pk = await p.evaluate(([k, n, pl]) => {
              const out = [], el = '#ovInbox ' + pl + ' page ' + (k + 1) + '/' + n, tx = document.querySelector('#ibTx'), fd = document.querySelector('.ibfd'), pap = document.querySelector('#ibPap');
              const o = tx.scrollHeight - tx.clientHeight; if (o > 2) out.push({ kind: 'pagecut', el, text: 'runs ' + o + 'px past the paper' });
              const fill = pap.getBoundingClientRect().height / fd.clientHeight; if (n > 1 && fill < .4) out.push({ kind: 'emptypage', el, text: Math.round(fill * 100) + '% filled' });
              if (!document.querySelector('#ovInbox').classList.contains('on')) out.push({ kind: 'closed', el, text: 'the printer did not open on #weekly-report' });
              return out }, [k, n, pl]);
            const r = (await p.evaluate(sel => window.__fit(sel), ROOT[v])).filter(x => x.kind !== 'ellipsis');
            rep[sz + ' weekly ' + pl + ' page ' + (k + 1) + '/' + n] = r.concat(pk);
            if (r.length || pk.length || !k) await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-weekly-${pl}-p${k + 1}.png`) });
          }
        }
        await p.evaluate(() => { location.hash = 'window' }); await p.waitForTimeout(800);
        continue;
      }
      await p.evaluate(v => { if ((v === 'account' || v === 'settings' || v === 'inbox') && window.__au) window.__au.sign('pro', 'play'); if (v === 'paid' && window.__au) window.__au.sign('pro'); location.hash = v === 'layers' ? 'window' : v === 'story' ? 'story-0' : v === 'place' ? 'place-UA' : v }, v); await p.waitForTimeout(v === 'list' ? 3000 : v === 'signup' || v === 'account' || v === 'settings' || v === 'paid' || v === 'inbox' || v === 'story' || v === 'place' ? 4000 : 2300);
      // 언어 글꼴 조각(한국어 Pretendard 등)을 이 화면에서 처음 쓰는 글자 때문에 새로 받는 중이면, 다 받고 신문이 장을 다시 나눈 뒤에 잽니다
      await p.evaluate(() => document.fonts ? Promise.race([document.fonts.ready.then(() => 1), new Promise(r => setTimeout(r, 20000))]) : 1); await p.waitForTimeout(400);
      // the payment stamp lands after the tablet is up; on the slow software renderer finish it before measuring
      if (v === 'paid') await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish() } catch (e) {} }));
      const r = await p.evaluate(sel => window.__fit(sel), ROOT[v]);
      rep[sz + ' ' + v] = r.filter(x => x.kind !== 'ellipsis');
      rep[sz + ' ' + v + ' (ellipsis)'] = r.filter(x => x.kind === 'ellipsis').map(x => x.el + ' | ' + x.text);
      await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-${v}.png`) });
      // 휴대폰 벽은 장으로 나뉩니다: 장마다 글자 검사, 장 밖으로 넘쳐 잘리는 곳(pagecut), 40%도 안 찬 장(emptypage)을 봅니다
      if (['board', 'console', 'shelf'].includes(v)) {
        const id = { board: 'wBoard', console: 'wCons', shelf: 'wShelf' }[v];
        const n = await p.evaluate(id => { const st = window.__pgw && window.__pgw.WS.get(document.getElementById(id)); return st && st.P ? st.P.length : 1 }, id);
        for (let k = 0; k < n && n > 1; k++) {
          // 보드는 손으로 종이를 넘기는 연출(약 1.5초)이 있어서, 넘김이 끝난 뒤(.bdov/.bdcl 사라짐)에 잽니다
          if (k) { await p.evaluate(id => document.querySelector('#' + id + '>.pgw [data-pg="1"]').click(), id); await p.waitForTimeout(200);
            await p.waitForFunction(id => !document.querySelector('#' + id + ' .bdov,#' + id + ' .bdcl'), id, { timeout: 4000 }).catch(() => {}); await p.waitForTimeout(250) }
          const pk = await p.evaluate(([id, k, n]) => {
            const W = document.getElementById(id), out = [], el = '#' + id + ' page ' + (k + 1) + '/' + n;
            const top = W.querySelector(':scope>.whead').getBoundingClientRect().bottom, pgt = W.querySelector(':scope>.pgw').getBoundingClientRect().top;
            let bot = top;
            for (const e of W.children) { if (e.matches('.pgw,.whead') || e.classList.contains('pgx') || /absolute|fixed/.test(getComputedStyle(e).position)) continue; const r = e.getBoundingClientRect(); if (r.height) bot = Math.max(bot, r.bottom) }
            const fill = (bot - top) / (pgt - top), o = W.scrollHeight - W.clientHeight;
            if (fill < .4) out.push({ kind: 'emptypage', el, text: Math.round(fill * 100) + '% filled' });
            if (o > 2) out.push({ kind: 'pagecut', el, text: 'runs ' + o + 'px past the page' });
            return out }, [id, k, n]);
          const r = k ? (await p.evaluate(sel => window.__fit(sel), ROOT[v])).filter(x => x.kind !== 'ellipsis') : [];
          rep[sz + ' ' + v + ' page ' + (k + 1) + '/' + n] = r.concat(pk);
          if (k && (r.length || pk.length)) await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-${v}-p${k + 1}.png`) });
        }
      }
      // 리스트 신문: 장마다 얼마나 찼는지 (npFit 이 재 둔 #ppr data-fill). 가운데 장이 50% 아래, 마지막 장이 35% 아래면 빈 장으로 봅니다 (끝의 두 장은 남은 기사를 반씩 나눠 담으므로 55% 안팎도 정상)
      // (2026-12-16: 짧은 휴대폰에서 1장이 제목 부분만 있고 아래가 비었는데 검사가 못 잡았음)
      if (v === 'list') {
        const f = await p.evaluate(() => { const e = document.querySelector('#ppr'); return (e && e.dataset.fill) || '' });
        const a = f ? f.split(',').map(Number) : [], out = [];
        a.forEach((x, k) => { if (k < a.length - 1 ? x < 50 : x < 35) out.push({ kind: 'emptypage', el: '#ppr page ' + (k + 1) + '/' + a.length, text: x + '% filled' }) });
        rep[sz + ' list pages'] = out;
      }
      // 알림 (2026-12-16 신혁님: 프린터 말고 "누르면 바로 밑에 뜨는 연출"): #inbox 로 열린 메시지 줄을 한 건씩 넘기며 글자 검사,
      // 다 읽은 뒤 표시등을 다시 눌렀을 때(최근 알림), 알림이 하나도 없을 때도 봅니다. 줄이 열려 있는지(open)도 확인합니다
      if (v === 'inbox') {
        const open = () => p.evaluate(() => { const c = document.querySelector('#cw'), r = c.getBoundingClientRect(); return !c.hidden && r.height > 0 });
        if (!(await open())) rep[sz + ' inbox open'] = [{ kind: 'closed', el: '#cw', text: 'the message line did not drop on #inbox' }];
        const n = await p.evaluate(() => { const q = document.querySelector('#cw .cwq'); return q ? +q.textContent.split('/')[1] : 1 });
        for (let k = 1; k < n; k++) {
          await p.evaluate(() => document.querySelector('#cw [data-cwn]').click()); await p.waitForTimeout(300);
          const r = (await p.evaluate(sel => window.__fit(sel), ROOT[v])).filter(x => x.kind !== 'ellipsis');
          rep[sz + ' inbox ' + (k + 1) + '/' + n] = r;
          if (r.length) await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-inbox-${k + 1}.png`) });
        }
        const lamp = async nm => { await p.evaluate(() => document.querySelector('#alLamp').click()); await p.waitForTimeout(700);
          const r = (await p.evaluate(sel => window.__fit(sel), ROOT[v])).filter(x => x.kind !== 'ellipsis');
          if (!(await open())) r.push({ kind: 'closed', el: '#cw', text: 'the lamp did not drop the line' });
          rep[sz + ' inbox ' + nm] = r; if (r.length || sz === 'p390' || sz === 'l1440') await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-inbox-${nm}.png`) });
          await p.evaluate(() => document.querySelector('#alLamp').click()); await p.waitForTimeout(500) };
        await p.evaluate(() => { document.querySelector('#alLamp').click(); window.__ib.st().L.forEach(a => a.r = 1); window.__lamp() }); await p.waitForTimeout(500);
        await lamp('read');
        // 안 읽은 알림이 뒷장에도 있으면 줄에 "Mark all read" 단추가 붙는다 (2026-12-18 신혁님: "알람 다 확인하기 기능도 있어야").
        // 좁은 화면·긴 언어에서는 단추가 한 줄 아래로 내려가야 하고, 글자가 접히거나 넘치면 안 됩니다
        await p.evaluate(() => { window.__ib.st().L.forEach(a => a.r = 0); window.__lamp() }); await p.waitForTimeout(300);
        await p.evaluate(() => document.querySelector('#alLamp').click()); await p.waitForTimeout(700);
        { const r = (await p.evaluate(sel => window.__fit(sel), ROOT[v])).filter(x => x.kind !== 'ellipsis');
          if (!(await p.$('#cw [data-cwall]'))) r.push({ kind: 'missing', el: '#cw', text: 'no Mark all read while later pages hold unread alerts' });
          rep[sz + ' inbox unread'] = r; if (r.length || sz === 'p360' || sz === 'p390' || sz === 'l1440') await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-inbox-unread.png`) }); }
        await p.evaluate(() => document.querySelector('#alLamp').click()); await p.waitForTimeout(500);
        await p.evaluate(() => { window.__ib.st().L = []; window.__lamp() }); await lamp('none');
      }
      if (v === 'plans') {
        for (const bb of ['y', 'l']) {
          await p.evaluate(bb => { const k = document.querySelector('#ovPlans .bill button[data-b="' + bb + '"]'); k && k.click() }, bb); await p.waitForTimeout(900);
          rep[sz + ' plans-' + bb] = (await p.evaluate(sel => window.__fit(sel), ROOT[v])).filter(x => x.kind !== 'ellipsis');
          await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-plans${bb}.png`) });
        }
        await p.evaluate(() => { const k = document.querySelector('#ovPlans .bill button[data-b="m"]'); k && k.click() });
      }
      // 위젯 시안 창은 탭(잠금화면·다이내믹 아일랜드·안드로이드·데스크톱)마다 그림과 설명이 바뀌므로 탭마다 봅니다
      if (v === 'widgets') {
        for (const t of ['lock', 'isl', 'and', 'desk']) {
          await p.evaluate(t => document.querySelector('#wgk-' + t).click(), t); await p.waitForTimeout(t === 'isl' ? 3000 : 700);
          rep[sz + ' widgets-' + t] = (await p.evaluate(sel => window.__fit(sel), ROOT[v])).filter(x => x.kind !== 'ellipsis');
          await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-widgets-${t}.png`) });
        }
        await p.evaluate(() => document.querySelector('#wgk-home').click());
      }
      // 가입 콘솔은 단계마다 화면이 바뀌므로 끝까지 눌러 가며 봅니다 (예시 동작: 아무 값이나 통과)
      // 지도 레이어: 조작판 서랍을 열고 6개 층을 모두 켠 상태, 거기에 Conflict 를 켠 상태, (휴대폰·태블릿) 조작판을 내려 넣은 상태
      if (v === 'layers') {
        const shot = async (name, sel, ms) => {
          await p.waitForTimeout(ms);
          rep[sz + ' ' + name] = (await p.evaluate(sel => window.__fit(sel), sel)).filter(x => x.kind !== 'ellipsis');
          await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-${name}.png`) });
        };
        await p.evaluate(() => { location.hash = 'window' }); await p.waitForTimeout(2300);
        await p.evaluate(() => { document.querySelector('#layBtn').click(); document.querySelectorAll('#layBk .lpb').forEach(b => b.click()) });
        await shot('layers', '#hudT,#tabs,.top,#layCred', 1500);
        await p.evaluate(() => document.querySelector('#warBtn').click());
        await shot('layers-war', '#hudT,#tabs,.top,#layCred', 1200);
        await p.evaluate(() => { document.querySelector('#warBtn').click(); const k = document.querySelector('#hudPull'); if (k && k.offsetWidth) k.click() });
        await shot('layers-stow', '#tabs,.top,#layCred,#hudPull', 1200);
        await p.evaluate(() => { const k = document.querySelector('#hudPull'); if (k && k.offsetWidth) k.click(); document.querySelectorAll('#layBk .lpb[aria-pressed=true]').forEach(b => b.click()) });
        await p.waitForTimeout(600);
      }
      if (v === 'signup') {
        const snap = async (name, ms) => {
          await p.waitForTimeout(ms);
          rep[sz + ' ' + name] = (await p.evaluate(sel => window.__fit(sel), ROOT.signup)).filter(x => x.kind !== 'ellipsis');
          await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-${name}.png`) });
        };
        const act = (fn, arg) => p.evaluate(fn, arg);
        await act(() => { const q = s => document.querySelector('#wAuth ' + s); q('#tEmail').value = 'mina.park@example.com'; q('#tPw').value = 'correct horse'; q('#tForm [type=submit]').click() });
        await p.waitForTimeout(1500);
        // 큰 화면에서 여러 화면을 연달아 그린 뒤엔 다음 단계가 늦게 뜰 수 있어, 닉네임 칸이 생길 때까지 기다립니다
        await p.waitForSelector('#tNick', { state: 'attached', timeout: 15000 }).catch(() => {});
        await act(() => { const n = document.querySelector('#tNick'); n.value = 'mina_park'; n.dispatchEvent(new Event('input', { bubbles: true })) });
        await snap('signup-profile', 1200);
        await act(() => { document.querySelector('#tYear').value = '1994'; const all = document.querySelector('#wAuth [data-all]'); all.click(); document.querySelector('#tProf [type=submit]').click() });
        await snap('signup-countries', 1500);
        await act(() => document.querySelector('#wAuth [data-next]').click());
        await snap('signup-alerts', 1200);
        await act(() => { location.hash = 'login' });
        await snap('login', 3000);
        await act(() => document.querySelector('#wAuth [data-forgot]').click());
        await snap('login-reset', 1000);
        await act(() => { document.querySelector('#tEmail').value = 'mina.park@example.com'; document.querySelector('#tReset [type=submit]').click() });
        await snap('login-sent', 1500);
      }
      // 계정: 삭제 1단계(지워지는 것·남는 것·스토어 구독 안내) → 2단계(비밀번호 다시 확인) → 삭제 완료
      if (v === 'account') {
        const snap = async (name, ms) => {
          await p.waitForTimeout(ms);
          rep[sz + ' ' + name] = (await p.evaluate(sel => window.__fit(sel), ROOT.account)).filter(x => x.kind !== 'ellipsis');
          await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-${name}.png`) });
        };
        await p.evaluate(() => document.querySelector('#wAuth [data-adel]').click());
        await snap('account-del1', 900);
        await p.evaluate(() => document.querySelector('#wAuth [data-anext]').click());
        await snap('account-del2', 900);
        await p.evaluate(() => { document.querySelector('#dPw').value = 'correct horse'; document.querySelector('#dOk').checked = true; document.querySelector('#tDel [type=submit]').click() });
        await snap('account-gone', 1800);
        // 웹 결제(Dodo) 구독자: 계정과 함께 플랜이 해지된다는 안내가 나오는 1단계
        await p.evaluate(() => { window.__au.sign('pro', 'web'); location.hash = 'window' }); await p.waitForTimeout(1500);
        await p.evaluate(() => { location.hash = 'account' }); await p.waitForTimeout(3000);
        await p.evaluate(() => document.querySelector('#wAuth [data-adel]').click());
        await snap('account-del1-web', 900);
      }
      // 캐빈 태블릿: 이야기 파일(출처·헤드라인·정정 탭)과 나라 파일(이야기 목록·정정 탭)
      if (v === 'story' || v === 'place') {
        for (const t of v === 'story' ? ['src', 'hl', 'fix'] : ['cst', 'cfx']) {
          await p.evaluate(t => document.querySelector('#ik-' + t).click(), t); await p.waitForTimeout(600);
          rep[sz + ' ' + v + '-' + t] = (await p.evaluate(sel => window.__fit(sel), ROOT[v])).filter(x => x.kind !== 'ellipsis');
          await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-${v}-${t}.png`) });
        }
      }
      // 지구본에 없는 이야기·고정 공지를 캐빈 태블릿에 연 모습 (2026-12-17 신혁님: "새로운 창으로 들어가는거 웬만한거 없게"):
      // 서버에서 받아 온 이야기(#issue-<id>, 요약·출처·헤드라인·정정 탭), 공지(#notice-<id>), 받지 못했을 때(다시 시도). 받기는 가짜 WWP_API 로
      if (v === 'story') {
        await p.evaluate(() => {
          const s = JSON.parse(JSON.stringify(window.WWP.stories[0])); s.id = 'x-check-0001'; // story-0 과 같은 내용: 받아 온 이야기도 같은 모양으로 그려지는지
          // 원래 값(시안에서는 없음)을 적어 두었다가 끝에 되돌립니다. 빈 WWP_API 가 남으면 다음 화면(가입)이 운영 사이트로 알고 서버를 부릅니다
          window.__wapi0 = { had: 'WWP_API' in window, v: window.WWP_API };
          window.WWP_API = Object.assign({}, window.WWP_API || {}, {
            story: id => Promise.resolve(id === 'x-check-0001' ? s : null),
            notice: id => Promise.resolve(id === 'n-check-0001' ? { h: 'Scheduled maintenance on 19 December', b: 'The service will be read-only for about 20 minutes from 02:00 UTC.\n\nAlerts sent during that time arrive once it ends, in the order they happened.', t: '2026-12-17T09:00:00Z' } : null),
          });
          location.hash = 'issue-x-check-0001';
        });
        await p.waitForTimeout(1500);
        for (const t of ['sum', 'src', 'hl', 'fix']) {
          if (t !== 'sum') { await p.evaluate(t => { const b = document.querySelector('#ik-' + t); if (b) b.click() }, t); await p.waitForTimeout(600) }
          rep[sz + ' xstory-' + t] = (await p.evaluate(sel => window.__fit(sel), ROOT.story)).filter(x => x.kind !== 'ellipsis');
          await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-xstory-${t}.png`) });
        }
        for (const [nm, h] of [['notice', 'notice-n-check-0001'], ['xfail', 'issue-x-check-gone']]) {
          await p.evaluate(h => { location.hash = h }, h); await p.waitForTimeout(1500);
          rep[sz + ' ' + nm] = (await p.evaluate(sel => window.__fit(sel), ROOT.story)).filter(x => x.kind !== 'ellipsis');
          await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-${nm}.png`) });
        }
        await p.evaluate(() => { const o = window.__wapi0 || { had: false }; if (o.had) window.WWP_API = o.v; else delete window.WWP_API; delete window.__wapi0; location.hash = 'window' }); await p.waitForTimeout(800);
      }
    }
    }
    // 남는 페이지: 화면마다, 장이 여러 장이면 장마다
    if (views.includes('pages')) {
      if (!iv.length) await p.addInitScript({ path: path.join(__dirname, 'fitcheck.js') });
      await p.goto('file://' + site + '/pages.html' + Q + '#' + PAGES[0]); await p.waitForTimeout(1500);
      // 넘김 애니메이션 겹·손, 시안 검토용 상태 버튼(배포 안 함)은 빼고 봅니다
      await p.addStyleTag({ content: '.ov,.hand,.rv{display:none!important}' });
      for (const r of PAGES) {
        // 'page@plan' opens the page on that plan (the page's preview state), then goes back to Free
        // 'page!state' also opens a preview state: empty/error/loading data, 'full' (3 countries picked), 'submit' (empty form, no countries, sent: every error shows; on a country page the weekly brief box)
        const [r0, stt] = r.split('!'), [hh, pl] = r0.split('@');
        await p.evaluate(([h, pl]) => { window.__pg.set({ plan: pl || 'free', data: 'ok' }); if (location.hash.slice(1) !== h) location.hash = h }, [hh, pl]); await p.waitForTimeout(600);
        if (stt) {
          await p.evaluate(st => {
            if (['empty', 'error', 'loading'].includes(st)) window.__pg.set({ data: st });
            else if (st === 'full') window.__pg.ui({ bcc: ['UA', 'RU', 'IL'] });
            else if (st === 'submit') { window.__pg.ui({ bcc: [] }); const f = document.querySelector('#pg form[data-form]'); if (f) f.requestSubmit() }
          }, stt); await p.waitForTimeout(400);
        }
        const n = await p.evaluate(() => { const i = window.__pg.leaves(); return i.on ? i.n : 1 });
        for (let k = 0; k < n; k++) {
          if (n > 1) { await p.evaluate(k => window.__pg.go(k), k); await p.waitForTimeout(250) }
          const key = sz + ' pages:' + (r || 'index') + (n > 1 ? ' ' + (k + 1) + '/' + n : '');
          const res = await p.evaluate(() => window.__fit('.bar,#pg,.pnav'));
          const lc = k ? [] : await p.evaluate(() => (window.__pg.audit() || []).map(x => ({ kind: 'leafcut', el: 'leaf ' + x.k, text: x.text })));
          const vs = await p.evaluate(() => { const o = document.documentElement.scrollHeight - innerHeight; return o > 2 ? [{ kind: 'vscroll', el: 'page', text: 'taller than the window by ' + o + 'px' }] : [] });
          rep[key] = res.filter(x => x.kind !== 'ellipsis').concat(lc, vs);
          rep[key + ' (ellipsis)'] = res.filter(x => x.kind === 'ellipsis').map(x => x.el + ' | ' + x.text);
          if (k === 0 || rep[key].length) await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-pages-${(r || 'index').replace('/', '_').replace('@', '-').replace('!', '~')}${n > 1 ? '-' + (k + 1) : ''}.png`) });
        }
      }
    }

    // 관리 콘솔 시안: 화면 → 탭 → 목록 쪽·패널 장, 그리고 서랍·확인 창
    if (views.includes('admin')) {
      await p.addInitScript({ path: path.join(__dirname, 'fitcheck.js') });
      if (process.env.ADMIN_URL) {
        // 실제 화면: 개발용 관리자 표시를 넣고 주소로 연다. 엔진 뼈대(#scr)가 뜰 때까지 기다린다
        await p.addInitScript(() => { try { localStorage.setItem('dev_uid', 'fitcheck-admin'); localStorage.setItem('onboarding_done', '1'); } catch (e) { /* 미리 보기 iframe(sandbox)에는 저장소가 없음 */ } });
        await p.goto(process.env.ADMIN_URL + '#dash'); await p.waitForSelector('#scr', { timeout: 60000 }); await p.waitForTimeout(2500);
        await p.addStyleTag({ content: '.tsqd-open-btn-container,.tsqd-parent-container,nextjs-portal{display:none!important}' });
      } else { await p.goto('file://' + site + '/admin.html#dash'); await p.waitForTimeout(1500); }
      await p.addStyleTag({ content: '#drw,#sheet,#dlg,#cmd{transition:none!important}#toasts{display:none!important}' });
      const AP = process.env.ADMIN ? process.env.ADMIN.split(',') : await p.evaluate(() => window.__ad.pages());
      const ROOTS = '#tb,#rail,#scr,#tabs,#pop.on,#drw.on,#dlg.on,#sheet.on,#cmd.on';
      // 화면이 창보다 길어지거나, 칸 안에서 아래로 스크롤이 생기거나(긴 내용은 장으로 나눔), 장이 40% 도 안 차면 문제
      const extra = () => p.evaluate(() => {
        const out = [], doc = document.documentElement.scrollHeight - innerHeight;
        if (doc > 2) out.push({ kind: 'vscroll', el: 'page', text: 'taller than the window by ' + doc + 'px' });
        for (const e of document.querySelectorAll('#scr *, #scr')) {
          const s = getComputedStyle(e); if (!/auto|scroll/.test(s.overflowY) || !e.offsetHeight) continue;
          const o = e.scrollHeight - e.clientHeight; if (o > 2) out.push({ kind: 'vscroll', el: e.id ? '#' + e.id : e.tagName.toLowerCase() + '.' + [...e.classList].join('.'), text: 'scrolls by ' + o + 'px' });
        }
        const pn = document.querySelector('#pgr .pn'), lst = document.querySelector('#lst');
        if (pn && lst && / \/ [2-9]|\/ \d\d/.test(pn.textContent)) {
          const kids = [...lst.querySelectorAll('.cards>*, tbody>tr')].filter(k => k.offsetHeight);
          if (kids.length) { const b = lst.getBoundingClientRect(), f = (Math.max(...kids.map(k => k.getBoundingClientRect().bottom)) - b.top) / b.height; if (f < .4) out.push({ kind: 'emptyleaf', el: '#lst', text: Math.round(f * 100) + '% filled' }) }
        }
        const L = window.__ad.leaves(), box = window.__ad.lbox && window.__ad.lbox();
        if (L.on && L.n > 1 && box) {
          const kids = [...box.children].filter(k => !k.hidden && k.offsetHeight), gap = parseFloat(getComputedStyle(box).rowGap) || 0;
          const f = (kids.reduce((a, k) => a + k.offsetHeight, 0) + gap * Math.max(0, kids.length - 1)) / box.clientHeight;
          if (f < .4) out.push({ kind: 'emptyleaf', el: (box.id ? '#' + box.id : box.className) + ' leaf ' + (L.k + 1), text: Math.round(f * 100) + '% filled' });
        }
        return out;
      });
      // 서랍·확인 창·메뉴 시트·찾기 창이 열렸을 땐 그 창만 봅니다(뒤에 깔린 화면은 가려져 있어 겹침이 아님)
      const audit = async (key, shot, roots) => {
        const res = await p.evaluate(sel => window.__fit(sel), roots || ROOTS);
        // 뒤에 깔린 화면의 장·스크롤은 그 화면을 볼 때 이미 검사했으므로, 창이 열렸을 땐 창만 봅니다
        rep[key] = res.filter(x => x.kind !== 'ellipsis').concat(roots ? [] : await extra());
        const el = res.filter(x => x.kind === 'ellipsis').map(x => x.el + ' | ' + x.text); if (el.length) rep[key + ' (ellipsis)'] = el;
        if (shot || rep[key].length || el.length) await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-admin-${key.slice(sz.length + 7).replace(/[\/ !]/g, '_')}.png`) });
      };
      // 지금 탭의 목록 쪽(1·2·마지막)과 패널 장(전부)을 넘기며 검사
      const flip = async (base, shot) => {
        const L = await p.evaluate(() => window.__ad.leaves());
        if (L.on && L.n > 1) { for (let k = 0; k < L.n; k++) { await p.evaluate(k => window.__ad.leaf(k), k); await p.waitForTimeout(120); await audit(`${base} leaf ${k + 1}/${L.n}`, shot && !k) } return }
        const N = await p.evaluate(() => { const t = document.querySelector('#pgr .pn'); return t ? +(t.textContent.match(/\/\s*(\d+)/) || [0, 1])[1] : 1 });
        await audit(N > 1 ? `${base} 1/${N}` : base, shot);
        for (const k of [...new Set([1, N - 1])].filter(k => k > 0 && k < N)) {
          await p.evaluate(k => { for (let i = 0; i < 400; i++) { const t = document.querySelector('#pgr .pn b'); if (!t || +t.textContent - 1 >= k) break; const b = document.querySelector('#pgr [data-act=pgn]'); if (!b || b.disabled) break; b.click() } }, k);
          await p.waitForTimeout(150); await audit(`${base} ${k + 1}/${N}`);
        }
      };
      for (const pg of AP) {
        await p.evaluate(h => { window.__ad.reset(); location.hash = h }, pg); await p.waitForTimeout(450);
        const tabs = await p.evaluate(() => [...document.querySelectorAll('#pb .seg [data-act=tab]')].map(b => b.dataset.k));
        await flip(`${sz} admin:${pg}`, true);
        for (const t of tabs.slice(1)) {
          await p.evaluate(t => document.querySelector(`#pb .seg [data-act=tab][data-k="${t}"]`).click(), t); await p.waitForTimeout(350);
          await flip(`${sz} admin:${pg}/${t}`, true);
        }
        for (const s of ['drawer', 'confirm']) {
          await p.evaluate(([h, s]) => { window.__ad.reset(); location.hash = h + '!' + s }, [pg, s]); await p.waitForTimeout(450);
          const sel = s === 'drawer' ? '#drw.on' : '#dlg.on';
          if (await p.evaluate(sel => !!document.querySelector(sel), sel)) await audit(`${sz} admin:${pg}!${s}`, true, sel);
        }
      }
      for (const s of mob ? ['menu', 'cmd'] : ['cmd']) {
        await p.evaluate(s => { location.hash = 'dash!' + s }, s); await p.waitForTimeout(450);
        await audit(`${sz} admin:dash!${s}`, true, s === 'menu' ? '#sheet.on' : '#cmd.on');
      }
    }
    // 첫 진입 덮개(wait.html): 10개 언어 × 단계(start·data·build·scene·done)와 실패(build 에서). 표시등 칸 글자가 칸 밖으로 나가는지(cut),
    // 덮개 묶음이 화면 가운데인지(offcenter), 화면 밖으로 나가는지(offscreen)도 봅니다. 표시등 판은 화면 낭독에서 빼 두었으므로 따로 잽니다
    if (views.includes('wait')) {
      await p.addInitScript({ path: path.join(__dirname, 'fitcheck.js') });
      const WL = (process.env.WAITLANG || 'en,ko,zh,ja,es,pt,fr,ru,ar,id').split(',');
      const MTN = { ko: '새 데이터베이스 서버로 옮기는 중입니다. 오후 1시(한국 시간)쯤 다시 열 예정입니다. 기다려 주셔서 고맙습니다.', ar: 'ننقل الخدمة إلى خادم جديد. نتوقع عودتها قبل الساعة 04:00 بالتوقيت العالمي. شكرا لانتظاركم.', en: 'We are moving WeWantPeace to a new database server. It should be back by 04:00 UTC. Thank you for waiting.' };
      for (const lg of WL) for (const st of ['start', 'data', 'build', 'scene', 'done', 'err', 'mt', 'mtn', 'mtc']) {
        const nt = encodeURIComponent(MTN[lg] || MTN.en);
        const q = st === 'err' ? 'stage=build&err=1' : st === 'mt' ? 'mt=1' : st === 'mtn' ? 'mt=1&note=' + nt : st === 'mtc' ? 'mt=1&chk=1&note=' + nt : 'stage=' + st;
        await p.goto('file://' + site + `/wait.html?ui=0&lang=${lg}&${q}`); await p.waitForTimeout(st === 'start' ? 900 : 250);
        const key = `${sz} wait:${lg}/${st}`;
        const res = await p.evaluate(() => window.__fit('.v2-wait'));
        const own = await p.evaluate(() => {
          // 창·표시등 판·문구·흐르는 선을 한 묶음으로 잰다 (벽 그림은 일부러 화면 밖까지 그려지므로 빼고 창 상자만)
          const out = [], vw = innerWidth, vh = innerHeight, R = [...document.querySelectorAll('.v2w-win,.v2w-pan,.v2w-t,.v2w-sw')].map(e => e.getBoundingClientRect());
          const g = { left: Math.min(...R.map(r => r.left)), right: Math.max(...R.map(r => r.right)), top: Math.min(...R.map(r => r.top)), bottom: Math.max(...R.map(r => r.bottom)) };
          if (Math.abs((g.left + g.right) / 2 - vw / 2) > 1) out.push({ kind: 'offcenter', el: '.v2-wait', text: 'centre ' + Math.round((g.left + g.right) / 2) + ' of ' + vw });
          if (g.left < 0 || g.right > vw || g.top < 0 || g.bottom > vh) out.push({ kind: 'offscreen', el: '.v2-wait', text: [g.left, g.top, g.right, g.bottom].map(Math.round).join(',') });
          for (const l of document.querySelectorAll('.v2w-l')) {
            if (!l.getClientRects().length) continue; // 점검 중엔 '점검 중' 등 하나만, 평소엔 그 등만 숨어 있습니다
            const b = [...l.querySelectorAll('b')].find(x => getComputedStyle(x).display !== 'none'); if (!b) { out.push({ kind: 'cut', el: l.className, text: 'no label' }); continue }
            const lr = l.getBoundingClientRect(), br = b.getBoundingClientRect();
            if (br.left < lr.left + 3 || br.right > lr.right - 3 || br.top < lr.top || br.bottom > lr.bottom) out.push({ kind: 'cut', el: l.className, text: b.textContent });
          }
          const bt = [...document.querySelectorAll('.v2-wait button')].find(x => x.offsetParent);
          if (bt) { const r = bt.getBoundingClientRect(); if (r.height < 44 || r.width < 44) out.push({ kind: 'target', el: 'button', text: Math.round(r.width) + 'x' + Math.round(r.height) }) }
          const tg = document.querySelector('.v2w-tag'); if (tg && tg.getClientRects().length) { const r = tg.getBoundingClientRect(); if (r.left < 0 || r.right > vw || r.top < 0 || r.bottom > vh) out.push({ kind: 'offscreen', el: '.v2w-tag', text: [r.left, r.top, r.right, r.bottom].map(Math.round).join(',') }) }
          if (document.documentElement.scrollWidth > vw) out.push({ kind: 'hscroll', el: 'page', text: document.documentElement.scrollWidth + '' });
          return out;
        });
        rep[key] = res.filter(x => x.kind !== 'ellipsis').concat(own);
        if (rep[key].length || ((lg === 'ko' || lg === 'ar' || lg === 'es') && (st === 'build' || st === 'err' || st === 'mtn'))) await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish() } catch (e) {} })), await p.screenshot({ path: path.join(OUT, `${tag}-${sz}-wait-${lg}-${st}.png`) });
      }
    }
    if (errs.length) rep[sz + ' errors'] = errs;
    await p.close();
    rep._done.push(sz); fs.writeFileSync(JSONP, JSON.stringify(rep, null, 1));
    console.log(sz, 'done');
  }
  fs.writeFileSync(JSONP, JSON.stringify(rep, null, 1));
  let n = 0;
  for (const k in rep) if (k[0] !== '_' && rep[k].length) { n += rep[k].length; console.log(k, rep[k].length) }
  console.log(n ? `문제 ${n}건: ${path.join(OUT, tag + '.json')}` : '문제 없음');
  await b.close();
  fs.rmSync(site, { recursive: true, force: true });
  process.exitCode = n ? 1 : 0;
})();
