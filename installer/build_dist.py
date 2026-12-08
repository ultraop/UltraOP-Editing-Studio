"""
UltraOP Distribution Packager
Builds:
  - Individual & All-in-One .drfx bundles for DaVinci Resolve 21 (Fusion Macros + dotOgraf packages)
  - Portable Asset Library ZIP ("Editing Studio - UltraOP.zip")
  - Workflow Integration Plugin Staging Folder (including WorkflowIntegration.node if available)
  - release_manifest.json with SHA-256 hashes for every artifact
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def zip_dir(src_dir: Path, out_zip: Path, arc_prefix: str = "") -> None:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for fp in sorted(src_dir.rglob("*")):
            if fp.is_file() and not fp.name.startswith("."):
                rel = fp.relative_to(src_dir)
                arc = Path(arc_prefix) / rel if arc_prefix else rel
                zf.write(fp, str(arc).replace("\\", "/"))


def build_ograf_dot_packages(ograf_titles_root: Path, staging_titles_dir: Path) -> int:
    """Package each OGraf template into a self-contained <slug>.ograf file inside Edit/Titles/<Category>/."""
    count = 0
    for cat_dir in sorted(p for p in ograf_titles_root.iterdir() if p.is_dir()):
        out_cat = staging_titles_dir / cat_dir.name
        out_cat.mkdir(parents=True, exist_ok=True)
        for mf in sorted(cat_dir.glob("*.ograf.json")):
            slug = mf.name[:-len(".ograf.json")]
            js = cat_dir / f"{slug}.js"
            png = cat_dir / f"{slug}.png"
            if not js.exists():
                continue
            dot_ograf = out_cat / f"{slug}.ograf"
            with zipfile.ZipFile(dot_ograf, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.write(mf, f"{slug}/{mf.name}")
                zf.write(js, f"{slug}/{js.name}")
            if png.exists():
                shutil.copy2(png, out_cat / png.name)
            count += 1
    return count


def build_drfx_bundles() -> list[Path]:
    drfx_dir = DIST / "drfx"
    drfx_dir.mkdir(parents=True, exist_ok=True)
    built: list[Path] = []

    fusion_edit = ROOT / "resolve-plugin" / "fusion-templates" / "Edit"
    ograf_titles = ROOT / "resolve-plugin" / "ograf-templates" / "Edit" / "Titles"

    # 1. Individual Fusion Macro DRFX packs
    fusion_packs = [
        ("UltraOP_Camera_and_Motion.drfx", "Edit/Effects/UltraOP - Camera & Motion", fusion_edit / "Effects" / "UltraOP - Camera & Motion"),
        ("UltraOP_Video_Effects.drfx", "Edit/Effects/UltraOP - Video Effects", fusion_edit / "Effects" / "UltraOP - Video Effects"),
        ("UltraOP_Video_Quality.drfx", "Edit/Effects/UltraOP - Video Quality", fusion_edit / "Effects" / "UltraOP - Video Quality"),
        ("UltraOP_Transitions.drfx", "Edit/Transitions/UltraOP - Transitions", fusion_edit / "Transitions" / "UltraOP - Transitions"),
        ("UltraOP_Text_and_3D.drfx", "Edit/Titles/UltraOP - Text & 3D", fusion_edit / "Titles" / "UltraOP - Text & 3D"),
    ]
    for drfx_name, arc_prefix, src in fusion_packs:
        if src.exists():
            out_p = drfx_dir / drfx_name
            zip_dir(src, out_p, arc_prefix=arc_prefix)
            built.append(out_p)

    # 2. Individual OGraf DRFX packs (per category)
    staging = Path(tempfile.mkdtemp())
    try:
        ograf_staging = staging / "Edit" / "Titles"
        build_ograf_dot_packages(ograf_titles, ograf_staging)
        for cat_dir in sorted(p for p in ograf_staging.iterdir() if p.is_dir()):
            safe_name = cat_dir.name.replace("UltraOP - ", "UltraOP_").replace(" ", "_") + "_OGraf.drfx"
            out_p = drfx_dir / safe_name
            zip_dir(cat_dir, out_p, arc_prefix=f"Edit/Titles/{cat_dir.name}")
            built.append(out_p)

        # 3. Unified All-in-One DRFX (contains ALL Fusion Macros + ALL OGraf dotOgraf templates)
        all_stage = staging / "all_in_one"
        shutil.copytree(ROOT / "resolve-plugin" / "fusion-templates" / "Edit", all_stage / "Edit", dirs_exist_ok=True)
        shutil.copytree(ograf_staging, all_stage / "Edit" / "Titles", dirs_exist_ok=True)
        all_drfx = drfx_dir / "UltraOP_All_In_One.drfx"
        zip_dir(all_stage, all_drfx)
        built.append(all_drfx)
    finally:
        shutil.rmtree(staging, ignore_errors=True)

    return built


def stage_workflow_plugin() -> Path:
    src = ROOT / "resolve-plugin" / "workflow-integration"
    dst = DIST / "workflow-integration" / "com.ultraop.editingstudio"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    # Copy server bridge so Workflow Integration works even if user launches Resolve first
    shutil.copy2(ROOT / "apps" / "asset-browser" / "server.py", dst / "server_bridge.py")
    # Note: WorkflowIntegration.node belongs to Blackmagic Design SDK and is copied from the user's
    # local Resolve Developer SDK at install time by ultraop_installer.py.
    return dst


def build_portable_library_zip() -> Path:
    lib_src = ROOT / "editing-asset-library" / "Editing Studio - UltraOP"
    # Mirror documentation & licenses into portable library
    docs_dst = lib_src / "12 - Documentation"
    lic_dst = lib_src / "13 - Licenses"
    docs_dst.mkdir(parents=True, exist_ok=True)
    lic_dst.mkdir(parents=True, exist_ok=True)
    for md in (ROOT / "docs").glob("*.md"):
        shutil.copy2(md, docs_dst / md.name)
    if (ROOT / "LICENSE").exists():
        shutil.copy2(ROOT / "LICENSE", lic_dst / "LICENSE.txt")

    out_zip = DIST / "Editing_Studio_UltraOP_Library.zip"
    zip_dir(lib_src, out_zip, arc_prefix="Editing Studio - UltraOP")
    return out_zip


def main() -> None:
    DIST.mkdir(parents=True, exist_ok=True)
    drfx_files = build_drfx_bundles()
    wf_dir = stage_workflow_plugin()
    lib_zip = build_portable_library_zip()

    # Copy plugin sub-assets into dist/plugin-bundle for installer packaging
    plug_dist = DIST / "plugin-bundle"
    if plug_dist.exists():
        shutil.rmtree(plug_dist)
    shutil.copytree(ROOT / "resolve-plugin" / "fuses", plug_dist / "fuses")
    shutil.copytree(ROOT / "resolve-plugin" / "dctl", plug_dist / "dctl")
    shutil.copytree(ROOT / "resolve-plugin" / "scripts", plug_dist / "scripts")
    shutil.copytree(wf_dir, plug_dist / "workflow-integration" / "com.ultraop.editingstudio")
    shutil.copytree(DIST / "drfx", plug_dist / "drfx")

    manifest_items = []
    for p in drfx_files + [lib_zip]:
        manifest_items.append({
            "name": p.name,
            "relative_path": str(p.relative_to(DIST)).replace("\\", "/"),
            "size": p.stat().st_size,
            "sha256": sha256_of(p),
        })

    manifest = {
        "version": "1.0.0",
        "artifacts": manifest_items,
    }
    (DIST / "release_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Built {len(drfx_files)} .drfx bundles, Workflow Integration stage, and {lib_zip.name}.")


if __name__ == "__main__":
    main()
