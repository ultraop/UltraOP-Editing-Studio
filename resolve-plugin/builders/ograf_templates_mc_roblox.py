"""
Generates authentic Minecraft Motion Graphics/HUD and Roblox Exclusive HUD OGraf templates.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ograf_core import (
    make_ograf_component_js,
    make_ograf_manifest,
    prop_bool,
    prop_color,
    prop_image,
    prop_num,
    prop_select,
    prop_str,
    write_ograf_bundle,
)

# Crisp 16x16 SVG pixel-art icons (exact nearest-neighbor crispEdges)
MC_PIXEL_ICONS = {
    "diamond": '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="6" y="2" width="4" height="1" fill="#185c6b"/><rect x="4" y="3" width="2" height="1" fill="#185c6b"/><rect x="10" y="3" width="2" height="1" fill="#185c6b"/><rect x="6" y="3" width="4" height="1" fill="#8ef7ff"/><rect x="3" y="4" width="1" height="6" fill="#185c6b"/><rect x="12" y="4" width="1" height="6" fill="#185c6b"/><rect x="4" y="4" width="8" height="6" fill="#2ce8f5"/><rect x="5" y="4" width="3" height="3" fill="#ffffff"/><rect x="7" y="7" width="4" height="4" fill="#0ea5e9"/><rect x="4" y="10" width="8" height="2" fill="#2ce8f5"/><rect x="5" y="12" width="6" height="1" fill="#0ea5e9"/><rect x="6" y="13" width="4" height="1" fill="#185c6b"/></svg>',
    "sword": '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="11" y="2" width="3" height="3" fill="#2ce8f5"/><rect x="9" y="4" width="3" height="3" fill="#2ce8f5"/><rect x="7" y="6" width="3" height="3" fill="#8ef7ff"/><rect x="5" y="8" width="3" height="3" fill="#0ea5e9"/><rect x="3" y="7" width="2" height="2" fill="#185c6b"/><rect x="7" y="11" width="2" height="2" fill="#185c6b"/><rect x="4" y="9" width="3" height="3" fill="#185c6b"/><rect x="2" y="12" width="2" height="2" fill="#7c4d25"/></svg>',
    "emerald": '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="5" y="2" width="6" height="1" fill="#065f46"/><rect x="4" y="3" width="8" height="10" fill="#10b981"/><rect x="5" y="4" width="4" height="4" fill="#6ee7b7"/><rect x="7" y="8" width="4" height="4" fill="#059669"/><rect x="5" y="13" width="6" height="1" fill="#065f46"/></svg>',
    "gold": '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="4" y="4" width="8" height="8" fill="#facc15"/><rect x="5" y="5" width="4" height="3" fill="#fef08a"/><rect x="7" y="8" width="4" height="3" fill="#ca8a04"/><rect x="3" y="5" width="1" height="6" fill="#713f12"/><rect x="12" y="5" width="1" height="6" fill="#713f12"/></svg>',
    "creeper": '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="2" y="2" width="12" height="12" fill="#22c55e"/><rect x="4" y="4" width="3" height="3" fill="#111827"/><rect x="9" y="4" width="3" height="3" fill="#111827"/><rect x="6" y="7" width="4" height="3" fill="#111827"/><rect x="5" y="9" width="2" height="4" fill="#111827"/><rect x="9" y="9" width="2" height="4" fill="#111827"/></svg>',
    "totem": '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="5" y="2" width="6" height="5" fill="#facc15"/><rect x="3" y="6" width="10" height="3" fill="#eab308"/><rect x="5" y="7" width="6" height="7" fill="#facc15"/><rect x="6" y="4" width="1" height="1" fill="#10b981"/><rect x="9" y="4" width="1" height="1" fill="#10b981"/></svg>',
    "nether_star": '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="7" y="1" width="2" height="14" fill="#fef08a"/><rect x="1" y="7" width="14" height="2" fill="#fef08a"/><rect x="4" y="4" width="8" height="8" fill="#ffffff"/><rect x="6" y="6" width="4" height="4" fill="#a855f7"/></svg>',
    "skull": '<svg viewBox="0 0 16 16" shape-rendering="crispEdges"><rect x="3" y="2" width="10" height="9" fill="#e2e8f0"/><rect x="4" y="5" width="3" height="3" fill="#0f172a"/><rect x="9" y="5" width="3" height="3" fill="#0f172a"/><rect x="7" y="8" width="2" height="2" fill="#475569"/><rect x="4" y="11" width="8" height="3" fill="#cbd5e1"/></svg>',
}


def build_minecraft_ograf_templates(base_dir: Path, lib_dir: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    out_cat = base_dir / "UltraOP - Minecraft HUD"
    lib_cat = lib_dir / "01 - Minecraft" / "Motion Graphics"

    def emit(slug: str, name: str, sub: str, desc: str, manifest: dict, js: str, c1: str, c2: str) -> None:
        m_path, j_path = write_ograf_bundle(out_cat, slug, manifest, js)
        write_ograf_bundle(lib_cat, slug, manifest, js)
        records.append({
            "id": manifest["id"],
            "name": name,
            "category": "Minecraft",
            "subcategory": sub,
            "kind": "ograf_template",
            "editability": "native_ograf",
            "compatibility": "free_and_studio",
            "description": desc,
            "manifest_path": m_path,
            "js_path": j_path,
            "c1": c1,
            "c2": c2,
            "motif": "block",
            "tags": ["minecraft", sub.lower(), "ograf", "hud"],
        })

    # 1-4: Authentic Minecraft Advancement / Goal / Challenge Toasts (4 specialized presets)
    adv_variants = [
        ("mc-advancement-toast", "Advancement Toast (Standard) — UltraOP", "Advancement Made!", "Diamonds!", "task", "diamond", "#ffff55", "#2ce8f5"),
        ("mc-goal-toast", "Advancement Toast (Goal Reached) — UltraOP", "Goal Reached!", "Monster Hunter", "goal", "sword", "#ffff55", "#f97316"),
        ("mc-challenge-toast", "Advancement Toast (Challenge Complete) — UltraOP", "Challenge Complete!", "How Did We Get Here?", "challenge", "nether_star", "#ff55ff", "#a855f7"),
        ("mc-achievement-legacy", "Achievement Get Popup (Classic) — UltraOP", "Achievement Get!", "Taking Inventory", "task", "emerald", "#ffff55", "#22c55e"),
    ]
    for slug, title_name, def_head, def_sub, def_tier, def_icon, c1, c2 in adv_variants:
        props = {
            "heading": prop_str("Header Text", def_head),
            "subtext": prop_str("Advancement Title", def_sub),
            "tier": prop_select("Toast Type", [("task", "Advancement (Yellow)"), ("goal", "Goal (Yellow)"), ("challenge", "Challenge (Magenta)")], def_tier),
            "iconPreset": prop_select("Built-in Pixel Icon", [("diamond", "Diamond"), ("sword", "Diamond Sword"), ("emerald", "Emerald"), ("gold", "Gold Ingot"), ("creeper", "Creeper"), ("totem", "Totem of Undying"), ("nether_star", "Nether Star")], def_icon),
            "customIcon": prop_image("Custom Icon PNG (Optional)"),
            "corner": prop_select("Screen Corner", [("tr", "Top Right"), ("tl", "Top Left"), ("br", "Bottom Right"), ("bl", "Bottom Left")], "tr"),
            "scale": prop_num("Pixel Scale", 3.5, 1.5, 6.0),
            "headerColor": prop_color("Custom Header Color", c1),
            "subColor": prop_color("Subtitle Color", "#ffffff"),
            "boxBgColor": prop_color("Panel Background", "#212121"),
            "offsetX": prop_num("Offset X (px)", 36, 0, 400, integer=True),
            "offsetY": prop_num("Offset Y (px)", 36, 0, 400, integer=True),
        }
        defaults = {k: v["default"] for k, v in props.items()}
        css = """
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
"""
        html = '<div class="toast-wrap" id="wrap"><div class="icon-box" id="icon"></div><div class="text-col"><div class="hdr" id="hdr"></div><div class="sub" id="sub"></div></div></div>'
        icons_js = repr(MC_PIXEL_ICONS)
        apply_js = f"""
