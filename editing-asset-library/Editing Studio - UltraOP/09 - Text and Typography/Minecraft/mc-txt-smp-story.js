// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {
  "text": "THE FALL OF L'MANBERG",
  "subtext": "",
  "colorTop": "#fef3c7",
  "colorBottom": "#f59e0b",
  "outlineColor": "#111827",
  "fontSize": 92,
  "letterSpacing": 3,
  "animSpeed": 1.0,
  "posY": 50
};
const INTRO_SECONDS = 0.500;
const OUTRO_SECONDS = 0.350;
const DEFAULT_DURATION = 4.000;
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
:host { position: absolute; inset: 0; display: block; pointer-events: none; font-family: "Monocraft", "Courier New", monospace; }
.scene { position: absolute; inset: 0; opacity: 0; }
.stage { position: absolute; left: 50%; transform: translate(-50%, -50%); text-align: center; width: 88%; }
.main-line {
  display: inline-flex; flex-wrap: wrap; justify-content: center; font-weight: 900; line-height: 1.08;
  filter: drop-shadow(0 8px 0 var(--shd)) drop-shadow(0 18px 30px rgba(0,0,0,0.55));
}
.glyph {
  display: inline-block;
  background: linear-gradient(180deg, var(--c1) 0%, var(--c2) 100%);
  -webkit-background-clip: text; color: transparent;
  -webkit-text-stroke: 2px var(--shd);
}
.sub-line { font-size: 26px; font-weight: 700; color: #f8fafc; margin-top: 12px; text-shadow: 0 3px 10px rgba(0,0,0,0.8); letter-spacing: 2px; }
`;

class UltraOpTypography extends HTMLElement {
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
    scene.innerHTML = `<div class="stage" id="stage"><div class="main-line" id="line"></div><div class="sub-line" id="sub"></div></div>`;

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
    
const st=r.getElementById("stage"); st.style.top=s.posY+"%";
this.style.setProperty("--c1", s.colorTop);
this.style.setProperty("--c2", s.colorBottom);
this.style.setProperty("--shd", s.outlineColor);
const line=r.getElementById("line");
line.style.fontSize=s.fontSize+"px"; line.style.letterSpacing=s.letterSpacing+"px";
const tokens = "cinematic_letter"==="word_slam" ? (s.text||"").split(/\s+/) : Array.from(s.text||"");
line.innerHTML = tokens.map((ch, idx) => `<span class="glyph" data-i="${idx}">${ch===" "?"&nbsp;":escapeHtml(ch)}</span>${"cinematic_letter"==="word_slam"?"&nbsp;":""}`).join("");
const sub=r.getElementById("sub"); sub.textContent=s.subtext||""; sub.style.display=s.subtext?"block":"none";

  }

  _setFrame(seconds, absSeconds = seconds) {
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    
let outP=1;
if(seconds<0) outP=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1));
if(outP<=0.001){scene.style.opacity="0";return;}
scene.style.opacity=String(outP);
const glyphs = r.querySelectorAll(".glyph");
const spd = Number(s.animSpeed || 1.0);
const tSec = Math.max(0, seconds) * spd;
glyphs.forEach((el, i) => {
  const delay = i * 0.045;
  const p = easeOutBack(clamp((tSec - delay) / 0.32, 0, 1), 1.6);
  if ("cinematic_letter" === "typewriter") {
    el.style.opacity = tSec >= i * 0.055 ? "1" : "0";
    el.style.transform = "none";
  } else if ("cinematic_letter" === "horror_shake" || "cinematic_letter" === "glitch_txt") {
    const jx = (seededRand(Math.floor(absSeconds*24), i*2)-0.5) * 6;
    const jy = (seededRand(Math.floor(absSeconds*24), i*2+1)-0.5) * 6;
    el.style.opacity = String(clamp(p, 0, 1));
    el.style.transform = `translate3d(${jx.toFixed(1)}px, ${jy.toFixed(1)}px, 0) scale(${(0.6 + 0.4*p).toFixed(3)})`;
  } else {
    el.style.opacity = String(clamp(p, 0, 1));
    el.style.transform = `translate3d(0, ${(1-p)*36}px, 0) scale(${p.toFixed(3)})`;
  }
});

  }
}

export default UltraOpTypography;
