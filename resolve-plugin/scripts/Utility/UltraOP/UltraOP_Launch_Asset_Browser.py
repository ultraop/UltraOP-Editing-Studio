"""
DaVinci Resolve Utility Script: Launch UltraOP Editing Studio Asset Browser
Place under: %APPDATA%\\Blackmagic Design\\DaVinci Resolve\\Support\\Fusion\\Scripts\\Utility\\UltraOP\\
"""
import os
import subprocess
from pathlib import Path


def main():
    local = Path(os.environ.get("LOCALAPPDATA", "")) / "UltraOP" / "Editing Studio - UltraOP"
    exe = local / "14 - Installers" / "UltraOP-Asset-Browser.exe"
    if exe.exists():
        subprocess.Popen([str(exe)])
    else:
        print("UltraOP-Asset-Browser.exe not found at:", exe)


if __name__ == "__main__":
    main()
