// 화면(renderer)이 쓸 수 있는 기능만 골라서 window.wwp 로 넘긴다. 화면은 Node 기능에 직접 닿지 못한다.
'use strict';

const { contextBridge, ipcRenderer } = require('electron');

const listen = (channel) => (cb) => {
  const h = (_e, v) => cb(v);
  ipcRenderer.on(channel, h);
  return () => ipcRenderer.removeListener(channel, h);
};

contextBridge.exposeInMainWorld('wwp', {
  getGlobe: () => ipcRenderer.invoke('wwp:getGlobe'),
  onGlobe: listen('wwp:globe'),
  getSettings: () => ipcRenderer.invoke('wwp:getSettings'),
  setSettings: (patch) => ipcRenderer.invoke('wwp:setSettings', patch),
  onSettings: listen('wwp:settings'),
  refresh: () => ipcRenderer.invoke('wwp:refresh'),
  openIssue: (url) => ipcRenderer.send('wwp:open', url),
  hide: () => ipcRenderer.send('wwp:hide'),
  platform: process.platform,
});
