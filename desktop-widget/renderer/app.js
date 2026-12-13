// 화면 연결: 데이터 → 지구본 핀, 돌아가며 소식 보여 주기, 새 소식 알리기, 설정.
(function () {
  const TH = window.WWP_THEME;
  const { S, country, ago, clock } = window.WWP_I18N;
  const $ = (s) => document.querySelector(s);
  const params = new URLSearchParams(location.search);

  /* ---------- 메인 프로세스와 주고받기 (브라우저에서 열면 예시 데이터로 흉내) ---------- */

  function demoBridge() {
    const st = { alwaysOnTop: false, openAtLogin: false, lang: params.get('lang') || 'ko', countries: (params.get('countries') || '').split(',').filter(Boolean) };
    st.resolvedLang = st.lang === 'en' ? 'en' : 'ko';
    const subs = { globe: [], settings: [] };
    const load = async () => {
      const r = await fetch(`demo/globe-${st.resolvedLang}.json`);
      const raw = await r.json();
      const set = new Set(st.countries.length ? st.countries : raw.followed || []);
      const pins = raw.pins.map((p) => ({ ...p, followed: set.has(p.code) }));
      return { data: { ...raw, pins, headline_id: raw.headline && raw.headline.id }, fetchedAt: new Date().toISOString(), offline: params.has('offline'), demo: true };
    };
    return {
      getGlobe: load,
      onGlobe: (cb) => subs.globe.push(cb),
      getSettings: async () => ({ ...st }),
      setSettings: async (p) => {
        Object.assign(st, p);
        st.resolvedLang = st.lang === 'en' ? 'en' : 'ko';
        subs.settings.forEach((cb) => cb({ ...st }));
        const g = await load();
        subs.globe.forEach((cb) => cb(g));
        return { ...st };
      },
      onSettings: (cb) => subs.settings.push(cb),
      refresh: async () => {},
      openIssue: (u) => console.log('open', u),
      hide: () => {},
      platform: 'browser',
    };
  }

  const B = window.wwp || demoBridge();
  let lang = 'ko';
  let data = null;
  let fetchedAt = null;
  let offline = false;
  let tour = [];
  let tourI = -1;
  let current = null; // 카드에 보이는 나라 코드
  let hover = null;
  const seen = new Map(); // 나라 코드 → 마지막으로 본 기사 id
  const fresh = new Set(); // 이번에 새로 들어온 나라
  let firstLoad = true;
  let tourTimer = null;

  /* ---------- 지구본 ---------- */

  const canvas = $('#globe');
  const opts = {
    onReady: () => {
      $('#loading').hidden = true;
      canvas.style.visibility = 'visible';
    },
    onError: () => {
      $('#loading').textContent = 'Could not load the Earth images.';
    },
  };
  let globe;
  try {
    globe = new window.WWPGlobe.Globe(canvas, TH, opts);
  } catch (err) {
    // 3D 를 못 그리는 컴퓨터: 지구 없이 소식 카드만 돌아가며 보여 준다
    console.warn('globe disabled', err);
    globe = noGlobe();
    document.body.classList.add('no-globe');
  }
  canvas.style.visibility = 'hidden';
  globe.onHover = (code) => {
    hover = code;
    canvas.classList.toggle('on-pin', !!code);
    if (code && code !== current) showCard(code, false);
  };
  globe.onClick = (code) => {
    if (code) openPin(code);
  };
  // 지구 자리: 위쪽 띠와 소식 카드 자리를 뺀 곳. 넓은 창이면 왼쪽 절반.
  function layout() {
    const W = window.innerWidth;
    const H = window.innerHeight;
    const g = TH.globe;
    const wide = W / H > g.wideRatio;
    document.body.classList.toggle('wide', wide);
    const top = 30;
    if (wide) {
      globe.setArea({ left: 0, top, width: W * g.wideSplit, height: H - top - 24 });
    } else {
      const card = $('#card');
      const reserve = parseFloat(getComputedStyle(card).minHeight) || 112;
      const cardTop = H - parseFloat(getComputedStyle(card).bottom) - reserve;
      globe.setArea({ left: 0, top, width: W, height: Math.max(60, cardTop + g.cardOverlap - top) });
    }
  }
  new ResizeObserver(layout).observe(document.body);
  layout();
  document.addEventListener('visibilitychange', () => (document.hidden ? globe.stop() : globe.start()));
  globe.start();

  function noGlobe() {
    return {
      pins: new Map(),
      reduced: true,
      userActive: false,
      setPins(list) {
        this.pins = new Map(list.map((p) => [p.code, p]));
      },
      setArea() {},
      resize() {},
      focus() {},
      ripple() {},
      start() {},
      stop() {},
    };
  }

  /* ---------- 글자 ---------- */

  function applyI18n() {
    const s = S[lang];
    document.documentElement.lang = lang;
    document.querySelectorAll('[data-i18n]').forEach((el) => (el.textContent = s[el.dataset.i18n]));
    document.querySelectorAll('[data-i18n-title]').forEach((el) => {
      el.title = s[el.dataset.i18nTitle];
      el.setAttribute('aria-label', s[el.dataset.i18nTitle]);
    });
    $('#demoTag').textContent = s.demo;
    $('#loading').textContent = s.waiting;
  }

  /* ---------- 데이터 ---------- */

  const byTime = (a, b) => (Date.parse(b.last_change_at || '') || 0) - (Date.parse(a.last_change_at || '') || 0);

  // 돌아가며 보여 줄 순서: 서버가 고른 대표 소식 → 팔로우한 나라 → 확인된 최근 변화
  function makeTour(d) {
    const pins = d.pins.slice();
    let list = pins.filter((p) => p.verified || p.followed).sort((a, b) => (b.followed - a.followed) || byTime(a, b));
    if (!list.length) list = pins.sort(byTime);
    list = list.slice(0, TH.tourSize);
    const h = d.headline_id && d.pins.find((p) => p.latest && p.latest.id === d.headline_id);
    if (h) list = [h, ...list.filter((p) => p.code !== h.code)];
    return list.map((p) => p.code);
  }

  function onGlobe(r) {
    if (!r) return;
    offline = !!r.offline;
    $('#demoTag').hidden = !r.demo;
    if (r.data) {
      data = r.data;
      fetchedAt = r.fetchedAt;
      globe.setPins(data.pins);
      tour = makeTour(data);
      // 새 소식: 기사 id 가 바뀐 나라 중 확인됐거나 팔로우한 곳
      const news = [];
      for (const p of data.pins) {
        const id = p.latest && p.latest.id;
        if (!firstLoad && id && seen.get(p.code) !== id && (p.verified || p.followed)) news.push(p);
        seen.set(p.code, id);
      }
      news.sort(byTime);
      news.forEach((p) => fresh.add(p.code));
      if (firstLoad) {
        firstLoad = false;
        const start = params.get('focus') || tour[0];
        if (start) show(start, { animate: false });
      } else if (news.length) {
        show(news[0].code, { isNew: true });
        news.slice(1, 4).forEach((p) => globe.ripple(p.code));
      } else if (current && !globe.pins.has(current)) {
        next();
      } else if (current) {
        showCard(current, false); // 글자만 새로
      }
      if (params.has('new')) {
        fresh.add(params.get('new'));
        show(params.get('new'), { isNew: true, animate: false });
      }
    }
    renderEmpty();
    renderStatus();
  }

  function renderEmpty() {
    const s = S[lang];
    if (!data) {
      $('#card').hidden = true;
      $('#loading').hidden = false;
      $('#loading').textContent = offline ? s.offline('') : s.waiting;
    } else if (!data.pins.length) {
      $('#card').hidden = true;
      $('#loading').hidden = false;
      $('#loading').textContent = s.empty;
    }
  }

  function renderStatus() {
    const s = S[lang];
    const el = $('#status');
    el.classList.toggle('offline', offline);
    if (!data) {
      el.textContent = '';
      return;
    }
    const t = clock(fetchedAt, lang);
    el.textContent = offline ? s.offline(t) : `${s.updated(t)} · ${s.pins(data.pins.length)}`;
  }

  /* ---------- 소식 카드 ---------- */

  function pinOf(code) {
    return data && data.pins.find((p) => p.code === code);
  }

  function showCard(code, fade = true) {
    const p = pinOf(code);
    if (!p) return;
    const s = S[lang];
    const card = $('#card');
    const fill = () => {
      const l = p.latest || {};
      const level = Math.min(4, Math.max(1, l.level || p.level || 1));
      $('#cLevel').textContent = s.level[level - 1];
      $('#cLevel').dataset.level = String(level);
      $('#cCountry').textContent = country(p.code, lang);
      const dir = $('#cDir');
      dir.className = `dir ${p.dir}`;
      dir.textContent = p.dir === 'worse' ? `▲ ${s.worse}` : p.dir === 'ease' ? `▼ ${s.ease}` : '';
      dir.hidden = p.dir === 'flat';
      $('#cFollow').hidden = !p.followed;
      $('#cFollow').textContent = s.followed;
      $('#cNew').hidden = !fresh.has(p.code);
      $('#cNew').textContent = s.fresh;
      $('#cTitle').textContent = l.title || '';
      const n = l.sources || p.sources;
      $('#cSources').textContent = l.verified ? s.verified(n) : s.unverified(n);
      $('#cAgo').textContent = ago(l.last_event_at || p.last_change_at, lang);
      $('#cAgo').dateTime = l.last_event_at || '';
      card.dataset.code = p.code;
      card.title = s.open;
      card.hidden = false;
      card.classList.remove('swap');
    };
    if (fade && !card.hidden && card.dataset.code !== code && !globe.reduced) {
      card.classList.add('swap');
      setTimeout(fill, 250);
    } else {
      fill();
    }
    current = code;
    $('#loading').hidden = true;
  }

  function show(code, { isNew = false, animate = true } = {}) {
    if (!pinOf(code)) return;
    globe.focus(code, animate);
    if (isNew) globe.ripple(code);
    showCard(code);
    const i = tour.indexOf(code);
    if (i >= 0) tourI = i;
    restartTour();
  }

  function next() {
    if (!tour.length) return;
    tourI = (tourI + 1) % tour.length;
    const code = tour[tourI];
    fresh.delete(current);
    show(code);
  }

  function restartTour() {
    clearInterval(tourTimer);
    tourTimer = setInterval(() => {
      if (hover || globe.userActive || document.body.classList.contains('settings-open') || document.hidden) return;
      next();
    }, TH.tourSec * 1000);
  }

  function openPin(code) {
    const p = pinOf(code);
    if (p && p.latest && p.latest.url) B.openIssue(p.latest.url);
  }

  $('#card').addEventListener('click', () => openPin($('#card').dataset.code));
  $('#card').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      openPin($('#card').dataset.code);
    }
  });
  setInterval(() => current && !$('#card').hidden && ($('#cAgo').textContent = ago(($('#cAgo').dateTime || (pinOf(current) || {}).last_change_at), lang)), 30000);

  /* ---------- 설정 ---------- */

  let settings = null;
  function applySettings(st) {
    settings = st;
    const changed = lang !== st.resolvedLang;
    lang = st.resolvedLang === 'ko' ? 'ko' : 'en';
    $('#sLang').value = st.lang;
    $('#sCountries').value = (st.countries || []).join(', ');
    $('#sTop').checked = !!st.alwaysOnTop;
    $('#sLogin').checked = !!st.openAtLogin;
    $('#sLoginRow').hidden = B.platform === 'linux';
    applyI18n();
    if (changed && current) showCard(current, false);
    renderStatus();
  }

  const CODES = /^\s*([A-Za-z]{2}(\s*,\s*[A-Za-z]{2})*)?\s*,?\s*$/;
  $('#sCountries').pattern = CODES.source;
  $('#sCountries').addEventListener('change', (e) => {
    const v = e.target.value;
    if (!CODES.test(v)) return;
    const list = v.split(',').map((c) => c.trim().toUpperCase()).filter(Boolean);
    B.setSettings({ countries: list });
  });
  $('#sLang').addEventListener('change', (e) => B.setSettings({ lang: e.target.value }));
  $('#sTop').addEventListener('change', (e) => B.setSettings({ alwaysOnTop: e.target.checked }));
  $('#sLogin').addEventListener('change', (e) => B.setSettings({ openAtLogin: e.target.checked }));

  const openSettings = (on) => {
    $('#settings').hidden = !on;
    document.body.classList.toggle('settings-open', on);
    if (on) $('#sLang').focus();
  };
  $('#btnSettings').addEventListener('click', () => openSettings($('#settings').hidden));
  $('#sDone').addEventListener('click', () => openSettings(false));
  $('#btnHide').addEventListener('click', () => B.hide());
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') openSettings(false);
  });

  /* ---------- 시작 ---------- */

  B.onSettings(applySettings);
  B.onGlobe(onGlobe);
  B.getSettings().then((st) => {
    applySettings(st);
    if (params.has('settings')) openSettings(true);
    return B.getGlobe();
  }).then(onGlobe);
})();
