"""Validate unified catalog.json, unique thumbnails, 48kHz WAVs, 3D GLB/OBJ/BBMODEL, skin swap & Text Studio."""
from __future__ import annotations

import hashlib
import json
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "editing-asset-library" / "Editing Studio - UltraOP"
sys.path.insert(0, str(ROOT / "apps" / "asset-extractors"))
sys.path.insert(0, str(ROOT / "apps" / "text-studio"))

from blockbench_converter import build_minecraft_character_rig  # noqa: E402
from text_studio import export_text_studio_asset  # noqa: E402


class TestCatalogAndAssets(unittest.TestCase):
    def test_catalog_structure_and_unique_thumbnails(self) -> None:
        cat_path = LIB / "catalog.json"
        self.assertTrue(cat_path.exists())
        cat = json.loads(cat_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(cat["total_items"], 900)
        self.assertEqual(len(cat["workspaces"]), 12)

        # Verify thumbnails are NOT generic duplicates across Fusion/OGraf presets
        preset_hashes = set()
        preset_count = 0
        for item in cat["items"]:
            if item["kind"] in ("fusion_macro", "ograf_template"):
                preset_count += 1
                tp = ROOT / item["thumb_rel"]
                self.assertTrue(tp.exists(), f"Missing thumbnail {tp}")
                preset_hashes.add(hashlib.sha256(tp.read_bytes()).hexdigest())
        self.assertEqual(len(preset_hashes), preset_count, "Duplicate/generic preset thumbnails detected!")

    def test_wav_sfx_format_48khz_stereo(self) -> None:
        wavs = sorted((LIB / "03 - Sound Effects").rglob("*.wav"))
        self.assertGreaterEqual(len(wavs), 240)
        for w in wavs[:30] + wavs[-10:]:
            with wave.open(str(w), "rb") as wf:
                self.assertEqual(wf.getframerate(), 48000)
                self.assertEqual(wf.getnchannels(), 2)
                self.assertEqual(wf.getsampwidth(), 2)
                self.assertGreater(wf.getnframes(), 1000)

    def test_3d_glb_and_skin_replacement(self) -> None:
        glbs = sorted(LIB.rglob("*.glb"))
        self.assertGreaterEqual(len(glbs), 15)
        for g in glbs:
            data = g.read_bytes()
            magic, ver, length = struct.unpack("<III", data[:12])
            self.assertEqual(magic, 0x46546C67, f"Invalid GLB magic in {g.name}")
            self.assertEqual(ver, 2)
            self.assertEqual(length, len(data))

        # Test real custom skin swap using sample skin if available
        sample_skin = ROOT.parent / "public" / "assets" / "skin.png"
        if sample_skin.exists():
            with tempfile.TemporaryDirectory() as td:
                res = build_minecraft_character_rig(sample_skin, Path(td), rig_name="Test_UltraOP_Rig", slim=False)
                self.assertTrue(res["glb"].exists())
                self.assertTrue(res["obj"].exists())
                self.assertTrue(res["bbmodel"].exists())
                self.assertIn("Walk", res["glb"].read_bytes().decode("latin1", errors="ignore"))

    def test_text_studio_png_and_sequence_export(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            res_png = export_text_studio_asset("DIAMOND", "minecraft_diamond", Path(td), export_format="png")
            self.assertTrue(Path(res_png["path"]).exists())
            res_seq = export_text_studio_asset("OBBY", "roblox_candy", Path(td), export_format="sequence", fps=12, duration_s=1.0)
            self.assertGreaterEqual(len(res_seq["files"]), 12)


if __name__ == "__main__":
    unittest.main()
