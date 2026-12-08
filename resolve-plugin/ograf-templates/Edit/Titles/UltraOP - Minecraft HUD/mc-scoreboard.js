// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {
  "serverTitle": "ULTRAOP SMP",
  "line1": "Day: 14",
  "line2": "Kills: 8",
  "line3": "Hearts: 12",
  "line4": "Rank: Champion",
  "footer": "play.ultraop.gg",
  "titleColor": "#ffff55",
  "scoreColor": "#ff5555",
  "bgColor": "#00000099"
};
const INTRO_SECONDS = 0.350;
const OUTRO_SECONDS = 0.350;
const DEFAULT_DURATION = 6.000;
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
.scene{position:absolute;inset:0;opacity:0;}
.board{position:absolute;right:24px;top:50%;min-width:290px;background:rgba(0,0,0,0.6);padding:10px 14px;color:#fff;text-shadow:2px 2px 0 #1f1f1f;}
.hdr{text-align:center;font-weight:800;font-size:22px;margin-bottom:8px;}
.row{display:flex;justify-content:space-between;gap:24px;font-size:19px;font-weight:700;padding:3px 0;}
.ftr{margin-top:8px;text-align:center;font-size:17px;color:#ffff55;font-weight:700;}`;

class McScoreboard extends HTMLElement {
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
    scene.innerHTML = `<div class="board" id="board"><div class="hdr" id="hdr"></div><div id="rows"></div><div class="ftr" id="ftr"></div></div>`;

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
    const b=r.getElementById("board"); b.style.background=s.bgColor;
const hdr=r.getElementById("hdr"); hdr.textContent=s.serverTitle; hdr.style.color=s.titleColor;
r.getElementById("ftr").textContent=s.footer;
const lines=[s.line1,s.line2,s.line3,s.line4].filter(Boolean);
r.getElementById("rows").innerHTML=lines.map((ln,i)=>`<div class="row"><span>${escapeHtml(ln)}</span><span style="color:${s.scoreColor}">${lines.length-i}</span></div>`).join("");
  }

  _setFrame(seconds, absSeconds = seconds) {
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutCubic(clamp(seconds/INTRO_SECONDS,0,1));
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const b=r.getElementById("board"); b.style.opacity=String(p);
b.style.transform=`translate3d(${((1-p)*120).toFixed(1)}px,-50%,0)`;
  }
}

export default McScoreboard;