const ICONS = {icons_js};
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
if (s.customIcon && s.customIcon.trim()) {{
  icon.innerHTML = `<img src="${{escapeHtml(s.customIcon)}}" alt="" />`;
}} else {{
  icon.innerHTML = ICONS[s.iconPreset] || ICONS.diamond;
}}
"""
        set_frame_js = """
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
"""
        manifest = make_ograf_manifest(slug, title_name, "Authentic 160x32 proportional Minecraft Advancement toast with pixel-crisp scaling.", f"{slug}.js", 5.0, 450, 400, props, ["heading", "subtext"])
        js = make_ograf_component_js("McAdvancementToast", defaults, 450, 400, 5.0, css, html, apply_js, set_frame_js, ['700 24px "Monocraft"', '700 24px "Courier New"'])
        emit(slug, title_name, "Advancement & Achievements", manifest["description"], manifest, js, c1, c2)

    # 5-8: Minecraft Chat, Join, Leave, Death Message (4 presets)
    chat_presets = [
        ("mc-chat-message", "Minecraft Chat Message — UltraOP", "[SMP]", "Steve", "Wait... did someone just awaken the Warden?!", "#55ff55", "#ffffff"),
        ("mc-player-join", "Player Join Notification — UltraOP", "", "", "UltraOP joined the game", "#ffff55", "#ffff55"),
        ("mc-player-leave", "Player Leave Notification — UltraOP", "", "", "Herobrine left the game", "#ffff55", "#ffff55"),
        ("mc-death-message", "Minecraft Death Message — UltraOP", "", "", "Steve was blown up by Creeper", "#ff5555", "#ffffff"),
    ]
    for slug, title_name, def_tag, def_player, def_msg, c_tag, c_msg in chat_presets:
        props = {
            "rankTag": prop_str("Rank / Prefix", def_tag),
            "playerName": prop_str("Player Name", def_player),
            "message": prop_str("Chat / System Message", def_msg),
            "tagColor": prop_color("Rank Color", c_tag),
            "playerColor": prop_color("Player Color", "#55ffff"),
            "msgColor": prop_color("Message Color", c_msg),
            "bgColor": prop_color("Chat Box Background", "#00000088", alpha=True),
            "fontSize": prop_num("Font Size (px)", 26, 14, 52, integer=True),
            "posX": prop_num("Position X (px)", 48, 0, 800, integer=True),
            "posY": prop_num("Bottom Offset (px)", 160, 20, 800, integer=True),
        }
        defaults = {k: v["default"] for k, v in props.items()}
        css = """
:host { position: absolute; inset: 0; display: block; pointer-events: none; font-family: "Monocraft", "Courier New", monospace; }
.scene { position: absolute; inset: 0; opacity: 0; }
.chat-box {
  position: absolute;
  padding: 10px 18px;
  max-width: 1120px;
  background: var(--bg-col, rgba(0,0,0,0.55));
  font-weight: 700;
  line-height: 1.3;
  text-shadow: 2px 2px 0 #1e1e1e;
  border-left: 4px solid rgba(255,255,255,0.22);
}
"""
        html = '<div class="chat-box" id="box"><span id="tag"></span> <span id="plr"></span> <span id="msg"></span></div>'
        apply_js = """
const box = r.getElementById("box");
const tag = r.getElementById("tag");
const plr = r.getElementById("plr");
const msg = r.getElementById("msg");
box.style.background = s.bgColor;
box.style.fontSize = s.fontSize + "px";
box.style.left = s.posX + "px";
box.style.bottom = s.posY + "px";
tag.textContent = s.rankTag || "";
tag.style.color = s.tagColor;
tag.style.display = s.rankTag ? "inline" : "none";
plr.textContent = s.playerName ? `<${s.playerName}>` : "";
plr.style.color = s.playerColor;
plr.style.display = s.playerName ? "inline" : "none";
msg.textContent = s.message || "";
msg.style.color = s.msgColor;
"""
        set_frame_js = """
