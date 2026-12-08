// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {
  "heading": "Challenge Complete!",
  "subtext": "How Did We Get Here?",
  "tier": "challenge",
  "iconPreset": "nether_star",
  "customIcon": "",
  "corner": "tr",
  "scale": 3.5,
  "headerColor": "#ff55ff",
  "subColor": "#ffffff",
  "boxBgColor": "#212121",
  "offsetX": 36,
  "offsetY": 36
};
const INTRO_SECONDS = 0.450;
const OUTRO_SECONDS = 0.400;
const DEFAULT_DURATION = 5.000;
const PRELOAD_FONTS = ["700 24px \"Monocraft\"", "700 24px \"Courier New\""];


function clamp(v, min, max) {
  return Math.max(min, Math.min(v, max));
}
function lerp(a, b, t) {
  return a + (b - a) * t;
}
function easeOutCubic(t) {
  const u = clamp(t, 0, 1);
  return 1 - Math.pow(1 - u, 3);
}
function easeInCubic(t) {
  const u = clamp(t, 0, 1);
  return u * u * u;
}
function easeOutBack(t, s = 1.70158) {
  const u = clamp(t, 0, 1) - 1;
  return 1 + (s + 1) * Math.pow(u, 3) + s * Math.pow(u, 2);
}
function easeOutElastic(t) {
  const u = clamp(t, 0, 1);
  if (u === 0 || u === 1) return u;
  return Math.pow(2, -10 * u) * Math.sin((u * 10 - 0.75) * ((2 * Math.PI) / 3)) + 1;
}
function seededRand(seed, idx) {
  let s = ((seed | 0) + (idx | 0) * 374761393) | 0;
  s = (s + 0x6d2b79f5) | 0;
  let t = Math.imul(s ^ (s >>> 15), 1 | s);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}


const STYLE_TEXT = `
:host { position: absolute; inset: 0; display: block; pointer-events: none; font-family: "Monocraft", "Courier New", monospace; }
.scene { position: absolute; inset: 0; opacity: 0; }
.toast-wrap {
  position: absolute;
  width: 160px; height: 32px;
  background: var(--box-bg, #212121);
  border: 2px solid #000000;
  box-shadow: inset 0 0 0 2px #555555, 0 8px 24px rgba(0,0,0,0.55);
  display: flex; align-items: center; gap: 7px; padding: 0 7px;
  image-rendering: pixelated;
  will-change: transform, opacity;
}
.toast-wrap.challenge {
  box-shadow: inset 0 0 0 2px #7e22ce, 0 8px 24px rgba(88,28,135,0.55);
}
.icon-box { width: 20px; height: 20px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }
.icon-box svg, .icon-box img { width: 20px; height: 20px; image-rendering: pixelated; object-fit: contain; }
.text-col { display: flex; flex-direction: column; justify-content: center; min-width: 0; line-height: 1.15; }
.hdr { font-size: 8.5px; font-weight: 700; color: var(--hdr-col, #ffff55); text-shadow: 1px 1px 0 #1f1f1f; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.sub { font-size: 8.5px; font-weight: 700; color: var(--sub-col, #ffffff); text-shadow: 1px 1px 0 #1f1f1f; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-top: 1px; }
`;

class McAdvancementToast extends HTMLElement {
  constructor() {
    super();
    this._state = { ...DEFAULT_STATE };
    this._initialData = {};
    this._currentStep = 0;
    this._schedule = [];
    this._renderCharacteristics = { resolution: { width: 1920, height: 1080 }, frameRate: 30 };
    this._elements = {};

    const root = this.attachShadow({ mode: "open" });
    const style = document.createElement("style");
    style.textContent = STYLE_TEXT;

    const scene = document.createElement("div");
    scene.className = "scene";
    scene.innerHTML = `<div class="toast-wrap" id="wrap"><div class="icon-box" id="icon"></div><div class="text-col"><div class="hdr" id="hdr"></div><div class="sub" id="sub"></div></div></div>`;

    root.append(style, scene);
    this._scene = scene;
    this._root = root;
  }

  async load(params) {
    this._initialData = { ...(params?.data || {}) };
    this._state = { ...DEFAULT_STATE, ...this._initialData };
    if (params?.renderCharacteristics) {
      this._renderCharacteristics = params.renderCharacteristics;
    }
    this._schedule = [];
    this._currentStep = 1;

    if (typeof document !== "undefined" && document.fonts && document.fonts.load) {
      await Promise.all(
        PRELOAD_FONTS.map((f) => document.fonts.load(f).catch(() => undefined))
      );
    }

    this._applyState();
    this._setFrame(0);
    return { statusCode: 200 };
  }

