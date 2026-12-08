"""Integration test for the local Asset Browser HTTP server & API endpoints."""
from __future__ import annotations

import json
import sys
import threading
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "asset-browser"))

from server import start_server  # noqa: E402


class TestAssetBrowserAPI(unittest.TestCase):
    def test_server_endpoints(self) -> None:
        srv, port = start_server(0)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        base = f"http://127.0.0.1:{port}"
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(f"{base}/api/health", timeout=5) as r:
                self.assertTrue(json.loads(r.read())["ok"])

            with opener.open(f"{base}/api/catalog", timeout=10) as r:
                payload = json.loads(r.read())
                items = payload["catalog"]["items"]
                self.assertGreaterEqual(len(items), 900)

            # Verify WAV range request streaming
            wav_item = next(i for i in items if i["kind"] == "audio_wav")
            req = urllib.request.Request(f"{base}/files/{urllib.parse.quote(wav_item['file_path_rel'])}", headers={"Range": "bytes=0-1023"})
            with opener.open(req, timeout=5) as r:
                self.assertEqual(r.status, 206)
                self.assertEqual(len(r.read()), 1024)

            # Verify OGraf JS serving
            og_item = next(i for i in items if i["kind"] == "ograf_template")
            with opener.open(f"{base}/files/{urllib.parse.quote(og_item['js_path'])}", timeout=5) as r:
                self.assertIn(b"export default", r.read())
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
