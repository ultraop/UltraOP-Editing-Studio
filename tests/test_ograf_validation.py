"""Validate all OGraf HTML5 templates against DaVinci Resolve 21's official lint-ograf.py and structural rules."""
from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OG_ROOT = ROOT / "resolve-plugin" / "ograf-templates"
RESOLVE_LINTER = Path(r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\OGraf HTML Templates\Scripts\lint-ograf.py")


class TestOgrafValidation(unittest.TestCase):
    def test_all_ograf_manifests_pass_resolve_linter(self) -> None:
        manifests = sorted(OG_ROOT.rglob("*.ograf.json"))
        self.assertGreaterEqual(len(manifests), 100, "Expected at least 100 OGraf templates")
        if RESOLVE_LINTER.exists():
            failures = []
            for m in manifests:
                r = subprocess.run(["python", str(RESOLVE_LINTER), str(m)], capture_output=True, text=True)
                if r.returncode != 0:
                    failures.append(f"{m.name}: {r.stdout} {r.stderr}")
            self.assertEqual(failures, [], f"OGraf lint failures:\n" + "\n".join(failures))

    def test_ograf_deterministic_contract(self) -> None:
        for js_file in sorted(OG_ROOT.rglob("*.js")):
            src = js_file.read_text(encoding="utf-8")
            self.assertIn("export default", src, f"{js_file.name} missing default export")
            self.assertNotIn("customElements.define", src, f"{js_file.name} must not call customElements.define")
            self.assertNotIn("Math.random()", src, f"{js_file.name} must not use unseeded Math.random()")
            self.assertNotIn("setTimeout(", src, f"{js_file.name} must not use setTimeout")
            self.assertNotIn("setInterval(", src, f"{js_file.name} must not use setInterval")
            for method in ("load(", "dispose(", "playAction(", "stopAction(", "updateAction(", "customAction(", "goToTime(", "setActionsSchedule("):
                self.assertIn(method, src, f"{js_file.name} missing required method {method}")

    def test_ograf_schema_limits(self) -> None:
        for m_file in sorted(OG_ROOT.rglob("*.ograf.json")):
            data = json.loads(m_file.read_text(encoding="utf-8"))
            self.assertFalse(data["supportsRealTime"])
            self.assertTrue(data["supportsNonRealTime"])
            props = data.get("schema", {}).get("properties", {})
            self.assertLessEqual(len(props), 20, f"{m_file.name} exceeds 20 Resolve schema properties")


if __name__ == "__main__":
    unittest.main()
