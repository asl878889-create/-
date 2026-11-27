// 大亂鬥助手：置頂小視窗 + 透過 Riot 官方 Live Client Data API 自動偵測英雄。
// 不讀遊戲記憶體、不注入遊戲；只對本機 127.0.0.1:2999 發 HTTPS 請求。
const { app, BrowserWindow, globalShortcut, ipcMain, screen } = require("electron");
const https = require("https");
const path = require("path");

const LIVE = { host: "127.0.0.1", port: 2999, path: "/liveclientdata/allgamedata" };
// 遊戲用自簽憑證，只對本機這個位址略過憑證驗證
const agent = new https.Agent({ rejectUnauthorized: false });

let win = null;
let inGame = false;
let lastKey = "";
let opaque = true;

function createWindow() {
  const wa = screen.getPrimaryDisplay().workArea;
  const w = 470, h = Math.min(860, wa.height - 40);
  win = new BrowserWindow({
    width: w, height: h,
    x: wa.x + wa.width - w - 20, y: wa.y + 20,
    minWidth: 360, minHeight: 300,
    title: "大亂鬥助手",
    icon: path.join(__dirname, "icon.png"),
    alwaysOnTop: true,
    autoHideMenuBar: true,
    backgroundColor: "#0c141c",
    webPreferences: { preload: path.join(__dirname, "preload.js"), contextIsolation: true, nodeIntegration: false },
  });
  // 置頂層級設高一點，無邊框視窗模式的遊戲才蓋不住
  win.setAlwaysOnTop(true, "screen-saver");
  win.setVisibleOnAllWorkspaces(true);
  win.loadFile(path.join(__dirname, "app", "index.html"));
  // 外部連結（OP.GG 等）用預設瀏覽器開
  win.webContents.setWindowOpenHandler(({ url }) => { require("electron").shell.openExternal(url); return { action: "deny" }; });
  win.on("closed", () => { win = null; });
}

function send(ch, data) { if (win && !win.isDestroyed()) win.webContents.send(ch, data); }

function fetchLive() {
  return new Promise((resolve) => {
    const req = https.get({ ...LIVE, agent, timeout: 1500 }, (res) => {
      let body = "";
      res.setEncoding("utf8");
      res.on("data", (c) => (body += c));
      res.on("end", () => {
        if (res.statusCode !== 200) return resolve(null);
        try { resolve(JSON.parse(body)); } catch { resolve(null); }
      });
    });
    req.on("timeout", () => req.destroy());
    req.on("error", () => resolve(null));
  });
}

function myChampion(d) {
  const ap = d.activePlayer || {};
  const me = ap.riotId || ap.summonerName || "";
  const list = d.allPlayers || [];
  const p = list.find((x) => (x.riotId && x.riotId === me) || (x.summonerName && x.summonerName === me))
    || list.find((x) => me && x.riotIdGameName && me.startsWith(x.riotIdGameName + "#"));
  if (!p) return null;
  const raw = p.rawChampionName || "";
  const key = raw.startsWith("game_character_displayname_") ? raw.slice("game_character_displayname_".length) : "";
  return { key, name: p.championName || "", mode: (d.gameData || {}).gameMode || "" };
}

async function poll() {
  const d = await fetchLive();
  const c = d && myChampion(d);
  if (c && (c.key || c.name)) {
    const newGame = !inGame;
    const changed = (c.key || c.name) !== lastKey;
    inGame = true; lastKey = c.key || c.name;
    if (newGame || changed) {
      send("champ", { ...c, newGame });
      if (newGame && win && !win.isVisible()) win.showInactive();
    }
    send("status", { inGame: true, champ: c.name || c.key });
  } else {
    if (inGame) send("status", { inGame: false });
    inGame = false;
  }
  setTimeout(poll, inGame ? 5000 : 3000);
}

ipcMain.handle("status", () => ({ inGame, champ: lastKey }));
ipcMain.on("ready", () => { if (inGame && lastKey) send("champ", { key: lastKey, name: "", newGame: false }); });

app.whenReady().then(() => {
  createWindow();
  // Ctrl+Shift+H 顯示／隱藏（不搶遊戲焦點）
  globalShortcut.register("CommandOrControl+Shift+H", () => {
    if (!win) return createWindow();
    if (win.isVisible()) win.hide(); else win.showInactive();
  });
  // Ctrl+Shift+O 半透明切換
  globalShortcut.register("CommandOrControl+Shift+O", () => {
    if (!win) return; opaque = !opaque; win.setOpacity(opaque ? 1 : 0.75);
  });
  poll();
});
app.on("will-quit", () => globalShortcut.unregisterAll());
app.on("window-all-closed", () => app.quit());
