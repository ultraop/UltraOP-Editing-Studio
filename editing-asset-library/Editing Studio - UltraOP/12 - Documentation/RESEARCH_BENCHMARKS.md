# Research Benchmarks & Technical Findings

This document summarizes pre-development research conducted across DaVinci Resolve 21.1.2 SDK documentation, professional Resolve/YouTube plugin benchmarks, gaming editing workflows, and official game/audio asset specifications.

---

## 1. DaVinci Resolve 21.1.2 Integration Surface (Verified Locally)

Inspected directly from `C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\`:

| Mechanism | Supported Pages / Scope | Free vs Studio | Key Technical Findings |
|---|---|---|---|
| **OGraf HTML Templates** (`.ograf.json` + `.js` Web Component, or `.ograf` / `.drfx`) | Edit / Cut / Fusion (`OGrafLoader`) | Works in Resolve 21 (Edit Titles) | Supports **non-real-time deterministic seeking** (`goToTime`, `setActionsSchedule`), native Fusion color pickers (`color-rrggbb`, `color-rrggbbaa` with lowercase regex `^#[0-9a-f]{6}$`), dropdowns (`gddType: "select"` + `gddOptions.labels`), sliders, checkboxes, image file pickers (`file-path/image-path`), custom actions, and automatic `stopAction` placement via `actionDurations`. Max **20** schema properties per template. |
| **Fusion Templates** (`.setting` `MacroOperator` / `GroupOperator`, bundled in `.drfx`) | Edit / Cut / Fusion (`Edit/Effects`, `Edit/Transitions`, `Edit/Titles`, `Edit/Generators`) | Free & Studio | Must use `AnimCurves` (`LUTLookup`) or `KeyStretcherMod` instead of fixed-frame keyframes so animations automatically adapt to clip duration and Edit-page transition curves. Supports `Setting:` relative path map for bundled images/FBX/LUTs and `104x58` `.png` matching thumbnails. |
| **Workflow Integration Plugins** (Electron + `WorkflowIntegration.node`) | `Workspace → Workflow Integrations` | **DaVinci Resolve Studio** | Resolve 21 uses sandboxed Electron (`contextIsolation: true`, `preload.js`, `ipcMain` bridge). Communicates with Resolve via `WorkflowIntegration.Initialize(pluginId)` and `GetResolve()` Promise APIs. |
| **Scripting API (v21.1.2)** | Internal menu (`Fusion/Scripts/Utility`, `Edit`, `Deliver`) & external Python 3.14 (`ResolvePython.exe`) | External scripting & Workflow Integrations require **Studio** | Resolve 21.1.2 adds `resolve.GetEffectsList()`, `TimelineItem.AddEffect()`, `TimelineItem.AddTransition()`, `Timeline.DeleteGaps()`, `TimelineItem.RippleDeleteSilence()`, `MediaPool.AppendToTimeline()`, `ExportFrame()`, and non-blocking `CreateSubtitlesFromAudio()`. |
| **Fusion Fuses (`.fuse`) & DCTLs (`.dctl`)** | Fusion / Color / Edit OpenFX | `.fuse` works broadly; DCTL OFX / ResolveFX requires **Studio** | `.fuse` supports clean `ControlNest` grouping, `ComboControl`, `SliderControl`, `ColorControl`, and GPU `DCTLProcess` kernels. `.dctl` runs as native GPU pixel shaders for color/quality/distortion. |

**Important Limitation Documented:** DaVinci Resolve does **not** support adding custom top-level workspace tabs (alongside Cut/Edit/Fusion/Color/Deliver) or modifying Resolve's closed internal UI binaries. The official supported integration path is **Workflow Integration Plugin** (`Workspace → Workflow Integrations`) + **Effects Toolbox categories via `.drfx` subfolders** (`Edit/Effects/UltraOP - ...`, `Edit/Transitions/UltraOP - ...`, `Edit/Titles/UltraOP - ...`, `Edit/Generators/UltraOP - ...`) + **Companion Asset Browser EXE**.

---

## 2. Industry & Creator Plugin Benchmarks

### MotionVFX (mTuber / mTransition / mBehavior)
- **What makes it feel premium:** Clean, minimal Inspector layout with grouped sections; duration-agnostic intro/hold/outro timing; consistent easing curves (cubic/expo out on enter, expo/quad in on exit); dedicated `16:9` and `9:16` layout awareness; bundled custom icons/thumbnails that match actual visual output.
- **Anti-patterns avoided:** No cluttered raw node graphs exposed to users; no jarring linear keyframes.

