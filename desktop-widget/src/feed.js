// 서버의 지구본 핀 목록(/widget/globe)을 받아 오고, 마지막으로 받은 것을 저장해 둔다.
// 화면(renderer)이 아니라 메인 프로세스에서 받아서 브라우저 보안 규칙(CORS)에 걸리지 않는다.
'use strict';

const fs = require('fs');
const path = require('path');

const API_BASE = process.env.WWP_API_BASE || 'https://api.wewantpeace.live';
const SITE = 'https://www.wewantpeace.live';
const MIN_SEC = 120;
const MAX_SEC = 900;

function globeUrl(base, { lang, countries }) {
  const u = new URL('/widget/globe', base);
  u.searchParams.set('lang', lang === 'ko' ? 'ko' : 'en');
  if (countries && countries.length) u.searchParams.set('countries', countries.join(','));
  return u.toString();
}

/** 서버 응답이 우리가 아는 모양인지 확인하고, 화면이 쓰는 필드만 남긴다. */
function sanitize(json) {
  if (!json || !Array.isArray(json.pins)) throw new Error('bad response');
  const pins = [];
  for (const p of json.pins) {
    if (!p || typeof p.code !== 'string' || !Array.isArray(p.anchor) || p.anchor.length !== 2) continue;
    const [lat, lon] = p.anchor.map(Number);
    if (!Number.isFinite(lat) || !Number.isFinite(lon)) continue;
    const l = p.latest || {};
    pins.push({
      code: p.code.slice(0, 2).toUpperCase(),
      anchor: [lat, lon],
      level: clampInt(p.level, 1, 4),
      verified: p.verified === true,
      sources: clampInt(p.sources, 0, 999),
      changes_24h: clampInt(p.changes_24h, 0, 9999),
      last_change_at: typeof p.last_change_at === 'string' ? p.last_change_at : null,
      followed: p.followed === true,
      dir: ['worse', 'ease', 'flat'].includes(p.dir) ? p.dir : 'flat',
      latest: {
        id: typeof l.id === 'string' ? l.id : null,
        title: typeof l.title === 'string' ? l.title.slice(0, 300) : '',
        level: clampInt(l.level, 1, 4),
        sources: clampInt(l.sources, 0, 999),
        verified: l.verified === true,
        last_event_at: typeof l.last_event_at === 'string' ? l.last_event_at : null,
        url: safeIssueUrl(l.url),
      },
    });
  }
  return {
    generated_at: json.generated_at || null,
    updated_at: json.updated_at || null,
    next_refresh_sec: clampInt(json.next_refresh_sec || 300, MIN_SEC, MAX_SEC),
    lang: json.lang === 'ko' ? 'ko' : 'en',
    followed: Array.isArray(json.followed) ? json.followed.filter((c) => /^[A-Z]{2}$/.test(c)) : [],
    pins,
    headline_id: json.headline && typeof json.headline.id === 'string' ? json.headline.id : null,
  };
}

function clampInt(v, lo, hi) {
  const n = Math.round(Number(v));
  if (!Number.isFinite(n)) return lo;
  return Math.max(lo, Math.min(hi, n));
}

/** 우리 사이트의 기사 주소만 연다. 다른 주소는 버린다. */
function safeIssueUrl(url) {
  try {
    const u = new URL(String(url));
    if (u.origin === SITE && /^\/issues\/[A-Za-z0-9-]{1,64}$/.test(u.pathname)) return u.toString();
  } catch {
    /* 아래로 */
  }
  return null;
}

/** 실패가 이어질수록 다시 시도하는 간격을 늘린다(1, 2, 4, 8, 최대 15분). */
function retryDelaySec(failures) {
  return Math.min(MAX_SEC, 60 * 2 ** Math.max(0, failures - 1));
}

class Feed {
  constructor({ cacheDir, fetchImpl, demoDir = null }) {
    this.cacheFile = path.join(cacheDir, 'globe-cache.json');
    this.fetchImpl = fetchImpl;
    this.demoDir = demoDir;
    this.failures = 0;
  }

  readCache() {
    try {
      const c = JSON.parse(fs.readFileSync(this.cacheFile, 'utf8'));
      return { data: sanitize(c.data), fetchedAt: c.fetchedAt || null };
    } catch {
      return null;
    }
  }

  writeCache(data, fetchedAt) {
    try {
      fs.mkdirSync(path.dirname(this.cacheFile), { recursive: true });
      fs.writeFileSync(this.cacheFile, JSON.stringify({ data, fetchedAt }));
    } catch {
      /* 저장 실패는 화면에 영향 없음 */
    }
  }

  /**
   * 한 번 받아 온다. 결과: { data, fetchedAt, offline, nextSec }
   * 실패하면 저장해 둔 마지막 결과를 offline: true 로 돌려준다.
   */
  async load({ lang, countries }) {
    if (this.demoDir) {
      const raw = JSON.parse(fs.readFileSync(path.join(this.demoDir, `globe-${lang === 'ko' ? 'ko' : 'en'}.json`), 'utf8'));
      const data = sanitize(raw);
      if (countries && countries.length) {
        const set = new Set(countries);
        data.followed = [...set];
        data.pins.forEach((p) => (p.followed = set.has(p.code)));
      }
      return { data, fetchedAt: new Date().toISOString(), offline: false, nextSec: data.next_refresh_sec };
    }
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 15000);
    try {
      const res = await this.fetchImpl(globeUrl(API_BASE, { lang, countries }), {
        signal: ctrl.signal,
        headers: { Accept: 'application/json' },
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = sanitize(await res.json());
      const fetchedAt = new Date().toISOString();
      this.failures = 0;
      this.writeCache(data, fetchedAt);
      return { data, fetchedAt, offline: false, nextSec: data.next_refresh_sec };
    } catch (err) {
      this.failures += 1;
      const cached = this.readCache();
      return {
        data: cached ? cached.data : null,
        fetchedAt: cached ? cached.fetchedAt : null,
        offline: true,
        error: String(err && err.message ? err.message : err),
        nextSec: retryDelaySec(this.failures),
      };
    } finally {
      clearTimeout(timer);
    }
  }
}

module.exports = { Feed, sanitize, globeUrl, safeIssueUrl, retryDelaySec, API_BASE, SITE };
