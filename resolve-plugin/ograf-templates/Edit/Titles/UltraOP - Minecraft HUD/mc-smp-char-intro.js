// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {
  "heading": "ULTRAOP",
  "subtitle": "Architect of the Winter Keep \u2022 Allies: 4",
  "iconPreset": "diamond",
  "customImage": "",
  "accentColor": "#38bdf8",
  "panelColor": "#0f172a",
  "position": "bottom"
};
const INTRO_SECONDS = 0.420;
const OUTRO_SECONDS = 0.380;
const DEFAULT_DURATION = 4.800;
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


const STYLE_TEXT = `:host{position:absolute;inset:0;display:block;pointer-events:none;font-family:"Monocraft","Courier New",monospace;}
.scene{position:absolute;inset:0;opacity:0;display:flex;justify-content:center;}
.card{position:absolute;display:flex;align-items:center;gap:20px;padding:18px 28px;border:4px solid #000;box-shadow:inset 0 0 0 3px var(--acc,#38bdf8), 0 14px 36px rgba(0,0,0,0.65);min-width:520px;max-width:960px;}
.ico{width:64px;height:64px;flex-shrink:0;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,0.45);border:2px solid #555;}
.ico svg,.ico img{width:52px;height:52px;image-rendering:pixelated;object-fit:contain;}
.ttl{font-size:30px;font-weight:800;color:var(--acc,#38bdf8);text-shadow:3px 3px 0 #111;letter-spacing:1px;}
.sub{font-size:20px;font-weight:700;color:#fff;text-shadow:2px 2px 0 #111;margin-top:4px;}`;

class McFeatureCard extends HTMLElement {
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
    scene.innerHTML = `<div class="card" id="card"><div class="ico" id="ico"></div><div><div class="ttl" id="ttl"></div><div class="sub" id="sub"></div></div></div>`;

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
    const ICONS={'diamond': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="6" y="2" width="4" height="1" fill="#185c6b"/><rect x="4" y="3" width="2" height="1" fill="#185c6b"/><rect x="10" y="3" width="2" height="1" fill="#185c6b"/><rect x="6" y="3" width="4" height="1" fill="#8ef7ff"/><rect x="3" y="4" width="1" height="6" fill="#185c6b"/><rect x="12" y="4" width="1" height="6" fill="#185c6b"/><rect x="4" y="4" width="8" height="6" fill="#2ce8f5"/><rect x="5" y="4" width="3" height="3" fill="#ffffff"/><rect x="7" y="7" width="4" height="4" fill="#0ea5e9"/><rect x="4" y="10" width="8" height="2" fill="#2ce8f5"/><rect x="5" y="12" width="6" height="1" fill="#0ea5e9"/><rect x="6" y="13" width="4" height="1" fill="#185c6b"/></svg>', 'sword': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="11" y="2" width="3" height="3" fill="#2ce8f5"/><rect x="9" y="4" width="3" height="3" fill="#2ce8f5"/><rect x="7" y="6" width="3" height="3" fill="#8ef7ff"/><rect x="5" y="8" width="3" height="3" fill="#0ea5e9"/><rect x="3" y="7" width="2" height="2" fill="#185c6b"/><rect x="7" y="11" width="2" height="2" fill="#185c6b"/><rect x="4" y="9" width="3" height="3" fill="#185c6b"/><rect x="2" y="12" width="2" height="2" fill="#7c4d25"/></svg>', 'emerald': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="5" y="2" width="6" height="1" fill="#065f46"/><rect x="4" y="3" width="8" height="10" fill="#10b981"/><rect x="5" y="4" width="4" height="4" fill="#6ee7b7"/><rect x="7" y="8" width="4" height="4" fill="#059669"/><rect x="5" y="13" width="6" height="1" fill="#065f46"/></svg>', 'gold': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="4" y="4" width="8" height="8" fill="#facc15"/><rect x="5" y="5" width="4" height="3" fill="#fef08a"/><rect x="7" y="8" width="4" height="3" fill="#ca8a04"/><rect x="3" y="5" width="1" height="6" fill="#713f12"/><rect x="12" y="5" width="1" height="6" fill="#713f12"/></svg>', 'creeper': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="2" y="2" width="12" height="12" fill="#22c55e"/><rect x="4" y="4" width="3" height="3" fill="#111827"/><rect x="9" y="4" width="3" height="3" fill="#111827"/><rect x="6" y="7" width="4" height="3" fill="#111827"/><rect x="5" y="9" width="2" height="4" fill="#111827"/><rect x="9" y="9" width="2" height="4" fill="#111827"/></svg>', 'totem': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="5" y="2" width="6" height="5" fill="#facc15"/><rect x="3" y="6" width="10" height="3" fill="#eab308"/><rect x="5" y="7" width="6" height="7" fill="#facc15"/><rect x="6" y="4" width="1" height="1" fill="#10b981"/><rect x="9" y="4" width="1" height="1" fill="#10b981"/></svg>', 'nether_star': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="7" y="1" width="2" height="14" fill="#fef08a"/><rect x="1" y="7" width="14" height="2" fill="#fef08a"/><rect x="4" y="4" width="8" height="8" fill="#ffffff"/><rect x="6" y="6" width="4" height="4" fill="#a855f7"/></svg>', 'skull': '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="3" y="2" width="10" height="9" fill="#e2e8f0"/><rect x="4" y="5" width="3" height="3" fill="#0f172a"/><rect x="9" y="5" width="3" height="3" fill="#0f172a"/><rect x="7" y="8" width="2" height="2" fill="#475569"/><rect x="4" y="11" width="8" height="3" fill="#cbd5e1"/></svg>'};
const card=r.getElementById("card"); card.style.background=s.panelColor;
this.style.setProperty("--acc", s.accentColor);
r.getElementById("ttl").textContent=s.heading; r.getElementById("sub").textContent=s.subtitle;
const ico=r.getElementById("ico");
ico.innerHTML = (s.customImage && s.customImage.trim()) ? `<img src="${escapeHtml(s.customImage)}" alt=""/>` : (ICONS[s.iconPreset] || ICONS.diamond);
card.style.top = s.position==="top"?"64px":(s.position==="center"?"50%":"auto");
card.style.bottom = s.position==="bottom"?"76px":"auto";
  }

  _setFrame(seconds, absSeconds = seconds) {
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutBack(clamp(seconds/INTRO_SECONDS,0,1));
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const card=r.getElementById("card");
card.style.opacity=String(clamp(p,0,1));
const yBase = s.position==="center" ? "-50%" : "0px";
card.style.transform=`translate3d(0, calc(${yBase} + ${((1-p)*28).toFixed(1)}px), 0) scale(${(0.88+0.12*p).toFixed(3)})`;
  }
}

export default McFeatureCard;
