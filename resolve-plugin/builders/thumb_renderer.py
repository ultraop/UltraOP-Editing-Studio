"""
Unique visual thumbnail generator for UltraOP presets (104x58 for Resolve + 360x202 for Browser).
Every preset gets a distinct visual icon/diagram encoding its curve, palette, direction, or motif.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\consolab.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_preset_thumbnail(
    name: str,
    category: str,
    subcategory: str,
    accent_hex: str,
    secondary_hex: str,
    motif: str,
    out_resolve_png: Path,
    out_browser_png: Path | None = None,
) -> None:
    """Render a crisp 360x202 browser thumbnail and downsample to 104x58 for Resolve."""
    w, h = 360, 202
    seed = int(hashlib.sha256(f"{category}:{subcategory}:{name}".encode()).hexdigest()[:8], 16)
    c1 = _hex_to_rgb(accent_hex)
    c2 = _hex_to_rgb(secondary_hex)

    img = Image.new("RGBA", (w, h), (13, 17, 26, 255))
    draw = ImageDraw.Draw(img)

    # Subtle diagonal ambient gradient backdrop unique per seed
    for y in range(0, h, 2):
        t = y / h
        r = int(12 + c1[0] * 0.14 * (1 - t) + c2[0] * 0.10 * t)
        g = int(15 + c1[1] * 0.14 * (1 - t) + c2[1] * 0.10 * t)
        b = int(24 + c1[2] * 0.14 * (1 - t) + c2[2] * 0.10 * t)
        draw.rectangle([0, y, w, y + 2], fill=(r, g, b, 255))

    # Subtle technical grid
    for gx in range(24, w, 36):
        draw.line([(gx, 0), (gx, h)], fill=(255, 255, 255, 14), width=1)
    for gy in range(20, h, 36):
        draw.line([(0, gy), (w, gy)], fill=(255, 255, 255, 14), width=1)

    cx, cy = w // 2, h // 2 - 12

    # Motif-specific visual diagram
    if motif in ("zoom_in", "zoom_out", "dolly", "focus"):
        rings = 4
        for i in range(rings):
            scale = 0.25 + i * 0.22
            rw, rh = int(110 * scale), int(62 * scale)
            alpha = 230 - i * 45 if motif == "zoom_in" else 90 + i * 45
            col = c1 if i % 2 == 0 else c2
            draw.rounded_rectangle([cx - rw, cy - rh, cx + rw, cy + rh], radius=6, outline=(*col, alpha), width=3)
        # Corner arrows
        dir_sign = 1 if motif == "zoom_in" else -1
        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            x0, y0 = cx + dx * 68, cy + dy * 38
            x1, y1 = x0 - dir_sign * dx * 18, y0 - dir_sign * dy * 10
            draw.line([(x0, y0), (x1, y1)], fill=(*c1, 255), width=4)

    elif motif in ("pan", "whip", "slide", "drift"):
        angle = ((seed % 8) * 45) * math.pi / 180.0
        for step in range(-2, 3):
            ox = int(math.cos(angle) * step * 18)
            oy = int(math.sin(angle) * step * 10)
            alpha = 240 if step == 2 else 70 + (step + 2) * 35
            draw.rounded_rectangle([cx - 52 + ox, cy - 30 + oy, cx + 52 + ox, cy + 30 + oy], radius=8, outline=(*c1, alpha), width=3)
        ax, ay = int(math.cos(angle) * 78), int(math.sin(angle) * 42)
        draw.line([(cx - ax, cy - ay), (cx + ax, cy + ay)], fill=(*c2, 255), width=4)

    elif motif in ("shake", "impact", "vibration", "glitch_shake"):
        pts = []
        freq = 3 + (seed % 5)
        amp = 14 + (seed % 18)
        for i in range(28):
            px = 45 + i * 10
            py = cy + int(math.sin(i * freq * 0.65 + seed) * amp * math.exp(-abs(i - 14) * 0.08))
            pts.append((px, py))
        draw.line(pts, fill=(*c1, 255), width=4)
        draw.line([(p[0] + 3, p[1] - 3) for p in pts], fill=(*c2, 160), width=2)

    elif motif in ("rotate", "spin", "orbit", "pendulum", "dutch"):
        for i in range(3):
            r = 28 + i * 16
            start = (seed % 90) + i * 40
            draw.arc([cx - r, cy - r, cx + r, cy + r], start=start, end=start + 230, fill=(*(c1 if i % 2 == 0 else c2), 220), width=4)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(*c2, 255))

    elif motif in ("object", "bounce", "elastic", "float", "reveal"):
        # Motion curve arc
        pts = []
        for i in range(32):
            t = i / 31.0
            px = 52 + int(t * 256)
            if motif == "bounce":
                val = abs(math.sin(t * math.pi * 2.5)) * (1 - t * 0.5)
            elif motif == "elastic":
                val = 1 - math.exp(-5 * t) * math.cos(t * 18)
            else:
                val = 0.5 - 0.5 * math.cos(t * math.pi * 2)
            py = cy + 28 - int(val * 56)
            pts.append((px, py))
        draw.line(pts, fill=(*c1, 255), width=4)
        draw.ellipse([pts[-1][0] - 8, pts[-1][1] - 8, pts[-1][0] + 8, pts[-1][1] + 8], fill=(*c2, 255))

    elif motif in ("glitch", "rgb", "pixel", "block", "digital"):
        for i in range(14):
            bx = 44 + ((seed + i * 37) % 230)
            by = 24 + ((seed + i * 29) % 100)
            bw = 18 + ((seed + i * 13) % 58)
            bh = 6 + ((seed + i * 7) % 16)
            col = c1 if i % 2 == 0 else c2
            draw.rectangle([bx, by, bx + bw, by + bh], fill=(*col, 195))

    elif motif in ("horror", "vhs", "dark", "jumpscare", "warning"):
        # Vignette + scanlines + pulse
        for y in range(18, h - 42, 6):
            draw.line([(20, y), (w - 20, y)], fill=(*c1, 45), width=2)
        draw.polygon([(cx, cy - 36), (cx + 38, cy + 28), (cx - 38, cy + 28)], outline=(*c1, 240), width=4)
        draw.line([(cx, cy - 14), (cx, cy + 8)], fill=(*c2, 255), width=5)
        draw.ellipse([cx - 3, cy + 15, cx + 3, cy + 21], fill=(*c2, 255))

    elif motif in ("cinematic", "bloom", "flare", "film", "quality", "color"):
        # Color/tone wheel + S-curve varied deterministically per preset seed
        shift = (seed % 18) - 9
        for idx_r, (r, col) in enumerate([(46, c1), (32, c2), (18, (255, 255, 255))]):
            ox = -45 + ((seed >> (idx_r * 3)) % 9) - 4
            draw.ellipse([cx - r + ox, cy - r, cx + r + ox, cy + r], outline=(*col, 210), width=3)
        curve = []
        gamma_pow = 0.7 + (seed % 7) * 0.12
        for i in range(25):
            t = i / 24.0
            s = (t ** gamma_pow) * (3 - 2 * t) if gamma_pow <= 1 else t * t * (3 - 2 * t)
            s = max(0.0, min(1.0, s))
            curve.append((cx + 15 + int(t * 95), cy + 36 + shift - int(s * 68)))
        draw.line(curve, fill=(*c2, 255), width=4)

    elif motif in ("transition", "portal", "wipe", "flash", "burn"):
        # Split A -> B transition frame
        draw.rounded_rectangle([42, 26, cx - 8, h - 54], radius=8, fill=(*c1, 70), outline=(*c1, 220), width=3)
        draw.rounded_rectangle([cx + 8, 26, w - 42, h - 54], radius=8, fill=(*c2, 70), outline=(*c2, 220), width=3)
        draw.polygon([(cx - 12, cy - 16), (cx + 16, cy), (cx - 12, cy + 16)], fill=(255, 255, 255, 240))

    else:
        # Typography / 3D badge with seed-varied accent bar
        font_big = _load_font(34)
        bar_w = 50 + (seed % 70)
        draw.rounded_rectangle([cx - bar_w, cy + 20, cx + bar_w, cy + 26], radius=3, fill=(*c1, 220))
        draw.text((cx + 3 + (seed % 5) - 2, cy - 14), "Aa", fill=(*c2, 210), font=font_big, anchor="mm")
        draw.text((cx, cy - 17), "Aa", fill=(*c1, 255), font=font_big, anchor="mm")

    # Bottom label bar — keep distinguishing suffix when long
    draw.rectangle([0, h - 42, w, h], fill=(8, 10, 16, 235))
    draw.rectangle([0, h - 42, w, h - 40], fill=(*c1, 220))
    font_lbl = _load_font(14)
    font_sub = _load_font(11)
    short_name = name.replace(" — UltraOP", "")
    if len(short_name) > 34:
        short_name = short_name[:15] + ".." + short_name[-17:]
    draw.text((12, h - 25), short_name, fill=(244, 247, 255, 255), font=font_lbl, anchor="lm")
    draw.text((w - 10, h - 12), subcategory.upper(), fill=(*c2, 230), font=font_sub, anchor="rm")

    out_resolve_png.parent.mkdir(parents=True, exist_ok=True)
    if out_browser_png is not None:
        out_browser_png.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_browser_png, "PNG")

    resolve_thumb = img.resize((104, 58), Image.Resampling.LANCZOS)
    resolve_thumb.save(out_resolve_png, "PNG")
