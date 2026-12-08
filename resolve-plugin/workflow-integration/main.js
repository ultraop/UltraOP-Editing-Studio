// UltraOP Editing Studio — DaVinci Resolve 21 Sandboxed Workflow Integration
const { app, BrowserWindow, ipcMain } = require("electron");
const path = require("path");
const fs = require("fs");
const http = require("http");
const { spawn } = require("child_process");
const WorkflowIntegration = require("./WorkflowIntegration.node");

const PLUGIN_ID = "com.ultraop.editingstudio";
const ASSET_PORT = 48920;
const ASSET_URL = `http://127.0.0.1:${ASSET_PORT}/`;

let mainWindow = null;
let resolveObj = null;
let serverProc = null;

async function getResolve() {
  if (!resolveObj) {
    const ok = await WorkflowIntegration.Initialize(PLUGIN_ID);
    if (!ok) return null;
    resolveObj = await WorkflowIntegration.GetResolve();
  }
  return resolveObj;
}

async function getOrCreateBin(mediaPool, binName) {
  const root = await mediaPool.GetRootFolder();
  const subs = (await root.GetSubFolderList()) || [];
  for (const f of subs) {
    if ((await f.GetName()) === binName) {
      await mediaPool.SetCurrentFolder(f);
      return f;
    }
  }
  const created = await mediaPool.AddSubFolder(root, binName);
  if (created) await mediaPool.SetCurrentFolder(created);
  return created;
}

function checkServerReady() {
  return new Promise((resolve) => {
    const req = http.get(`${ASSET_URL}api/health`, (res) => {
      resolve(res.statusCode === 200);
    });
    req.on("error", () => resolve(false));
    req.setTimeout(800, () => { req.destroy(); resolve(false); });
  });
}

async function ensureAssetServer() {
  if (await checkServerReady()) return true;
  const localAppData = process.env.LOCALAPPDATA || "";
  const candidates = [
    path.join(localAppData, "UltraOP", "Editing Studio - UltraOP", "14 - Installers", "UltraOP-Asset-Server.exe"),
    path.join(__dirname, "server_bridge.py"),
  ];
  const exe = candidates.find((p) => fs.existsSync(p));
  if (!exe) return false;

  if (exe.endsWith(".exe")) {
    serverProc = spawn(exe, [], { detached: false, windowsHide: true });
  } else {
    const py = "C:\\Program Files\\Blackmagic Design\\DaVinci Resolve\\ResolvePython\\ResolvePython.exe";
    const pyBin = fs.existsSync(py) ? py : "python";
    serverProc = spawn(pyBin, [exe], { detached: false, windowsHide: true });
  }
  for (let i = 0; i < 20; i++) {
    if (await checkServerReady()) return true;
    await new Promise((r) => setTimeout(r, 250));
  }
  return false;
}

function registerHandlers() {
  ipcMain.handle("ultraop:addToBin", async (_ev, binName, filePaths) => {
    const resolve = await getResolve();
    if (!resolve) return { ok: false, error: "Resolve interface unavailable" };
    const pm = await resolve.GetProjectManager();
    const proj = pm ? await pm.GetCurrentProject() : null;
    if (!proj) return { ok: false, error: "No open project" };
    const mp = await proj.GetMediaPool();
    await getOrCreateBin(mp, `UltraOP - ${binName || "Assets"}`);
    const ms = await resolve.GetMediaStorage();
    const clips = await ms.AddItemListToMediaPool(filePaths);
    return { ok: true, count: clips ? clips.length : 0 };
  });

  ipcMain.handle("ultraop:appendToTimeline", async (_ev, filePaths) => {
    const resolve = await getResolve();
    if (!resolve) return { ok: false, error: "Resolve interface unavailable" };
    const pm = await resolve.GetProjectManager();
    const proj = pm ? await pm.GetCurrentProject() : null;
    if (!proj) return { ok: false, error: "No open project" };
    const mp = await proj.GetMediaPool();
    const ms = await resolve.GetMediaStorage();
    const clips = await ms.AddItemListToMediaPool(filePaths);
    if (clips && clips.length > 0) {
      await mp.AppendToTimeline(clips);
      return { ok: true };
    }
    return { ok: false, error: "Import failed" };
  });

  ipcMain.handle("ultraop:openPage", async (_ev, pageName) => {
    const resolve = await getResolve();
    if (!resolve) return false;
    return await resolve.OpenPage(pageName);
  });
}

async function createWindow() {
  await ensureAssetServer();
  mainWindow = new BrowserWindow({
    width: 1360,
    height: 860,
    useContentSize: true,
    backgroundColor: "#0b0e14",
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      sandbox: true,
    },
  });
  mainWindow.setMenu(null);
  mainWindow.on("close", () => app.quit());

  if (await checkServerReady()) {
    mainWindow.loadURL(ASSET_URL);
  } else {
    mainWindow.loadFile("fallback.html");
  }
}

app.whenReady().then(() => {
  registerHandlers();
  createWindow();
});

app.on("window-all-closed", () => {
  if (serverProc) {
    try { serverProc.kill(); } catch (_) {}
  }
  WorkflowIntegration.CleanUp();
  app.quit();
});
