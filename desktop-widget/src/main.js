// WeWantPeace 바탕화면 지구본: 메인 프로세스.
// 창(테두리 없는 투명 창), 트레이 메뉴, 설정 저장, 데이터 받아 오기를 맡는다.
'use strict';

const path = require('path');
const { app, BrowserWindow, Tray, Menu, ipcMain, shell, screen, nativeImage, net, powerMonitor } = require('electron');
const settingsStore = require('./settings');
const { Feed, safeIssueUrl } = require('./feed');

const DEMO = process.argv.includes('--demo');
const ROOT = path.join(__dirname, '..');
const DEFAULT_SIZE = { width: 380, height: 480 };

let win = null;
let tray = null;
let settings = null;
let feed = null;
let previewFeed = null;
let timer = null;
let last = null; // 마지막으로 화면에 보낸 결과
let quitting = false;

// 그래픽 카드가 막혀 있는 컴퓨터(오래된 드라이버, 원격 데스크톱)에서도 지구본이 소프트웨어로 그려지게 한다.
// 이 창은 우리 파일만 열기 때문에 이 설정을 켜도 괜찮다.
app.commandLine.appendSwitch('enable-unsafe-swiftshader');

if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on('second-instance', () => showWindow());
  app.whenReady().then(start);
}

function userDir() {
  return app.getPath('userData');
}

function lang() {
  return settingsStore.resolveLang(settings.lang, app.getLocale());
}

const T = {
  ko: {
    show: '지구본 보이기',
    hide: '지구본 숨기기',
    top: '항상 위에 두기',
    login: '컴퓨터 켤 때 열기',
    lang: '언어',
    auto: '자동',
    refresh: '지금 새로 받기',
    site: '웹사이트 열기',
    quit: '끝내기',
  },
  en: {
    show: 'Show globe',
    hide: 'Hide globe',
    top: 'Keep on top',
    login: 'Open at login',
    lang: 'Language',
    auto: 'Automatic',
    refresh: 'Refresh now',
    site: 'Open website',
    quit: 'Quit',
  },
};

async function start() {
  settings = settingsStore.load(userDir());
  feed = new Feed({
    cacheDir: userDir(),
    fetchImpl: (url, opts) => net.fetch(url, opts),
    demoDir: DEMO ? path.join(ROOT, 'renderer', 'demo') : null,
  });
  previewFeed = new Feed({ cacheDir: userDir(), fetchImpl: null, demoDir: path.join(ROOT, 'renderer', 'demo') });
  if (process.platform === 'darwin' && app.dock) app.dock.hide(); // 위젯처럼 Dock 에 안 보이게
  createWindow();
  createTray();
  applyLoginItem();
  powerMonitor.on('resume', () => refresh());
  refresh();
}

/* ---------- 창 ---------- */

function visibleBounds(b) {
  if (!b) return null;
  // 저장한 위치가 지금 연결된 모니터 안에 있을 때만 쓴다(모니터를 뺐을 때 화면 밖으로 사라지지 않게).
  const ok = screen.getAllDisplays().some(({ workArea: w }) =>
    b.x + 60 > w.x && b.y + 40 > w.y && b.x + 60 < w.x + w.width && b.y + 40 < w.y + w.height);
  return ok ? b : null;
}

function defaultBounds() {
  const w = screen.getPrimaryDisplay().workArea;
  return {
    width: DEFAULT_SIZE.width,
    height: DEFAULT_SIZE.height,
    x: w.x + w.width - DEFAULT_SIZE.width - 24,
    y: w.y + w.height - DEFAULT_SIZE.height - 24,
  };
}

function createWindow() {
  const b = visibleBounds(settings.bounds) || defaultBounds();
  win = new BrowserWindow({
    ...b,
    minWidth: 240,
    minHeight: 280,
    frame: false,
    transparent: true,
    backgroundColor: '#00000000',
    hasShadow: false,
    resizable: true,
    maximizable: false,
    fullscreenable: false,
    skipTaskbar: true,
    show: false,
    title: 'WeWantPeace Globe',
    alwaysOnTop: settings.alwaysOnTop,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      sandbox: true,
      nodeIntegration: false,
      spellcheck: false,
      backgroundThrottling: true,
    },
  });
  if (process.platform === 'darwin') win.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: false });

  // 창 안에서 다른 페이지로 넘어가거나 새 창을 여는 일은 막고, 기사 주소만 기본 브라우저로 연다.
  win.webContents.setWindowOpenHandler(({ url }) => {
    const safe = safeIssueUrl(url);
    if (safe) shell.openExternal(safe);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (e) => e.preventDefault());

  win.loadFile(path.join(ROOT, 'renderer', 'index.html'), { query: DEMO ? { demo: '1' } : {} });
  win.once('ready-to-show', () => win.showInactive());

  // 개발용: WWP_SHOT=파일.png 로 실행하면 6초 뒤 창을 찍고 끝낸다(자동 점검에 쓴다)
  if (process.env.WWP_SHOT) {
    setTimeout(async () => {
      const img = await win.webContents.capturePage();
      require('fs').writeFileSync(process.env.WWP_SHOT, img.toPNG());
      quitting = true;
      app.quit();
    }, 6000);
  }

  let saveTimer = null;
  const remember = () => {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
      if (!win || win.isDestroyed()) return;
      settings.bounds = win.getBounds();
      settingsStore.save(userDir(), settings);
    }, 400);
  };
  win.on('move', remember);
  win.on('resize', remember);
  win.on('close', (e) => {
    // 창의 X 나 Alt+F4 는 끄지 않고 숨긴다. 끄려면 트레이 메뉴의 '끝내기'.
    if (!quitting) {
      e.preventDefault();
      win.hide();
      rebuildTrayMenu();
    }
  });
  win.on('show', rebuildTrayMenu);
  win.on('hide', rebuildTrayMenu);
}

