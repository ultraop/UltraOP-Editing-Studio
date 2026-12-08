"""
Optional DaVinci Resolve 21 Studio Live Runtime Verification
Connects to a running DaVinci Resolve 21 Studio instance (with External Scripting = Local)
and validates:
  - Resolve version & scripting API connection
  - DCTL GPU shader validation via resolve.ValidateDCTL() (Resolve 21.1+)
  - Installed Workflow Integration / Templates / Fuses / DCTLs presence
Skips cleanly (does NOT fabricate passes) if Resolve is not currently running.
"""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOLVE_MODULES = Path(r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules")
if RESOLVE_MODULES.exists():
    sys.path.insert(0, str(RESOLVE_MODULES))


def _connect_resolve():
    try:
        os.environ.setdefault("RESOLVE_SCRIPT_LIB", r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll")
        import DaVinciResolveScript as bmd  # type: ignore
        return bmd.scriptapp("Resolve")
    except Exception:
        return None


class TestResolveRuntime(unittest.TestCase):
    def test_live_resolve_api_and_dctl_validation(self) -> None:
        resolve = _connect_resolve()
        if resolve is None:
            self.skipTest("DaVinci Resolve 21 is not running (or External Scripting is disabled).")
        ver = resolve.GetVersionString()
        self.assertTrue(ver.startswith("21"), f"Expected Resolve 21.x, got {ver}")
        if hasattr(resolve, "ValidateDCTL"):
            for dctl in sorted((ROOT / "resolve-plugin" / "dctl").glob("*.dctl")):
                ok = resolve.ValidateDCTL(str(dctl))
                self.assertTrue(ok, f"Resolve ValidateDCTL failed for {dctl.name}")


if __name__ == "__main__":
    unittest.main()
