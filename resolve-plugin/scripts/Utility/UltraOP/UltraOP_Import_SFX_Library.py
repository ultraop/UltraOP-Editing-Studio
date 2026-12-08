"""
DaVinci Resolve Utility Script: Import UltraOP 48kHz Sound Effects into Resolve Bins
Creates categorized "UltraOP SFX" bins in the active project's Media Pool.
"""
import os
from pathlib import Path


def main():
    try:
        r = resolve  # type: ignore[name-defined]
    except NameError:
        import DaVinciResolveScript as bmd  # type: ignore
        r = bmd.scriptapp("Resolve")
    if not r:
        print("Open DaVinci Resolve with an active project first.")
        return
    pm = r.GetProjectManager()
    proj = pm.GetCurrentProject()
    mp = proj.GetMediaPool()
    ms = r.GetMediaStorage()
    root = mp.GetRootFolder()

    sfx_root = Path(os.environ.get("LOCALAPPDATA", "")) / "UltraOP" / "Editing Studio - UltraOP" / "03 - Sound Effects"
    if not sfx_root.exists():
        print("SFX folder not found:", sfx_root)
        return

    parent_bin = mp.AddSubFolder(root, "UltraOP - Sound Effects")
    for cat_dir in sorted(p for p in sfx_root.iterdir() if p.is_dir()):
        wavs = [str(w) for w in sorted(cat_dir.glob("*.wav"))]
        if not wavs:
            continue
        sub_bin = mp.AddSubFolder(parent_bin or root, cat_dir.name)
        if sub_bin:
            mp.SetCurrentFolder(sub_bin)
        ms.AddItemListToMediaPool(wavs)
    print("Imported UltraOP Sound Effects into Media Pool.")


if __name__ == "__main__":
    main()
