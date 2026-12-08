// UltraOP Editing Studio — Shared 12-Workspace UI Controller
const WORKSPACES = [
  "Minecraft",
  "Roblox",
  "General Gaming",
  "Creator and Social Media",
  "Camera and Motion",
  "Sound Effects",
  "Text and Typography",
  "PNG and Graphics",
  "3D Assets",
  "Video Quality",
  "Favorites and Top Picks",
  "Settings and Updates",
];

let STATE = {
  items: [],
  user: { favorites: [], recent: [], custom_imports: [] },
  workspace: "Minecraft",
  subcategory: "ALL",
  kind: "all",
  search: "",
  topOnly: false,
  page: 1,
  perPage: 48,
  selected: null,
  libraryRoot: "",
  repoRoot: "",
  ographTimer: null,
};

const $ = (id) => document.getElementById(id);

function showToast(msg) {
  const t = $("toast");
  t.textContent = msg;
  t.classList.remove("hidden");
  clearTimeout(showToast._tm);
  showToast._tm = setTimeout(() => t.classList.add("hidden"), 2600);
}

function getBaseApiUrl() {
  // If running inside Electron file://, connect to local asset server on 48920
  if (location.protocol === "file:") return "http://127.0.0.1:48920";
  return "";
}

async function apiGet(path) {
  const res = await fetch(getBaseApiUrl() + path);
  return res.json();
}

async function apiPost(path, body) {
  const res = await fetch(getBaseApiUrl() + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {}),
  });
  return res.json();
}

function fileUrl(relPath) {
  if (!relPath) return "";
  return getBaseApiUrl() + "/files/" + encodeURI(relPath.replace(/\\/g, "/"));
}

function getAllItems() {
  const custom = (STATE.user.custom_imports || []).map((c) => ({ ...c }));
  return [...custom, ...STATE.items];
}

function itemsForWorkspace(ws) {
  const all = getAllItems();
  if (ws === "Favorites and Top Picks") {
    const favSet = new Set(STATE.user.favorites || []);
    return all.filter((it) => favSet.has(it.id) || it.top_pick);
  }
  if (ws === "3D Assets") {
    return all.filter((it) => it.workspace === "3D Assets" || it.kind === "3d_model" || it.kind === "3d_rig");
  }
  return all.filter((it) => it.workspace === ws);
}

function renderSidebar() {
  const nav = $("wsNav");
  nav.innerHTML = WORKSPACES.map((ws) => {
    const cnt = ws === "Settings and Updates" ? "" : `<span class="ws-cnt">${itemsForWorkspace(ws).length}</span>`;
    return `<button class="ws-btn ${ws === STATE.workspace ? "active" : ""}" data-ws="${ws}"><span>${ws}</span>${cnt}</button>`;
  }).join("");
  nav.querySelectorAll(".ws-btn").forEach((btn) => {
    btn.onclick = () => {
      STATE.workspace = btn.dataset.ws;
      STATE.subcategory = "ALL";
      STATE.page = 1;
      renderAll();
    };
  });
}

