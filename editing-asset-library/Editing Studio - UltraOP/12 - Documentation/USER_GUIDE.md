# User Guide — UltraOP Editing Studio

## 1. Using Camera & Motion Presets Without Black Borders
- Drag any preset from **Toolbox → Effects → UltraOP - Camera & Motion** onto a clip or Adjustment Clip.
- In the **Inspector → Effects** tab, adjust:
  - **Intensity / Zoom Delta** & **Animation Speed** (adapts automatically to clip length via `AnimCurves`).
  - **Ease In / Ease Out** (`Expo`, `Back`, `Elastic`, `Bounce`, `Sine`, etc.).
  - **Edge Handling**: Defaults to `3` (**Mirror**) so aggressive shakes, whip pans, and zoom-outs never show black borders.
  - **Motion Blur** & **Shutter Angle** for natural high-speed sweeps.

## 2. Using OGraf HUD, Social Media & Subtitle Templates
- Drag any **OGraf** template (Minecraft Advancement Toast, Lifesteal Hearts, Roblox Obby Counter, YouTube Subscribe & Bell, Discord Notification, Word Highlight Subtitle) from **Toolbox → Titles**.
- Edit text, native color wheels, dropdown placement, and replaceable PNG logos/avatars directly in the **Inspector**.
- Use **Scheduled Actions** in the Inspector (`Play From`, `Stop From`) to re-trigger or time the outro exit precisely.
- Note on Auto-Captions: DaVinci Resolve Studio 21 provides built-in **Timeline → Create Subtitles from Audio** for automatic speech-to-text timing. For animated word-by-word pop subtitles, customize UltraOP's OGraf Subtitle templates or export timed transparent overlays.

## 3. Using UltraOP Text & 3D Studio + Skin Replacer
- Open **Text & 3D Studio** in the sidebar of the Asset Browser or Workflow Integration panel.
- Choose a style (Minecraft Diamond/Emerald/Gold/Netherite/Lava, Roblox Candy/Simulator, Neon Cyber, Chrome, Horror), enter your text, and export as **Transparent PNG**, **PNG Sequence**, or **VP9 Alpha WebM** (explicitly labeled as rendered assets, separate from Fusion's native editable `Text+`/`Text3D` macros).
- Open **MC Skin Replacer**, upload any `64×64` Minecraft skin PNG, and generate a custom UV-mapped **Animated `.glb` (Walk, Run, Idle, Attack)** + **`.obj/.mtl`** + **`.bbmodel`** ready for Resolve Fusion 3D or Blender/Blockbench.

## 4. Video Quality & Super Scale Notes
- **Video Quality presets** use native Resolve color & luminance unsharp pipelines (`ColorCorrector`, `UnsharpMask`, `SoftGlow`, and GPU `.dctl` shaders).
- **Super Scale (AI Upscaling):** Native DaVinci Resolve Studio Super Scale is a per-clip **Clip Attributes → Super Scale (2x / 3x / 4x)** or **Timeline Settings → Output Scaling** feature and cannot be triggered from inside a Fusion `.setting` macro. UltraOP does not falsely label sharpening macros as AI upscaling.