function showWindow() {
  if (!win) return;
  win.show();
  win.focus();
}

/* ---------- 트레이(작업 표시줄 오른쪽 / Mac 메뉴 막대) ---------- */

function trayIcon() {
  const file = process.platform === 'darwin' ? 'trayTemplate.png' : 'tray.png';
  const img = nativeImage.createFromPath(path.join(ROOT, 'assets', file));
  if (process.platform === 'darwin') img.setTemplateImage(true);
  return img;
}

function createTray() {
  tray = new Tray(trayIcon());
  tray.setToolTip('WeWantPeace Globe');
  tray.on('click', () => (win.isVisible() ? win.hide() : showWindow()));
  rebuildTrayMenu();
}

function rebuildTrayMenu() {
  if (!tray) return;
  const t = T[lang()];
  const setLang = (v) => () => updateSettings({ lang: v });
  tray.setContextMenu(
    Menu.buildFromTemplate([
      { label: win && win.isVisible() ? t.hide : t.show, click: () => (win.isVisible() ? win.hide() : showWindow()) },
      { type: 'separator' },
      { label: t.top, type: 'checkbox', checked: settings.alwaysOnTop, click: (i) => updateSettings({ alwaysOnTop: i.checked }) },
      { label: t.login, type: 'checkbox', checked: settings.openAtLogin, click: (i) => updateSettings({ openAtLogin: i.checked }) },
      {
        label: t.lang,
        submenu: [
          { label: t.auto, type: 'radio', checked: settings.lang === 'auto', click: setLang('auto') },
          { label: '한국어', type: 'radio', checked: settings.lang === 'ko', click: setLang('ko') },
          { label: 'English', type: 'radio', checked: settings.lang === 'en', click: setLang('en') },
        ],
      },
      { label: t.refresh, click: () => refresh() },
      { label: t.site, click: () => shell.openExternal('https://www.wewantpeace.live/') },
      { type: 'separator' },
      { label: t.quit, click: () => { quitting = true; app.quit(); } },
    ]),
  );
}

/* ---------- 설정 ---------- */

function applyLoginItem() {
  if (process.platform === 'linux') return; // 리눅스는 배포판마다 달라서 지원하지 않는다
  try {
    app.setLoginItemSettings({ openAtLogin: settings.openAtLogin, openAsHidden: false });
  } catch {
    /* 권한이 없으면 조용히 넘어간다 */
  }
}

function publicSettings() {
  return { alwaysOnTop: settings.alwaysOnTop, openAtLogin: settings.openAtLogin, lang: settings.lang, resolvedLang: lang(), countries: settings.countries };
}

function updateSettings(patch) {
  const before = { lang: lang(), countries: settings.countries.join(',') };
  settings = settingsStore.clean({ ...settings, ...patch, bounds: settings.bounds });
  settingsStore.save(userDir(), settings);
  if (win && !win.isDestroyed()) {
    win.setAlwaysOnTop(settings.alwaysOnTop);
    win.webContents.send('wwp:settings', publicSettings());
  }
  applyLoginItem();
  rebuildTrayMenu();
  if (before.lang !== lang() || before.countries !== settings.countries.join(',')) refresh();
  return publicSettings();
}

/* ---------- 데이터 ---------- */

async function refresh() {
  clearTimeout(timer);
  let result = await feed.load({ lang: lang(), countries: settings.countries });
  let demo = DEMO;
  // 서버에 위젯 주소가 아직 없으면(배포 전, 404) 받아 둔 것도 없을 때만 예시 데이터를 '예시 데이터' 표시와 함께 보여 준다
  if (!result.data && /HTTP 404/.test(result.error || '')) {
    const sample = await previewFeed.load({ lang: lang(), countries: settings.countries });
    result = { ...sample, nextSec: result.nextSec };
    demo = true;
  }
  if (result.data || !last) {
    last = { ...result, demo };
    if (win && !win.isDestroyed()) win.webContents.send('wwp:globe', last);
  } else if (win && !win.isDestroyed()) {
    win.webContents.send('wwp:globe', { ...last, offline: true });
  }
  timer = setTimeout(refresh, Math.max(60, result.nextSec || 300) * 1000);
}

/* ---------- 화면과 주고받기 ---------- */

ipcMain.handle('wwp:getGlobe', () => last);
ipcMain.handle('wwp:getSettings', () => publicSettings());
ipcMain.handle('wwp:setSettings', (_e, patch) => {
  const allowed = {};
  if (patch && typeof patch === 'object') {
    for (const k of ['alwaysOnTop', 'openAtLogin', 'lang', 'countries']) if (k in patch) allowed[k] = patch[k];
  }
  return updateSettings(allowed);
});
ipcMain.handle('wwp:refresh', () => refresh());
ipcMain.on('wwp:open', (_e, url) => {
  const safe = safeIssueUrl(url);
  if (safe) shell.openExternal(safe);
});
ipcMain.on('wwp:hide', () => win && win.hide());

app.on('before-quit', () => {
  quitting = true;
});
app.on('window-all-closed', () => {
  /* 트레이에 남아 있는다 */
});
