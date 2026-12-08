"""Run real Chromium/Edge visual render tests on OGraf templates, check transparency, content & determinism."""
from __future__ import annotations

import json
import subprocess
import sys
import threading
import unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "asset-browser"))
from server import start_server  # noqa: E402


class TestVisualRenders(unittest.TestCase):
    def test_ograf_visual_transparency_and_determinism(self) -> None:
        srv, port = start_server(0)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        out_dir = ROOT / "docs" / "previews"
        try:
            proc = subprocess.run(
                ["node", str(ROOT / "tests" / "visual_render_gallery.mjs"), f"http://127.0.0.1:{port}", str(out_dir)],
                capture_output=True,
                text=True,
                timeout=90,
            )
            self.assertEqual(proc.returncode, 0, f"Visual render failed:\n{proc.stderr}\n{proc.stdout}")
            results = json.loads(proc.stdout.strip().splitlines()[-1])
            self.assertGreaterEqual(len(results), 12)
            for item in results:
                self.assertTrue(item["deterministic"], f"Non-deterministic render on {item['name']}")
                p = Path(item["path"])
                self.assertTrue(p.exists())
                with Image.open(p) as im:
                    self.assertEqual(im.size, (1920, 1080))
                    # Verify transparent corner (no full-screen opaque background)
                    tl_alpha = im.getpixel((2, 2))[3]
                    self.assertEqual(tl_alpha, 0, f"{item['name']} has non-transparent corner pixel!")
                    # Verify visible graphic exists (bounding box non-empty)
                    bbox = im.getbbox()
                    self.assertIsNotNone(bbox, f"{item['name']} rendered completely blank!")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
