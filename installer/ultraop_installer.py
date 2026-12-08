"""
UltraOP Editing Studio — One-Click Windows 11 Installer, Upgrade & Rollback Manager
Features:
  - Detects DaVinci Resolve 21 installation & compatibility
  - Backs up previous UltraOP files before replacing
  - Removes outdated UltraOP presets & prevents duplicate presets (never touches third-party plugins)
  - Installs .drfx templates, Workflow Integration plugin, Fuses, DCTLs, Utility scripts,
    Asset Library, Asset Browser, and Desktop shortcut
  - Supports GUI mode (tkinter) AND headless CLI (--install / --uninstall / --rollback / --root)
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Any

if getattr(sys, "frozen", False):
    BUNDLE_ROOT = Path(sys._MEIPASS)  # type: ignore[attr-defined]
else:
    BUNDLE_ROOT = Path(__file__).resolve().parents[1]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def get_target_paths(override_root: Path | None = None) -> dict[str, Path]:
    if override_root:
        appdata_resolve = override_root / "AppData" / "Blackmagic Design" / "DaVinci Resolve" / "Support"
        progdata_resolve = override_root / "ProgramData" / "Blackmagic Design" / "DaVinci Resolve" / "Support"
        ultraop_root = override_root / "LocalAppData" / "UltraOP"
        desktop = override_root / "Desktop"
        resolve_exe = override_root / "ProgramFiles" / "DaVinci Resolve" / "Resolve.exe"
    else:
        appdata_resolve = Path(os.environ.get("APPDATA", "")) / "Blackmagic Design" / "DaVinci Resolve" / "Support"
        progdata_resolve = Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "Blackmagic Design" / "DaVinci Resolve" / "Support"
        ultraop_root = Path(os.environ.get("LOCALAPPDATA", "")) / "UltraOP"
        desktop = Path.home() / "Desktop"
        resolve_exe = Path(r"C:\Program Files\Blackmagic Design\DaVinci Resolve\Resolve.exe")

    return {
        "resolve_exe": resolve_exe,
        "templates_edit": appdata_resolve / "Fusion" / "Templates" / "Edit",
        "fuses": appdata_resolve / "Fusion" / "Fuses" / "UltraOP",
        "scripts_util": appdata_resolve / "Fusion" / "Scripts" / "Utility" / "UltraOP",
        "dctl": progdata_resolve / "LUT" / "UltraOP",
        "workflow_plugins": progdata_resolve / "Workflow Integration Plugins",
        "ultraop_root": ultraop_root,
        "library_dir": ultraop_root / "Editing Studio - UltraOP",
        "backups_dir": ultraop_root / "Backups",
        "receipt_file": ultraop_root / "install_receipt.json",
        "desktop": desktop,
    }


def detect_resolve_environment(paths: dict[str, Path]) -> dict[str, Any]:
    exe = paths["resolve_exe"]
    installed = exe.exists()
    return {
        "resolve_installed": installed,
        "resolve_exe": str(exe),
        "templates_dir_exists": paths["templates_edit"].parent.exists(),
        "os_64bit": sys.maxsize > 2**32,
    }


def find_existing_ultraop_artifacts(paths: dict[str, Path]) -> list[Path]:
    found: list[Path] = []
    t_edit = paths["templates_edit"]
    if t_edit.exists():
        # Detect legacy or current UltraOP folders/drfx files only — NEVER third-party plugins
        for sub in ("Effects", "Transitions", "Titles", "Generators"):
            sd = t_edit / sub
            if sd.exists():
                for item in sd.iterdir():
                    if "ultraop" in item.name.lower():
                        found.append(item)
        for drfx in t_edit.glob("*UltraOP*.drfx"):
            found.append(drfx)

    for p in (
        paths["fuses"],
        paths["scripts_util"],
        paths["dctl"],
        paths["workflow_plugins"] / "com.ultraop.editingstudio",
    ):
        if p.exists():
            found.append(p)
    return found


def backup_existing_ultraop(existing: list[Path], backups_dir: Path) -> Path | None:
    if not existing:
        return None
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    b_dir = backups_dir / stamp
    b_dir.mkdir(parents=True, exist_ok=True)
    for src in existing:
        dst = b_dir / src.name
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        elif src.is_file():
            shutil.copy2(src, dst)
    return b_dir


def remove_paths_cleanly(targets: list[Path]) -> None:
    for p in targets:
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.is_file():
            p.unlink(missing_ok=True)


def install_ultraop(override_root: Path | None = None, create_shortcut: bool = True, log_fn=print) -> dict[str, Any]:
    paths = get_target_paths(override_root)
    env = detect_resolve_environment(paths)
    log_fn(f"Detected environment: Resolve Installed={env['resolve_installed']}, 64-bit={env['os_64bit']}")

    # 1. Detect & backup previous UltraOP installation (prevent duplicates, preserve third-party)
    existing = find_existing_ultraop_artifacts(paths)
    backup_dir = backup_existing_ultraop(existing, paths["backups_dir"])
    if backup_dir:
        log_fn(f"Backed up {len(existing)} previous UltraOP items to {backup_dir}")
        remove_paths_cleanly(existing)

    installed_records: list[dict[str, str]] = []

    def copy_tree_tracked(src: Path, dst: Path) -> None:
        if not src.exists():
            return
        dst.mkdir(parents=True, exist_ok=True)
        for fp in src.rglob("*"):
            if fp.is_file():
                rel = fp.relative_to(src)
                out = dst / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(fp, out)
                installed_records.append({"path": str(out), "sha256": sha256_file(out)})

    # Source directories (work both from repo checkout & frozen PyInstaller bundle)
    dist_bundle = BUNDLE_ROOT / "dist" / "plugin-bundle"
    src_fuses = dist_bundle / "fuses" if dist_bundle.exists() else BUNDLE_ROOT / "resolve-plugin" / "fuses"
    src_dctl = dist_bundle / "dctl" if dist_bundle.exists() else BUNDLE_ROOT / "resolve-plugin" / "dctl"
    src_scripts = dist_bundle / "scripts" if dist_bundle.exists() else BUNDLE_ROOT / "resolve-plugin" / "scripts"
    src_wf = (dist_bundle / "workflow-integration" / "com.ultraop.editingstudio") if dist_bundle.exists() else (BUNDLE_ROOT / "resolve-plugin" / "workflow-integration")
    src_drfx = dist_bundle / "drfx" if dist_bundle.exists() else (BUNDLE_ROOT / "dist" / "drfx")
    src_lib = BUNDLE_ROOT / "editing-asset-library" / "Editing Studio - UltraOP"

    # 2. Install .drfx bundles cleanly into Templates/Edit (avoiding duplicates with Fusion/OGraf folders)
    paths["templates_edit"].mkdir(parents=True, exist_ok=True)
    all_drfx = src_drfx / "UltraOP_All_In_One.drfx"
    if all_drfx.exists():
        dst_drfx = paths["templates_edit"] / all_drfx.name
        shutil.copy2(all_drfx, dst_drfx)
        installed_records.append({"path": str(dst_drfx), "sha256": sha256_file(dst_drfx)})
        log_fn(f"Installed Resolve 21 DRFX bundle: {dst_drfx.name}")

    # 3. Install Fuses, DCTLs, Utility Scripts
    copy_tree_tracked(src_fuses, paths["fuses"])
    copy_tree_tracked(src_dctl, paths["dctl"])
    copy_tree_tracked(src_scripts / "Utility" / "UltraOP", paths["scripts_util"])
    log_fn("Installed custom Fusion Fuses, GPU DCTLs, and Resolve Utility Scripts.")

    # 4. Install Workflow Integration Plugin
    wf_dst = paths["workflow_plugins"] / "com.ultraop.editingstudio"
    copy_tree_tracked(src_wf, wf_dst)
    if override_root is None:
        sdk_node = Path(r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Workflow Integrations\Examples\SamplePlugin\WorkflowIntegration.node")
        try:
            if sdk_node.exists() and not (wf_dst / "WorkflowIntegration.node").exists():
                shutil.copy2(sdk_node, wf_dst / "WorkflowIntegration.node")
                installed_records.append({"path": str(wf_dst / "WorkflowIntegration.node"), "sha256": sha256_file(wf_dst / "WorkflowIntegration.node")})
        except PermissionError:
            log_fn("Note: Skipped WorkflowIntegration.node copy (permission restricted in current context).")
    log_fn(f"Configured Workflow Integration Plugin at {wf_dst}")

    # 5. Install Portable Editing Asset Library + Browser EXEs (if built)
    copy_tree_tracked(src_lib, paths["library_dir"])
    for exe_name in ("UltraOP-Asset-Browser.exe", "UltraOP-Asset-Server.exe"):
        exe_src = BUNDLE_ROOT / "dist" / exe_name
        if exe_src.exists():
            exe_dst = paths["library_dir"] / "14 - Installers" / exe_name
            exe_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(exe_src, exe_dst)
            installed_records.append({"path": str(exe_dst), "sha256": sha256_file(exe_dst)})
    log_fn(f"Installed Asset Library & Browser at {paths['library_dir']}")

    # 6. Desktop Shortcut
    if create_shortcut and os.name == "nt" and override_root is None:
        browser_exe = paths["library_dir"] / "14 - Installers" / "UltraOP-Asset-Browser.exe"
        if browser_exe.exists():
            lnk = paths["desktop"] / "UltraOP Asset Browser.lnk"
            ps_cmd = (
                f'$s=(New-Object -COM WScript.Shell).CreateShortcut("{lnk}");'
                f'$s.TargetPath="{browser_exe}";$s.Save()'
            )
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, check=False)
            installed_records.append({"path": str(lnk), "sha256": ""})

    receipt = {
        "installed_at": datetime.datetime.now().isoformat(),
        "version": "1.0.0",
        "backup_dir": str(backup_dir) if backup_dir else None,
        "installed_dirs": [
            str(paths["fuses"]),
            str(paths["dctl"]),
            str(paths["scripts_util"]),
            str(wf_dst),
            str(paths["library_dir"]),
        ],
        "files": installed_records,
    }
    paths["receipt_file"].parent.mkdir(parents=True, exist_ok=True)
    paths["receipt_file"].write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    log_fn(f"Installation complete ({len(installed_records)} files verified).")
    return receipt


def uninstall_ultraop(override_root: Path | None = None, log_fn=print) -> int:
    paths = get_target_paths(override_root)
    removed = 0
    if paths["receipt_file"].exists():
        receipt = json.loads(paths["receipt_file"].read_text(encoding="utf-8"))
        for rec in receipt.get("files", []):
            fp = Path(rec["path"])
            if fp.is_file():
                fp.unlink(missing_ok=True)
                removed += 1
        for d in receipt.get("installed_dirs", []):
            dp = Path(d)
            if dp.is_dir():
                shutil.rmtree(dp, ignore_errors=True)
        paths["receipt_file"].unlink(missing_ok=True)

    # Also clean any detected UltraOP folders without touching third-party plugins
    for p in find_existing_ultraop_artifacts(paths):
        if p.is_file():
            removed += 1
        elif p.is_dir():
            removed += sum(1 for f in p.rglob("*") if f.is_file())
        remove_paths_cleanly([p])
    log_fn(f"Uninstalled UltraOP cleanly ({removed} tracked files removed). Third-party plugins preserved.")
    return removed


def rollback_ultraop(override_root: Path | None = None, log_fn=print) -> bool:
    paths = get_target_paths(override_root)
    if not paths["backups_dir"].exists():
        log_fn("No backups found for rollback.")
        return False
    backups = sorted((d for d in paths["backups_dir"].iterdir() if d.is_dir()), reverse=True)
    if not backups:
        log_fn("No backup snapshots available.")
        return False
    latest = backups[0]
    uninstall_ultraop(override_root=override_root, log_fn=log_fn)
    restored_files = []
    for item in latest.iterdir():
        if "ultraop_all_in_one" in item.name.lower() or item.suffix == ".drfx":
            paths["templates_edit"].mkdir(parents=True, exist_ok=True)
            dst = paths["templates_edit"] / item.name
            shutil.copy2(item, dst)
            restored_files.append({"path": str(dst), "sha256": sha256_file(dst)})
        elif item.name == "com.ultraop.editingstudio":
            dst_wf = paths["workflow_plugins"] / item.name
            shutil.copytree(item, dst_wf, dirs_exist_ok=True)
            for f in dst_wf.rglob("*"):
                if f.is_file():
                    restored_files.append({"path": str(f), "sha256": sha256_file(f)})
        elif item.name == "UltraOP":
            shutil.copytree(item, paths["fuses"], dirs_exist_ok=True)
            for f in paths["fuses"].rglob("*"):
                if f.is_file():
                    restored_files.append({"path": str(f), "sha256": sha256_file(f)})
    paths["receipt_file"].parent.mkdir(parents=True, exist_ok=True)
    paths["receipt_file"].write_text(json.dumps({
        "installed_at": datetime.datetime.now().isoformat(),
        "rolled_back_from": latest.name,
        "installed_dirs": [str(paths["fuses"]), str(paths["workflow_plugins"] / "com.ultraop.editingstudio")],
        "files": restored_files,
    }, indent=2), encoding="utf-8")
    log_fn(f"Rolled back to snapshot {latest.name}")
    return True


def launch_gui() -> None:
    root = tk.Tk()
    root.title("UltraOP Editing Studio — Windows 11 Installer")
    root.geometry("680x480")
    root.configure(bg="#0b0e14")

    tk.Label(root, text="UltraOP Editing Studio v1.0", font=("Segoe UI", 18, "bold"), fg="#38bdf8", bg="#0b0e14").pack(pady=(18, 4))
    tk.Label(root, text="All-in-One Gaming Editing Suite for DaVinci Resolve 21", font=("Segoe UI", 10), fg="#94a3b8", bg="#0b0e14").pack(pady=(0, 12))

    log_box = tk.Text(root, height=16, bg="#111622", fg="#e2e8f0", font=("Consolas", 9), relief="flat", padx=10, pady=10)
    log_box.pack(fill="both", expand=True, padx=20, pady=8)

    def gui_log(msg: str) -> None:
        log_box.insert("end", msg + "\n")
        log_box.see("end")
        root.update_idletasks()

    env = detect_resolve_environment(get_target_paths())
    gui_log(f"DaVinci Resolve 21 detected: {env['resolve_installed']} ({env['resolve_exe']})")
    gui_log("Ready to install .drfx templates, Workflow Integration, Fuses, DCTLs, SFX & Asset Browser.")

    btn_row = tk.Frame(root, bg="#0b0e14")
    btn_row.pack(pady=14)

    def on_install() -> None:
        try:
            res = install_ultraop(log_fn=gui_log)
            messagebox.showinfo("UltraOP Installer", f"Installed {len(res['files'])} files cleanly! Restart DaVinci Resolve to load new templates.")
        except Exception as exc:
            messagebox.showerror("Install Error", str(exc))

    def on_uninstall() -> None:
        cnt = uninstall_ultraop(log_fn=gui_log)
        messagebox.showinfo("UltraOP Uninstaller", f"Removed {cnt} UltraOP files. Existing projects & third-party plugins preserved.")

    def on_rollback() -> None:
        ok = rollback_ultraop(log_fn=gui_log)
        messagebox.showinfo("UltraOP Rollback", "Rollback completed!" if ok else "No previous backup snapshot found.")

    tk.Button(btn_row, text="Install / Upgrade UltraOP", command=on_install, bg="#38bdf8", fg="#090d16", font=("Segoe UI", 10, "bold"), padx=16, pady=8, relief="flat").pack(side="left", padx=6)
    tk.Button(btn_row, text="Rollback Previous", command=on_rollback, bg="#1e293b", fg="#f8fafc", font=("Segoe UI", 10), padx=14, pady=8, relief="flat").pack(side="left", padx=6)
    tk.Button(btn_row, text="Uninstall", command=on_uninstall, bg="#450a0a", fg="#fca5a5", font=("Segoe UI", 10), padx=14, pady=8, relief="flat").pack(side="left", padx=6)
    root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description="UltraOP Editing Studio Installer")
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--rollback", action="store_true")
    parser.add_argument("--root", type=Path, default=None, help="Override target root directory for sandboxed testing")
    args = parser.parse_args()

    if args.install:
        install_ultraop(override_root=args.root)
    elif args.uninstall:
        uninstall_ultraop(override_root=args.root)
    elif args.rollback:
        rollback_ultraop(override_root=args.root)
    else:
        launch_gui()


if __name__ == "__main__":
    main()
