// 위젯 글자(한국어·영어). 단계 이름은 앱 전체와 같은 4단계. 0~100 점수는 쓰지 않는다.
(function () {
  const S = {
    ko: {
      level: ['관심', '주의', '경계', '심각'],
      worse: '나빠짐',
      ease: '누그러짐',
      verified: (n) => `매체 ${n}곳 확인`,
      unverified: (n) => `확인 전, 지금까지 매체 ${n}곳`,
      now: '방금',
      min: (n) => `${n}분 전`,
      hour: (n) => `${n}시간 전`,
      day: (n) => `${n}일 전`,
      fresh: '새 소식',
      followed: '팔로우',
      updated: (t) => `${t} 업데이트`,
      pins: (n) => `나라 ${n}곳`,
      offline: (t) => (t ? `연결 끊김 · ${t}에 받은 소식` : '연결 끊김'),
      waiting: '첫 소식을 받아 오는 중',
      empty: '지난 48시간 동안 확인된 변화가 없어요',
      open: '기사 열기',
      settings: '설정',
      hide: '숨기기',
      sLang: '언어',
      sAuto: '자동',
      sCountries: '크게 보여 줄 나라',
      sCountriesHint: '나라 코드 두 글자를 쉼표로. 예: UA, KR, IL',
      sTop: '다른 창보다 항상 위에',
      sLogin: '컴퓨터 켤 때 열기',
      sDone: '닫기',
      demo: '예시 데이터',
    },
    en: {
      level: ['Watch', 'Serious', 'Severe', 'Critical'],
      worse: 'Worse',
      ease: 'Eased',
      verified: (n) => `Verified by ${n} outlets`,
      unverified: (n) => `Unconfirmed, ${n} outlet${n === 1 ? '' : 's'} so far`,
      now: 'just now',
      min: (n) => `${n} min ago`,
      hour: (n) => `${n} h ago`,
      day: (n) => `${n} d ago`,
      fresh: 'New',
      followed: 'Following',
      updated: (t) => `Updated ${t}`,
      pins: (n) => `${n} countries`,
      offline: (t) => (t ? `Offline · last update ${t}` : 'Offline'),
      waiting: 'Waiting for the first update',
      empty: 'No verified changes in the last 48 hours',
      open: 'Open story',
      settings: 'Settings',
      hide: 'Hide',
      sLang: 'Language',
      sAuto: 'Automatic',
      sCountries: 'Countries to highlight',
      sCountriesHint: 'Two-letter codes, separated by commas. For example: UA, KR, IL',
      sTop: 'Keep on top of other windows',
      sLogin: 'Open at login',
      sDone: 'Done',
      demo: 'Sample data',
    },
  };

  const names = {};
  function country(code, lang) {
    try {
      names[lang] = names[lang] || new Intl.DisplayNames([lang], { type: 'region' });
      return names[lang].of(code) || code;
    } catch {
      return code;
    }
  }

  function ago(iso, lang, now = Date.now()) {
    const t = Date.parse(iso || '');
    if (!Number.isFinite(t)) return '';
    const m = Math.max(0, Math.floor((now - t) / 60000));
    const s = S[lang];
    if (m < 1) return s.now;
    if (m < 60) return s.min(m);
    if (m < 60 * 24) return s.hour(Math.floor(m / 60));
    return s.day(Math.floor(m / 1440));
  }

  function clock(iso, lang) {
    const t = Date.parse(iso || '');
    if (!Number.isFinite(t)) return '';
    return new Intl.DateTimeFormat(lang === 'ko' ? 'ko-KR' : 'en-GB', { hour: '2-digit', minute: '2-digit', hour12: false }).format(t);
  }

  window.WWP_I18N = { S, country, ago, clock };
})();
