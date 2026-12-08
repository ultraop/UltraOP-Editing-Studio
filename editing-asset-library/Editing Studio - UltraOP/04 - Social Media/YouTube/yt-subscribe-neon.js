// Auto-built UltraOP OGraf Web Component — Deterministic Non-Real-Time Renderer
const DEFAULT_STATE = {
  "channelName": "UltraOP",
  "handleText": "@UltraOpLive \u2022 Gaming Studio",
  "subscribeLabel": "Subscribe",
  "subscribedLabel": "Subscribed",
  "avatarImage": "",
  "cardBg": "#090d16",
  "textColor": "#22d3ee",
  "accentColor": "#ff0033",
  "showBell": true,
  "position": "bottom",
  "scale": 1.0
};
const INTRO_SECONDS = 0.520;
const OUTRO_SECONDS = 0.420;
const DEFAULT_DURATION = 5.000;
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
:host { position: absolute; inset: 0; display: block; pointer-events: none; font-family: "Roboto", "Segoe UI", sans-serif; }
.scene { position: absolute; inset: 0; opacity: 0; }
.yt-card {
  position: absolute; bottom: 72px; display: flex; align-items: center; gap: 16px;
  padding: 14px 20px; border-radius: 999px; border: 2px solid #22d3ee; box-shadow: 0 0 28px rgba(34,211,238,0.35), 0 18px 40px rgba(0,0,0,0.6);
  will-change: transform, opacity;
}
.ava {
  width: 56px; height: 56px; border-radius: 50%; overflow: hidden; flex-shrink: 0;
  background: linear-gradient(135deg, var(--acc, #ff0000), #991b1b);
  display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 24px; color: #fff;
  border: 2px solid rgba(255,255,255,0.25);
}
.ava img { width: 100%; height: 100%; object-fit: cover; }
.meta { display: flex; flex-direction: column; min-width: 190px; margin-right: 6px; }
.cname { font-size: 22px; font-weight: 800; line-height: 1.15; }
.chandle { font-size: 14px; opacity: 0.72; font-weight: 500; margin-top: 2px; }
.actions { position: relative; display: flex; align-items: center; gap: 10px; }
.sub-btn {
  padding: 11px 22px; border-radius: 999px; font-size: 16px; font-weight: 700;
  letter-spacing: 0.2px; transition: none; transform-origin: center; white-space: nowrap;
}
.bell-wrap {
  width: 44px; height: 44px; border-radius: 50%; background: rgba(255,255,255,0.14);
  display: flex; align-items: center; justify-content: center; position: relative;
  transform-origin: top center;
}
.ring-waves { position: absolute; inset: -6px; border-radius: 50%; border: 2px solid var(--acc, #ff0000); opacity: 0; }
.cursor { position: absolute; width: 26px; height: 26px; pointer-events: none; z-index: 10; filter: drop-shadow(0 3px 6px rgba(0,0,0,0.45)); }
`;

class YtSubscribeBell extends HTMLElement {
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
    scene.innerHTML = `<div class="yt-card" id="card"><div class="ava" id="ava">U</div><div class="meta"><div class="cname" id="cname"></div><div class="chandle" id="chandle"></div></div><div class="actions"><div class="sub-btn" id="subBtn"></div><div class="bell-wrap" id="bellWrap"><div class="ring-waves" id="waves"></div><svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor"><path d="M12 22c1.1 0 2-.9 2-2h-4c0 1.1.9 2 2 2zm6-6v-5c0-3.07-1.63-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.64 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z"/></svg></div><div class="cursor" id="cursor"><svg width="26" height="26" viewBox="0 0 24 24" fill="none"><path d="M5 3L19 12.5L12.2 14.1L9.2 20.5L5 3Z" fill="#ffffff" stroke="#0f172a" stroke-width="2" stroke-linejoin="round"/></svg></div></div></div>`;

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
    
const card=r.getElementById("card"); card.style.background=s.cardBg; card.style.color=s.textColor;
this.style.setProperty("--acc", s.accentColor);
r.getElementById("cname").textContent=s.channelName;
r.getElementById("chandle").textContent=s.handleText;
const ava=r.getElementById("ava");
ava.innerHTML=(s.avatarImage&&s.avatarImage.trim())?`<img src="${escapeHtml(s.avatarImage)}" alt=""/>`:escapeHtml((s.channelName||"U")[0].toUpperCase());
r.getElementById("bellWrap").style.display=s.showBell?"flex":"none";
if(s.position==="bottom"){card.style.left="50%";card.style.right="auto";}
else if(s.position==="bl"){card.style.left="56px";card.style.right="auto";}
else{card.style.right="56px";card.style.left="auto";}

  }

  _setFrame(seconds, absSeconds = seconds) {
    const s = this._state;
    const scene = this._scene;
    const r = this._root;
    
const card=r.getElementById("card");
const btn=r.getElementById("subBtn");
const bell=r.getElementById("bellWrap");
const waves=r.getElementById("waves");
const cur=r.getElementById("cursor");

let vis=1;
if(seconds<0) vis=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1));
else if(seconds<INTRO_SECONDS) vis=easeOutBack(clamp(seconds/INTRO_SECONDS,0,1), 1.3);
if(vis<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";

const baseX = s.position==="bottom" ? "-50%" : "0px";
card.style.opacity=String(clamp(vis,0,1));
card.style.transform=`translate3d(${baseX}, ${((1-vis)*90).toFixed(1)}px, 0) scale(${s.scale})`;

// 12-Step deterministic cursor & button state machine
// t=0.6..1.15: cursor moves to Subscribe button (x=48, y=14)
// t=1.15..1.35: click press & morph to Subscribed
// t=1.4..1.8: bell pops in, cursor moves to bell (x=148, y=14)
// t=1.85..2.05: cursor clicks bell -> bell rings 2.05..2.9
const curEnter = easeOutCubic(clamp((seconds-0.55)/0.55, 0, 1));
const curExit = easeInCubic(clamp((seconds-2.35)/0.45, 0, 1));
const clickSub = clamp((seconds-1.15)/0.16, 0, 1);
const isSub = seconds >= 1.24;
const bellMove = easeOutCubic(clamp((seconds-1.42)/0.4, 0, 1));
const clickBell = clamp((seconds-1.85)/0.16, 0, 1);
const isRinging = seconds >= 1.94;

btn.textContent = isSub ? s.subscribedLabel : s.subscribeLabel;
btn.style.background = isSub ? "rgba(128,128,128,0.28)" : s.accentColor;
btn.style.color = "#ffffff";
const subPress = clickSub > 0 && clickSub < 1 ? 1 - Math.sin(clickSub * Math.PI) * 0.14 : 1;
btn.style.transform = `scale(${subPress.toFixed(3)})`;

if (s.showBell) {
  const bellPop = isSub ? easeOutBack(clamp((seconds-1.26)/0.28, 0, 1)) : 0;
  const bellPress = clickBell > 0 && clickBell < 1 ? 1 - Math.sin(clickBell * Math.PI) * 0.18 : 1;
  const ringT = isRinging ? clamp((seconds-1.94)/0.95, 0, 1) : 0;
  const ringAngle = isRinging && ringT < 1 ? Math.sin(ringT * Math.PI * 5) * (1 - ringT) * 24 : 0;
  bell.style.opacity = String(clamp(bellPop, 0, 1));
  bell.style.background = isRinging ? s.accentColor : "rgba(128,128,128,0.25)";
  bell.style.transform = `scale(${(bellPop * bellPress).toFixed(3)}) rotate(${ringAngle.toFixed(1)}deg)`;
  waves.style.opacity = isRinging && ringT < 0.8 ? String((1 - ringT / 0.8) * 0.9) : "0";
  waves.style.transform = `scale(${(1 + ringT * 0.7).toFixed(2)})`;
}

// Cursor path
const cx = lerp(120, 52, curEnter) + (s.showBell ? lerp(0, 96, bellMove) : 0) + lerp(0, 60, curExit);
const cy = lerp(90, 18, curEnter) + lerp(0, 80, curExit);
const curPress = (clickSub > 0 && clickSub < 1) || (s.showBell && clickBell > 0 && clickBell < 1) ? 0.82 : 1.0;
cur.style.opacity = String(clamp(curEnter * (1 - curExit), 0, 1));
cur.style.transform = `translate3d(${cx.toFixed(1)}px, ${cy.toFixed(1)}px, 0) scale(${curPress})`;

  }
}

export default YtSubscribeBell;
