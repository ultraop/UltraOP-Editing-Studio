"""Sandboxed lifecycle tests: clean install, upgrade/duplicate prevention, third-party preservation, rollback, uninstall."""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "installer"))

from ultraop_installer import (  # noqa: E402
    get_target_paths,
    install_ultraop,
    rollback_ultraop,
    uninstall_ultraop,
)


class TestInstallerLifecycle(unittest.TestCase):
    def test_clean_upgrade_rollback_uninstall_preserves_third_party(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            sim_root = Path(td)
            paths = get_target_paths(sim_root)

            # Seed unrelated third-party plugin & user project
            third_party_fx = paths["templates_edit"] / "Effects" / "ThirdPartyVendor"
            third_party_fx.mkdir(parents=True, exist_ok=True)
            tp_file = third_party_fx / "VendorEffect.setting"
            tp_file.write_text("-- keep me", encoding="utf-8")

            # Seed legacy outdated UltraOP preset to verify backup + removal + zero duplicates
            legacy_dir = paths["templates_edit"] / "Effects" / "UltraOP - Legacy Old"
            legacy_dir.mkdir(parents=True, exist_ok=True)
            (legacy_dir / "OldPreset.setting").write_text("-- old", encoding="utf-8")

            # 1. Clean / Upgrade Install
            receipt = install_ultraop(override_root=sim_root, create_shortcut=False, log_fn=lambda *_: None)
            self.assertGreater(len(receipt["files"]), 50)
            self.assertFalse(legacy_dir.exists(), "Outdated UltraOP folder should be removed")
            self.assertTrue(tp_file.exists(), "Third-party plugin must NEVER be touched")
            self.assertTrue((paths["templates_edit"] / "UltraOP_All_In_One.drfx").exists())
            self.assertTrue((paths["fuses"] / "UltraOP_CameraEngine.fuse").exists())
            self.assertTrue((paths["dctl"] / "UltraOP_GamingVibrance.dctl").exists())
            self.assertTrue((paths["workflow_plugins"] / "com.ultraop.editingstudio" / "manifest.xml").exists())
            self.assertTrue((paths["library_dir"] / "catalog.json").exists())

            # 2. Second Upgrade Install (creates backup snapshot & prevents duplicates)
            receipt2 = install_ultraop(override_root=sim_root, create_shortcut=False, log_fn=lambda *_: None)
            self.assertIsNotNone(receipt2["backup_dir"])
            self.assertTrue(Path(receipt2["backup_dir"]).exists())
            self.assertTrue(tp_file.exists())

            # 3. Rollback
            self.assertTrue(rollback_ultraop(override_root=sim_root, log_fn=lambda *_: None))
            self.assertTrue((paths["templates_edit"] / "UltraOP_All_In_One.drfx").exists())
            self.assertTrue(tp_file.exists())

            # 4. Uninstall
            removed = uninstall_ultraop(override_root=sim_root, log_fn=lambda *_: None)
            self.assertGreater(removed, 0)
            self.assertFalse((paths["templates_edit"] / "UltraOP_All_In_One.drfx").exists())
            self.assertTrue(tp_file.exists(), "Uninstall must preserve third-party plugins!")


if __name__ == "__main__":
    unittest.main()