const box = r.getElementById("box");
let p = 1;
if (seconds < 0) p = 1 - easeInCubic(clamp(-seconds / OUTRO_SECONDS, 0, 1));
else if (seconds < INTRO_SECONDS) p = easeOutCubic(clamp(seconds / INTRO_SECONDS, 0, 1));
if (p <= 0.001) { scene.style.opacity = "0"; return; }
scene.style.opacity = "1";
box.style.opacity = String(p);
box.style.transform = `translate3d(${((1 - p) * -40).toFixed(1)}px, 0, 0)`;
"""
        manifest = make_ograf_manifest(slug, title_name, "Authentic Minecraft translucent chat & system notification line.", f"{slug}.js", 4.5, 280, 320, props, ["message"])
        js = make_ograf_component_js("McChatLine", defaults, 280, 320, 4.5, css, html, apply_js, set_frame_js)
        emit(slug, title_name, "Chat & Server Events", manifest["description"], manifest, js, c_tag, "#22d3ee")

    # 9-12: Lifesteal Hearts / Hardcore Hearts / Heart Gain / Heart Loss (4 presets)
    heart_presets = [
        ("mc-lifesteal-hearts", "Lifesteal Hearts HUD — UltraOP", "gain", 10, 11, False, "#ef4444", "#22c55e"),
        ("mc-heart-loss-hit", "Heart Loss & Damage Shake — UltraOP", "loss", 10, 7, False, "#ef4444", "#7f1d1d"),
        ("mc-hardcore-hearts", "Hardcore Hearts HUD — UltraOP", "loss", 10, 4, True, "#dc2626", "#facc15"),
        ("mc-golden-absorption", "Golden Apple Absorption Hearts — UltraOP", "gain", 10, 14, False, "#facc15", "#f97316"),
    ]
    for slug, title_name, mode, start_hp, end_hp, hardcore, c1, c2 in heart_presets:
        props = {
            "label": prop_str("HUD Label", "LIFESTEAL SMP" if mode == "gain" else "SURVIVAL HP"),
            "startHearts": prop_num("Start Hearts", start_hp, 0, 20, integer=True),
            "endHearts": prop_num("End Hearts", end_hp, 0, 20, integer=True),
            "maxHearts": prop_num("Max Slots", max(start_hp, end_hp), 1, 20, integer=True),
            "hardcore": prop_bool("Hardcore Eyes", hardcore),
            "heartColor": prop_color("Fill Color", c1),
            "goldColor": prop_color("Absorption (>10) Color", "#facc15"),
            "scale": prop_num("Pixel Scale", 4.2, 2.0, 8.0),
            "posY": prop_num("Bottom Offset (px)", 95, 20, 900, integer=True),
        }
        defaults = {k: v["default"] for k, v in props.items()}
        css = """