function renderSettingsView() {
  const area = $("contentArea");
  area.innerHTML = `
    <div class="settings-panel">
      <div class="set-card">
        <h3>Mojang Official Minecraft Asset Extractor</h3>
        <p>Extracts authentic Minecraft Java Edition PNGs (1x + 4x/8x Nearest-Neighbor), models, and 48 kHz WAV sounds from your local <code>.minecraft</code> installation or Mojang's official CDN (SHA-1 verified).</p>
        <button class="act-btn primary" id="runMojangExtract">Run Official Minecraft Asset Extraction</button>
        <div class="modal-status" id="mojangStatus" style="margin-top:8px;"></div>
      </div>
      <div class="set-card">
        <h3>DaVinci Resolve 21 Integration Paths</h3>
        <p>Library Root: <code>${STATE.libraryRoot || "Local"}</code><br/>
        Workflow Integration: <code>Workspace → Workflow Integrations → UltraOP Editing Studio</code><br/>
        Templates: <code>Edit/Effects, Edit/Transitions, Edit/Titles (Fusion + OGraf)</code></p>
      </div>
      <div class="set-card">
        <h3>Updates &amp; Rollback</h3>
        <p>Private GitHub Repository: <code>https://github.com/ultraop/UltraOP-Editing-Studio</code><br/>
        Use <code>UltraOP-Studio-Installer.exe</code> or <code>ultraop_updater.py</code> for SHA-256 verified updates and clean rollback.</p>
      </div>
    </div>`;
  const btn = $("runMojangExtract");
  if (btn) {
    btn.onclick = async () => {
      $("mojangStatus").textContent = "Extracting official Minecraft assets...";
      const r = await apiPost("/api/mojang-extract", { allow_network: true });
      $("mojangStatus").textContent = r.ok
        ? `Done: ${r.stats.textures_1x || 0} textures, ${r.stats.models_json || 0} models, ${r.stats.sounds_wav || 0} WAV sounds.`
        : `Note: ${r.error}`;
    };
  }
}

