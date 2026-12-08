"""
Generates Social Media platform-specific CTAs, OGraf Text & Typography templates,
and Gaming Animated Subtitles for DaVinci Resolve 21.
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

CURSOR_SVG = '<svg width="26" height="26" viewBox="0 0 24 24" fill="none"><path d="M5 3L19 12.5L12.2 14.1L9.2 20.5L5 3Z" fill="#ffffff" stroke="#0f172a" stroke-width="2" stroke-linejoin="round"/></svg>'
BELL_SVG = '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor"><path d="M12 22c1.1 0 2-.9 2-2h-4c0 1.1.9 2 2 2zm6-6v-5c0-3.07-1.63-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.64 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z"/></svg>'


def build_social_text_sub_ograf(base_dir: Path, lib_dir: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []

    def emit(cat_folder: str, lib_folder: str, cat_name: str, sub: str, slug: str, name: str, desc: str, manifest: dict, js: str, c1: str, c2: str, motif: str) -> None:
        out_cat = base_dir / cat_folder
        lib_cat = lib_dir / lib_folder
        m_path, j_path = write_ograf_bundle(out_cat, slug, manifest, js)
        write_ograf_bundle(lib_cat, slug, manifest, js)
        records.append({
            "id": manifest["id"],
            "name": name,
            "category": cat_name,
            "subcategory": sub,
            "kind": "ograf_template",
            "editability": "native_ograf",
            "compatibility": "free_and_studio",
            "description": desc,
            "manifest_path": m_path,
            "js_path": j_path,
            "c1": c1,
            "c2": c2,
            "motif": motif,
            "tags": [cat_name.lower(), sub.lower(), "ograf"],
        })

    # ---- 1. YOUTUBE 12-STEP SUBSCRIBE + BELL + CURSOR (4 DISTINCT STYLES) ----
    yt_styles = [
        ("yt-subscribe-modern", "YouTube Subscribe & Bell (Modern Pill) — UltraOP", "modern", "#0f0f0f", "#ffffff", "#ff0000"),
        ("yt-subscribe-neon", "YouTube Subscribe & Bell (Gaming Neon) — UltraOP", "neon", "#090d16", "#22d3ee", "#ff0033"),
        ("yt-subscribe-cinematic", "YouTube Subscribe & Bell (Cinematic Glass) — UltraOP", "glass", "#111827", "#f8fafc", "#ef4444"),
        ("yt-subscribe-playful", "YouTube Subscribe & Bell (Playful Bounce) — UltraOP", "playful", "#ffffff", "#0f0f0f", "#ff0000"),
    ]
    for slug, name, style_key, bg_def, txt_def, accent_def in yt_styles:
        props = {
            "channelName": prop_str("Channel Name", "UltraOP"),
            "handleText": prop_str("Handle / Subs", "@UltraOpLive • Gaming Studio"),
            "subscribeLabel": prop_str("Button Text", "Subscribe"),
            "subscribedLabel": prop_str("Clicked Text", "Subscribed"),
            "avatarImage": prop_image("Channel Logo / Avatar PNG"),
            "cardBg": prop_color("Card Background", bg_def),
            "textColor": prop_color("Text Color", txt_def),
            "accentColor": prop_color("YouTube Red / Accent", accent_def),
            "showBell": prop_bool("Include Notification Bell", True),
            "position": prop_select("Screen Position", [("bottom", "Bottom Center"), ("bl", "Bottom Left"), ("br", "Bottom Right")], "bottom"),
            "scale": prop_num("Scale", 1.0, 0.5, 1.8),
        }
        defs = {k: v["default"] for k, v in props.items()}
        border_css = "border: 2px solid #22d3ee; box-shadow: 0 0 28px rgba(34,211,238,0.35), 0 18px 40px rgba(0,0,0,0.6);" if style_key == "neon" else ("backdrop-filter: blur(14px); border: 1px solid rgba(255,255,255,0.2);" if style_key == "glass" else "border: 1px solid rgba(255,255,255,0.14); box-shadow: 0 18px 42px rgba(0,0,0,0.45);")
        css = f"""
