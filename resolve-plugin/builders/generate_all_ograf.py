"""
Master OGraf Generator: builds all Minecraft HUD, Roblox HUD, Social Media,
Typography, and Subtitle OGraf templates + unique Asset Browser thumbnails + ograf_manifest.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from ograf_templates_mc_roblox import build_minecraft_ograf_templates
from ograf_templates_social_text_subs import build_social_text_sub_ograf
from thumb_renderer import render_preset_thumbnail


def main() -> None:
    ograf_base = ROOT / "resolve-plugin" / "ograf-templates" / "Edit" / "Titles"
    lib_base = ROOT / "editing-asset-library" / "Editing Studio - UltraOP"
    thumbs_dir = lib_base / ".thumbnails" / "ograf"

    records = []
    records.extend(build_minecraft_ograf_templates(ograf_base, lib_base))
    records.extend(build_social_text_sub_ograf(ograf_base, lib_base))

    serializable = []
    for rec in records:
        thumb_path = thumbs_dir / f"{rec['id']}.png"
        render_preset_thumbnail(
            name=rec["name"],
            category=rec["category"],
            subcategory=rec["subcategory"],
            accent_hex=rec["c1"],
            secondary_hex=rec["c2"],
            motif=rec["motif"],
            out_resolve_png=rec["manifest_path"].parent / f"{rec['manifest_path'].stem.replace('.ograf', '')}.png",
            out_browser_png=thumb_path,
        )
        serializable.append({
            "id": rec["id"],
            "name": rec["name"],
            "category": rec["category"],
            "subcategory": rec["subcategory"],
            "kind": rec["kind"],
            "editability": rec["editability"],
            "compatibility": rec["compatibility"],
            "description": rec["description"],
            "manifest_path": str(rec["manifest_path"].relative_to(ROOT)).replace("\\", "/"),
            "js_path": str(rec["js_path"].relative_to(ROOT)).replace("\\", "/"),
            "browser_thumb": str(thumb_path.relative_to(ROOT)).replace("\\", "/"),
            "tags": rec["tags"],
        })

    out_json = ROOT / "resolve-plugin" / "builders" / "ograf_manifest.json"
    out_json.write_text(json.dumps(serializable, indent=2), encoding="utf-8")
    print(f"Generated {len(serializable)} OGraf templates + thumbnails.")


if __name__ == "__main__":
    main()