  async dispose() {
    if (this._scene && this._scene.parentNode) {
      this._scene.remove();
    }
    this._elements = {};
    return { statusCode: 200 };
  }

  async playAction(params) {
    this._currentStep = params?.goto ?? 1;
    this._setFrame(params?.skipAnimation ? INTRO_SECONDS : 0);
    return { statusCode: 200, currentStep: this._currentStep };
  }

  async stopAction(params) {
    this._currentStep = 0;
    this._setFrame(params?.skipAnimation ? -OUTRO_SECONDS : -0.001);
    return { statusCode: 200 };
  }

  async updateAction(params) {
    this._state = { ...this._state, ...(params?.data || {}) };
    this._applyState();
    const hasScheduleUpdate = this._schedule.some((e) => e?.action?.type === "updateAction");
    if (!hasScheduleUpdate) {
      this._initialData = { ...this._initialData, ...(params?.data || {}) };
    }
    return { statusCode: 200 };
  }

  async customAction(params) {
    return { statusCode: 200 };
  }

  async setActionsSchedule(payload) {
    this._schedule = (payload?.schedule || []).slice().sort((a, b) => a.timestamp - b.timestamp);
    return { statusCode: 200 };
  }

  async goToTime(payload) {
    const timestamp = payload?.timestamp ?? 0;
    this._state = { ...DEFAULT_STATE, ...this._initialData };
    this._currentStep = 1;

    let lastPlayTimestamp = 0;
    let lastStopTimestamp = null;
    let hasExplicitPlay = false;

    for (const event of this._schedule) {
      if (event.timestamp > timestamp) break;
      const type = event?.action?.type;
      const params = event?.action?.params;
      if (type === "updateAction") {
        this._state = { ...this._state, ...(params?.data || {}) };
      } else if (type === "playAction") {
        hasExplicitPlay = true;
        lastPlayTimestamp = event.timestamp;
        lastStopTimestamp = null;
        this._currentStep = 1;
      } else if (type === "stopAction") {
        lastStopTimestamp = event.timestamp;
        this._currentStep = 0;
      }
    }

    this._applyState();

    if (lastStopTimestamp !== null) {
      const elapsed = Math.max(0, (timestamp - lastStopTimestamp) / 1000);
      const outTime = -Math.min(elapsed, OUTRO_SECONDS) - 1e-6;
      this._setFrame(outTime, timestamp / 1000);
    } else if (hasExplicitPlay) {
      const elapsed = Math.max(0, (timestamp - lastPlayTimestamp) / 1000);
      this._setFrame(elapsed, timestamp / 1000);
    } else {
      this._setFrame(timestamp / 1000, timestamp / 1000);
    }
    return { statusCode: 200 };
  }

