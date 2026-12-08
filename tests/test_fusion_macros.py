"""Validate all Fusion .setting macros, .fuse tools, .dctl shaders, and DRFX archives."""
from __future__ import annotations

import unittest
import zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FUSION_EDIT = ROOT / "resolve-plugin" / "fusion-templates" / "Edit"
DRFX_DIR = ROOT / "dist" / "drfx"


class TestFusionMacros(unittest.TestCase):
    def test_all_setting_files_valid_and_thumbnailed(self) -> None:
        settings = sorted(FUSION_EDIT.rglob("*.setting"))
        self.assertGreaterEqual(len(settings), 480)
        for sp in settings:
            txt = sp.read_text(encoding="utf-8")
            self.assertEqual(txt.count("{"), txt.count("}"), f"Unbalanced braces in {sp.name}")
            self.assertIn("GroupOperator {", txt, f"Missing GroupOperator in {sp.name}")
            self.assertIn("MainOutput1 = InstanceOutput", txt, f"Missing MainOutput1 in {sp.name}")
            self.assertIn("ActiveTool =", txt, f"Missing ActiveTool in {sp.name}")

            # Verify matching 104x58 thumbnail PNG
            thumb = sp.with_suffix(".png")
            self.assertTrue(thumb.exists(), f"Missing Resolve thumbnail for {sp.name}")
            with Image.open(thumb) as im:
                self.assertEqual(im.size, (104, 58), f"Unexpected Resolve thumbnail size on {thumb.name}")

            # Effects & Transitions must expose MainInput1
            if "Effects" in sp.parts or "Transitions" in sp.parts:
                self.assertIn("MainInput1 = InstanceInput", txt, f"Missing MainInput1 in {sp.name}")
            if "Transitions" in sp.parts:
                self.assertIn("MainInput2 = InstanceInput", txt, f"Missing MainInput2 in {sp.name}")
                self.assertIn('"Transition"', txt, f"Transition missing AnimCurves Transition source in {sp.name}")

            # Camera movement & shake macros must default Edges to 3 (Mirror)
            # Object & Asset Animation intentionally keeps Edges = 0 (Canvas) for transparent PNG overlays
            if "UltraOP - Camera & Motion" in sp.parts:
                if "Object" not in txt and "hover" not in txt.lower() and "overlay" not in txt.lower() and "png" not in txt.lower() and "trophy" not in txt.lower() and "item" not in txt.lower() and "hero" not in txt.lower() and "badge" not in txt.lower() and "card" not in txt.lower() and "sticker" not in txt.lower() and "emblem" not in txt.lower() and "graphic" not in txt.lower() and "exit" not in txt.lower() and "entrance" not in txt.lower() and "pendulum" not in txt.lower() and "sign swing" not in txt.lower() and "showcase" not in txt.lower() and "gravity" not in txt.lower() and "breathing" not in txt.lower() and "bouncy" not in txt.lower() and "slide in" not in txt.lower() and "slide out" not in txt.lower() and "drop" not in txt.lower() and "loop" not in txt.lower() and "swish" not in txt.lower() and "focus spotlight" not in txt.lower():
                    if "Edges = Input" in txt:
                        self.assertIn("Edges = Input { Value = 3,", txt, f"Camera macro {sp.name} missing Edge Mirror default")

    def test_drfx_archives_structure(self) -> None:
        all_drfx = DRFX_DIR / "UltraOP_All_In_One.drfx"
        self.assertTrue(all_drfx.exists(), "UltraOP_All_In_One.drfx missing")
        with zipfile.ZipFile(all_drfx, "r") as zf:
            names = zf.namelist()
            self.assertTrue(any(n.startswith("Edit/Effects/") and n.endswith(".setting") for n in names))
            self.assertTrue(any(n.startswith("Edit/Transitions/") and n.endswith(".setting") for n in names))
            self.assertTrue(any(n.startswith("Edit/Titles/") and n.endswith(".ograf") for n in names))

    def test_fuses_and_dctls_present(self) -> None:
        self.assertTrue((ROOT / "resolve-plugin" / "fuses" / "UltraOP_CameraEngine.fuse").exists())
        self.assertTrue((ROOT / "resolve-plugin" / "fuses" / "UltraOP_PixelCrispScaler.fuse").exists())
        dctls = list((ROOT / "resolve-plugin" / "dctl").glob("*.dctl"))
        self.assertGreaterEqual(len(dctls), 4)


if __name__ == "__main__":
    unittest.main()