:host { position: absolute; inset: 0; display: block; pointer-events: none; font-family: "Monocraft", "Consolas", "Courier New", monospace; }
.scene { position: absolute; inset: 0; opacity: 0; display: flex; justify-content: center; }
.hud { position: absolute; display: flex; flex-direction: column; align-items: center; gap: 18px; }
.lbl { font-size: 28px; font-weight: 900; color: #ffffff; text-shadow: 3px 3px 0 #111111, -1px -1px 0 #111111; -webkit-text-stroke: 1px #111111; letter-spacing: 1.5px; }
.row { display: flex; gap: 3px; image-rendering: pixelated; transform-origin: top center; }
.heart { width: 11px; height: 11px; transform-origin: center; }
"""
        html = '<div class="hud" id="hud"><div class="lbl" id="lbl"></div><div class="row" id="row"></div></div>'
        apply_js = """
r.getElementById("lbl").textContent = s.label || "";
r.getElementById("hud").style.bottom = s.posY + "px";
"""
        set_frame_js = """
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
"""
        manifest = make_ograf_manifest(slug, title_name, "Pixel-accurate animated Minecraft hearts HUD with lifesteal & hardcore modes.", f"{slug}.js", 4.5, 350, 350, props, [])
        js = make_ograf_component_js("McHeartsHud", defaults, 350, 350, 4.5, css, html, apply_js, set_frame_js)
        emit(slug, title_name, "Hearts & Lifesteal HUD", manifest["description"], manifest, js, c1, c2)

    # 13-17: Boss Bar, Scoreboard, Hotbar, Coordinates/Day Counter, XP Level Up (5 presets)
    # Boss Bar
    bb_props = {
        "bossName": prop_str("Boss Name", "ENDER DRAGON"),
        "startHealth": prop_num("Start HP (%)", 100, 0, 100),
        "endHealth": prop_num("End HP (%)", 28, 0, 100),
        "barColor": prop_color("Bar Color", "#c026d3"),
        "notches": prop_select("Segments", [("1", "Smooth"), ("6", "6 Notches"), ("10", "10 Notches"), ("12", "12 Notches"), ("20", "20 Notches")], "10"),
        "topOffset": prop_num("Top Offset (px)", 38, 10, 400, integer=True),
        "widthPx": prop_num("Bar Width (px)", 640, 300, 1200, integer=True),
    }
    bb_def = {k: v["default"] for k, v in bb_props.items()}
    bb_manifest = make_ograf_manifest("mc-boss-bar", "Minecraft Boss Health Bar — UltraOP", "Authentic segmented Minecraft Boss Health Bar with animated HP drain.", "mc-boss-bar.js", 5.0, 400, 350, bb_props, ["bossName"])
    bb_js = make_ograf_component_js(
        "McBossBar", bb_def, 400, 350, 5.0,
        """:host{position:absolute;inset:0;display:block;pointer-events:none;font-family:"Monocraft","Consolas","Courier New",monospace;}
.scene{position:absolute;inset:0;opacity:0;display:flex;justify-content:center;}
.wrap{position:absolute;display:flex;flex-direction:column;align-items:center;gap:8px;}
.title{font-size:26px;font-weight:900;color:#fff;text-shadow:3px 3px 0 #111,-1px -1px 0 #111;-webkit-text-stroke:1px #111;letter-spacing:1.2px;}
.track{position:relative;height:18px;background:#1e1b24;border:3px solid #000;overflow:hidden;box-shadow:0 6px 20px rgba(0,0,0,0.6);}
.fill{position:absolute;inset:0 auto 0 0;background:var(--bar-col,#c026d3);box-shadow:inset 0 4px 0 rgba(255,255,255,0.28);}
.notches{position:absolute;inset:0;display:flex;}
.notch{flex:1;border-right:3px solid rgba(0,0,0,0.7);}
.notch:last-child{border-right:none;}""",
        '<div class="wrap" id="wrap"><div class="title" id="title"></div><div class="track" id="track"><div class="fill" id="fill"></div><div class="notches" id="notches"></div></div></div>',
        """r.getElementById("title").textContent = s.bossName;
r.getElementById("wrap").style.top = s.topOffset + "px";
r.getElementById("track").style.width = s.widthPx + "px";
this.style.setProperty("--bar-col", s.barColor);
const n = parseInt(s.notches, 10) || 1;
r.getElementById("notches").innerHTML = n > 1 ? Array.from({length:n}, () => '<div class="notch"></div>').join("") : "";""",
        """let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutCubic(clamp(seconds/INTRO_SECONDS,0,1));
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const wrap=r.getElementById("wrap");
wrap.style.opacity=String(p); wrap.style.transform=`translate3d(0,${((1-p)*-30).toFixed(1)}px,0)`;
const hpT = easeOutCubic(clamp((seconds - 0.6)/1.6, 0, 1));
const pct = clamp(lerp(s.startHealth, s.endHealth, hpT), 0, 100);
r.getElementById("fill").style.width = pct.toFixed(2) + "%";""",
    )
    emit("mc-boss-bar", "Minecraft Boss Health Bar — UltraOP", "Boss Bar & Combat", bb_manifest["description"], bb_manifest, bb_js, "#c026d3", "#f43f5e")

    # Scoreboard Sidebar
    sb_props = {
        "serverTitle": prop_str("Scoreboard Title", "ULTRAOP SMP"),
        "line1": prop_str("Row 1", "Day: 14"),
        "line2": prop_str("Row 2", "Kills: 8"),
        "line3": prop_str("Row 3", "Hearts: 12"),
        "line4": prop_str("Row 4", "Rank: Champion"),
        "footer": prop_str("Footer IP", "play.ultraop.gg"),
        "titleColor": prop_color("Title Color", "#ffff55"),
        "scoreColor": prop_color("Line Number Color", "#ff5555"),
        "bgColor": prop_color("Panel Background", "#00000099", alpha=True),
    }
    sb_def = {k: v["default"] for k, v in sb_props.items()}
    sb_manifest = make_ograf_manifest("mc-scoreboard", "Minecraft Server Scoreboard — UltraOP", "Authentic right-hand SMP server scoreboard with red line indices.", "mc-scoreboard.js", 6.0, 350, 350, sb_props, ["serverTitle"])
    sb_js = make_ograf_component_js(
        "McScoreboard", sb_def, 350, 350, 6.0,
        """:host{position:absolute;inset:0;display:block;pointer-events:none;font-family:"Monocraft","Courier New",monospace;}
.scene{position:absolute;inset:0;opacity:0;}
.board{position:absolute;right:24px;top:50%;min-width:290px;background:rgba(0,0,0,0.6);padding:10px 14px;color:#fff;text-shadow:2px 2px 0 #1f1f1f;}
.hdr{text-align:center;font-weight:800;font-size:22px;margin-bottom:8px;}
.row{display:flex;justify-content:space-between;gap:24px;font-size:19px;font-weight:700;padding:3px 0;}
.ftr{margin-top:8px;text-align:center;font-size:17px;color:#ffff55;font-weight:700;}""",
        '<div class="board" id="board"><div class="hdr" id="hdr"></div><div id="rows"></div><div class="ftr" id="ftr"></div></div>',
        """const b=r.getElementById("board"); b.style.background=s.bgColor;
const hdr=r.getElementById("hdr"); hdr.textContent=s.serverTitle; hdr.style.color=s.titleColor;
r.getElementById("ftr").textContent=s.footer;
const lines=[s.line1,s.line2,s.line3,s.line4].filter(Boolean);
r.getElementById("rows").innerHTML=lines.map((ln,i)=>`<div class="row"><span>${escapeHtml(ln)}</span><span style="color:${s.scoreColor}">${lines.length-i}</span></div>`).join("");""",
        """let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutCubic(clamp(seconds/INTRO_SECONDS,0,1));
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const b=r.getElementById("board"); b.style.opacity=String(p);
b.style.transform=`translate3d(${((1-p)*120).toFixed(1)}px,-50%,0)`;""",
    )
    emit("mc-scoreboard", "Minecraft Server Scoreboard — UltraOP", "Scoreboard & HUD", sb_manifest["description"], sb_manifest, sb_js, "#ffff55", "#ff5555")

    # Coordinates & Day Counter + XP Level Up + Hotbar + SMP Character Intro + Inventory Reveal + Quest Tracker (6 more core HUDs)
    # Coordinates & Day Counter
    coord_props = {
        "dayText": prop_str("Day Counter", "DAY 42"),
        "xyzText": prop_str("Coordinates", "XYZ: 142 / 64 / -890"),
        "biomeText": prop_str("Biome / Dimension", "Overworld • Snowy Taiga"),
        "accentColor": prop_color("Accent Color", "#55ff55"),
        "bgColor": prop_color("Panel Background", "#0f172acc", alpha=True),
        "corner": prop_select("Corner", [("tl", "Top Left"), ("tr", "Top Right")], "tl"),
    }
    coord_def = {k: v["default"] for k, v in coord_props.items()}
    coord_m = make_ograf_manifest("mc-coords-day", "Coordinates & Day Counter — UltraOP", "Clean F3-inspired Minecraft coordinates, biome, and Day Counter HUD.", "mc-coords-day.js", 5.0, 350, 350, coord_props, ["dayText"])
    coord_js = make_ograf_component_js(
        "McCoordsDay", coord_def, 350, 350, 5.0,
        """:host{position:absolute;inset:0;display:block;pointer-events:none;font-family:"Monocraft","Courier New",monospace;}
.scene{position:absolute;inset:0;opacity:0;}
.card{position:absolute;top:34px;padding:12px 18px;border:2px solid rgba(255,255,255,0.2);box-shadow:0 8px 24px rgba(0,0,0,0.45);color:#fff;text-shadow:2px 2px 0 #111;}
.day{font-size:24px;font-weight:800;letter-spacing:1px;}
.xyz{font-size:18px;font-weight:700;margin-top:4px;color:#e2e8f0;}
.bio{font-size:14px;margin-top:2px;color:#94a3b8;}""",
        '<div class="card" id="card"><div class="day" id="day"></div><div class="xyz" id="xyz"></div><div class="bio" id="bio"></div></div>',
        """const c=r.getElementById("card"); c.style.background=s.bgColor;
c.style.left=s.corner==="tl"?"36px":"auto"; c.style.right=s.corner==="tr"?"36px":"auto";
const d=r.getElementById("day"); d.textContent=s.dayText; d.style.color=s.accentColor;
r.getElementById("xyz").textContent=s.xyzText; r.getElementById("bio").textContent=s.biomeText;""",
        """let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutCubic(clamp(seconds/INTRO_SECONDS,0,1));
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const c=r.getElementById("card"); c.style.opacity=String(p);
c.style.transform=`translate3d(0,${((1-p)*-24).toFixed(1)}px,0)`;""",
    )
    emit("mc-coords-day", "Coordinates & Day Counter — UltraOP", "Scoreboard & HUD", coord_m["description"], coord_m, coord_js, "#55ff55", "#38bdf8")

    # Hotbar Selector
    hb_props = {
        "activeSlot": prop_num("Target Slot (1-9)", 3, 1, 9, integer=True),
        "startSlot": prop_num("Start Slot (1-9)", 1, 1, 9, integer=True),
        "itemLabel": prop_str("Held Item Tooltip", "Sharpness V Diamond Sword"),
        "scale": prop_num("Pixel Scale", 3.6, 2.0, 6.0),
        "bottomOffset": prop_num("Bottom Offset (px)", 36, 10, 400, integer=True),
    }
    hb_def = {k: v["default"] for k, v in hb_props.items()}
    hb_m = make_ograf_manifest("mc-hotbar-selector", "Minecraft Hotbar Selector — UltraOP", "9-slot pixel-accurate hotbar with animated selector highlight & held-item tooltip.", "mc-hotbar-selector.js", 4.5, 300, 300, hb_props, [])
    hb_js = make_ograf_component_js(
        "McHotbar", hb_def, 300, 300, 4.5,
        """:host{position:absolute;inset:0;display:block;pointer-events:none;font-family:"Monocraft","Courier New",monospace;}
.scene{position:absolute;inset:0;opacity:0;display:flex;justify-content:center;}
.wrap{position:absolute;display:flex;flex-direction:column;align-items:center;gap:6px;transform-origin:bottom center;}
.tip{font-size:9px;font-weight:700;color:#55ffff;text-shadow:1px 1px 0 #111;}
.bar{position:relative;display:flex;background:#2a2a2a;border:2px solid #000;padding:1px;box-shadow:0 4px 18px rgba(0,0,0,0.65);}
.slot{width:20px;height:20px;background:#8b8b8b;border-top:1px solid #373737;border-left:1px solid #373737;border-right:1px solid #fff;border-bottom:1px solid #fff;display:flex;align-items:center;justify-content:center;}
.slot svg{width:14px;height:14px;}
.sel{position:absolute;top:-1px;width:24px;height:24px;border:2px solid #fff;box-shadow:0 0 0 1px #000;box-sizing:border-box;pointer-events:none;}""",
        f'<div class="wrap" id="wrap"><div class="tip" id="tip"></div><div class="bar" id="bar"><div class="slots" id="slots" style="display:flex"></div><div class="sel" id="sel"></div></div></div>',
        f"""const ICONS = {repr(MC_PIXEL_ICONS)};
const keys=["sword","diamond","emerald","gold","totem","nether_star","creeper","diamond","sword"];
r.getElementById("tip").textContent=s.itemLabel;
r.getElementById("slots").innerHTML=keys.map(k=>`<div class="slot">${{ICONS[k]}}</div>`).join("");
r.getElementById("wrap").style.bottom=s.bottomOffset+"px";""",
        """let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutCubic(clamp(seconds/INTRO_SECONDS,0,1));
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const wrap=r.getElementById("wrap");
wrap.style.opacity=String(p);
wrap.style.transform=`scale(${s.scale})`;
const t=easeOutBack(clamp((seconds-0.5)/0.55,0,1));
const slotIdx=lerp(s.startSlot-1, s.activeSlot-1, t);
r.getElementById("sel").style.left = (slotIdx * 20 - 1).toFixed(2) + "px";""",
    )
    emit("mc-hotbar-selector", "Minecraft Hotbar Selector — UltraOP", "Hotbar & Inventory", hb_m["description"], hb_m, hb_js, "#8b8b8b", "#2ce8f5")

    # XP Counter & Level Up + Item Showcase + SMP Character Intro + Quest Tracker + Inventory Reveal (5 more)
    mc_cards = [
        ("mc-xp-levelup", "XP Counter & Level Up — UltraOP", "XP & Levels", "LEVEL UP!", "Level 30 Enchantment Ready", "#80ff20", "#166534"),
        ("mc-item-showcase", "Minecraft Item Showcase — UltraOP", "Items & Loot", "MYTHIC LOOT FOUND", "Netherite Blade (Unbreaking III)", "#2ce8f5", "#1e293b"),
        ("mc-smp-char-intro", "SMP Character Intro Card — UltraOP", "SMP Storytelling", "ULTRAOP", "Architect of the Winter Keep • Allies: 4", "#38bdf8", "#0f172a"),
        ("mc-quest-tracker", "Minecraft Quest Tracker — UltraOP", "Quest & Objectives", "ACTIVE QUEST", "Defeat the Ender Dragon (0/1)", "#facc15", "#1e1b4b"),
        ("mc-loot-reveal", "Chest Loot Reveal Banner — UltraOP", "Hotbar & Inventory", "TREASURE CHEST", "3x Enchanted Golden Apples", "#f97316", "#451a03"),
        ("mc-bedwars-elim", "Bedwars Team Eliminated — UltraOP", "Chat & Server Events", "TEAM ELIMINATED!", "Red Team's Bed was Destroyed!", "#ef4444", "#450a0a"),
        ("mc-lifesteal-ban", "SMP Banish / Elimination Banner — UltraOP", "SMP Storytelling", "PLAYER BANISHED", "0 Hearts Remaining", "#dc2626", "#09090b"),
        ("mc-day-chapter", "100 Days Chapter Banner — UltraOP", "SMP Storytelling", "DAY 50 OF 100", "The Fortress Expansion Begins", "#fde047", "#1e293b"),
    ]
    for slug, title_name, sub, def_h, def_b, c1, c2 in mc_cards:
        props = {
            "heading": prop_str("Title", def_h),
            "subtitle": prop_str("Subtitle / Details", def_b),
            "iconPreset": prop_select("Pixel Icon", [("sword", "Sword"), ("diamond", "Diamond"), ("emerald", "Emerald"), ("totem", "Totem"), ("nether_star", "Nether Star"), ("creeper", "Creeper"), ("skull", "Skull")], "nether_star" if "quest" in slug else "diamond"),
            "customImage": prop_image("Replace Skin / Item PNG (Optional)"),
            "accentColor": prop_color("Accent Color", c1),
            "panelColor": prop_color("Card Background", c2),
            "position": prop_select("Placement", [("bottom", "Bottom Third"), ("top", "Top Banner"), ("center", "Center Spotlight")], "bottom"),
        }
        defs = {k: v["default"] for k, v in props.items()}
        m = make_ograf_manifest(slug, title_name, f"Minecraft {sub} motion graphic with pixel border & replaceable PNG.", f"{slug}.js", 4.8, 420, 380, props, ["heading"])
        js = make_ograf_component_js(
            "McFeatureCard", defs, 420, 380, 4.8,
            """:host{position:absolute;inset:0;display:block;pointer-events:none;font-family:"Monocraft","Courier New",monospace;}
.scene{position:absolute;inset:0;opacity:0;display:flex;justify-content:center;}
.card{position:absolute;display:flex;align-items:center;gap:20px;padding:18px 28px;border:4px solid #000;box-shadow:inset 0 0 0 3px var(--acc,#38bdf8), 0 14px 36px rgba(0,0,0,0.65);min-width:520px;max-width:960px;}
.ico{width:64px;height:64px;flex-shrink:0;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,0.45);border:2px solid #555;}
.ico svg,.ico img{width:52px;height:52px;image-rendering:pixelated;object-fit:contain;}
.ttl{font-size:30px;font-weight:800;color:var(--acc,#38bdf8);text-shadow:3px 3px 0 #111;letter-spacing:1px;}
.sub{font-size:20px;font-weight:700;color:#fff;text-shadow:2px 2px 0 #111;margin-top:4px;}""",
            '<div class="card" id="card"><div class="ico" id="ico"></div><div><div class="ttl" id="ttl"></div><div class="sub" id="sub"></div></div></div>',
            f"""const ICONS={repr(MC_PIXEL_ICONS)};
const card=r.getElementById("card"); card.style.background=s.panelColor;
this.style.setProperty("--acc", s.accentColor);
r.getElementById("ttl").textContent=s.heading; r.getElementById("sub").textContent=s.subtitle;
const ico=r.getElementById("ico");
ico.innerHTML = (s.customImage && s.customImage.trim()) ? `<img src="${{escapeHtml(s.customImage)}}" alt=""/>` : (ICONS[s.iconPreset] || ICONS.diamond);
card.style.top = s.position==="top"?"64px":(s.position==="center"?"50%":"auto");
card.style.bottom = s.position==="bottom"?"76px":"auto";""",
            """let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutBack(clamp(seconds/INTRO_SECONDS,0,1));
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const card=r.getElementById("card");
card.style.opacity=String(clamp(p,0,1));
const yBase = s.position==="center" ? "-50%" : "0px";
card.style.transform=`translate3d(0, calc(${yBase} + ${((1-p)*28).toFixed(1)}px), 0) scale(${(0.88+0.12*p).toFixed(3)})`;""",
        )
        emit(slug, title_name, sub, m["description"], m, js, c1, c2)

    # ---- ROBLOX EXCLUSIVE HUD & MOTION GRAPHICS (22 presets) ----
    rb_out = base_dir / "UltraOP - Roblox HUD"
    rb_lib = lib_dir / "02 - Roblox" / "HUD"

    def emit_rb(slug: str, name: str, sub: str, desc: str, manifest: dict, js: str, c1: str, c2: str) -> None:
        m_path, j_path = write_ograf_bundle(rb_out, slug, manifest, js)
        write_ograf_bundle(rb_lib, slug, manifest, js)
        records.append({
            "id": manifest["id"],
            "name": name,
            "category": "Roblox",
            "subcategory": sub,
            "kind": "ograf_template",
            "editability": "native_ograf",
            "compatibility": "free_and_studio",
            "description": desc,
            "manifest_path": m_path,
            "js_path": j_path,
            "c1": c1,
            "c2": c2,
            "motif": "bounce",
            "tags": ["roblox", sub.lower(), "ograf", "hud"],
        })

    # Roblox Obby Stage Counter (dedicated interactive pill)
    obby_props = {
        "stageStart": prop_num("Start Stage", 41, 1, 9999, integer=True),
        "stageEnd": prop_num("New Stage", 42, 1, 9999, integer=True),
        "totalStages": prop_num("Total Stages", 100, 1, 9999, integer=True),
        "labelPrefix": prop_str("Label", "STAGE"),
        "primaryColor": prop_color("Accent Color", "#22c55e"),
        "bgColor": prop_color("Pill Background", "#111827e6", alpha=True),
        "topOffset": prop_num("Top Offset (px)", 32, 10, 400, integer=True),
    }
    obby_def = {k: v["default"] for k, v in obby_props.items()}
    obby_m = make_ograf_manifest("rb-obby-stage-counter", "Roblox Obby Stage Counter — UltraOP", "Authentic top-center Roblox Obby stage counter pill with animated stage bump.", "rb-obby-stage-counter.js", 4.5, 350, 300, obby_props, [])
    obby_js = make_ograf_component_js(
        "RbObbyStage", obby_def, 350, 300, 4.5,
        """:host{position:absolute;inset:0;display:block;pointer-events:none;font-family:"Fredoka","Montserrat","Segoe UI",sans-serif;}
.scene{position:absolute;inset:0;opacity:0;display:flex;justify-content:center;}
.pill{position:absolute;display:flex;align-items:center;gap:16px;padding:10px 26px;border-radius:999px;border:3px solid rgba(255,255,255,0.22);box-shadow:0 12px 30px rgba(0,0,0,0.45);color:#fff;}
.arrow{width:32px;height:32px;border-radius:50%;background:rgba(255,255,255,0.12);display:flex;align-items:center;justify-content:center;font-weight:900;font-size:20px;}
.mid{display:flex;flex-direction:column;align-items:center;min-width:190px;}
.txt{font-size:28px;font-weight:800;letter-spacing:0.5px;text-shadow:0 3px 0 rgba(0,0,0,0.4);}
.bar{width:100%;height:7px;background:rgba(255,255,255,0.16);border-radius:99px;margin-top:4px;overflow:hidden;}
.fill{height:100%;background:var(--acc,#22c55e);border-radius:99px;}""",
        '<div class="pill" id="pill"><div class="arrow">&lt;</div><div class="mid"><div class="txt" id="txt"></div><div class="bar"><div class="fill" id="fill"></div></div></div><div class="arrow">&gt;</div></div>',
        """r.getElementById("pill").style.background=s.bgColor;
r.getElementById("pill").style.top=s.topOffset+"px";
this.style.setProperty("--acc", s.primaryColor);""",
        """let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutBack(clamp(seconds/INTRO_SECONDS,0,1));
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const pill=r.getElementById("pill");
const bumpT = clamp((seconds-0.7)/0.35, 0, 1);
const curStage = Math.round(lerp(s.stageStart, s.stageEnd, easeOutCubic(bumpT)));
const bumpScale = 1 + Math.sin(bumpT * Math.PI) * 0.12;
r.getElementById("txt").textContent = `${s.labelPrefix} ${curStage} / ${s.totalStages}`;
r.getElementById("fill").style.width = clamp((curStage / Math.max(1, s.totalStages))*100, 0, 100).toFixed(1) + "%";
pill.style.opacity=String(clamp(p,0,1));
pill.style.transform=`translate3d(0,${((1-p)*-32).toFixed(1)}px,0) scale(${(p*bumpScale).toFixed(3)})`;""",
    )
    emit_rb("rb-obby-stage-counter", "Roblox Obby Stage Counter — UltraOP", "Obby HUD", obby_m["description"], obby_m, obby_js, "#22c55e", "#38bdf8")

    # 21 more distinct Roblox HUD & Game Event OGraf templates
    rb_cards = [
        ("rb-checkpoint-reached", "Roblox Checkpoint Reached — UltraOP", "Obby HUD", "CHECKPOINT REACHED!", "Stage 42 Unlocked • +25 Coins", "#22c55e", "#064e3b", "CHECKPOINT"),
        ("rb-coin-popup", "Roblox Simulator Coin Popup — UltraOP", "Simulator Graphics", "+2,500 COINS", "2x Multiplier Active!", "#facc15", "#713f12", "COINS"),
        ("rb-gem-popup", "Roblox Gem & Diamonds Popup — UltraOP", "Simulator Graphics", "+150 GEMS", "Bonus Chest Reward", "#22d3ee", "#164e63", "GEMS"),
        ("rb-pet-common", "Roblox Pet Reveal (Rare) — UltraOP", "Pet Reveal", "RARE PET HATCHED!", "Cyber Fox • +45% Luck", "#38bdf8", "#0c4a6e", "RARE"),
        ("rb-pet-legendary", "Roblox Pet Reveal (Legendary) — UltraOP", "Pet Reveal", "LEGENDARY PET!", "Golden Dragon • 0.05% Chance", "#facc15", "#451a03", "LEGENDARY"),
        ("rb-pet-mythic", "Roblox Pet Reveal (Mythic Secret) — UltraOP", "Pet Reveal", "MYTHIC SECRET PET!", "Cosmic Dominus • 1 in 1,000,000", "#ec4899", "#4a044e", "MYTHIC"),
        ("rb-level-up", "Roblox Level Up Banner — UltraOP", "Progression HUD", "LEVEL UP!", "Reached Level 50 • New Area Unlocked", "#a855f7", "#2e1065", "LVL 50"),
        ("rb-quest-panel", "Roblox Quest Panel — UltraOP", "Quest Panels", "ACTIVE QUEST", "Collect 50 Star Coins (38 / 50)", "#3b82f6", "#172554", "QUEST"),
        ("rb-round-start", "Roblox Round Start Banner — UltraOP", "Round & Match", "ROUND STARTING!", "Survive the Disaster • 60s", "#f97316", "#431407", "START"),
        ("rb-round-winner", "Roblox Round Winner Showcase — UltraOP", "Round & Match", "ROUND WINNER!", "UltraOP Survived! +500 Cash", "#22c55e", "#14532d", "WINNER"),
        ("rb-round-lost", "Roblox Round Lost Banner — UltraOP", "Round & Match", "ROUND LOST!", "Better Luck Next Round", "#ef4444", "#450a0a", "DEFEAT"),
        ("rb-game-over", "Roblox Game Over Screen — UltraOP", "Round & Match", "GAME OVER", "Final Score: 12,450", "#dc2626", "#09090b", "WASTED"),
        ("rb-escape-countdown", "Roblox Escape Countdown — UltraOP", "Horror & Escape", "ESCAPE IN 00:15", "RUN TO THE EXIT DOOR!", "#ef4444", "#18181b", "WARNING"),
        ("rb-monster-warning", "Roblox Monster Warning Alert — UltraOP", "Horror & Escape", "MONSTER NEARBY!", "Hide Immediately — Entity Approaching", "#dc2626", "#450a0a", "DANGER"),
        ("rb-horror-objective", "Roblox Horror Objective Toast — UltraOP", "Horror & Escape", "NEW OBJECTIVE", "Find 3 Fuse Boxes in Basement", "#f43f5e", "#09090b", "HORROR"),
        ("rb-health-bar", "Roblox Health & Shield Bar — UltraOP", "Player HUD", "HEALTH: 85 / 100", "Shield Boost +25 Active", "#22c55e", "#111827", "HP"),
        ("rb-inventory-slot", "Roblox Inventory Gear Popup — UltraOP", "Inventory & Gear", "ITEM EQUIPPED", "Laser Hyper-Sword [Slot 1]", "#38bdf8", "#0f172a", "GEAR"),
        ("rb-rebirth-popup", "Roblox Simulator Rebirth Alert — UltraOP", "Simulator Graphics", "REBIRTH SUCCESSFUL!", "Multiplier Upgraded to x16", "#ec4899", "#3b0764", "REBIRTH"),
        ("rb-tycoon-cash", "Roblox Tycoon Cash Counter — UltraOP", "Simulator Graphics", "$1,250,000 CASH", "+$2,500 / sec Income", "#10b981", "#052e16", "TYCOON"),
        ("rb-vip-badge", "Roblox VIP / Gamepass Unlocked — UltraOP", "Reward Popups", "VIP UNLOCKED!", "2x Speed + Golden Nametag", "#fbbf24", "#422006", "VIP"),
        ("rb-trade-win", "Roblox Trade Accepted Toast — UltraOP", "Reward Popups", "TRADE COMPLETED!", "Received: Dominus Empyreus", "#22d3ee", "#083344", "TRADE"),
    ]
    for slug, title_name, sub, def_h, def_b, c1, c2, badge_txt in rb_cards:
        props = {
            "badge": prop_str("Badge Tag", badge_txt),
            "heading": prop_str("Headline", def_h),
            "subtext": prop_str("Subtitle", def_b),
            "customIcon": prop_image("Custom Avatar / Pet / Item PNG"),
            "accentColor": prop_color("Accent Color", c1),
            "cardBg": prop_color("Card Background", c2),
            "position": prop_select("Screen Position", [("top", "Top Center"), ("center", "Center"), ("bottom", "Bottom Center")], "center" if "pet" in slug or "game-over" in slug else "top"),
            "bounceStrength": prop_num("Pop Strength", 1.0, 0.2, 1.8),
        }
        defs = {k: v["default"] for k, v in props.items()}
        m = make_ograf_manifest(slug, title_name, f"Roblox {sub} animated UI popup with glossy badge & custom image slot.", f"{slug}.js", 4.5, 380, 320, props, ["heading"])
        js = make_ograf_component_js(
            "RbFeatureBanner", defs, 380, 320, 4.5,
            """:host{position:absolute;inset:0;display:block;pointer-events:none;font-family:"Fredoka","Montserrat","Segoe UI",sans-serif;}
.scene{position:absolute;inset:0;opacity:0;display:flex;justify-content:center;}
.card{position:absolute;display:flex;align-items:center;gap:18px;padding:16px 28px;border-radius:22px;border:3px solid var(--acc,#22c55e);box-shadow:0 16px 40px rgba(0,0,0,0.55), inset 0 2px 0 rgba(255,255,255,0.28);min-width:440px;max-width:860px;}
.badge{padding:6px 14px;border-radius:12px;background:var(--acc,#22c55e);color:#09090b;font-weight:900;font-size:15px;letter-spacing:1px;text-transform:uppercase;display:inline-block;margin-bottom:4px;}
.ttl{font-size:32px;font-weight:900;color:#fff;text-shadow:0 3px 0 rgba(0,0,0,0.45);line-height:1.1;}
.sub{font-size:18px;font-weight:700;color:#e2e8f0;margin-top:3px;}
.ava{width:64px;height:64px;border-radius:16px;background:rgba(255,255,255,0.12);border:2px solid rgba(255,255,255,0.28);display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:900;color:var(--acc);overflow:hidden;flex-shrink:0;}
.ava img{width:100%;height:100%;object-fit:contain;}""",
            '<div class="card" id="card"><div class="ava" id="ava">★</div><div><div class="badge" id="badge"></div><div class="ttl" id="ttl"></div><div class="sub" id="sub"></div></div></div>',
            """const card=r.getElementById("card"); card.style.background=`linear-gradient(135deg, ${s.cardBg}, #090d16)`;
this.style.setProperty("--acc", s.accentColor);
r.getElementById("badge").textContent=s.badge;
r.getElementById("ttl").textContent=s.heading;
r.getElementById("sub").textContent=s.subtext;
const ava=r.getElementById("ava");
ava.innerHTML=(s.customIcon&&s.customIcon.trim())?`<img src="${escapeHtml(s.customIcon)}" alt=""/>`:"★";
card.style.top=s.position==="top"?"48px":(s.position==="center"?"50%":"auto");
card.style.bottom=s.position==="bottom"?"72px":"auto";""",
            """let p=1; if(seconds<0) p=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1)); else if(seconds<INTRO_SECONDS) p=easeOutBack(clamp(seconds/INTRO_SECONDS,0,1), 1.7*s.bounceStrength);
if(p<=0.001){scene.style.opacity="0";return;} scene.style.opacity="1";
const card=r.getElementById("card");
card.style.opacity=String(clamp(p,0,1));
const yBase=s.position==="center"?"-50%":"0px";
card.style.transform=`translate3d(0,calc(${yBase} + ${((1-p)*28).toFixed(1)}px),0) scale(${(0.75+0.25*p).toFixed(3)})`;""",
        )
        emit_rb(slug, title_name, sub, m["description"], m, js, c1, c2)

    return records