  _applyState() {
    const s = this._state;
    const r = this._root;
    
const ICONS = {'diamond': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="6" y="2" width="4" height="1" fill="#185c6b"/><rect x="4" y="3" width="2" height="1" fill="#185c6b"/><rect x="10" y="3" width="2" height="1" fill="#185c6b"/><rect x="6" y="3" width="4" height="1" fill="#8ef7ff"/><rect x="3" y="4" width="1" height="6" fill="#185c6b"/><rect x="12" y="4" width="1" height="6" fill="#185c6b"/><rect x="4" y="4" width="8" height="6" fill="#2ce8f5"/><rect x="5" y="4" width="3" height="3" fill="#ffffff"/><rect x="7" y="7" width="4" height="4" fill="#0ea5e9"/><rect x="4" y="10" width="8" height="2" fill="#2ce8f5"/><rect x="5" y="12" width="6" height="1" fill="#0ea5e9"/><rect x="6" y="13" width="4" height="1" fill="#185c6b"/></svg>', 'sword': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="11" y="2" width="3" height="3" fill="#2ce8f5"/><rect x="9" y="4" width="3" height="3" fill="#2ce8f5"/><rect x="7" y="6" width="3" height="3" fill="#8ef7ff"/><rect x="5" y="8" width="3" height="3" fill="#0ea5e9"/><rect x="3" y="7" width="2" height="2" fill="#185c6b"/><rect x="7" y="11" width="2" height="2" fill="#185c6b"/><rect x="4" y="9" width="3" height="3" fill="#185c6b"/><rect x="2" y="12" width="2" height="2" fill="#7c4d25"/></svg>', 'emerald': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="5" y="2" width="6" height="1" fill="#065f46"/><rect x="4" y="3" width="8" height="10" fill="#10b981"/><rect x="5" y="4" width="4" height="4" fill="#6ee7b7"/><rect x="7" y="8" width="4" height="4" fill="#059669"/><rect x="5" y="13" width="6" height="1" fill="#065f46"/></svg>', 'gold': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="4" y="4" width="8" height="8" fill="#facc15"/><rect x="5" y="5" width="4" height="3" fill="#fef08a"/><rect x="7" y="8" width="4" height="3" fill="#ca8a04"/><rect x="3" y="5" width="1" height="6" fill="#713f12"/><rect x="12" y="5" width="1" height="6" fill="#713f12"/></svg>', 'creeper': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="2" y="2" width="12" height="12" fill="#22c55e"/><rect x="4" y="4" width="3" height="3" fill="#111827"/><rect x="9" y="4" width="3" height="3" fill="#111827"/><rect x="6" y="7" width="4" height="3" fill="#111827"/><rect x="5" y="9" width="2" height="4" fill="#111827"/><rect x="9" y="9" width="2" height="4" fill="#111827"/></svg>', 'totem': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="5" y="2" width="6" height="5" fill="#facc15"/><rect x="3" y="6" width="10" height="3" fill="#eab308"/><rect x="5" y="7" width="6" height="7" fill="#facc15"/><rect x="6" y="4" width="1" height="1" fill="#10b981"/><rect x="9" y="4" width="1" height="1" fill="#10b981"/></svg>', 'nether_star': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="7" y="1" width="2" height="14" fill="#fef08a"/><rect x="1" y="7" width="14" height="2" fill="#fef08a"/><rect x="4" y="4" width="8" height="8" fill="#ffffff"/><rect x="6" y="6" width="4" height="4" fill="#a855f7"/></svg>', 'skull': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="3" y="2" width="10" height="9" fill="#e2e8f0"/><rect x="4" y="5" width="3" height="3" fill="#0f172a"/><rect x="9" y="5" width="3" height="3" fill="#0f172a"/><rect x="7" y="8" width="2" height="2" fill="#475569"/><rect x="4" y="11" width="8" height="3" fill="#cbd5e1"/></svg>'};
const wrap = r.getElementById("wrap");
const hdr = r.getElementById("hdr");
const sub = r.getElementById("sub");
const icon = r.getElementById("icon");
hdr.textContent = s.heading;
sub.textContent = s.subtext;
const tierCol = s.tier === "challenge" ? "#ff55ff" : s.headerColor;
this.style.setProperty("--hdr-col", tierCol);
this.style.setProperty("--sub-col", s.subColor);
this.style.setProperty("--box-bg", s.boxBgColor);
wrap.className = "toast-wrap" + (s.tier === "challenge" ? " challenge" : "");
if (s.customIcon && s.customIcon.trim()) {
  icon.innerHTML = `<img src="${escapeHtml(s.customIcon)}" alt="" />`;
} else {
  icon.innerHTML = ICONS[s.iconPreset] || ICONS.diamond;
}

  }

  _setFrame(seconds, absSeconds = seconds) {
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    
const wrap = r.getElementById("wrap");
let p = 1;
if (seconds < 0) {
  p = 1 - easeInCubic(clamp(-seconds / OUTRO_SECONDS, 0, 1));
} else if (seconds < INTRO_SECONDS) {
  p = easeOutCubic(clamp(seconds / INTRO_SECONDS, 0, 1));
}
if (p <= 0.001) { scene.style.opacity = "0"; return; }
scene.style.opacity = "1";
const sc = Number(s.scale || 3.5);
const ox = Number(s.offsetX || 36);
const oy = Number(s.offsetY || 36);
const fromRight = s.corner === "tr" || s.corner === "br";
const isTop = s.corner === "tr" || s.corner === "tl";
wrap.style.top = isTop ? oy + "px" : "auto";
wrap.style.bottom = isTop ? "auto" : oy + "px";
wrap.style.right = fromRight ? ox + "px" : "auto";
wrap.style.left = fromRight ? "auto" : ox + "px";
wrap.style.transformOrigin = (isTop ? "top " : "bottom ") + (fromRight ? "right" : "left");
const slidePx = (fromRight ? 1 : -1) * (1 - p) * 220;
wrap.style.transform = `translate3d(${slidePx.toFixed(1)}px, 0, 0) scale(${sc})`;
wrap.style.opacity = String(clamp(p * 1.4, 0, 1));

  }
}

export default McAdvancementToast;