function renderGrid() {
  $("wsTitle").textContent = STATE.workspace;
  $("sharedBanner").classList.toggle("hidden", !(STATE.workspace === "Minecraft" || STATE.workspace === "Roblox"));

  if (STATE.workspace === "Settings and Updates") {
    $("subPills").innerHTML = "";
    $("resultCount").textContent = "System";
    renderSettingsView();
    return;
  }

  // Ensure grid DOM exists if returning from Settings
  if (!$("assetGrid")) {
    $("contentArea").innerHTML = '<div class="asset-grid" id="assetGrid"></div><div class="pagination-bar" id="paginationBar"></div>';
  }

  const baseList = STATE.search.trim() ? getAllItems() : itemsForWorkspace(STATE.workspace);
  const subs = Array.from(new Set(baseList.map((i) => i.subcategory).filter(Boolean))).sort();
  $("subPills").innerHTML = [`<button class="sub-pill ${STATE.subcategory === "ALL" ? "active" : ""}" data-sub="ALL">All</button>`]
    .concat(subs.map((s) => `<button class="sub-pill ${STATE.subcategory === s ? "active" : ""}" data-sub="${s}">${s}</button>`))
    .join("");
  $("subPills").querySelectorAll(".sub-pill").forEach((p) => {
    p.onclick = () => { STATE.subcategory = p.dataset.sub; STATE.page = 1; renderGrid(); };
  });

  const q = STATE.search.trim().toLowerCase();
  const filtered = baseList.filter((it) => {
    if (STATE.subcategory !== "ALL" && it.subcategory !== STATE.subcategory) return false;
    if (STATE.kind !== "all" && it.kind !== STATE.kind) return false;
    if (STATE.topOnly && !it.top_pick) return false;
    if (q) {
      const hay = `${it.name} ${it.subcategory} ${it.description || ""} ${(it.tags || []).join(" ")}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  $("resultCount").textContent = `${filtered.length} items`;
  const totalPages = Math.max(1, Math.ceil(filtered.length / STATE.perPage));
  STATE.page = Math.min(STATE.page, totalPages);
  const slice = filtered.slice((STATE.page - 1) * STATE.perPage, STATE.page * STATE.perPage);

  const favSet = new Set(STATE.user.favorites || []);
  const grid = $("assetGrid");
  grid.innerHTML = slice.map((it) => {
    const thumb = it.thumb_rel ? `<img src="${fileUrl(it.thumb_rel)}" class="${it.kind === "png_sprite" ? "pixelated" : ""}" loading="lazy" alt="" />`
      : (it.kind === "audio_wav" ? `<div class="wav-tile">♫ 48kHz WAV<span style="font-size:10px;opacity:.75">${it.duration_s || ""}s</span></div>`
      : `<div class="wav-tile">◈ ${it.file_format || it.kind}</div>`);
    const topTag = it.top_pick ? `<span class="top-star">TOP</span>` : "";
    const favTag = favSet.has(it.id) ? "★ " : "";
    return `
      <article class="card ${STATE.selected?.id === it.id ? "selected" : ""}" data-id="${it.id}">
        <div class="thumb-box">${thumb}<span class="card-badge">${it.file_format || it.kind}</span>${topTag}</div>
        <div class="card-body">
          <div class="card-title">${favTag}${it.name}</div>
          <div class="card-sub"><span>${it.subcategory || it.workspace}</span><span>${it.file_size ? Math.round(it.file_size / 1024) + " KB" : ""}</span></div>
        </div>
      </article>`;
  }).join("");

  grid.querySelectorAll(".card").forEach((el) => {
    el.onclick = () => selectItem(slice.find((x) => x.id === el.dataset.id));
  });

  $("paginationBar").innerHTML = totalPages > 1 ? `
    <button class="page-btn" id="prevPage" ${STATE.page <= 1 ? "disabled" : ""}>← Prev</button>
    <span style="font-size:12px;color:var(--muted)">Page ${STATE.page} / ${totalPages}</span>
    <button class="page-btn" id="nextPage" ${STATE.page >= totalPages ? "disabled" : ""}>Next →</button>` : "";
  if ($("prevPage")) $("prevPage").onclick = () => { STATE.page--; renderGrid(); };
  if ($("nextPage")) $("nextPage").onclick = () => { STATE.page++; renderGrid(); };
}

async function mountOgrafPreview(item) {
  const stage = $("ografStage");
  stage.innerHTML = "";
  stage.classList.remove("hidden");
  $("ografControls").classList.remove("hidden");

  const stageWrap = $("previewStage").getBoundingClientRect();
  const scale = stageWrap.width / 1920;
  stage.style.transform = `scale(${scale.toFixed(4)})`;

  try {
    const mod = await import(fileUrl(item.js_path));
    const ElClass = mod.default;
    let tag = customElements.getName ? customElements.getName(ElClass) : null;
    if (!tag) {
      tag = "ultraop-prev-" + item.id.replace(/[^a-z0-9]/gi, "").toLowerCase();
      if (!customElements.get(tag)) customElements.define(tag, ElClass);
    }
    const el = document.createElement(tag);
    stage.appendChild(el);
    await el.load({ data: {}, renderType: "non-realtime" });
    await el.setActionsSchedule({
      schedule: [
        { timestamp: 0, action: { type: "playAction", params: {} } },
        { timestamp: 4200, action: { type: "stopAction", params: {} } },
      ],
    });
    const scrub = $("ografScrub");
    const renderAt = async (ms) => {
      await el.goToTime({ timestamp: ms });
      $("ografTimeLbl").textContent = (ms / 1000).toFixed(2) + "s";
    };
    scrub.oninput = () => renderAt(Number(scrub.value));
    renderAt(1200);

    let playing = false;
    $("ografPlayBtn").textContent = "Play";
    $("ografPlayBtn").onclick = () => {
      playing = !playing;
      $("ografPlayBtn").textContent = playing ? "Pause" : "Play";
      clearInterval(STATE.ographTimer);
      if (playing) {
        let t = 0;
        STATE.ographTimer = setInterval(() => {
          t = (t + 50) % 4800;
          scrub.value = String(t);
          renderAt(t);
        }, 50);
      }
    };
  } catch (e) {
    stage.innerHTML = `<div style="color:#fff;font-size:48px;padding:60px">Preview fallback: ${e.message}</div>`;
  }
}

async function renderObjWireframe(relOrAbsPath) {
  const canvas = $("objCanvas");
  canvas.classList.remove("hidden");
  const ctx = canvas.getContext("2d");
  try {
    const txt = await (await fetch(fileUrl(relOrAbsPath))).text();
    const verts = [];
    const faces = [];
    for (const ln of txt.split("\n")) {
      if (ln.startsWith("v ")) {
        const [, x, y, z] = ln.trim().split(/\s+/).map(Number);
        verts.push([x, y, z]);
      } else if (ln.startsWith("f ")) {
        const idxs = ln.trim().split(/\s+/).slice(1).map((tok) => parseInt(tok.split("/")[0], 10) - 1);
        faces.push(idxs);
      }
    }
    let ang = 0.4;
    clearInterval(STATE.ographTimer);
    const draw = () => {
      ang += 0.03;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 1.2;
      const ca = Math.cos(ang), sa = Math.sin(ang);
      const proj = verts.map(([x, y, z]) => {
        const rx = x * ca - z * sa;
        const rz = x * sa + z * ca + 2.8;
        const f = 220 / Math.max(0.5, rz);
        return [canvas.width / 2 + rx * f, canvas.height * 0.72 - y * f];
      });
      ctx.beginPath();
      for (const f of faces) {
        for (let i = 0; i < f.length; i++) {
          const p0 = proj[f[i]], p1 = proj[f[(i + 1) % f.length]];
          if (p0 && p1) { ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]); }
        }
      }
      ctx.stroke();
    };
    draw();
    STATE.ographTimer = setInterval(draw, 40);
  } catch (_) {}
}

function selectItem(item) {
  if (!item) return;
  STATE.selected = item;
  clearInterval(STATE.ographTimer);
  apiPost("/api/recent", { id: item.id });

  $("inspEmpty").classList.add("hidden");
  $("inspBody").classList.remove("hidden");
  $("previewImg").classList.add("hidden");
  $("ografStage").classList.add("hidden");
  $("ografControls").classList.add("hidden");
  $("audioCard").classList.add("hidden");
  $("objCanvas").classList.add("hidden");
  $("audioPlayer").pause();

  if (item.kind === "ograf_template" && item.js_path) {
    mountOgrafPreview(item);
  } else if (item.kind === "audio_wav" && item.file_path_rel) {
    $("audioCard").classList.remove("hidden");
    $("audioPlayer").src = fileUrl(item.file_path_rel);
    $("audioPlayer").play().catch(() => {});
  } else if ((item.kind === "3d_rig" || item.kind === "3d_model") && item.obj_path) {
    const rel = item.obj_path.replace(STATE.repoRoot, "").replace(/^[\\/]/, "");
    renderObjWireframe(rel);
  } else if (item.thumb_rel) {
    $("previewImg").src = fileUrl(item.thumb_rel);
    $("previewImg").className = item.kind === "png_sprite" ? "pixelated" : "";
    $("previewImg").classList.remove("hidden");
  }

  $("inspTitle").textContent = item.name;
  $("inspDesc").textContent = item.description || "";
  $("inspBadges").innerHTML = [item.workspace, item.editability, item.compatibility]
    .filter(Boolean).map((b) => `<span class="badge-pill">${b}</span>`).join("");

  const pathDisplay = item.file_path_rel || item.file_path || "";
  $("metaTable").innerHTML = `
    <dt>Category</dt><dd>${item.subcategory || item.category}</dd>
    <dt>Format</dt><dd>${item.file_format || item.kind}</dd>
    <dt>Size</dt><dd>${item.file_size ? (item.file_size / 1024).toFixed(1) + " KB" : "Template"}</dd>
    <dt>License</dt><dd>${item.license || "MIT / Original"}</dd>
    <dt>Location</dt><dd>${pathDisplay}</dd>`;

  const inResolve = Boolean(window.resolveAPI);
  $("btnResolveImport").classList.toggle("hidden", !inResolve);
  $("btnResolveTimeline").classList.toggle("hidden", !inResolve);

  const isFav = (STATE.user.favorites || []).includes(item.id);
  $("btnFavToggle").textContent = isFav ? "★ Remove Favorite" : "☆ Add to Favorites";

  // Refresh card highlight
  document.querySelectorAll(".card").forEach((c) => c.classList.toggle("selected", c.dataset.id === item.id));
}

function renderAll() {
  renderSidebar();
  renderGrid();
}

async function init() {
  if (window.resolveAPI) {
    $("resolveBadge").textContent = "DaVinci Resolve Connected";
  }
  const data = await apiGet("/api/catalog");
  STATE.items = data.catalog.items || [];
  STATE.user = data.user_state || { favorites: [], recent: [], custom_imports: [] };
  STATE.libraryRoot = data.library_root || "";
  STATE.repoRoot = data.repo_root || "";

  $("searchInput").oninput = (e) => { STATE.search = e.target.value; STATE.page = 1; renderGrid(); };
  $("kindFilter").onchange = (e) => { STATE.kind = e.target.value; STATE.page = 1; renderGrid(); };
  $("topPicksOnly").onchange = (e) => { STATE.topOnly = e.target.checked; STATE.page = 1; renderGrid(); };
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); $("searchInput").focus(); }
  });

  document.querySelectorAll("#sharedBanner button").forEach((b) => {
    b.onclick = () => { STATE.workspace = b.dataset.jump; STATE.subcategory = "ALL"; STATE.page = 1; renderAll(); };
  });

  $("btnOpenFolder").onclick = async () => {
    if (!STATE.selected) return;
    const p = STATE.selected.file_path || STATE.selected.file_path_rel;
    const r = await apiPost("/api/open-folder", { path: p });
    showToast(r.ok ? "Opened in Windows Explorer" : "Could not locate file");
  };
  $("btnCopyPath").onclick = async () => {
    if (!STATE.selected) return;
    const p = STATE.selected.file_path || STATE.selected.file_path_rel || "";
    await navigator.clipboard.writeText(p);
    showToast("File path copied!");
  };
  $("btnFavToggle").onclick = async () => {
    if (!STATE.selected) return;
    const r = await apiPost("/api/favorite", { id: STATE.selected.id });
    STATE.user.favorites = r.favorites;
    $("btnFavToggle").textContent = r.active ? "★ Remove Favorite" : "☆ Add to Favorites";
    renderAll();
  };

  if (window.resolveAPI) {
    $("btnResolveImport").onclick = async () => {
      if (!STATE.selected) return;
      const abs = STATE.selected.file_path || (STATE.repoRoot + "\\" + (STATE.selected.file_path_rel || "").replace(/\//g, "\\"));
      await window.resolveAPI.addToBin(STATE.selected.workspace, [abs]);
      showToast("Imported into Resolve Media Pool!");
    };
    $("btnResolveTimeline").onclick = async () => {
      if (!STATE.selected) return;
      const abs = STATE.selected.file_path || (STATE.repoRoot + "\\" + (STATE.selected.file_path_rel || "").replace(/\//g, "\\"));
      await window.resolveAPI.appendToTimeline([abs]);
      showToast("Appended to current Resolve Timeline!");
    };
  }

  // Modals
  $("openTextStudioBtn").onclick = () => $("textStudioModal").classList.remove("hidden");
  $("openSkinSwapBtn").onclick = () => $("skinModal").classList.remove("hidden");
  document.querySelectorAll(".close-btn").forEach((b) => {
    b.onclick = () => $(b.dataset.close).classList.add("hidden");
  });

  $("tsExportBtn").onclick = async () => {
    $("tsStatus").textContent = "Rendering...";
    const r = await apiPost("/api/text-studio/export", {
      text: $("tsText").value,
      style: $("tsStyle").value,
      format: $("tsFormat").value,
    });
    $("tsStatus").textContent = r.ok ? `Exported: ${r.result.path}` : `Error: ${r.error}`;
  };

  $("skinBuildBtn").onclick = async () => {
    const file = $("skinFile").files[0];
    if (!file) { $("skinStatus").textContent = "Choose a 64x64 Minecraft skin PNG first."; return; }
    const reader = new FileReader();
    reader.onload = async () => {
      $("skinStatus").textContent = "Building rigged 3D .glb + .obj + .bbmodel...";
      const r = await apiPost("/api/skin-swap", {
        rig_name: $("skinRigName").value,
        slim: $("skinSlim").value === "true",
        skin_base64: reader.result,
      });
      $("skinStatus").textContent = r.ok ? `Created: ${r.files.glb}` : `Error: ${r.error}`;
    };
    reader.readAsDataURL(file);
  };

  renderAll();
}

init();
