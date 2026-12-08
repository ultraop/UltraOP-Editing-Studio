"""
UltraOP Mojang Official Asset Extractor & Converter
Legitimately extracts authentic Minecraft Java Edition textures, GUI sprites, models,
and sounds from either:
  1. Local Minecraft installation (%APPDATA%\\.minecraft\\assets & versions JAR)
  2. Official Mojang Piston-Meta CDN (version_manifest_v2.json -> assetIndex -> objects)
Always verifies SHA-1 hashes, preserves 1x pixel art, generates crisp nearest-neighbor
4x and 8x PNGs (no blurry upscaling), and converts .ogg audio to 48 kHz WAV when FFmpeg is present.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import urllib.request
import zipfile
from pathlib import Path
from typing import Callable, Iterable
from PIL import Image

VERSION_MANIFEST_URL = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
RESOURCES_BASE_URL = "https://resources.download.minecraft.net"

# Categorization rules mapping official Minecraft texture paths -> UltraOP library folders
TEXTURE_CATEGORY_MAP = [
    ("gui/sprites/hud/heart", "PNG/Hearts"),
    ("gui/hud", "PNG/HUD"),
    ("gui/sprites/hud", "PNG/HUD"),
    ("gui/sprites/toast", "PNG/Advancements"),
    ("gui/advancements", "PNG/Advancements"),
    ("gui/container", "PNG/GUI"),
    ("gui/", "PNG/GUI"),
    ("item/", None),  # Refined below by weapon/tool/armor/food/item
    ("block/", "PNG/Blocks"),
    ("entity/player", "PNG/Characters"),
    ("entity/", "PNG/Mobs"),
    ("mob_effect/", "PNG/StatusEffects"),
    ("particle/", "PNG/Particles"),
]


def classify_item_subfolder(filename: str) -> str:
    n = filename.lower()
    if any(k in n for k in ("sword", "bow", "crossbow", "trident", "mace", "shield", "arrow")):
        return "PNG/Weapons"
    if any(k in n for k in ("pickaxe", "axe", "shovel", "hoe", "shears", "flint_and_steel", "fishing_rod", "brush")):
        return "PNG/Tools"
    if any(k in n for k in ("helmet", "chestplate", "leggings", "boots", "elytra", "turtle_helmet")):
        return "PNG/Armor"
    return "PNG/Items"


def classify_mc_texture(rel_path: str) -> str | None:
    rel = rel_path.replace("\\", "/").lower()
    if not rel.endswith(".png"):
        return None
    if "assets/minecraft/textures/" in rel:
        rel = rel.split("assets/minecraft/textures/", 1)[1]
    elif rel.startswith("minecraft/textures/"):
        rel = rel.split("minecraft/textures/", 1)[1]

    for prefix, target in TEXTURE_CATEGORY_MAP:
        if rel.startswith(prefix):
            if target is None:
                return classify_item_subfolder(Path(rel).name)
            return target
    return None


def upscale_nearest(src_png: Path, out_4x: Path, out_8x: Path) -> None:
    """Save crisp nearest-neighbor 4x and 8x enlarged copies without any smoothing."""
    with Image.open(src_png) as im:
        im_rgba = im.convert("RGBA")
        w, h = im_rgba.size
        # Skip massive atlases
        if w > 512 or h > 512:
            return
        out_4x.parent.mkdir(parents=True, exist_ok=True)
        out_8x.parent.mkdir(parents=True, exist_ok=True)
        im_rgba.resize((w * 4, h * 4), Image.Resampling.NEAREST).save(out_4x, "PNG")
        im_rgba.resize((w * 8, h * 8), Image.Resampling.NEAREST).save(out_8x, "PNG")


def detect_local_minecraft_dir() -> Path | None:
    appdata = os.environ.get("APPDATA")
    if not appdata:
        return None
    mc = Path(appdata) / ".minecraft"
    return mc if mc.exists() else None


def find_latest_local_jar(mc_dir: Path) -> Path | None:
    versions_dir = mc_dir / "versions"
    if not versions_dir.exists():
        return None
    jars = sorted(versions_dir.glob("*/*.jar"), key=lambda p: p.stat().st_mtime, reverse=True)
    return jars[0] if jars else None


def extract_from_jar(jar_path: Path, out_mc_root: Path, progress_cb: Callable[[str], None] | None = None) -> dict[str, int]:
    """Extract official Minecraft PNGs & models from a local client JAR with nearest-neighbor 4x/8x."""
    stats = {"textures_1x": 0, "textures_upscaled": 0, "models_json": 0}
    with zipfile.ZipFile(jar_path, "r") as zf:
        for member in zf.namelist():
            if member.startswith("assets/minecraft/textures/") and member.endswith(".png"):
                sub = classify_mc_texture(member)
                if not sub:
                    continue
                rel_name = member.split("assets/minecraft/textures/", 1)[1]
                dest_1x = out_mc_root / sub / "1x" / rel_name
                dest_4x = out_mc_root / sub / "4x_Nearest" / rel_name
                dest_8x = out_mc_root / sub / "8x_Nearest" / rel_name
                dest_1x.parent.mkdir(parents=True, exist_ok=True)
                dest_1x.write_bytes(zf.read(member))
                stats["textures_1x"] += 1
                upscale_nearest(dest_1x, dest_4x, dest_8x)
                stats["textures_upscaled"] += 1
            elif member.startswith("assets/minecraft/models/") and member.endswith(".json"):
                rel_m = member.split("assets/minecraft/models/", 1)[1]
                dest_m = out_mc_root / "Source Models" / rel_m
                dest_m.parent.mkdir(parents=True, exist_ok=True)
                dest_m.write_bytes(zf.read(member))
                stats["models_json"] += 1
    if progress_cb:
        progress_cb(f"Extracted {stats['textures_1x']} textures and {stats['models_json']} models from {jar_path.name}")
    return stats


def _fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "UltraOP-Editing-Studio/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_sha1(url: str, expected_sha1: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "UltraOP-Editing-Studio/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
    digest = hashlib.sha1(data).hexdigest()
    if expected_sha1 and digest.lower() != expected_sha1.lower():
        raise ValueError(f"SHA-1 mismatch for {url}: got {digest}, expected {expected_sha1}")
    dest.write_bytes(data)
    return True


def extract_from_mojang_official_cdn(
    out_mc_root: Path,
    version_id: str | None = None,
    include_sounds: bool = True,
    ffmpeg_path: str | None = None,
    max_sounds: int = 250,
    progress_cb: Callable[[str], None] | None = None,
) -> dict[str, int]:
    """
    Download official Minecraft client JAR + assetIndex from Mojang Piston-Meta
    and reconstruct textures, models, and 48 kHz WAV sounds on the user's PC.
    """
    cache_dir = out_mc_root / ".mojang_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    manifest = _fetch_json(VERSION_MANIFEST_URL)
    target_id = version_id or manifest["latest"]["release"]
    ver_entry = next((v for v in manifest["versions"] if v["id"] == target_id), None)
    if not ver_entry:
        raise ValueError(f"Minecraft version {target_id} not found in Mojang manifest.")

    if progress_cb:
        progress_cb(f"Fetching Mojang metadata for Minecraft {target_id}...")
    ver_json = _fetch_json(ver_entry["url"])

    # 1. Client JAR -> official textures & models
    client_dl = ver_json["downloads"]["client"]
    jar_path = cache_dir / f"client-{target_id}.jar"
    if not jar_path.exists():
        if progress_cb:
            progress_cb(f"Downloading official Minecraft {target_id} client JAR (SHA-1 verified)...")
        _download_sha1(client_dl["url"], client_dl["sha1"], jar_path)
    stats = extract_from_jar(jar_path, out_mc_root, progress_cb=progress_cb)
    stats["sounds_wav"] = 0

    # 2. Asset Index -> official .ogg sounds -> 48 kHz WAV
    if include_sounds:
        idx_info = ver_json["assetIndex"]
        idx_path = cache_dir / f"index-{idx_info['id']}.json"
        if not idx_path.exists():
            _download_sha1(idx_info["url"], idx_info["sha1"], idx_path)
        idx_data = json.loads(idx_path.read_text(encoding="utf-8"))
        ff = ffmpeg_path or shutil.which("ffmpeg")
        sound_out = out_mc_root / "Sounds_48kHz"
        sound_out.mkdir(parents=True, exist_ok=True)

        count = 0
        for key, meta in idx_data.get("objects", {}).items():
            if not key.startswith("minecraft/sounds/") or not key.endswith(".ogg"):
                continue
            if count >= max_sounds:
                break
            h = meta["hash"]
            url = f"{RESOURCES_BASE_URL}/{h[:2]}/{h}"
            rel_sound = key.split("minecraft/sounds/", 1)[1]
            ogg_cache = cache_dir / "objects" / h[:2] / h
            if not ogg_cache.exists():
                _download_sha1(url, h, ogg_cache)
            if ff:
                wav_dest = (sound_out / rel_sound).with_suffix(".wav")
                wav_dest.parent.mkdir(parents=True, exist_ok=True)
                if not wav_dest.exists():
                    subprocess.run(
                        [ff, "-y", "-i", str(ogg_cache), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(wav_dest)],
                        capture_output=True,
                        check=False,
                    )
                stats["sounds_wav"] += 1
            count += 1
    return stats


def run_best_available_extraction(out_mc_root: Path, allow_network: bool = True) -> dict[str, int]:
    mc_dir = detect_local_minecraft_dir()
    if mc_dir:
        jar = find_latest_local_jar(mc_dir)
        if jar:
            return extract_from_jar(jar, out_mc_root)
    if allow_network:
        return extract_from_mojang_official_cdn(out_mc_root)
    raise RuntimeError("No local .minecraft installation found and network extraction disabled.")
