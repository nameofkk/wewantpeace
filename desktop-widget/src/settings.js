// 설정 파일 읽고 쓰기. 위치: 사용자 데이터 폴더/settings.json
// (Windows: %APPDATA%\WeWantPeace Globe, Mac: ~/Library/Application Support/WeWantPeace Globe)
'use strict';

const fs = require('fs');
const path = require('path');

const DEFAULTS = Object.freeze({
  bounds: null, // { x, y, width, height }
  alwaysOnTop: false,
  openAtLogin: false,
  lang: 'auto', // auto | ko | en
  countries: [], // 크게 보여 줄 나라 (ISO 두 글자, 예: ["UA", "KR"])
});

const CODE = /^[A-Z]{2}$/;

/** 사람이 고친 값이나 오래된 파일이 들어와도 안전한 값만 남긴다. */
function clean(raw) {
  const s = { ...DEFAULTS };
  if (!raw || typeof raw !== 'object') return s;
  const b = raw.bounds;
  if (b && [b.x, b.y, b.width, b.height].every(Number.isFinite)) {
    s.bounds = { x: Math.round(b.x), y: Math.round(b.y), width: Math.round(b.width), height: Math.round(b.height) };
  }
  s.alwaysOnTop = raw.alwaysOnTop === true;
  s.openAtLogin = raw.openAtLogin === true;
  s.lang = ['auto', 'ko', 'en'].includes(raw.lang) ? raw.lang : 'auto';
  if (Array.isArray(raw.countries)) {
    s.countries = [...new Set(raw.countries.map((c) => String(c).trim().toUpperCase()).filter((c) => CODE.test(c)))].slice(0, 20);
  }
  return s;
}

function load(dir) {
  try {
    return clean(JSON.parse(fs.readFileSync(path.join(dir, 'settings.json'), 'utf8')));
  } catch {
    return clean(null);
  }
}

function save(dir, settings) {
  const file = path.join(dir, 'settings.json');
  const tmp = file + '.tmp';
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(tmp, JSON.stringify(clean(settings), null, 2));
  fs.renameSync(tmp, file);
}

/** 'auto' 를 실제 언어로. 컴퓨터 언어가 한국어면 ko, 아니면 en. */
function resolveLang(lang, systemLocale) {
  if (lang === 'ko' || lang === 'en') return lang;
  return String(systemLocale || '').toLowerCase().startsWith('ko') ? 'ko' : 'en';
}

module.exports = { DEFAULTS, clean, load, save, resolveLang };
