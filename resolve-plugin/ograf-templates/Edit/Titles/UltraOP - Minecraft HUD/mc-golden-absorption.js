// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {
  "label": "LIFESTEAL SMP",
  "startHearts": 10,
  "endHearts": 14,
  "maxHearts": 14,
  "hardcore": false,
  "heartColor": "#facc15",
  "goldColor": "#facc15",
  "scale": 4.2,
  "posY": 95
};
const INTRO_SECONDS = 0.350;
const OUTRO_SECONDS = 0.350;
const DEFAULT_DURATION = 4.500;
const PRELOAD_FONTS = ["700 32px \"Segoe UI\"", "800 40px \"Arial\""];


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
:host { position: absolute; inset: 0; display: block; pointer-events: none; font-family: "Monocraft", "Consolas", "Courier New", monospace; }
.scene { position: absolute; inset: 0; opacity: 0; display: flex; justify-content: center; }
.hud { position: absolute; display: flex; flex-direction: column; align-items: center; gap: 18px; }
.lbl { font-size: 28px; font-weight: 900; color: #ffffff; text-shadow: 3px 3px 0 #111111, -1px -1px 0 #111111; -webkit-text-stroke: 1px #111111; letter-spacing: 1.5px; }
.row { display: flex; gap: 3px; image-rendering: pixelated; transform-origin: top center; }
.heart { width: 11px; height: 11px; transform-origin: center; }
`;

class McHeartsHud extends HTMLElement {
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
    scene.innerHTML = `<div class="hud" id="hud"><div class="lbl" id="lbl"></div><div class="row" id="row"></div></div>`;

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
    
r.getElementById("lbl").textContent = s.label || "";
r.getElementById("hud").style.bottom = s.posY + "px";

  }

  _setFrame(seconds, absSeconds = seconds) {
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    
const hud = r.getElementById("hud");
const row = r.getElementById("row");
let vis = 1;
if (seconds < 0) vis = 1 - easeInCubic(clamp(-seconds / OUTRO_SECONDS, 0, 1));
else if (seconds < 0.35) vis = easeOutBack(clamp(seconds / 0.35, 0, 1));
if (vis <= 0.001) { scene.style.opacity = "0"; return; }
scene.style.opacity = "1";

const changeT = clamp((seconds - 0.8) / 0.9, 0, 1);
const curHP = Math.round(lerp(s.startHearts, s.endHearts, easeOutCubic(changeT)));
const maxH = Math.max(1, Math.min(20, Math.round(s.maxHearts)));
const isLow = curHP <= 3 && curHP > 0;

let heartsHtml = "";
for (let i = 0; i < maxH; i++) {
  const filled = i < curHP;
  const col = !filled ? "#2b2b2b" : (i >= 10 ? s.goldColor : s.heartColor);
  const pulseY = isLow ? Math.sin(absSeconds * 18 + i * 1.4) * 1.4 : 0;
  const eyes = s.hardcore && filled ? '<rect x="3" y="3" width="1" height="1" fill="#111"/><rect x="5" y="3" width="1" height="1" fill="#111"/>' : '<rect x="2" y="2" width="1" height="1" fill="#ffffff" opacity="0.8"/>';
  heartsHtml += `<svg class="heart" style="transform: translateY(${pulseY.toFixed(1)}px)" viewBox="0 0 9 9" shape-rendering="crispEdges">
    <path d="M1 1h2v1h1v1h1V2h1V1h2v1h1v3H8v1H7v1H6v1H5v1H4V8H3V7H2V6H1V5H0V2h1V1z" fill="#000"/>
    <path d="M1 2h2v1h1v1h1V3h1V2h2v3H7v1H6v1H5v1H4V7H3V6H2V5H1V2z" fill="${col}"/>
    ${eyes}
  </svg>`;
}
row.innerHTML = heartsHtml;
hud.style.opacity = String(clamp(vis, 0, 1));
row.style.transform = `scale(${(s.scale * (0.85 + 0.15 * vis)).toFixed(3)})`;

  }
}

export default McHeartsHud;
