// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {
  "stageStart": 41,
  "stageEnd": 42,
  "totalStages": 100,
  "labelPrefix": "STAGE",
  "primaryColor": "#22c55e",
  "bgColor": "#111827e6",
  "topOffset": 32
};
const INTRO_SECONDS = 0.350;
const OUTRO_SECONDS = 0.300;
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


const STYLE_TEXT = `:host{position:absolute;inset:0;display:block;pointer-events:none;font-family:"Fredoka","Montserrat","Segoe UI",sans-serif;}
.scene{position:absolute;inset:0;opacity:0;display:flex;justify-content:center;}
.pill{position:absolute;display:flex;align-items:center;gap:16px;padding:10px 26px;border-radius:999px;border:3px solid rgba(255,255,255,0.22);box-shadow:0 12px 30px rgba(0,0,0,0.45);color:#fff;}
.arrow{width:32px;height:32px;border-radius:50%;background:rgba(255,255,255,0.12);display:flex;align-items:center;justify-content:center;font-weight:900;font-size:20px;}
.mid{display:flex;flex-direction:column;align-items:center;min-width:190px;}
.txt{font-size:28px;font-weight:800;letter-spacing:0.5px;text-shadow:0 3px 0 rgba(0,0,0,0.4);}
.bar{width:100%;height:7px;background:rgba(255,255,255,0.16);border-radius:99px;margin-top:4px;overflow:hidden;}
.fill{height:100%;background:var(--acc,#22c55e);border-radius:99px;}`;

class RbObbyStage extends HTMLElement {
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
    scene.innerHTML = `<div class="pill" id="pill"><div class="arrow">&lt;</div><div class="mid"><div class="txt" id="txt"></div><div class="bar"><div class="fill" id="fill"></div></div></div><div class="arrow">&gt;</div></div>`;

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
    r.getElementById("pill").style.background=s.bgColor;
r.getElementById("pill").style.top=s.topOffset+"px";
this.style.setProperty("--acc", s.primaryColor);
  }

  _setFrame(seconds, absSeconds = seconds) {
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutBack(clamp(seconds/INTRO_SECONDS,0,1));
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const pill=r.getElementById("pill");
const bumpT = clamp((seconds-0.7)/0.35, 0, 1);
const curStage = Math.round(lerp(s.stageStart, s.stageEnd, easeOutCubic(bumpT)));
const bumpScale = 1 + Math.sin(bumpT * Math.PI) * 0.12;
r.getElementById("txt").textContent = `${s.labelPrefix} ${curStage} / ${s.totalStages}`;
r.getElementById("fill").style.width = clamp((curStage / Math.max(1, s.totalStages))*100, 0, 100).toFixed(1) + "%";
pill.style.opacity=String(clamp(p,0,1));
pill.style.transform=`translate3d(0,${((1-p)*-32).toFixed(1)}px,0) scale(${(p*bumpScale).toFixed(3)})`;
  }
}

export default RbObbyStage;
