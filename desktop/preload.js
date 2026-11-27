const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("mayhemDesktop", {
  onChamp: (cb) => ipcRenderer.on("champ", (_e, d) => cb(d)),
  onStatus: (cb) => ipcRenderer.on("status", (_e, d) => cb(d)),
  ready: () => ipcRenderer.send("ready"),
});
