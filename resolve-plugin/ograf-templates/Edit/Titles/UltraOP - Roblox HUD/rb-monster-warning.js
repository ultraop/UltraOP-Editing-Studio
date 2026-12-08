// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {
  "badge": "DANGER",
  "heading": "MONSTER NEARBY!",
  "subtext": "Hide Immediately \u2014 Entity Approaching",
  "customIcon": "",
  "accentColor": "#dc2626",
  "cardBg": "#450a0a",
  "position": "top",
  "bounceStrength": 1.0
};
const INTRO_SECONDS = 0.380;
const OUTRO_SECONDS = 0.320;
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
.card{position:absolute;display:flex;align-items:center;gap:18px;padding:16px 28px;border-radius:22px;border:3px solid var(--acc,#22c55e);box-shadow:0 16px 40px rgba(0,0,0,0.55), inset 0 2px 0 rgba(255,255,255,0.28);min-width:440px;max-width:860px;}
.badge{padding:6px 14px;border-radius:12px;background:var(--acc,#22c55e);color:#09090b;font-weight:900;font-size:15px;letter-spacing:1px;text-transform:uppercase;display:inline-block;margin-bottom:4px;}
.ttl{font-size:32px;font-weight:900;color:#fff;text-shadow:0 3px 0 rgba(0,0,0,0.45);line-height:1.1;}
.sub{font-size:18px;font-weight:700;color:#e2e8f0;margin-top:3px;}
.ava{width:64px;height:64px;border-radius:16px;background:rgba(255,255,255,0.12);border:2px solid rgba(255,255,255,0.28);display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:900;color:var(--acc);overflow:hidden;flex-shrink:0;}
.ava img{width:100%;height:100%;object-fit:contain;}`;

class RbFeatureBanner extends HTMLElement {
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
    scene.innerHTML = `<div class="card" id="card"><div class="ava" id="ava">★</div><div><div class="badge" id="badge"></div><div class="ttl" id="ttl"></div><div class="sub" id="sub"></div></div></div>`;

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
    const card=r.getElementById("card"); card.style.background=`linear-gradient(135deg, ${s.cardBg}, #090d16)`;
this.style.setProperty("--acc", s.accentColor);
r.getElementById("badge").textContent=s.badge;
r.getElementById("ttl").textContent=s.heading;
r.getElementById("sub").textContent=s.subtext;
const ava=r.getElementById("ava");
ava.innerHTML=(s.customIcon&&s.customIcon.trim())?`<img src="${escapeHtml(s.customIcon)}" alt=""/>`:"★";
card.style.top=s.position==="top"?"48px":(s.position==="center"?"50%":"auto");
card.style.bottom=s.position==="bottom"?"72px":"auto";
  }

  _setFrame(seconds, absSeconds = seconds) {
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutBack(clamp(seconds/INTRO_SECONDS,0,1), 1.7*s.bounceStrength);
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const card=r.getElementById("card");
card.style.opacity=String(clamp(p,0,1));
const yBase=s.position==="center"?"-50%":"0px";
card.style.transform=`translate3d(0,calc(${yBase} + ${((1-p)*28).toFixed(1)}px),0) scale(${(0.75+0.25*p).toFixed(3)})`;
  }
}

export default RbFeatureBanner;
