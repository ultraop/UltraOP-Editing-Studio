"""
UltraOP PNG, Pixel-Art, Roblox GUI, & Graphics Generator
Creates crisp, transparent high-res PNGs (and nearest-neighbor pixel art for Minecraft)
for 01 - Minecraft/PNG, 02 - Roblox/PNG+HUD+GUI, and 05 - Graphics/.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any
from PIL import Image, ImageDraw, ImageFont


def _hex(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def _font(sz: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\seguiemj.ttf"):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def _draw_pixel_grid(grid: list[str], palette: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    h = len(grid)
    w = len(grid[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in palette:
                im.putpixel((x, y), palette[ch])
    return im


def _save_pixel_asset(
    im_1x: Image.Image,
    out_dir: Path,
    stem: str,
    cat: str,
    sub: str,
    desc: str,
    records: list[dict[str, Any]],
) -> None:
    dir_1x = out_dir / "1x"
    dir_8x = out_dir / "8x_Nearest"
    dir_1x.mkdir(parents=True, exist_ok=True)
    dir_8x.mkdir(parents=True, exist_ok=True)
    p1 = dir_1x / f"{stem}.png"
    p8 = dir_8x / f"{stem}.png"
    im_1x.save(p1, "PNG")
    im_1x.resize((im_1x.width * 8, im_1x.height * 8), Image.Resampling.NEAREST).save(p8, "PNG")
    records.append({
        "id": f"PNG_{cat}_{stem}",
        "name": f"{stem.replace('_', ' ')} — UltraOP",
        "category": cat,
        "subcategory": sub,
        "kind": "png_sprite",
        "editability": "pixel_nearest_png",
        "compatibility": "free_and_studio",
        "description": f"{desc} (includes 1x original + 8x nearest-neighbor PNG).",
        "file_path": str(p8),
        "browser_thumb": str(p8),
        "tags": [cat.lower(), sub.lower(), "png", "pixel-art"],
    })


def build_minecraft_core_pngs(lib_root: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    mc_png = lib_root / "01 - Minecraft" / "PNG"

    # Authentic 9x9 Hearts
    heart_grid = [
        ".OO...OO.",
        "ORRO.ORRO",
        "OWRRRORRO",
        "ORRRRRRRO",
        "ORRRRRRRO",
        ".ORRRRRO.",
        "..ORRRO..",
        "...ORO...",
        "....O....",
    ]
    heart_palettes = [
        ("Heart_Full", {"O": _hex("#000000"), "R": _hex("#ff1313"), "W": _hex("#ffbdbd")}, "Classic full survival heart"),
        ("Heart_Hardcore", {"O": _hex("#000000"), "R": _hex("#dc0000"), "W": _hex("#181818")}, "Hardcore survival heart"),
        ("Heart_Golden_Absorption", {"O": _hex("#000000"), "R": _hex("#facc15"), "W": _hex("#fef9c3")}, "Golden Apple absorption heart"),
        ("Heart_Poison", {"O": _hex("#000000"), "R": _hex("#789e1f"), "W": _hex("#d9f99d")}, "Poison status heart"),
        ("Heart_Wither", {"O": _hex("#000000"), "R": _hex("#27272a"), "W": _hex("#52525b")}, "Wither effect heart"),
        ("Heart_Empty", {"O": _hex("#000000"), "R": _hex("#2e2e2e"), "W": _hex("#3f3f3f")}, "Empty heart container"),
    ]
    for stem, pal, desc in heart_palettes:
        _save_pixel_asset(_draw_pixel_grid(heart_grid, pal), mc_png / "Hearts", stem, "Minecraft", "Hearts", desc, records)

    # Armor 9x9
    armor_grid = [
        ".OO...OO.",
        "OAAO.OAAO",
        "OAAAAAAAO",
        "OAAAAAAAO",
        "OAAAAAAAO",
        "OAAAAAAAO",
        ".OAAAAAO.",
        "..OAAAO..",
        "...OOO...",
    ]
    _save_pixel_asset(_draw_pixel_grid(armor_grid, {"O": _hex("#000000"), "A": _hex("#cbd5e1")}), mc_png / "Armor", "Armor_Full", "Minecraft", "Armor", "Classic armor HUD icon", records)
    _save_pixel_asset(_draw_pixel_grid(armor_grid, {"O": _hex("#000000"), "A": _hex("#334155")}), mc_png / "Armor", "Armor_Empty", "Minecraft", "Armor", "Empty armor HUD slot", records)

    # Swords (Diamond, Netherite, Gold, Iron) 16x16
    sword_grid = [
        ".............OOO",
        "............OBBO",
        "...........OBWBO",
        "..........OBWBO.",
        ".........OBWBO..",
        "........OBWBO...",
        "..OO...OBWBO....",
        "..OGOOOBWBO.....",
        "...OGGGWBO......",
        "....OGGGO.......",
        "...OHOGGGO......",
        "..OHO..OGO......",
        ".OHO....OO......",
        "OHO.............",
        "OO..............",
        "................",
    ]
    sword_mats = [
        ("Weapons", "Sword_Diamond", "#185c6b", "#2ce8f5", "#b8fbff", "#1e3a8a", "#7c4d25", "Diamond Sword sprite"),
        ("Weapons", "Sword_Netherite", "#1e1b24", "#524d58", "#8b8594", "#3f3b44", "#5c391c", "Netherite Sword sprite"),
        ("Weapons", "Sword_Golden", "#713f12", "#facc15", "#fef08a", "#a16207", "#7c4d25", "Golden Sword sprite"),
        ("Weapons", "Sword_Iron", "#334155", "#cbd5e1", "#f8fafc", "#64748b", "#7c4d25", "Iron Sword sprite"),
    ]
    for sub, stem, o, b, w, g, h, desc in sword_mats:
        pal = {"O": _hex(o), "B": _hex(b), "W": _hex(w), "G": _hex(g), "H": _hex(h)}
        _save_pixel_asset(_draw_pixel_grid(sword_grid, pal), mc_png / sub, stem, "Minecraft", sub, desc, records)

    # Pickaxes 16x16
    pick_grid = [
        "....OOOOOO......",
        "...OBWWWWBO.....",
        "..OBBBOOOOBO....",
        ".........OBBO...",
        "........OHOBO...",
        ".......OHOOBO...",
        "......OHO..OO...",
        ".....OHO........",
        "....OHO.........",
        "...OHO..........",
        "..OHO...........",
        ".OHO............",
        "OHO.............",
        "OO..............",
        "................",
        "................",
    ]
    for stem, o, b, w, desc in [
        ("Pickaxe_Diamond", "#185c6b", "#2ce8f5", "#b8fbff", "Diamond Pickaxe sprite"),
        ("Pickaxe_Netherite", "#1e1b24", "#524d58", "#9ca3af", "Netherite Pickaxe sprite"),
    ]:
        _save_pixel_asset(_draw_pixel_grid(pick_grid, {"O": _hex(o), "B": _hex(b), "W": _hex(w), "H": _hex("#7c4d25")}), mc_png / "Tools", stem, "Minecraft", "Tools", desc, records)

    # Items & Blocks (Diamond, Emerald, Golden Apple, Creeper Face, Steve Head, TNT)
    gem_grid = [
        "......OOOO......",
        "....OOBWWBOO....",
        "...OBBWWWWBBO...",
        "..OBWWWWBBBBBO..",
        "..OBWWBBBBBBBO..",
        "..OBBBBBBBBBBO..",
        "...OBBBBBBBBO...",
        "....OBBBBBBO....",
        ".....OBBBBO.....",
        "......OOOO......",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    for stem, o, b, w, desc in [
        ("Item_Diamond", "#185c6b", "#2ce8f5", "#d8feff", "Diamond gem sprite"),
        ("Item_Emerald", "#065f46", "#10b981", "#a7f3d0", "Emerald gem sprite"),
        ("Item_Golden_Apple", "#713f12", "#facc15", "#fef9c3", "Golden Apple item sprite"),
        ("Item_Ender_Pearl", "#042f2e", "#14b8a6", "#99f6e4", "Ender Pearl item sprite"),
    ]:
        _save_pixel_asset(_draw_pixel_grid(gem_grid, {"O": _hex(o), "B": _hex(b), "W": _hex(w)}), mc_png / "Items", stem, "Minecraft", "Items", desc, records)

    creeper_grid = [
        "GGGGGGGGGGGGGGGG",
        "GLLLLGGGGGGLLLLG",
        "GGLLLLGGGGLLLLGG",
        "GGLLLLGGGGLLLLGG",
        "GGBBBBGGGGGBBBBG",
        "GGBBBBGGGGGBBBBG",
        "GGBBBBGGGGGBBBBG",
        "GGGGGGGBBGGGGGGG",
        "GGGGGBBBBBGGGGGG",
        "GGGGGBBBBBGGGGGG",
        "GGGGGBBBBBGGGGGG",
        "GGGGGBBGGBBGGGGG",
        "GGGGGBBGGBBGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGG",
    ]
    _save_pixel_asset(_draw_pixel_grid(creeper_grid, {"G": _hex("#22c55e"), "L": _hex("#4ade80"), "B": _hex("#09090b")}), mc_png / "Mobs", "Mob_Creeper_Face", "Minecraft", "Mobs", "Creeper face 16x16 sprite", records)

    # HUD Hotbar & Advancement Toast Plates (native 182x22 & 160x32)
    hb = Image.new("RGBA", (182, 22), _hex("#212121"))
    d = ImageDraw.Draw(hb)
    d.rectangle([0, 0, 181, 21], outline=_hex("#000000"))
    for i in range(9):
        x0 = 2 + i * 20
        d.rectangle([x0, 2, x0 + 18, 19], fill=_hex("#8b8b8b"), outline=_hex("#373737"))
    _save_pixel_asset(hb, mc_png / "HUD", "HUD_Hotbar_9Slot", "Minecraft", "HUD", "182x22 9-slot hotbar frame", records)

    toast = Image.new("RGBA", (160, 32), _hex("#212121"))
    td = ImageDraw.Draw(toast)
    td.rectangle([0, 0, 159, 31], outline=_hex("#000000"))
    td.rectangle([1, 1, 158, 30], outline=_hex("#555555"))
    _save_pixel_asset(toast, mc_png / "Advancements", "Advancement_Toast_Plate", "Minecraft", "Advancements", "160x32 Advancement toast frame", records)

    return records


def build_roblox_and_graphics_pngs(lib_root: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    rb_png = lib_root / "02 - Roblox" / "PNG"
    gfx_root = lib_root / "05 - Graphics"

    def save_vec(out_path: Path, cat: str, sub: str, name: str, desc: str, draw_fn) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(im), im)
        im.save(out_path, "PNG")
        records.append({
            "id": f"GFX_{cat}_{out_path.stem}",
            "name": f"{name} — UltraOP",
            "category": cat,
            "subcategory": sub,
            "kind": "png_graphic",
            "editability": "transparent_png_512",
            "compatibility": "free_and_studio",
            "description": desc,
            "file_path": str(out_path),
            "browser_thumb": str(out_path),
            "tags": [cat.lower(), sub.lower(), "png", "transparent"],
        })

    # 1. Roblox Exclusive PNG Assets (Coins, Gems, Crowns, Rarity Badges, Warnings, Checkpoints, Cursors)
    save_vec(rb_png / "Coin_Gold.png", "Roblox", "Currency Graphics", "Roblox Gold Coin", "High-res glossy Roblox simulator coin PNG.", lambda d, _: (
        d.ellipse([48, 48, 464, 464], fill=_hex("#facc15"), outline=_hex("#b45309"), width=18),
        d.ellipse([88, 88, 424, 424], fill=_hex("#fde047"), outline=_hex("#ca8a04"), width=10),
        d.text((256, 256), "$", fill=_hex("#92400e"), font=_font(210), anchor="mm"),
    ))
    save_vec(rb_png / "Gem_Diamond.png", "Roblox", "Currency Graphics", "Roblox Blue Gem", "Vibrant simulator gem icon PNG.", lambda d, _: (
        d.polygon([(140, 96), (372, 96), (456, 204), (256, 432), (56, 204)], fill=_hex("#22d3ee"), outline=_hex("#0e7490"), width=14),
        d.polygon([(168, 114), (344, 114), (390, 204), (256, 376), (122, 204)], fill=_hex("#67e8f9")),
    ))
    save_vec(rb_png / "Crown_Winner.png", "Roblox", "Reward Icons", "Roblox Winner Crown", "Golden Victory Crown icon PNG.", lambda d, _: (
        d.polygon([(72, 368), (72, 160), (168, 256), (256, 116), (344, 256), (440, 160), (440, 368)], fill=_hex("#facc15"), outline=_hex("#b45309"), width=14),
        d.rounded_rectangle([72, 340, 440, 404], radius=16, fill=_hex("#eab308"), outline=_hex("#92400e"), width=12),
    ))
    for tier, c_fill, c_out in [("Common", "#94a3b8", "#475569"), ("Rare", "#38bdf8", "#0369a1"), ("Epic", "#a855f7", "#6b21a8"), ("Legendary", "#facc15", "#b45309"), ("Mythic", "#ec4899", "#9d174d")]:
        save_vec(rb_png / f"Badge_{tier}.png", "Roblox", "Reward Icons", f"Roblox {tier} Pet Badge", f"{tier} rarity pill badge.", lambda d, _, t=tier, cf=c_fill, co=c_out: (
            d.rounded_rectangle([40, 168, 472, 344], radius=56, fill=_hex(cf), outline=_hex(co), width=14),
            d.text((256, 256), t.upper(), fill=_hex("#ffffff"), font=_font(62), anchor="mm"),
        ))
    save_vec(rb_png / "Horror_Monster_Warning.png", "Roblox", "Horror Notifications", "Roblox Monster Warning Icon", "Red horror caution triangle.", lambda d, _: (
        d.polygon([(256, 62), (464, 430), (48, 430)], fill=_hex("#ef4444"), outline=_hex("#7f1d1d"), width=18),
        d.text((256, 300), "!", fill=_hex("#ffffff"), font=_font(220), anchor="mm"),
    ))
    save_vec(rb_png / "Obby_Checkmark.png", "Roblox", "Checkpoint Notifications", "Roblox Checkpoint Star", "Green checkpoint badge.", lambda d, _: (
        d.ellipse([56, 56, 456, 456], fill=_hex("#22c55e"), outline=_hex("#14532d"), width=16),
        d.line([(152, 266), (224, 338), (364, 182)], fill=_hex("#ffffff"), width=38, joint="curve"),
    ))

    # 2. General Gaming Graphics (Arrows, Pins, Warning/Question/Exclamation, Cursors, Keyboard, Controller, Shapes, Social Icons)
    for col_name, hex_c in [("Red", "#ef4444"), ("Cyan", "#22d3ee"), ("Yellow", "#facc15"), ("Green", "#22c55e")]:
        save_vec(gfx_root / "Arrows" / f"Arrow_Pointer_{col_name}.png", "PNG and Graphics", "Arrows", f"Bold Arrow ({col_name})", "Clean vector callout arrow PNG.", lambda d, _, hc=hex_c: (
            d.polygon([(64, 212), (288, 212), (288, 128), (456, 256), (288, 384), (288, 300), (64, 300)], fill=_hex(hc), outline=_hex("#09090b"), width=14),
        ))
        save_vec(gfx_root / "Pins" / f"Map_Pin_{col_name}.png", "PNG and Graphics", "Pins & Markers", f"Location Pin ({col_name})", "Map / objective pin marker PNG.", lambda d, _, hc=hex_c: (
            d.polygon([(128, 260), (384, 260), (256, 464)], fill=_hex(hc), outline=_hex("#09090b"), width=12),
            d.ellipse([112, 64, 400, 344], fill=_hex(hc), outline=_hex("#09090b"), width=14),
            d.ellipse([196, 144, 316, 264], fill=_hex("#ffffff")),
        ))

    # Warning, Question, Exclamation, Reaction Emojis
    callouts = [("Question_Mark", "?", "#38bdf8"), ("Exclamation_Alert", "!", "#facc15"), ("Warning_Stop", "!!", "#ef4444"), ("Check_Verified", "✓", "#22c55e")]
    for stem, sym, hc in callouts:
        save_vec(gfx_root / "Callouts" / f"{stem}.png", "PNG and Graphics", "Callouts", stem.replace("_", " "), "High-res callout symbol PNG.", lambda d, _, sy=sym, col=hc: (
            d.ellipse([56, 56, 456, 456], fill=_hex(col), outline=_hex("#09090b"), width=16),
            d.text((256, 256), sy, fill=_hex("#09090b" if col == "#facc15" else "#ffffff"), font=_font(220), anchor="mm"),
        ))

    # Mouse Cursor & Click Burst
    save_vec(gfx_root / "Icons" / "Cursor_Pointer.png", "PNG and Graphics", "Cursor Icons", "Mouse Cursor Pointer", "Crisp white pointer cursor with dark stroke.", lambda d, _: (
        d.polygon([(110, 64), (390, 268), (256, 296), (316, 424), (256, 452), (196, 320), (110, 384)], fill=_hex("#ffffff"), outline=_hex("#09090b"), width=16),
    ))
    save_vec(gfx_root / "Icons" / "Click_Burst_Ring.png", "PNG and Graphics", "Mouse Click Graphics", "Mouse Click Burst", "Radial click burst ring graphic.", lambda d, _: (
        [d.line([(256 + int(math.cos(a) * 110), 256 + int(math.sin(a) * 110)), (256 + int(math.cos(a) * 200), 256 + int(math.sin(a) * 200))], fill=_hex("#38bdf8"), width=20) for a in [i * math.pi / 4 for i in range(8)]],
        d.ellipse([212, 212, 300, 300], outline=_hex("#ffffff"), width=14),
    ))

    # Keyboard Keys & Controller Icons
    for key_lbl in ["W", "A", "S", "D", "E", "F", "SHIFT", "SPACE"]:
        save_vec(gfx_root / "Icons" / f"Key_{key_lbl}.png", "PNG and Graphics", "Keyboard Icons", f"Keyboard Key [{key_lbl}]", f"Clean {key_lbl} keycap graphic.", lambda d, _, kl=key_lbl: (
            d.rounded_rectangle([56, 76, 456, 456], radius=44, fill=_hex("#1e293b"), outline=_hex("#475569"), width=14),
            d.rounded_rectangle([76, 86, 436, 404], radius=34, fill=_hex("#334155"), outline=_hex("#94a3b8"), width=8),
            d.text((256, 245), kl, fill=_hex("#f8fafc"), font=_font(95 if len(kl) > 2 else 170), anchor="mm"),
        ))

    for btn_lbl, btn_col in [("A", "#22c55e"), ("B", "#ef4444"), ("X", "#3b82f6"), ("Y", "#facc15")]:
        save_vec(gfx_root / "Icons" / f"Controller_{btn_lbl}.png", "PNG and Graphics", "Controller Icons", f"Controller Button ({btn_lbl})", f"Xbox-style {btn_lbl} button icon.", lambda d, _, bl=btn_lbl, bc=btn_col: (
            d.ellipse([64, 64, 448, 448], fill=_hex("#18181b"), outline=_hex(bc), width=20),
            d.text((256, 256), bl, fill=_hex(bc), font=_font(210), anchor="mm"),
        ))

    # Clean Platform Logos (YouTube, Discord, Kick, Twitch, Instagram, TikTok, X)
    logos = [
        ("YouTube_Play", "YouTube Logo Badge", "#ff0000", "▶"),
        ("Discord_Badge", "Discord Blurple Badge", "#5865f2", "DC"),
        ("Kick_Badge", "KICK Neon Badge", "#53fc18", "K"),
        ("Twitch_Badge", "Twitch Purple Badge", "#9146ff", "TW"),
        ("Instagram_Badge", "Instagram Gradient Badge", "#e1306c", "IG"),
        ("TikTok_Badge", "TikTok Badge", "#fe2c55", "TT"),
        ("X_Badge", "X / Twitter Badge", "#0f172a", "𝕏"),
    ]
    for stem, nm, bgc, txt in logos:
        save_vec(gfx_root / "Logos" / f"{stem}.png", "PNG and Graphics", "Social Media Logos", nm, f"High-res {nm} PNG.", lambda d, _, b=bgc, t=txt: (
            d.rounded_rectangle([56, 56, 456, 456], radius=96, fill=_hex(b), outline=_hex("#ffffff", 90), width=12),
            d.text((256, 256), t, fill=_hex("#09090b" if b == "#53fc18" else "#ffffff"), font=_font(165 if len(t) == 1 else 130), anchor="mm"),
        ))

    # Emojis / Shapes / Progress Bars / Highlight Frames
    for shp_name, fn in [
        ("Shape_Highlight_Circle", lambda d, _: d.ellipse([48, 48, 464, 464], outline=_hex("#ef4444"), width=24)),
        ("Shape_Highlight_Rect", lambda d, _: d.rounded_rectangle([44, 108, 468, 404], radius=28, outline=_hex("#facc15"), width=22)),
        ("Shape_Progress_Bar", lambda d, _: (d.rounded_rectangle([40, 200, 472, 312], radius=48, fill=_hex("#1e293b"), outline=_hex("#94a3b8"), width=10), d.rounded_rectangle([56, 216, 360, 296], radius=36, fill=_hex("#22c55e")))),
        ("Frame_Cinematic_HUD", lambda d, _: (d.line([(48, 128), (48, 48), (128, 48)], fill=_hex("#38bdf8"), width=18), d.line([(464, 128), (464, 48), (384, 48)], fill=_hex("#38bdf8"), width=18), d.line([(48, 384), (48, 464), (128, 464)], fill=_hex("#38bdf8"), width=18), d.line([(464, 384), (464, 464), (384, 464)], fill=_hex("#38bdf8"), width=18))),
    ]:
        save_vec(gfx_root / "Shapes" / f"{shp_name}.png", "PNG and Graphics", "Shapes & Frames", shp_name.replace("_", " "), "Transparent overlay shape PNG.", fn)

    return records