:host {{ position: absolute; inset: 0; display: block; pointer-events: none; font-family: "Roboto", "Segoe UI", sans-serif; }}
.scene {{ position: absolute; inset: 0; opacity: 0; }}
.yt-card {{
  position: absolute; bottom: 72px; display: flex; align-items: center; gap: 16px;
  padding: 14px 20px; border-radius: 999px; {border_css}
  will-change: transform, opacity;
}}
.ava {{
  width: 56px; height: 56px; border-radius: 50%; overflow: hidden; flex-shrink: 0;
  background: linear-gradient(135deg, var(--acc, #ff0000), #991b1b);
  display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 24px; color: #fff;
  border: 2px solid rgba(255,255,255,0.25);
}}
.ava img {{ width: 100%; height: 100%; object-fit: cover; }}
.meta {{ display: flex; flex-direction: column; min-width: 190px; margin-right: 6px; }}
.cname {{ font-size: 22px; font-weight: 800; line-height: 1.15; }}
.chandle {{ font-size: 14px; opacity: 0.72; font-weight: 500; margin-top: 2px; }}
.actions {{ position: relative; display: flex; align-items: center; gap: 10px; }}
.sub-btn {{
  padding: 11px 22px; border-radius: 999px; font-size: 16px; font-weight: 700;
  letter-spacing: 0.2px; transition: none; transform-origin: center; white-space: nowrap;
}}
.bell-wrap {{
  width: 44px; height: 44px; border-radius: 50%; background: rgba(255,255,255,0.14);
  display: flex; align-items: center; justify-content: center; position: relative;
  transform-origin: top center;
}}
.ring-waves {{ position: absolute; inset: -6px; border-radius: 50%; border: 2px solid var(--acc, #ff0000); opacity: 0; }}
.cursor {{ position: absolute; width: 26px; height: 26px; pointer-events: none; z-index: 10; filter: drop-shadow(0 3px 6px rgba(0,0,0,0.45)); }}
"""
        html = f'<div class="yt-card" id="card"><div class="ava" id="ava">U</div><div class="meta"><div class="cname" id="cname"></div><div class="chandle" id="chandle"></div></div><div class="actions"><div class="sub-btn" id="subBtn"></div><div class="bell-wrap" id="bellWrap"><div class="ring-waves" id="waves"></div>{BELL_SVG}</div><div class="cursor" id="cursor">{CURSOR_SVG}</div></div></div>'
        apply_js = """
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
"""
        set_frame_js = """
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
"""
        m = make_ograf_manifest(slug, name, "12-step YouTube Subscribe + Cursor + Bell Ringing animation.", f"{slug}.js", 5.0, 520, 420, props, ["channelName"])
        js = make_ograf_component_js("YtSubscribeBell", defs, 520, 420, 5.0, css, html, apply_js, set_frame_js)
        emit("UltraOP - Social Media", "04 - Social Media/YouTube", "Creator and Social Media", "YouTube", slug, name, m["description"], m, js, accent_def, bg_def, "reveal")

    # ---- 2. DISCORD, INSTAGRAM, KICK, TWITCH, TIKTOK, X, ROOTER, FACEBOOK, TELEGRAM, WHATSAPP (16 PLATFORM-AUTHENTIC TEMPLATES) ----
    platforms = [
        # (slug, name, sub, folder, badge, primary_txt, secondary_txt, btn_a, btn_b, bg_hex, acc_hex, sec_hex, layout_type)
        ("dc-message-notif", "Discord Message Notification — UltraOP", "Discord", "Discord", "DISCORD", "UltraOP", "@everyone New SMP Episode is LIVE in #announcements!", "#general • Today at 8:00 PM", "View", "#313338", "#5865f2", "#23a55a", "discord_msg"),
        ("dc-join-server", "Discord Join Server Card — UltraOP", "Discord", "Discord", "INVITE", "UltraOP Gaming Hub", "14,280 Members • 1,420 Online", "Join Server", "Joined ✓", "#2b2d31", "#23a55a", "#5865f2", "discord_invite"),
        ("ig-follow-card", "Instagram Follow Animation — UltraOP", "Instagram", "Instagram", "IG", "ultraopp", "Behind the scenes & Shorts edits", "Follow", "Following", "#121212", "#e1306c", "#f56040", "ig_card"),
        ("ig-notification", "Instagram Notification Toast — UltraOP", "Instagram", "Instagram", "NEW POST", "ultraopp posted a new Reel", "Tap to watch the full breakdown", "Open", "Opened", "#ffffff", "#c13584", "#fd1d1d", "ig_toast"),
        ("kick-follow-live", "KICK Follow & Live Card — UltraOP", "KICK", "KICK", "LIVE", "ultraopp", "Streaming Minecraft Hardcore 100 Days", "Follow", "Following", "#0b0e0f", "#53fc18", "#191b1f", "kick_card"),
        ("twitch-sub-alert", "Twitch Follow & Sub Alert — UltraOP", "Twitch", "Twitch", "NEW SUB", "UltraOPViewer", "Subscribed at Tier 1 • 6 Months Streak!", "Hype!", "Thanked", "#18181b", "#9146ff", "#bf94ff", "twitch_alert"),
        ("tiktok-follow-card", "TikTok Follow & Creator Card — UltraOP", "TikTok", "TikTok", "TIKTOK", "@ultraopp", "Daily Gaming Edits & VFX", "Follow", "Following", "#121212", "#fe2c55", "#25f4ee", "tiktok_card"),
        ("x-follow-callout", "X / Twitter Follow & Post Card — UltraOP", "X / Twitter", "Twitter", "POST", "UltraOP", "@ultraopp • Dropping the full pack tonight!", "Follow", "Following", "#000000", "#1d9bf0", "#eff3f4", "x_card"),
        ("rooter-live-follow", "Rooter Stream Follow Card — UltraOP", "Rooter", "Rooter", "LIVE", "UltraOP Gaming", "Watch live tournaments on Rooter", "Follow", "Following", "#111827", "#ff4d00", "#fb923c", "kick_card"),
        ("fb-follow-page", "Facebook Page Follow Card — UltraOP", "Facebook", "Facebook", "PAGE", "UltraOP Studio", "Gaming Creator • 120K Followers", "Follow", "Following", "#242526", "#1877f2", "#e4e6eb", "ig_card"),
        ("tg-channel-join", "Telegram Channel Join Toast — UltraOP", "Telegram", "Other Platforms", "CHANNEL", "UltraOP Updates", "Join for project files & SFX drops", "Join Channel", "Joined", "#17212b", "#2aabee", "#ffffff", "discord_invite"),
        ("wa-community-alert", "WhatsApp Channel Alert — UltraOP", "WhatsApp", "Other Platforms", "CHANNEL", "UltraOP Official", "New gaming pack update released!", "Follow", "Following", "#111b21", "#25d366", "#e9edef", "discord_invite"),
        ("yt-like-comment-share", "YouTube Like + Comment + Share Bar — UltraOP", "YouTube", "YouTube", "ENGAGE", "Enjoying the Video?", "Drop a Like, Comment & Share with a friend!", "Liked 👍", "Shared", "#0f0f0f", "#3ea6ff", "#ffffff", "engagement_bar"),
        ("yt-member-alert", "YouTube Membership & Super Alert — UltraOP", "YouTube", "YouTube", "MEMBER", "Welcome to UltraOP VIP!", "Thank you for supporting the channel", "Joined", "VIP", "#0f0f0f", "#2ba640", "#fde047", "twitch_alert"),
        ("creator-code-bar", "Creator Code & Sponsor Callout — UltraOP", "Sponsor & Creator Code", "Other Platforms", "CODE", "USE CODE: ULTRAOP", "Support the channel in the Item Shop!", "Copied!", "Active", "#090d16", "#facc15", "#38bdf8", "sponsor_bar"),
        ("social-lower-third", "Multi-Platform Social Handle Pill — UltraOP", "Social Lower Third", "Other Platforms", "FOLLOW", "@ultraopp", "YouTube • Instagram • Kick • Discord", "Follow", "Thanks!", "#0f172a", "#38bdf8", "#a855f7", "sponsor_bar"),
    ]
    for slug, name, sub, folder, badge, def_title, def_sub, btn_a, btn_b, bg_hex, acc_hex, sec_hex, layout_type in platforms:
        props = {
            "badge": prop_str("Platform / Status Tag", badge),
            "title": prop_str("Display Name / Title", def_title),
            "subtitle": prop_str("Handle / Message", def_sub),
            "ctaBefore": prop_str("Button Initial", btn_a),
            "ctaAfter": prop_str("Button Clicked", btn_b),
            "avatarImage": prop_image("Profile / Server Icon PNG"),
            "cardBg": prop_color("Card Background", bg_hex),
            "accentColor": prop_color("Platform Accent", acc_hex),
            "secondaryColor": prop_color("Secondary Accent", sec_hex),
            "position": prop_select("Position", [("bl", "Bottom Left"), ("bc", "Bottom Center"), ("br", "Bottom Right"), ("tr", "Top Right")], "tr" if "notif" in slug or "alert" in slug else "bl"),
            "scale": prop_num("Scale", 1.0, 0.5, 1.8),
        }
        defs = {k: v["default"] for k, v in props.items()}
        css = f"""
:host {{ position: absolute; inset: 0; display: block; pointer-events: none; font-family: "Inter", "Segoe UI", sans-serif; }}
.scene {{ position: absolute; inset: 0; opacity: 0; }}
.soc-card {{
  position: absolute; display: flex; align-items: center; gap: 15px; padding: 14px 20px;
  border-radius: {"8px" if "discord" in layout_type or "kick" in layout_type else "18px"};
  box-shadow: 0 18px 42px rgba(0,0,0,0.5);
  border-left: 4px solid var(--acc);
  min-width: 420px; max-width: 760px; color: #f8fafc;
}}
.ava {{
  position: relative; width: 52px; height: 52px; border-radius: {"14px" if "discord" in layout_type else "50%"};
  background: linear-gradient(135deg, var(--acc), var(--sec));
  display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 22px; color: #fff; flex-shrink: 0;
  box-shadow: {"0 0 0 3px var(--acc), 2px 0 0 3px var(--sec)" if layout_type == "tiktok_card" else ("0 0 0 3px var(--acc)" if layout_type == "ig_card" else "none")};
}}
.ava img {{ width: 100%; height: 100%; border-radius: inherit; object-fit: cover; }}
.dot {{ position: absolute; bottom: -2px; right: -2px; width: 14px; height: 14px; border-radius: 50%; background: #23a55a; border: 3px solid #2b2d31; display: {"block" if "discord" in layout_type else "none"}; }}
.body {{ flex: 1; min-width: 0; }}
.top-line {{ display: flex; align-items: center; gap: 8px; }}
.badge {{ padding: 2px 8px; border-radius: 6px; background: var(--acc); color: {"#090d16" if acc_hex in ("#53fc18","#facc15") else "#ffffff"}; font-size: 11px; font-weight: 900; letter-spacing: 0.7px; }}
.ttl {{ font-size: 20px; font-weight: 800; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.sub {{ font-size: 14px; opacity: 0.82; margin-top: 3px; line-height: 1.3; }}
.cta-wrap {{ position: relative; flex-shrink: 0; }}
.cta {{ padding: 9px 18px; border-radius: 10px; font-weight: 800; font-size: 14px; background: var(--acc); color: {"#090d16" if acc_hex in ("#53fc18","#facc15") else "#ffffff"}; }}
.cur {{ position: absolute; width: 22px; height: 22px; top: 14px; left: 32px; }}
"""
        html = f'<div class="soc-card" id="card"><div class="ava" id="ava"><span id="ini">U</span><div class="dot"></div></div><div class="body"><div class="top-line"><span class="badge" id="badge"></span><span class="ttl" id="ttl"></span></div><div class="sub" id="sub"></div></div><div class="cta-wrap"><div class="cta" id="cta"></div><div class="cur" id="cur">{CURSOR_SVG}</div></div></div>'
        apply_js = """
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
"""
        set_frame_js = """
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
"""
        m = make_ograf_manifest(slug, name, f"Platform-authentic {sub} animated graphic with replaceable avatar & cursor click.", f"{slug}.js", 4.5, 420, 350, props, ["title"])
        js = make_ograf_component_js("PlatformSocialCard", defs, 420, 350, 4.5, css, html, apply_js, set_frame_js)
        emit("UltraOP - Social Media", f"04 - Social Media/{folder}", "Creator and Social Media", sub, slug, name, m["description"], m, js, acc_hex, sec_hex, "reveal")

    # ---- 3. TEXT & TYPOGRAPHY OGRAF TEMPLATES (24 DISTINCT STYLES: MINECRAFT, ROBLOX, GENERAL) ----
    typo_defs = [
        # Minecraft (12)
        ("mc-txt-diamond", "Minecraft Diamond Block Title — UltraOP", "Minecraft", "Minecraft Block Text", "DIAMOND!", "#2ce8f5", "#0ea5e9", "#083344", "pixel_block"),
        ("mc-txt-emerald", "Minecraft Emerald Block Title — UltraOP", "Minecraft", "Minecraft Block Text", "EMERALD!", "#34d399", "#059669", "#064e3b", "pixel_block"),
        ("mc-txt-gold", "Minecraft Gold Ingot Title — UltraOP", "Minecraft", "Minecraft Block Text", "GOLDEN!", "#fef08a", "#eab308", "#713f12", "pixel_block"),
        ("mc-txt-netherite", "Minecraft Netherite Forged Title — UltraOP", "Minecraft", "Minecraft Block Text", "NETHERITE", "#94a3b8", "#a855f7", "#1e1b24", "pixel_block"),
        ("mc-txt-obsidian", "Minecraft Obsidian Portal Title — UltraOP", "Minecraft", "Minecraft Block Text", "THE NETHER", "#c084fc", "#6b21a8", "#0f0720", "pixel_block"),
        ("mc-txt-lava", "Minecraft Magma & Lava Title — UltraOP", "Minecraft", "Minecraft Block Text", "MAGMA CORE", "#fde047", "#ef4444", "#450a0a", "pixel_block"),
        ("mc-txt-ice", "Minecraft Packed Ice Title — UltraOP", "Minecraft", "Minecraft Block Text", "FROZEN PEAK", "#e0f2fe", "#38bdf8", "#0c4a6e", "pixel_block"),
        ("mc-txt-tnt", "Minecraft TNT Explosive Title — UltraOP", "Minecraft", "Minecraft Block Text", "BOOM!!", "#ffffff", "#ef4444", "#7f1d1d", "pixel_block"),
        ("mc-txt-grass", "Minecraft Grass & Dirt Title — UltraOP", "Minecraft", "Minecraft Block Text", "SURVIVAL", "#4ade80", "#854d0e", "#3f2e18", "pixel_block"),
        ("mc-txt-stone", "Minecraft Cobblestone Carved Title — UltraOP", "Minecraft", "Minecraft Block Text", "DUNGEON", "#e2e8f0", "#64748b", "#1e293b", "pixel_block"),
        ("mc-txt-enchant", "Minecraft Enchantment Rune Title — UltraOP", "Minecraft", "Minecraft Enchantment Text", "SHARPNESS V", "#e879f9", "#818cf8", "#2e1065", "enchant"),
        ("mc-txt-smp-story", "Minecraft SMP Story Chapter Title — UltraOP", "Minecraft", "Minecraft SMP Story Titles", "THE FALL OF L'MANBERG", "#fef3c7", "#f59e0b", "#111827", "cinematic_letter"),
        # Roblox (6)
        ("rb-txt-obby", "Roblox Obby Bold Title — UltraOP", "Roblox", "Roblox Text", "MEGA OBBY!", "#22c55e", "#facc15", "#052e16", "candy"),
        ("rb-txt-candy", "Roblox Candy Glossy Title — UltraOP", "Roblox", "Roblox Candy Text", "SUGAR RUSH!", "#f472b6", "#38bdf8", "#500724", "candy"),
        ("rb-txt-simulator", "Roblox Simulator Multiplier Title — UltraOP", "Roblox", "Roblox Simulator Text", "x100 COINS!", "#fde047", "#f97316", "#431407", "candy"),
        ("rb-txt-arcade", "Roblox Arcade Pop Title — UltraOP", "Roblox", "Roblox Arcade Text", "LEVEL CLEAR!", "#38bdf8", "#a855f7", "#1e1b4b", "candy"),
        ("rb-txt-horror", "Roblox Monster Warning Title — UltraOP", "Roblox", "Roblox Horror Text", "RUN NOW!", "#ef4444", "#7f1d1d", "#09090b", "horror_shake"),
        ("rb-txt-victory", "Roblox Victory Crown Title — UltraOP", "Roblox", "Roblox Victory Text", "VICTORY!", "#facc15", "#22c55e", "#14532d", "candy"),
        # General Kinetic / Letter-by-Letter (6)
        ("gen-txt-letter-pop", "Letter-by-Letter Elastic Pop — UltraOP", "Text and Typography", "Kinetic Typography", "WATCH THIS!", "#ffffff", "#38bdf8", "#0f172a", "letter_pop"),
        ("gen-txt-typewriter", "Typewriter Terminal Reveal — UltraOP", "Text and Typography", "Typewriter", "ACCESS GRANTED_", "#22c55e", "#10b981", "#022c22", "typewriter"),
        ("gen-txt-word-slam", "Word-by-Word Impact Slam — UltraOP", "Text and Typography", "Kinetic Typography", "NO WAY THAT WORKED", "#facc15", "#ef4444", "#18181b", "word_slam"),
        ("gen-txt-glitch-reveal", "Cyber Glitch Text Reveal — UltraOP", "Text and Typography", "Glitch Text", "SYSTEM BREACH", "#22d3ee", "#f43f5e", "#09090b", "glitch_txt"),
        ("gen-txt-gradient-sweep", "Animated Gradient Hero Title — UltraOP", "Text and Typography", "Gradient Text", "ULTRAOP STUDIO", "#38bdf8", "#ec4899", "#0f172a", "gradient_sweep"),
        ("gen-txt-glass-title", "Glassmorphic Gaming Title — UltraOP", "Text and Typography", "Glass Text", "DOCUMENTARY", "#f8fafc", "#38bdf8", "#0f172a", "cinematic_letter"),
    ]
    for slug, name, cat_name, sub, def_txt, c1, c2, shadow_c, anim_mode in typo_defs:
        props = {
            "text": prop_str("Text Content", def_txt),
            "subtext": prop_str("Optional Sub-line", ""),
            "colorTop": prop_color("Top / Primary Color", c1),
            "colorBottom": prop_color("Bottom / Gradient Color", c2),
            "outlineColor": prop_color("Outline / Shadow Color", shadow_c),
            "fontSize": prop_num("Font Size (px)", 92, 32, 220, integer=True),
            "letterSpacing": prop_num("Letter Spacing (px)", 3, -4, 32, integer=True),
            "animSpeed": prop_num("Animation Speed", 1.0, 0.3, 3.0),
            "posY": prop_num("Vertical Position (%)", 50, 10, 90, integer=True),
        }
        defs = {k: v["default"] for k, v in props.items()}
        is_mc = cat_name == "Minecraft"
        font_stack = '"Monocraft", "Courier New", monospace' if is_mc else ('"Fredoka", "Montserrat", sans-serif' if cat_name == "Roblox" else '"Montserrat", "Segoe UI", sans-serif')
        css = f"""
:host {{ position: absolute; inset: 0; display: block; pointer-events: none; font-family: {font_stack}; }}
.scene {{ position: absolute; inset: 0; opacity: 0; }}
.stage {{ position: absolute; left: 50%; transform: translate(-50%, -50%); text-align: center; width: 88%; }}
.main-line {{
  display: inline-flex; flex-wrap: wrap; justify-content: center; font-weight: 900; line-height: 1.08;
  filter: drop-shadow(0 8px 0 var(--shd)) drop-shadow(0 18px 30px rgba(0,0,0,0.55));
}}
.glyph {{
  display: inline-block;
  background: linear-gradient(180deg, var(--c1) 0%, var(--c2) 100%);
  -webkit-background-clip: text; color: transparent;
  -webkit-text-stroke: 2px var(--shd);
}}
.sub-line {{ font-size: 26px; font-weight: 700; color: #f8fafc; margin-top: 12px; text-shadow: 0 3px 10px rgba(0,0,0,0.8); letter-spacing: 2px; }}
"""
        html = '<div class="stage" id="stage"><div class="main-line" id="line"></div><div class="sub-line" id="sub"></div></div>'
        apply_js = f"""
const st=r.getElementById("stage"); st.style.top=s.posY+"%";
this.style.setProperty("--c1", s.colorTop);
this.style.setProperty("--c2", s.colorBottom);
this.style.setProperty("--shd", s.outlineColor);
const line=r.getElementById("line");
line.style.fontSize=s.fontSize+"px"; line.style.letterSpacing=s.letterSpacing+"px";
const tokens = "{anim_mode}"==="word_slam" ? (s.text||"").split(/\\s+/) : Array.from(s.text||"");
line.innerHTML = tokens.map((ch, idx) => `<span class="glyph" data-i="${{idx}}">${{ch===" "?"&nbsp;":escapeHtml(ch)}}</span>${{"{anim_mode}"==="word_slam"?"&nbsp;":""}}`).join("");
const sub=r.getElementById("sub"); sub.textContent=s.subtext||""; sub.style.display=s.subtext?"block":"none";
"""
        set_frame_js = f"""
let outP=1;
if(seconds<0) outP=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1));
if(outP<=0.001){{scene.style.opacity="0";return;}}
scene.style.opacity=String(outP);
const glyphs = r.querySelectorAll(".glyph");
const spd = Number(s.animSpeed || 1.0);
const tSec = Math.max(0, seconds) * spd;
glyphs.forEach((el, i) => {{
  const delay = i * 0.045;
  const p = easeOutBack(clamp((tSec - delay) / 0.32, 0, 1), 1.6);
  if ("{anim_mode}" === "typewriter") {{
    el.style.opacity = tSec >= i * 0.055 ? "1" : "0";
    el.style.transform = "none";
  }} else if ("{anim_mode}" === "horror_shake" || "{anim_mode}" === "glitch_txt") {{
    const jx = (seededRand(Math.floor(absSeconds*24), i*2)-0.5) * 6;
    const jy = (seededRand(Math.floor(absSeconds*24), i*2+1)-0.5) * 6;
    el.style.opacity = String(clamp(p, 0, 1));
    el.style.transform = `translate3d(${{jx.toFixed(1)}}px, ${{jy.toFixed(1)}}px, 0) scale(${{(0.6 + 0.4*p).toFixed(3)}})`;
  }} else {{
    el.style.opacity = String(clamp(p, 0, 1));
    el.style.transform = `translate3d(0, ${{(1-p)*36}}px, 0) scale(${{p.toFixed(3)}})`;
  }}
}});
"""
        m = make_ograf_manifest(slug, name, f"Editable {sub} animated typography template with gradient, outline, and per-glyph motion.", f"{slug}.js", 4.0, 500, 350, props, ["text"])
        js = make_ograf_component_js("UltraOpTypography", defs, 500, 350, 4.0, css, html, apply_js, set_frame_js)
        cat_folder = "UltraOP - Typography"
        lib_folder = f"09 - Text and Typography/{cat_name}"
        emit(cat_folder, lib_folder, cat_name, sub, slug, name, m["description"], m, js, c1, c2, "typography")

    # ---- 4. ANIMATED GAMING SUBTITLES (16 TEMPLATES) ----
    sub_defs = [
        ("sub-word-highlight", "Word-by-Word Highlight Subtitle — UltraOP", "Word Highlight", "WAIT DID YOU JUST SEE THAT?!", "word_hl", "#facc15", "#ffffff", "#000000aa"),
        ("sub-karaoke-sweep", "Karaoke Color Sweep Subtitle — UltraOP", "Karaoke", "WE ONLY HAVE ONE HEART LEFT", "karaoke", "#22d3ee", "#ffffff", "#0f172acc"),
        ("sub-speaker-id", "Speaker ID Color-Coded Subtitle — UltraOP", "Speaker ID", "ULTRAOP: Guard the Nether Portal!", "speaker", "#38bdf8", "#f8fafc", "#090d16dd"),
        ("sub-word-pop", "Individual Word Pop Subtitle — UltraOP", "Word Pop", "NO WAY WE SURVIVED THAT", "word_pop", "#22c55e", "#ffffff", "#00000000"),
        ("sub-comedy-bounce", "Comedy Reaction Caption — UltraOP", "Comedy Subtitle", "BRO WHAT ARE YOU DOING?!", "comedy", "#fde047", "#ffffff", "#00000000"),
        ("sub-horror-whisper", "Horror Glitch & Tremor Subtitle — UltraOP", "Horror Subtitle", "Something is right behind us...", "horror", "#ef4444", "#fca5a5", "#09090bcc"),
        ("sub-cinematic-doc", "Cinematic Documentary Subtitle — UltraOP", "Cinematic Subtitle", "And on day ninety-nine, everything changed.", "cine", "#f8fafc", "#cbd5e1", "#00000099"),
        ("sub-mc-pixel", "Minecraft Pixel Subtitle — UltraOP", "Minecraft Subtitle", "Found 12 Diamonds at Y -58!", "mc_pixel", "#55ff55", "#ffffff", "#00000099"),
        ("sub-roblox-arcade", "Roblox Arcade Gaming Subtitle — UltraOP", "Roblox Subtitle", "SPEEDRUN WORLD RECORD PACE!", "rb_arcade", "#ec4899", "#ffffff", "#1e1b4bcc"),
        ("sub-shorts-hook", "Large Shorts Hook Caption (9:16 Safe) — UltraOP", "Shorts Caption", "1% CHANCE TO CLUTCH THIS", "word_pop", "#f97316", "#ffffff", "#00000000"),
        ("sub-emphasis-box", "Pill Box Word Emphasis Subtitle — UltraOP", "Emphasis", "NEVER DIG STRAIGHT DOWN", "pill_hl", "#ef4444", "#ffffff", "#111827dd"),
        ("sub-debate-p1", "Co-Op Player 1 Cyan Caption — UltraOP", "Color-Coded Dialogue", "PLAYER 1: Watch the flank!", "speaker", "#22d3ee", "#e0f2fe", "#083344cc"),
        ("sub-debate-p2", "Co-Op Player 2 Coral Caption — UltraOP", "Color-Coded Dialogue", "PLAYER 2: I got the shield!", "speaker", "#fb7185", "#ffe4e6", "#4c0519cc"),
        ("sub-panic-shout", "Loud Shout Shaking Caption — UltraOP", "Reaction Caption", "RUN RUN RUN!!", "horror", "#facc15", "#ef4444", "#00000000"),
        ("sub-narrator-type", "Storyteller Typewriter Subtitle — UltraOP", "Narration", "Nobody knew what was inside the vault.", "type", "#fde047", "#f8fafc", "#0f172acc"),
        ("sub-clean-minimal", "Clean YouTube Retention Subtitle — UltraOP", "Minimal Gaming", "Let's test this in survival mode.", "word_hl", "#38bdf8", "#f8fafc", "#00000088"),
    ]
    for slug, name, sub, def_txt, smode, acc_c, base_c, bg_c in sub_defs:
        props = {
            "captionText": prop_str("Caption Line", def_txt, multiline=True),
            "highlightColor": prop_color("Active Word Color", acc_c),
            "baseColor": prop_color("Base Text Color", base_c),
            "bgColor": prop_color("Backdrop Color", bg_c, alpha=True),
            "fontSize": prop_num("Font Size (px)", 52, 24, 110, integer=True),
            "wordsPerSec": prop_num("Speech Speed (Words/s)", 3.2, 0.8, 8.0),
            "posY": prop_num("Bottom Offset (px)", 115, 20, 900, integer=True),
            "maxWidthPx": prop_num("Wrap Width (px)", 1280, 400, 1800, integer=True),
        }
        defs = {k: v["default"] for k, v in props.items()}
        f_stack = '"Monocraft", "Courier New", monospace' if smode == "mc_pixel" else ('"Fredoka", "Montserrat", sans-serif' if smode in ("rb_arcade", "comedy") else '"Montserrat", "Segoe UI", sans-serif')
        css = f"""
:host {{ position: absolute; inset: 0; display: block; pointer-events: none; font-family: {f_stack}; }}
.scene {{ position: absolute; inset: 0; opacity: 0; display: flex; justify-content: center; }}
.sub-wrap {{
  position: absolute; display: flex; flex-wrap: wrap; justify-content: center; align-items: center;
  gap: 10px 14px; padding: 12px 24px; border-radius: {"4px" if smode=="mc_pixel" else "16px"};
  text-align: center; line-height: 1.25;
}}
.w {{
  display: inline-block; font-weight: 900;
  text-shadow: 0 4px 0 #09090b, 0 8px 18px rgba(0,0,0,0.8);
  -webkit-text-stroke: {"2px #09090b" if smode in ("word_pop","comedy","rb_arcade") else "0px transparent"};
  padding: 2px 6px; border-radius: 8px;
}}
"""
        html = '<div class="sub-wrap" id="wrap"></div>'
        apply_js = """
const wrap=r.getElementById("wrap");
wrap.style.background=s.bgColor;
wrap.style.bottom=s.posY+"px";
wrap.style.maxWidth=s.maxWidthPx+"px";
wrap.style.fontSize=s.fontSize+"px";
const words=(s.captionText||"").trim().split(/\\s+/).filter(Boolean);
wrap.innerHTML=words.map((w,i)=>`<span class="w" data-i="${i}">${escapeHtml(w)}</span>`).join("");
"""
        set_frame_js = f"""
let vis=1;
if(seconds<0) vis=1-easeInCubic(clamp(-seconds/OUTRO_SECONDS,0,1));
else if(seconds<0.14) vis=easeOutBack(clamp(seconds/0.14,0,1), 1.4);
if(vis<=0.001){{scene.style.opacity="0";return;}} scene.style.opacity="1";
const wrap=r.getElementById("wrap"); wrap.style.opacity=String(clamp(vis,0,1));
const spans=r.querySelectorAll(".w");
const total=Math.max(1, spans.length);
const activeFloat = Math.max(0, seconds) * Number(s.wordsPerSec || 3.2);
const activeIdx = Math.min(total - 1, Math.floor(activeFloat));
spans.forEach((sp, i) => {{
  const isActive = i === activeIdx;
  const isPast = i < activeIdx;
  const localT = clamp(activeFloat - i, 0, 1);
  if ("{smode}" === "type") {{
    sp.style.opacity = i <= activeIdx ? "1" : "0";
    sp.style.color = isActive ? s.highlightColor : s.baseColor;
    sp.style.transform = "none";
  }} else {{
    sp.style.opacity = "1";
    sp.style.color = (isActive || (("{smode}" === "karaoke") && isPast)) ? s.highlightColor : s.baseColor;
    sp.style.background = ("{smode}" === "pill_hl" && isActive) ? "rgba(255,255,255,0.18)" : "transparent";
    const pop = isActive ? 1 + Math.sin(clamp(localT * 2, 0, 1) * Math.PI) * 0.16 : 1;
    const jx = "{smode}" === "horror" ? (seededRand(Math.floor(absSeconds*24), i)-0.5)*5 : 0;
    sp.style.transform = `translate3d(${{jx.toFixed(1)}}px, 0, 0) scale(${{pop.toFixed(3)}})`;
  }}
}});
"""
        m = make_ograf_manifest(slug, name, f"Animated {sub} gaming subtitle preset with word-level timing speed control.", f"{slug}.js", 3.5, 160, 200, props, ["captionText"])
        js = make_ograf_component_js("UltraOpSubtitle", defs, 160, 200, 3.5, css, html, apply_js, set_frame_js)
        emit("UltraOP - Subtitles", "09 - Text and Typography/Subtitles", "Text and Typography", sub, slug, name, m["description"], m, js, acc_c, base_c, "typography")

    return records
