// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {
  "captionText": "ULTRAOP: Guard the Nether Portal!",
  "highlightColor": "#38bdf8",
  "baseColor": "#f8fafc",
  "bgColor": "#090d16dd",
  "fontSize": 52,
  "wordsPerSec": 3.2,
  "posY": 115,
  "maxWidthPx": 1280
};
const INTRO_SECONDS = 0.160;
const OUTRO_SECONDS = 0.200;
const DEFAULT_DURATION = 3.500;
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
:host { position: absolute; inset: 0; display: block; pointer-events: none; font-family: "Montserrat", "Segoe UI", sans-serif; }
.scene { position: absolute; inset: 0; opacity: 0; display: flex; justify-content: center; }
.sub-wrap {
  position: absolute; display: flex; flex-wrap: wrap; justify-content: center; align-items: center;
  gap: 10px 14px; padding: 12px 24px; border-radius: 16px;
  text-align: center; line-height: 1.25;
}
.w {
  display: inline-block; font-weight: 900;
  text-shadow: 0 4px 0 #09090b, 0 8px 18px rgba(0,0,0,0.8);
  -webkit-text-stroke: 0px transparent;
  padding: 2px 6px; border-radius: 8px;
}
`;

class UltraOpSubtitle extends HTMLElement {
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
    scene.innerHTML = `<div class="sub-wrap" id="wrap"></div>`;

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
    
const wrap=r.getElementById("wrap");
wrap.style.background=s.bgColor;
wrap.style.bottom=s.posY+"px";
wrap.style.maxWidth=s.maxWidthPx+"px";
wrap.style.fontSize=s.fontSize+"px";
const words=(s.captionText||"").trim().split(/\s+/).filter(Boolean);
wrap.innerHTML=words.map((w,i)=>`<span class="w" data-i="${i}">${escapeHtml(w)}</span>`).join("");

  }

  _setFrame(seconds, absSeconds = seconds) {
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    
let vis=1;
if(seconds<0) vis=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1));
else if(seconds<0.14) vis=easeOutBack(clamp(seconds/0.14,0,1), 1.4);
if(vis<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const wrap=r.getElementById("wrap"); wrap.style.opacity=String(clamp(vis,0,1));
const spans=r.querySelectorAll(".w");
const total=Math.max(1, spans.length);
const activeFloat = Math.max(0, seconds) * Number(s.wordsPerSec || 3.2);
const activeIdx = Math.min(total - 1, Math.floor(activeFloat));
spans.forEach((sp, i) => {
  const isActive = i === activeIdx;
  const isPast = i < activeIdx;
  const localT = clamp(activeFloat - i, 0, 1);
  if ("speaker" === "type") {
    sp.style.opacity = i <= activeIdx ? "1" : "0";
    sp.style.color = isActive ? s.highlightColor : s.baseColor;
    sp.style.transform = "none";
  } else {
    sp.style.opacity = "1";
    sp.style.color = (isActive || (("speaker" === "karaoke") && isPast)) ? s.highlightColor : s.baseColor;
    sp.style.background = ("speaker" === "pill_hl" && isActive) ? "rgba(255,255,255,0.18)" : "transparent";
    const pop = isActive ? 1 + Math.sin(clamp(localT * 2, 0, 1) * Math.PI) * 0.16 : 1;
    const jx = "speaker" === "horror" ? (seededRand(Math.floor(absSeconds*24), i)-0.5)*5 : 0;
    sp.style.transform = `translate3d(${jx.toFixed(1)}px, 0, 0) scale(${pop.toFixed(3)})`;
  }
});

  }
}

export default UltraOpSubtitle;
