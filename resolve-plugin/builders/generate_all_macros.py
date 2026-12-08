"""
Generates all Fusion .setting macros + unique thumbnails into resolve-plugin/fusion-templates/
and writes a machine-readable fusion_manifest.json for the Catalog Builder & Tests.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fusion_macro_builder import (
    build_camera_motion_macro,
    build_quality_macro,
    build_title_macro,
    build_transition_macro,
    build_vfx_macro,
)
from preset_specs import (
    get_camera_motion_specs,
    get_fusion_title_specs,
    get_quality_specs,
    get_transition_specs,
    get_vfx_specs,
)
from thumb_renderer import render_preset_thumbnail


def _safe_filename(name: str) -> str:
    return "".join(c if c.isalnum() or c in " -_()" else "-" for c in name).strip()


def main() -> None:
    templates_root = ROOT / "resolve-plugin" / "fusion-templates" / "Edit"
    browser_thumbs_root = ROOT / "editing-asset-library" / "Editing Studio - UltraOP" / ".thumbnails" / "fusion"
    manifest: list[dict] = []

    groups = [
        ("Effects/UltraOP - Camera & Motion", "06 - Camera and Motion", get_camera_motion_specs(), build_camera_motion_macro),
        ("Effects/UltraOP - Video Effects", "07 - Video Effects", get_vfx_specs(), build_vfx_macro),
        ("Transitions/UltraOP - Transitions", "08 - Transitions", get_transition_specs(), build_transition_macro),
        ("Effects/UltraOP - Video Quality", "10 - Video Quality", get_quality_specs(), build_quality_macro),
        ("Titles/UltraOP - Text & 3D", "09 - Text and Typography", get_fusion_title_specs(), build_title_macro),
    ]

    for rel_dir, lib_dir, specs, builder_fn in groups:
        out_dir = templates_root / rel_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        lib_out_dir = ROOT / "editing-asset-library" / "Editing Studio - UltraOP" / lib_dir / "Fusion Macros"
        lib_out_dir.mkdir(parents=True, exist_ok=True)

        for spec in specs:
            fname = _safe_filename(spec["name"])
            safe_id = _safe_filename(spec["id"]).replace(" ", "_")
            spec["id"] = safe_id
            setting_path = out_dir / f"{fname}.setting"
            thumb_resolve = out_dir / f"{fname}.png"
            thumb_browser = browser_thumbs_root / f"{safe_id}.png"

            lua_content = builder_fn(spec)
            setting_path.write_text(lua_content, encoding="utf-8")
            # Mirror into portable library too
            (lib_out_dir / f"{fname}.setting").write_text(lua_content, encoding="utf-8")

            c1 = spec.get("c1_hex", spec["c1"]) if isinstance(spec["c1"], str) else spec.get("c1_hex", "#38bdf8")
            c2 = spec.get("c2_hex", spec["c2"]) if isinstance(spec["c2"], str) else spec.get("c2_hex", "#818cf8")
            render_preset_thumbnail(
                name=spec["name"],
                category=spec["category"],
                subcategory=spec["subcategory"],
                accent_hex=c1,
                secondary_hex=c2,
                motif=spec.get("motif", "cinematic"),
                out_resolve_png=thumb_resolve,
                out_browser_png=thumb_browser,
            )

            manifest.append({
                "id": spec["id"],
                "name": spec["name"],
                "category": spec["category"],
                "subcategory": spec["subcategory"],
                "kind": "fusion_macro",
                "editability": "native_fusion",
                "compatibility": "free_and_studio",
                "description": spec["description"],
                "setting_path": str(setting_path.relative_to(ROOT)).replace("\\", "/"),
                "resolve_thumb": str(thumb_resolve.relative_to(ROOT)).replace("\\", "/"),
                "browser_thumb": str(thumb_browser.relative_to(ROOT)).replace("\\", "/"),
                "tags": [spec["category"].lower(), spec["subcategory"].lower(), "fusion", "macro", "resolve"],
            })

    manifest_path = ROOT / "resolve-plugin" / "builders" / "fusion_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(manifest)} Fusion macros + thumbnails.")


if __name__ == "__main__":
    main()
