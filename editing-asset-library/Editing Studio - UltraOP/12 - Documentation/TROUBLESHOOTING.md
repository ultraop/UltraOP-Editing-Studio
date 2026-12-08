# Troubleshooting Guide

## Templates Don't Appear in DaVinci Resolve Toolbox
1. Confirm `UltraOP_All_In_One.drfx` is inside `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Templates\Edit\` (or `%PROGRAMDATA%\...\Fusion\Templates\Edit\`).
2. Restart DaVinci Resolve completely so it rescans `.drfx` and `.ograf` packages.
3. Ensure no older conflicting UltraOP folders exist alongside the `.drfx` (run `UltraOP-Studio-Installer.exe` to automatically clean duplicates).

## Workflow Integration Menu Item Missing or Shows Fallback Page
1. Verify you are running **DaVinci Resolve Studio 21** (Workflow Integration Electron plugins are a Studio feature; Resolve Free users can use `.drfx` templates + the standalone `UltraOP-Asset-Browser.exe`).
2. Check `%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Workflow Integration Plugins\com.ultraop.editingstudio\WorkflowIntegration.node` exists (copied from Resolve's Developer SDK during installation).
3. If the fallback screen appears, launch `UltraOP-Asset-Browser.exe` once or verify port `48920` is free.

## Minecraft Pixel Art Looks Blurry on Timeline
1. Use the `8x_Nearest` PNG versions from `01 - Minecraft/PNG/` or apply **UltraOP Pixel Crisp Scaler** (`Fusion/Fuses/UltraOP/UltraOP_PixelCrispScaler.fuse`).
2. In Resolve Edit Inspector **Retime and Scaling**, set **Scaling** to `Crop` or **Resize Filter** to `Nearest Neighbor` where available.

## GitHub Updater Returns 401 / 404 on Private Repository
1. Ensure `ULTRAOP_GITHUB_TOKEN` (a GitHub Personal Access Token with `repo` read scope on `ultraop/UltraOP-Editing-Studio`) is set in your environment or credential prompt.
2. Never commit tokens into source files.
