# Installation Guide — UltraOP Editing Studio

## System Requirements
- **OS:** Windows 11 (64-bit)
- **Software:** DaVinci Resolve Studio 21 (recommended for Workflow Integrations & External Scripting) or DaVinci Resolve Free 21 (supports `.drfx` Fusion Macros, OGraf Titles, and Standalone Asset Browser)
- **GPU:** NVIDIA RTX 3060 12GB or equivalent recommended for 4K 60fps Fusion/DCTL playback

---

## Option 1: One-Click Windows Installer (Recommended)
1. Download or run `UltraOP-Studio-Installer.exe` (or `python installer/ultraop_installer.py` from source).
2. Click **Install / Upgrade UltraOP**.
   - Automatically detects DaVinci Resolve 21.
   - Backs up any previous UltraOP installation into `%LOCALAPPDATA%\UltraOP\Backups\`.
   - Removes outdated UltraOP presets without touching any third-party plugins or Resolve projects.
   - Installs `UltraOP_All_In_One.drfx`, custom `.fuse` tools, `.dctl` shaders, Workflow Integration (`com.ultraop.editingstudio`), Utility Scripts, Portable Asset Library, and Desktop shortcut.
3. Restart DaVinci Resolve 21.

---

## Option 2: Manual `.drfx` Installation
1. Double-click `dist/drfx/UltraOP_All_In_One.drfx` (or individual category `.drfx` bundles).
2. Click **Install** when DaVinci Resolve prompts.
3. Access templates on the **Edit** or **Cut** page under:
   - **Effects Library → Toolbox → Effects → UltraOP - Camera & Motion / Video Effects / Video Quality**
   - **Effects Library → Toolbox → Transitions → UltraOP - Transitions**
   - **Effects Library → Toolbox → Titles → UltraOP - Minecraft HUD / Roblox HUD / Social Media / Typography / Subtitles / Text & 3D**

---

## Opening the Integrated Panel Inside DaVinci Resolve Studio 21
1. Open DaVinci Resolve Studio 21.
2. Go to **Workspace → Workflow Integrations → UltraOP Editing Studio**.
3. Ensure **Preferences → System → General → External scripting using** is set to **Local** if using Utility scripts.

---

## Integrating the Sound Effects Library in DaVinci Resolve
1. Open the **Sound Library** panel on the Edit or Fairlight page.
2. Click the `...` menu → **Add Library...** and select `%LOCALAPPDATA%\UltraOP\Editing Studio - UltraOP\03 - Sound Effects`.
3. Alternatively, run **Workspace → Scripts → Utility → UltraOP → UltraOP_Import_SFX_Library** to auto-create categorized `UltraOP - Sound Effects` bins inside your active project's Media Pool.

---

## Extracting Official Minecraft Java Edition Assets
To comply with Mojang's Brand and Asset Guidelines, official Mojang textures and sounds are extracted on your PC:
1. Open the **Settings and Updates** workspace inside UltraOP Asset Browser (or Workflow Integration panel).
2. Click **Run Official Minecraft Asset Extraction**.
3. It automatically extracts from your local `%APPDATA%\.minecraft` or downloads SHA-1 verified files from Mojang's official `piston-meta.mojang.com` manifest, generating 1x original + 4x/8x Nearest-Neighbor PNGs and 48 kHz WAVs.
