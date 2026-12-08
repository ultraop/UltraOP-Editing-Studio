const { contextBridge, ipcRenderer } = require("electron/renderer");

contextBridge.exposeInMainWorld("resolveAPI", {
  addToBin: (binName, filePaths) => ipcRenderer.invoke("ultraop:addToBin", binName, filePaths),
  appendToTimeline: (filePaths) => ipcRenderer.invoke("ultraop:appendToTimeline", filePaths),
  openPage: (pageName) => ipcRenderer.invoke("ultraop:openPage", pageName),
});
