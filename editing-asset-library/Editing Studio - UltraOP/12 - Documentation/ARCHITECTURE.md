# System Architecture — UltraOP Editing Studio

## 1. High-Level Architecture

UltraOP Editing Studio combines **four tightly integrated layers** so editors get native Resolve timeline convenience *and* instant access to external PNGs, 3D models, SFX, and Text Studio exports:

```text
+-------------------------------------------------------------------------+
|                    DaVinci Resolve Studio 21.1.2                        |
|  +----------------------------------+  +-----------------------------+  |
|  | Edit / Cut / Fusion Effects Lib  |  | Workspace -> Workflow Int.  |  |
|  |  - UltraOP Camera & Motion (.drfx)| |  UltraOP Editing Studio     |  |
|  |  - UltraOP Video Effects (.drfx) |  |  (Electron + Node IPC)      |  |
|  |  - UltraOP Transitions (.drfx)   |  +--------------+--------------+  |
|  |  - UltraOP Minecraft HUD (.drfx) |                 |                 |
|  |  - UltraOP Roblox HUD (.drfx)    |                 | Resolve API     |
|  |  - UltraOP Social Media (.drfx)  |                 | (MediaPool /    |
|  |  - UltraOP Typography (.drfx)    |                 |  Timeline /     |
|  |  - UltraOP Subtitles (.drfx)     |                 |  Effects)       |
|  |  - UltraOP Quality & Color       |                 |                 |
|  |  - Custom Fuses & DCTLs          |                 v                 |
|  +----------------------------------+  +-----------------------------+  |
+----------------------------------------+  Local Asset Engine & API   +--+
                                         |  http://127.0.0.1:48920     |
                                         +--------------+--------------+
                                                        ^
+-------------------------------------------------------+-----------------+
| Standalone Apps & Portable Library ("Editing Studio - UltraOP/")        |
|  - UltraOP-Asset-Browser.exe  (Offline-capable 12-workspace browser)    |
|  - UltraOP-Text-Studio.exe    (3D/Extruded/Textured Text -> PNG/MOV/OBJ)|
|  - Mojang Asset Extractor     (Official piston-meta / local .minecraft) |
|  - Blockbench / 3D Converter  (JSON/.bbmodel -> OBJ/GLTF + Skin Swap)   |
|  - UltraOP-Studio-Installer.exe (Backup, Clean Replace, Uninstall)      |
+-------------------------------------------------------------------------+
```

---

## 2. Why This Architecture Fits DaVinci Resolve 21

1. **OGraf HTML5 Templates for Complex Motion Graphics & UI**
   - Social media CTAs (YouTube Subscribe + Bell + Animated Cursor), Minecraft Advancements/Chat/Hotbar/Scoreboards, Roblox Obby/Simulator/Horror HUDs, and Animated Subtitles require crisp vector/pixel layout, dynamic text auto-sizing, avatar image clipping, multi-step cursor choreography, and exact color palettes.
   - Resolve 21 natively renders OGraf templates directly in the **Edit & Cut page Toolbox** via `OGrafLoader`, exposing up to 20 clean Inspector parameters (native color wheels, dropdowns, sliders, image pickers, checkboxes) and deterministic frame-by-frame seeking (`goToTime`).
2. **Fusion Macros (`.setting`) + Custom Fuses (`.fuse`) + DCTLs (`.dctl`) for Video/Camera/Transitions/Quality**
   - Camera Push/Pull/Zoom/Pan/Shake, Glitch/RGB/Shockwave/VHS/Bloom VFX, Seamless Transitions, and Color/Quality enhancements operate directly on timeline video clips using GPU-accelerated Fusion/DCTL pipelines.
   - Every movement macro uses `AnimCurves` (`LUTLookup`) for duration-independent timing and `Edges = 3` (Mirror) overscan handling to eliminate black edges.
   - Every macro exposes clean, purpose-built Inspector controls (no raw internal node clutter).
3. **Workflow Integration Plugin + Companion Asset Browser (Shared Web UI)**
   - Both the inside-Resolve Electron panel (`Workspace → Workflow Integrations → UltraOP Editing Studio`) and the standalone `UltraOP-Asset-Browser.exe` render the **same modern 12-workspace UI** backed by a unified `catalog.json` index.
   - Inside Resolve, clicking **Import to Media Pool** or **Add to Timeline** calls Resolve's official API (`MediaStorage.AddItemListToMediaPool`, `MediaPool.AppendToTimeline`, bin creation per category).
   - Outside Resolve (or for Resolve Free users), the standalone Asset Browser provides instant search, animated/audio/3D previews, **Open Folder** (Explorer with `/select`), and **Copy File Path**.

---

## 3. Preset Naming & Workspace Separation Rules

- **Feature-First Naming:** Presets are named `<Feature Name> — UltraOP` (e.g., `Cinematic Push In — UltraOP`, `Advancement Toast — UltraOP`, `YouTube Subscribe Pill — UltraOP`) so editors immediately see the effect name before the brand suffix.
- **Game Separation:**
  - `Minecraft` workspace shows only Minecraft-exclusive templates, HUDs, PNGs, 3D models, fonts, and MC SFX — plus clearly tagged shared effects accessible from a "Shared Gaming Tools" drawer.
  - `Roblox` workspace shows only Roblox-exclusive templates, HUDs, PNGs, 3D models, fonts, and Roblox SFX — completely isolated from Minecraft assets.
- **Honest Compatibility Labeling:** Every asset in `catalog.json` declares `compatibility` (`free_and_studio` vs `studio_only`), `editability` (`native_ograf`, `native_fusion`, `exported_render`, `static_asset`, `rigged_3d`), and `license` (`MIT`, `CC0-1.0`, `OFL-1.1`, `User-Extracted-Mojang`, etc.).

---

## 4. Directory & Installation Mapping (Windows 11)

| Component | Target Install Location on Windows 11 |
|---|---|
| Fusion & OGraf `.drfx` Bundles | `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Templates\Edit\` (installed via `.drfx` or extracted cleanly under `UltraOP_*` subfolders) |
| Custom Fusion Fuses (`.fuse`) | `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Fuses\UltraOP\` |
| Custom DCTLs (`.dctl`) | `%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\LUT\UltraOP\` |
| Workflow Integration Plugin | `%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Workflow Integration Plugins\com.ultraop.editingstudio\` |
| Resolve Utility Scripts | `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\UltraOP\` |
| Portable Asset Library & Apps | `%LOCALAPPDATA%\UltraOP\Editing Studio - UltraOP\` (or user-selected install path) |
| Fonts | `%LOCALAPPDATA%\Microsoft\Windows\Fonts\` + User Registry `HKCU\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts` (no admin required!) |
| Backups & Manifests | `%LOCALAPPDATA%\UltraOP\Backups\<timestamp>\` (records every installed file + SHA-256 for clean upgrade/uninstall/rollback) |
