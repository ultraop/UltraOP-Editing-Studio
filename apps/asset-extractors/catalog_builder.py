"""
Master Asset & Catalog Builder
Runs 3D library generation, SFX WAV generation, Minecraft/Roblox/Graphics PNG generation,
merges with Fusion & OGraf manifests, computes SHA-256 & sizes, and outputs unified:
  editing-asset-library/Editing Studio - UltraOP/catalog.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from blockbench_converter import generate_core_3d_library
from graphics_and_roblox_builder import build_minecraft_core_pngs, build_roblox_and_graphics_pngs
from sfx_pack_manager import generate_sfx_library

WORKSPACES = [
    "Minecraft",
    "Roblox",
    "General Gaming",
    "Creator and Social Media",
    "Camera and Motion",
    "Sound Effects",
    "Text and Typography",
    "PNG and Graphics",
    "3D Assets",
    "Video Quality",
    "Favorites and Top Picks",
    "Settings and Updates",
]

TOP_PICKS_KEYWORDS = [
    "Cinematic Push In",
    "Crash Zoom",
    "Whip Pan Left",
    "Advancement Toast (Standard)",
    "Lifesteal Hearts HUD",
    "YouTube Subscribe & Bell (Modern Pill)",
    "Discord Message Notification",
    "Roblox Obby Stage Counter",
    "Word-by-Word Highlight Subtitle",
    "True 3D Extruded Hero",
    "Gaming Color Enhancement",
    "Fast Air Sweep 01",
    "Cinematic Bass Hit 01",
]


def _sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _assign_workspace(item: dict[str, Any]) -> str:
    cat = item.get("category", "")
    if cat in WORKSPACES:
        return cat
    if cat in ("Video Effects", "Transitions"):
        return "General Gaming"
    if cat == "PNG and Graphics":
        return "PNG and Graphics"
    return "General Gaming"


def main() -> None:
    lib_root = ROOT / "editing-asset-library" / "Editing Studio - UltraOP"
    # Ensure all 14 portable folders exist cleanly
    for sub in [
        "01 - Minecraft/PNG", "01 - Minecraft/3D Models", "01 - Minecraft/Animations", "01 - Minecraft/Textures", "01 - Minecraft/Fonts", "01 - Minecraft/Motion Graphics", "01 - Minecraft/Source Models",
        "02 - Roblox/PNG", "02 - Roblox/Characters", "02 - Roblox/3D Models", "02 - Roblox/Animations", "02 - Roblox/Weapons", "02 - Roblox/Items", "02 - Roblox/HUD", "02 - Roblox/GUI", "02 - Roblox/Fonts", "02 - Roblox/Textures",
        "03 - Sound Effects", "04 - Social Media", "05 - Graphics", "06 - Camera and Motion", "07 - Video Effects", "08 - Transitions", "09 - Text and Typography", "10 - Video Quality", "11 - Favorites", "12 - Documentation", "13 - Licenses", "14 - Installers",
    ]:
        (lib_root / sub).mkdir(parents=True, exist_ok=True)

    # Check if sample skin exists in parent workspace for default preview rig
    sample_skin = ROOT.parent / "public" / "assets" / "skin.png"
    items: list[dict[str, Any]] = []

    # Load Fusion & OGraf manifests
    fusion_json = ROOT / "resolve-plugin" / "builders" / "fusion_manifest.json"
    ograf_json = ROOT / "resolve-plugin" / "builders" / "ograf_manifest.json"
    if fusion_json.exists():
        items.extend(json.loads(fusion_json.read_text(encoding="utf-8")))
    if ograf_json.exists():
        items.extend(json.loads(ograf_json.read_text(encoding="utf-8")))

    # Generate core 3D, SFX, Minecraft/Roblox/Graphics PNGs
    items.extend(generate_core_3d_library(lib_root, sample_skin=sample_skin if sample_skin.exists() else None))
    items.extend(generate_sfx_library(lib_root))
    items.extend(build_minecraft_core_pngs(lib_root))
    items.extend(build_roblox_and_graphics_pngs(lib_root))

    # Normalize paths, compute sizes & SHA-256, mark Top Picks
    enriched: list[dict[str, Any]] = []
    for it in items:
        rec = dict(it)
        rec["workspace"] = _assign_workspace(rec)
        # Resolve primary file path relative to repo root where applicable
        fp_raw = rec.get("file_path") or rec.get("setting_path") or rec.get("manifest_path")
        if fp_raw:
            fp = Path(fp_raw) if Path(fp_raw).is_absolute() else (ROOT / fp_raw)
            if fp.exists():
                rec["file_path_rel"] = str(fp.relative_to(ROOT)).replace("\\", "/")
                rec["file_size"] = fp.stat().st_size
                rec["file_format"] = fp.suffix.lstrip(".").upper()
                rec["sha256"] = _sha256_file(fp)
        thumb_raw = rec.get("browser_thumb")
        if thumb_raw:
            tp = Path(thumb_raw) if Path(thumb_raw).is_absolute() else (ROOT / thumb_raw)
            if tp.exists():
                rec["thumb_rel"] = str(tp.relative_to(ROOT)).replace("\\", "/")
        rec["top_pick"] = any(kw in rec["name"] for kw in TOP_PICKS_KEYWORDS)
        rec.setdefault("source", "UltraOP Editing Studio")
        rec.setdefault("license", "MIT / Original")
        enriched.append(rec)

    # Sort Top Picks first within categories
    enriched.sort(key=lambda r: (not r["top_pick"], r["workspace"], r["subcategory"], r["name"]))

    catalog = {
        "version": "1.0.0",
        "project": "UltraOP Editing Studio",
        "total_items": len(enriched),
        "workspaces": WORKSPACES,
        "counts_by_workspace": {
            ws: sum(1 for r in enriched if r["workspace"] == ws) for ws in WORKSPACES
        },
        "items": enriched,
    }

    catalog_path = lib_root / "catalog.json"
    catalog_path.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    print(f"Built unified catalog with {len(enriched)} items:")
    for ws, cnt in catalog["counts_by_workspace"].items():
        print(f"  - {ws}: {cnt}")


if __name__ == "__main__":
    main()
