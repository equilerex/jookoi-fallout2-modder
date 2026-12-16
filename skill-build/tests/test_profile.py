import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import f2profile as P


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "mods" / "mr").mkdir(parents=True)
        (self.root / "mods" / "base").mkdir()
        (self.root / "data").mkdir()
        (self.root / "mods" / "mods_order.txt").write_text("base\nmr\n")
        (self.root / "fallout2.cfg").write_text(
            "[system]\nmaster_patches=data\ncritter_patches=data\nmaster_dat=master.dat\ncritter_dat=critter.dat\nf2_res_dat=f2_res.dat\n"
        )
        for name in ("master.dat", "critter.dat", "f2_res.dat", "ce.dat", "sfall.dat"):
            (self.root / name).write_bytes(b"fixture")
        (self.root / "fallout2-ce.exe").write_bytes(b"ce")
        (self.root / "fallout2.exe").write_bytes(b"sfall")
        self.profile_file = self.root / "profile.json"

    def tearDown(self):
        self.tmp.cleanup()

    def _load(self, extra=None):
        data = {"schema_version": 1, "release_dir": ".", "mod_dir": "mods/mr", "engine": "ce"}
        data.update(extra or {})
        self.profile_file.write_text(json.dumps(data))
        return P.load_profile(self.profile_file)

    def test_ce_layers_use_release_config_and_reverse_mod_order(self):
        profile = self._load()
        layers, notes = P.discover_layers(profile, "ce")
        labels = [x["label"] for x in layers]
        self.assertEqual(labels[:2], ["release:data", "mod:mr"])
        self.assertIn("release:ce.dat", labels)
        self.assertNotIn("release:patch000.dat", labels)
        self.assertFalse(notes)

    def test_sfall_does_not_inherit_ce_dat_or_comparison_install(self):
        profile = self._load({"game_dir": "C:/unrelated/legacy", "layer_overrides": {}})
        layers, _notes = P.discover_layers(profile, "sfall")
        labels = [x["label"] for x in layers]
        self.assertIn("release:sfall.dat", labels)
        self.assertNotIn("release:ce.dat", labels)
        self.assertFalse(any("legacy" in x["path"] for x in layers))

    def test_ce_and_sfall_have_distinct_engine_resource_precedence(self):
        profile = self._load()
        ce, ce_notes = P.discover_layers(profile, "ce")
        sfall, sfall_notes = P.discover_layers(profile, "sfall")
        ce_labels = [x["label"] for x in ce]
        sfall_labels = [x["label"] for x in sfall]
        self.assertLess(ce_labels.index("release:ce.dat"), ce_labels.index("release:f2_res.dat"))
        self.assertIn("release:sfall.dat", sfall_labels)
        self.assertNotIn("release:ce.dat", sfall_labels)
        self.assertEqual(ce_notes, [])
        self.assertEqual(sfall_notes, [])

    def test_sfall_resource_layers_include_hrp_directory_and_keep_coverage_open(self):
        (self.root / "hrp-patches").mkdir()
        (self.root / "f2_res.ini").write_text(
            "[Main]\nf2_res_dat=f2_res.dat\nf2_res_patches=hrp-patches\\\n"
        )
        layers, notes = P.discover_layers(self._load(), "sfall")
        labels = [x["label"] for x in layers]
        self.assertIn("release:sfall.dat", labels)
        self.assertIn("release:critter.dat", labels)
        self.assertIn("release:hrp-patches", labels)
        self.assertIn("release:f2_res.dat", labels)
        self.assertTrue(any("f2_res_patches" in note for note in notes))

    def test_explicit_layer_order_is_preserved(self):
        profile = self._load({"layer_overrides": {"ce": [
            {"kind": "dat2", "path": "master.dat", "label": "owner-high"},
            {"kind": "directory", "path": "data", "label": "owner-low"},
        ]}})
        layers, notes = P.discover_layers(profile, "ce")
        self.assertEqual([x["label"] for x in layers], ["owner-high", "owner-low"])
        self.assertTrue(all(x["declared"] for x in layers))
        self.assertEqual(notes, [])

    def test_target_executable_path_is_relative_to_profile_file(self):
        (self.root / "bin").mkdir()
        executable = self.root / "bin" / "custom-ce.exe"
        executable.write_bytes(b"ce")
        profile = self._load({"targets": {"ce": {"executable": "bin/custom-ce.exe", "ruleset_id": "fixture"}}})
        self.assertEqual(Path(profile["targets"]["ce"]["executable"]), executable.resolve())
        self.assertEqual(profile["targets"]["ce"]["ruleset_id"], "fixture")

    def test_extra_patch_configuration_is_reported_as_unresolved(self):
        (self.root / "ddraw.ini").write_text("[ExtraPatches]\nPatchFile0=hotfix.dat\n")
        (self.root / "hotfix.dat").write_bytes(b"fixture")
        layers, notes = P.discover_layers(self._load(), "ce")
        self.assertTrue(any("ExtraPatches" in note for note in notes))
        self.assertFalse(any("hotfix" in x["path"] for x in layers))

    def test_missing_release_root_does_not_treat_current_directory_as_runtime_root(self):
        profile = self._load({"release_dir": None})
        layers, notes = P.discover_layers(profile, "sfall")
        self.assertEqual(layers, [])
        self.assertEqual(notes, ["release root is unresolved; archive-aware checks were not run"])

    def test_explicit_layers_work_without_release_root(self):
        profile = self._load({"release_dir": None, "layer_overrides": {"sfall": [
            {"kind": "directory", "path": "data", "label": "owner-layer"},
        ]}})
        layers, notes = P.discover_layers(profile, "sfall")
        self.assertEqual([x["label"] for x in layers], ["owner-layer"])
        self.assertEqual(notes, [])

    def test_missing_base_archives_are_reported_as_incomplete_release_inputs(self):
        (self.root / "master.dat").unlink()
        (self.root / "critter.dat").unlink()
        _layers, notes = P.discover_layers(self._load(), "sfall")
        self.assertTrue(any("required Fallout 2 archive is missing" in note and "critter.dat" in note
                            for note in notes))
        self.assertTrue(any("required Fallout 2 archive is missing" in note and "master.dat" in note
                            for note in notes))


if __name__ == "__main__":
    unittest.main()
