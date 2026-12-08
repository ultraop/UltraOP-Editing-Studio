# UltraOP Editing Studio — All-in-One Gaming Editing Suite for DaVinci Resolve 21

**UltraOP Editing Studio** is a complete, professional-grade plugin, template, asset management, and installer ecosystem built specifically for **DaVinci Resolve Studio 21** (with broad compatibility for **DaVinci Resolve Free 21** where Blackmagic's plugin surface permits) on **Windows 11 (64-bit)**.

Designed for Minecraft SMP storytellers, Roblox creators, gaming documentary editors, and high-retention YouTube / Shorts editors.

---

## Core Architecture

1. **DaVinci Resolve Workflow Integration Panel (`com.ultraop.editingstudio`)**
   - Opens directly inside Resolve Studio via **Workspace → Workflow Integrations → UltraOP Editing Studio**.
   - Unified 12-workspace hub with instant search, unique rendered thumbnails, animated previews, audio playback, favorites, top picks, and one-click **Import to Media Pool / Add to Timeline** via `WorkflowIntegration.node`.
2. **Native Resolve 21 `.drfx` Template Bundles**
   - **Fusion Macros (`.setting`)**: Camera movements & shakes (with Edge Mirror / Reflect overscan handling and `AnimCurves` duration-adaptive timing), Video Effects, Transitions, 3D/Text+ Titles, and Video Quality/Color macros.
   - **OGraf HTML5 Web-Component Templates (`.ograf` / `.ograf.json`)**: Native Resolve 21 deterministic frame-accurate motion graphics with Inspector color pickers, dropdowns, sliders, image replacement, and automatic `playAction` / `stopAction` timing — powering authentic **Minecraft HUD**, **Roblox HUD**, **Platform-Specific Social Media CTAs**, **Animated Subtitles**, and **Typography**.
3. **Custom Fusion Fuses (`.fuse`) & GPU DCTLs (`.dctl`)**
   - Hardware-friendly GPU shaders for Gaming Vibrance, Dark Gameplay Lift, Chromatic Prism, Edge-Handled Camera Engine, and Crisp Pixel Scaling (nearest-neighbor).
4. **Standalone Asset Browser (`UltraOP-Asset-Browser.exe`) & Portable Asset Library (`Editing Studio - UltraOP/`)**
   - Fast offline local asset browser with search, preview, category filters, Explorer **Open Folder (select file)**, **Copy Path**, and Resolve Media Pool bridge.
5. **UltraOP Text & 3D Typography Studio**
   - Dedicated studio for multi-layer extruded, textured, metallic, neon, Minecraft-block, and Roblox-arcade typography exporting transparent PNG, PNG sequences, alpha-channel video, and 3D OBJ/GLTF.
6. **Legitimate Asset Extractors & 3D Converters**
   - **Mojang Official Asset Extractor**: Pulls authentic Minecraft Java Edition textures, GUI sprites, and sounds from your local Minecraft installation or Mojang's official `piston-meta.mojang.com` manifest with SHA-1 verification, strict nearest-neighbor scaling (no blurry AI upscaling), and 48 kHz WAV conversion.
   - **Blockbench / Geometry JSON → OBJ/GLTF Converter**: Converts Minecraft geometry JSON and `.bbmodel` definitions with UV preservation and custom skin replacement.
7. **One-Click Windows Installer & Updater (`UltraOP-Studio-Installer.exe`)**
   - Detects DaVinci Resolve, backs up previous UltraOP files, removes outdated UltraOP presets without touching third-party plugins, installs `.drfx`, Workflow Integration, Fuses, DCTLs, Fonts, SFX, Asset Library, and Desktop shortcuts, and supports full rollback & uninstallation.

---

## The 12 Studio Workspaces

1. **Minecraft** (Exclusive HUD, UI, Advancements, Items, Mobs, 3D Models, Block Text, MC SFX)
2. **Roblox** (Exclusive Obby, Simulator, Horror, Currency, Avatar UI, Arcade Text, Roblox SFX)
3. **General Gaming** (Action, Impact, Comedy, Horror, Cinematic VFX, Transitions, HUD)
4. **Creator & Social Media** (Platform-authentic YouTube Subscribe+Bell+Cursor, Instagram, Kick, Twitch, Discord, TikTok, X, Rooter, Facebook, Telegram, WhatsApp)
5. **Camera & Motion** (100+ Push/Pull, Crash/Whip/Dolly Zooms, Shakes, Object Animations with Edge Mirror)
6. **Sound Effects** (Categorized 48 kHz WAV library + Resolve Sound Library integration)
7. **Text & Typography** (Minecraft, Roblox, General 3D/Metallic/Neon/Horror/Kinetic + Subtitles + Text Studio)
8. **PNG & Graphics** (Emojis, Arrows, Pins, Cursors, Keyboard/Controller Icons, Callouts, Overlays)
9. **3D Assets** (OBJ/GLTF/BBMODEL Props, Weapons, Characters, Rigs, Skin Replacer)
10. **Video Quality** (Sharpening, Detail, Dark Gameplay Lift, Vibrance, Super Scale Guide, Film Grain)
11. **Favorites & Top Picks** (Curated editor picks, personal favorites, recently used)
12. **Settings & Updates** (Resolve paths, Mojang Extractor, GitHub Release Updater, Cache, Rollback)

---

## Repository Layout

- `resolve-plugin/` — Workflow Integration plugin, Fusion `.setting` macros, OGraf HTML5 templates, `.fuse` tools, `.dctl` shaders, Resolve Python scripts
- `apps/asset-browser/` — Local HTTP server + shared 12-workspace Asset Browser UI + EXE launcher
- `apps/text-studio/` — Standalone Text & 3D Typography exporter
- `apps/asset-extractors/` — Mojang official extractor, Blockbench/JSON 3D converter, SFX pack manager, catalog builder
- `editing-asset-library/` — Portable `Editing Studio - UltraOP/` directory structure
- `installer/` — Packaging scripts (`build_dist.py`), One-Click Windows Installer, Rollback/Uninstaller, GitHub Updater
- `tests/` — OGraf linter, Fusion macro parser, visual Playwright renderer, catalog verifier, installer lifecycle suite, and Resolve 21 runtime tests
- `docs/` — Architecture, research benchmarks, installation guide, user guide, troubleshooting, licenses, and verification report

---

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Research Benchmarks](docs/RESEARCH_BENCHMARKS.md)
- [Installation Guide](docs/INSTALLATION_GUIDE.md)
- [User Guide](docs/USER_GUIDE.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Licenses & Sources](docs/LICENSES_AND_SOURCES.md)
- [Verification Report](docs/VERIFICATION_REPORT.md)
