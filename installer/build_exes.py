"""
Build standalone Windows 11 64-bit .exe binaries via PyInstaller:
  - dist/UltraOP-Asset-Browser.exe
  - dist/UltraOP-Asset-Server.exe
  - dist/UltraOP-Studio-Installer.exe
Also updates Editing_Studio_UltraOP_Library.zip and release_manifest.json.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
WORK = ROOT / "build" / "pyi"

sys.path.insert(0, str(ROOT / "installer"))
from build_dist import build_portable_library_zip, sha256_of  # noqa: E402


def run_pyi(args: list[str]) -> None:
    cmd = ["python", "-m", "PyInstaller", "--noconfirm", "--clean", "--workpath", str(WORK), "--distpath", str(DIST)] + args
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, cwd=str(ROOT), check=True)


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    DIST.mkdir(parents=True, exist_ok=True)

    common_mods = [
        "--add-data", f"{ROOT / 'apps/asset-browser/ui'};ui",
        "--add-data", f"{ROOT / 'apps/asset-extractors'};bundled_modules",
        "--add-data", f"{ROOT / 'apps/text-studio'};bundled_modules",
        "--hidden-import", "PIL",
        "--hidden-import", "numpy",
    ]

    # 1. Standalone Asset Browser EXE
    run_pyi([
        "--onefile", "--noconsole", "--name", "UltraOP-Asset-Browser",
        "--specpath", str(WORK),
        *common_mods,
        str(ROOT / "apps/asset-browser/launcher.py"),
    ])

    # 2. Headless Asset Server EXE (used by Resolve Workflow Integration)
    run_pyi([
        "--onefile", "--noconsole", "--name", "UltraOP-Asset-Server",
        "--specpath", str(WORK),
        *common_mods,
        str(ROOT / "apps/asset-browser/server.py"),
    ])

    # Place browser/server EXEs into 14 - Installers/ inside portable library
    inst_folder = ROOT / "editing-asset-library" / "Editing Studio - UltraOP" / "14 - Installers"
    inst_folder.mkdir(parents=True, exist_ok=True)
    shutil.copy2(DIST / "UltraOP-Asset-Browser.exe", inst_folder / "UltraOP-Asset-Browser.exe")
    shutil.copy2(DIST / "UltraOP-Asset-Server.exe", inst_folder / "UltraOP-Asset-Server.exe")

    # 3. One-Click Windows Studio Installer EXE
    run_pyi([
        "--onefile", "--noconsole", "--name", "UltraOP-Studio-Installer",
        "--specpath", str(WORK),
        "--add-data", f"{ROOT / 'dist/plugin-bundle'};dist/plugin-bundle",
        "--add-data", f"{ROOT / 'dist/UltraOP-Asset-Browser.exe'};dist",
        "--add-data", f"{ROOT / 'dist/UltraOP-Asset-Server.exe'};dist",
        "--add-data", f"{ROOT / 'editing-asset-library'};editing-asset-library",
        str(ROOT / "installer/ultraop_installer.py"),
    ])

    # Refresh portable ZIP + release_manifest.json
    lib_zip = build_portable_library_zip()
    manifest_path = DIST / "release_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    # Update / append EXEs + refreshed library zip
    by_name = {a["name"]: a for a in manifest["artifacts"]}
    for p in (
        DIST / "UltraOP-Asset-Browser.exe",
        DIST / "UltraOP-Asset-Server.exe",
        DIST / "UltraOP-Studio-Installer.exe",
        lib_zip,
    ):
        by_name[p.name] = {
            "name": p.name,
            "relative_path": str(p.relative_to(DIST)).replace("\\", "/"),
            "size": p.stat().st_size,
            "sha256": sha256_of(p),
        }
    manifest["artifacts"] = list(by_name.values())
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Built all standalone Windows .exe binaries cleanly.")


if __name__ == "__main__":
    main()
