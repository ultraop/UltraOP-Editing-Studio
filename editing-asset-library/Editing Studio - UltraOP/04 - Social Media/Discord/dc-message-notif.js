// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {
  "badge": "DISCORD",
  "title": "UltraOP",
  "subtitle": "@everyone New SMP Episode is LIVE in #announcements!",
  "ctaBefore": "#general \u2022 Today at 8:00 PM",
  "ctaAfter": "View",
  "avatarImage": "",
  "cardBg": "#313338",
  "accentColor": "#5865f2",
  "secondaryColor": "#23a55a",
  "position": "tr",
  "scale": 1.0
};
const INTRO_SECONDS = 0.420;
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
:host { position: absolute; inset: 0; display: block; pointer-events: none; font-family: "Inter", "Segoe UI", sans-serif; }
.scene { position: absolute; inset: 0; opacity: 0; }
.soc-card {
  position: absolute; display: flex; align-items: center; gap: 15px; padding: 14px 20px;
  border-radius: 8px;
  box-shadow: 0 18px 42px rgba(0,0,0,0.5);
  border-left: 4px solid var(--acc);
  min-width: 420px; max-width: 760px; color: #f8fafc;
}
.ava {
  position: relative; width: 52px; height: 52px; border-radius: 14px;
  background: linear-gradient(135deg, var(--acc), var(--sec));
  display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 22px; color: #fff; flex-shrink: 0;
  box-shadow: none;
}
.ava img { width: 100%; height: 100%; border-radius: inherit; object-fit: cover; }
.dot { position: absolute; bottom: -2px; right: -2px; width: 14px; height: 14px; border-radius: 50%; background: #23a55a; border: 3px solid #2b2d31; display: block; }
.body { flex: 1; min-width: 0; }
.top-line { display: flex; align-items: center; gap: 8px; }
.badge { padding: 2px 8px; border-radius: 6px; background: var(--acc); color: #ffffff; font-size: 11px; font-weight: 900; letter-spacing: 0.7px; }
.ttl { font-size: 20px; font-weight: 800; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.sub { font-size: 14px; opacity: 0.82; margin-top: 3px; line-height: 1.3; }
.cta-wrap { position: relative; flex-shrink: 0; }
.cta { padding: 9px 18px; border-radius: 10px; font-weight: 800; font-size: 14px; background: var(--acc); color: #ffffff; }
.cur { position: absolute; width: 22px; height: 22px; top: 14px; left: 32px; }
`;

class PlatformSocialCard extends HTMLElement {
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
    scene.innerHTML = `<div class="soc-card" id="card"><div class="ava" id="ava"><span id="ini">U</span><div class="dot"></div></div><div class="body"><div class="top-line"><span class="badge" id="badge"></span><span class="ttl" id="ttl"></span></div><div class="sub" id="sub"></div></div><div class="cta-wrap"><div class="cta" id="cta"></div><div class="cur" id="cur"><svg width="26" height="26" viewBox="0 0 24 24" fill="none"><path d="M5 3L19 12.5L12.2 14.1L9.2 20.5L5 3Z" fill="#ffffff" stroke="#0f172a" stroke-width="2" stroke-linejoin="round"/></svg></div></div></div>`;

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
    
const card=r.getElementById("card"); card.style.background=s.cardBg;
card.style.color = s.cardBg === "#ffffff" ? "#0f172a" : "#f8fafc";
this.style.setProperty("--acc", s.accentColor);
this.style.setProperty("--sec", s.secondaryColor);
r.getElementById("badge").textContent=s.badge;
r.getElementById("ttl").textContent=s.title;
r.getElementById("sub").textContent=s.subtitle;
const ava=r.getElementById("ava");
if(s.avatarImage&&s.avatarImage.trim()){ ava.innerHTML=`<img src="${escapeHtml(s.avatarImage)}" alt=""/><div class="dot"></div>`; }
else{ r.getElementById("ini").textContent=(s.title||"U")[0].toUpperCase(); }
card.style.top = s.position==="tr" ? "44px" : "auto";
card.style.bottom = s.position!=="tr" ? "58px" : "auto";
card.style.left = s.position==="bl" ? "48px" : (s.position==="bc" ? "50%" : "auto");
card.style.right = (s.position==="br"||s.position==="tr") ? "48px" : "auto";

  }

  _setFrame(seconds, absSeconds = seconds) {
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    
const card=r.getElementById("card");
const cta=r.getElementById("cta");
const cur=r.getElementById("cur");
let vis=1;
if(seconds<0) vis=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1));
else if(seconds<INTRO_SECONDS) vis=easeOutBack(clamp(seconds/INTRO_SECONDS,0,1), 1.3);
if(vis<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";

const cx = s.position==="bc" ? "-50%" : "0px";
const slide = (s.position==="tr"||s.position==="br") ? (1-vis)*80 : (1-vis)*-80;
card.style.opacity=String(clamp(vis,0,1));
card.style.transform=`translate3d(calc(${cx} + ${slide.toFixed(1)}px), 0, 0) scale(${s.scale})`;

const curIn = easeOutCubic(clamp((seconds-0.6)/0.45, 0, 1));
const curOut = easeInCubic(clamp((seconds-1.7)/0.35, 0, 1));
const clickT = clamp((seconds-1.12)/0.16, 0, 1);
const clicked = seconds >= 1.2;
cta.textContent = clicked ? s.ctaAfter : s.ctaBefore;
cta.style.opacity = clicked ? "0.85" : "1";
const press = clickT > 0 && clickT < 1 ? 1 - Math.sin(clickT * Math.PI)*0.15 : 1;
cta.style.transform = `scale(${press.toFixed(3)})`;
cur.style.opacity = String(clamp(curIn * (1 - curOut), 0, 1));
cur.style.transform = `translate3d(${lerp(50, 0, curIn).toFixed(1)}px, ${lerp(45, 0, curIn).toFixed(1)}px, 0) scale(${press.toFixed(2)})`;

  }
}

export default PlatformSocialCard;