### MrAlexTech (MagicZoom / MagicAnimate / MagicToolkit)
- **What makes it essential for gaming/YouTube:** Eliminates repetitive keyframing on every zoom/pop. Uses **Mirror / Reflect edge handling** (`Edges = 3` in Fusion `Transform`) so punch zooms, camera shakes, and whip pans never expose black borders; uses **non-linear exponential/back/elastic easing**; pairs camera motion with directional/optical motion blur.
- **UltraOP improvement:** Expose intuitive Intensity, Speed, Easing Curve, Overscan/Edge Handling (`Canvas / Wrap / Mirror`), Pivot Point, Motion Blur, and Seed controls directly in clean Inspector groups.

### Gaming Pack Benchmarks (CreatorSet, BroVFX, VINNYFLICS, SilkGG, Stirling Supply Co, JayAreTV, ProductionCrate)
- **Long-form Minecraft SMP & Documentary editing:** Relies heavily on layered audio (whoosh + subtle riser + soft pop/click), smooth 3D-feeling parallax/push-ins over builds, authentic Minecraft Advancement toasts & chat boxes (pixel-crisp nearest-neighbor scaling, exact Minecraft color codes `§e`/`§d`/`§f` with 1px drop shadow), custom character reveals, and color-coded animated subtitles.
- **Roblox & High-Retention Shorts/Challenge editing:** Relies on snappy elastic pops (120–220ms), rounded bold/candy typography (`Fredoka`, `Rubik`, `Montserrat ExtraBold`, `Builder`-style geometric sans), bright Obby stage counters, checkpoint bursts, coin/pet reward popups, and fast whip/impact transitions paired with clean UI SFX.
- **Social Media CTAs:** Viewers immediately spot fake generic boxes. Real platform CTAs match the actual UI anatomy:
  - **YouTube:** Channel avatar + channel name + handle/sub count + pill Subscribe button (dark/light pill `#0f0f0f` / `#ffffff`) -> animated pointer cursor moves in -> click compression -> morphs to `Subscribed` (`#272727` / `#f2f2f2`) -> bell icon slides/pops -> cursor clicks bell -> bell rings with notification wave + subtle chime sync marker.
  - **Discord:** Dark slate card (`#313338` / `#1e1f22`), circular server/user avatar with online status dot (`#23a55a`), `@mention` pill (`#5865f2` / `rgba(88,101,242,0.3)`), timestamp, Discord-style message pop.
  - **Twitch / Kick:** Kick vibrant neon green (`#53fc18`) sharp gaming badge vs Twitch purple (`#9146ff`) live/sub/bits alert card.
  - **Instagram / TikTok / X:** Native platform card proportions, verified badge geometry, heart/follow micro-interactions.

---

## 3. Minecraft & Roblox Asset & Licensing Rules

### Minecraft (Mojang)
- **Official Asset Retrieval:** Mojang hosts official Java Edition version manifests at `https://piston-meta.mojang.com/mc/game/version_manifest_v2.json`. Each version JSON points to an `assetIndex` JSON listing SHA-1 hashes for every texture, sound (`.ogg`), and language file, downloadable with SHA-1 verification from `https://resources.download.minecraft.net/<first2>/<hash>`, or extracted locally from `%APPDATA%\.minecraft\assets\` and client `.jar` (`assets/minecraft/textures/...`, `assets/minecraft/models/...`).
- **Pixel Integrity:** All Minecraft pixel art (16×16 items/blocks, 160×32 advancement toast, 182×22 hotbar, 9×9 hearts, 64×64 player skins) MUST use **nearest-neighbor** (`Image.Resampling.NEAREST` / `image-rendering: pixelated`) — never bilinear/bicubic/AI smoothing.
- **Licensing Compliance:** Because Mojang's Brand and Asset Guidelines prohibit standalone commercial redistribution of raw Mojang texture/sound binaries, UltraOP implements a **legitimate local extractor + official Mojang CDN fetcher** on the user's PC, while bundling 100% original pixel-art/OFL/CC0 fonts (such as `Monocraft` OFL-1.1 / original pixel fonts) and authentic geometry converters (`.bbmodel` / Minecraft JSON → `.obj`/`.gltf`).

### Roblox
- **Typography & UI:** Uses clean geometric sans (`Builder`-inspired / `Montserrat` / `Plus Jakarta Sans`), rounded playful display (`Fredoka`), and bold arcade/horror fonts (`Bangers` / `Creepster` / `Rubik`, all SIL OFL-1.1).
- **Licensing Compliance:** UltraOP builds original, Roblox-authentic vector/HTML5/3D UI templates, icons, and rigs without scraping private creator assets.

### Sound Effects & Fonts
- **Audio Standard:** 48 kHz WAV (matching video editing timeline sample rate), properly normalized (-3 dBFS peak for SFX, -14 LUFS integrated reference for ambience), clean zero-crossing fades to prevent clicks, structured filenames (`Category - Descriptive Name 01.wav`), and metadata sidecars tracking source and license (`CC0-1.0`, `Original-Procedural`).
