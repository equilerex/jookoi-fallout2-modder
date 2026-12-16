import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[2] / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import validate_mod as V


class ValidateModTests(unittest.TestCase):
    def test_unexpected_scan_errors_exit_cleanly_without_traceback(self):
        with tempfile.TemporaryDirectory() as temp:
            mod = Path(temp)
            scripts = mod / "scripts"
            scripts.mkdir()
            profile = {
                "engine": "sfall", "mod_dir": str(mod), "scripts_dir": str(scripts),
                "release_dir": None, "game_dir": None,
            }
            stderr = StringIO()
            with patch.object(V, "_profile_from_args", return_value=profile), \
                    patch.object(V, "run_target", side_effect=TypeError("bad input")), \
                    redirect_stderr(stderr):
                exit_code = V.main(["--mod-dir", str(mod), "--engine", "sfall"])

            self.assertEqual(exit_code, 2)
            self.assertIn("scan stopped unexpectedly (TypeError): bad input", stderr.getvalue())
            self.assertNotIn("Traceback", stderr.getvalue())

    def test_partial_runtime_inputs_are_explained_in_markdown(self):
        report = {
            "summary": {
                "engine": "sfall", "language": "english", "release_root": None,
                "scripts": 0, "message_files_checked": 0, "errors": 0,
                "warnings": 0, "not_checked": 1,
                "coverage": [{
                    "domain": "runtime resource resolution", "status": "not checked",
                    "detail": "missing master.dat",
                    "next_step": "Copy master.dat from a local game installation and rerun.",
                }],
                "layers": [],
            },
            "findings": [],
        }
        markdown = V.render_markdown(report)
        self.assertIn("missing master.dat", markdown)
        self.assertIn("Copy master.dat from a local game installation and rerun.", markdown)

    def test_missing_local_var_max_does_not_crash_without_scripts_lst(self):
        with tempfile.TemporaryDirectory() as temp:
            mod = Path(temp)
            scripts = mod / "scripts"
            scripts.mkdir()
            (scripts / "fixture.int").write_bytes(b"fixture")
            scan = SimpleNamespace(
                findings=[], hooks=[], registers_hooks=[], local_var_max=None,
                local_var_not_literal=False, msg_refs=[], opcodes_used=set(),
            )
            profile = {
                "release_dir": None,
                "game_dir": None,
                "language": "english",
                "targets": {},
                "layer_overrides": {"sfall": [{
                    "kind": "directory", "path": str(mod), "label": "fixture",
                }]},
            }
            with patch.object(V.L, "load_int", return_value=object()), \
                    patch.object(V.C, "scan_int", return_value=scan):
                result = V.run_target(profile, "sfall", mod, scripts, args=None)

            self.assertEqual(result["summary"]["scripts"], 1)
            self.assertEqual(result["summary"]["unparsable"], 0)
            self.assertTrue(any(item["domain"] == "resource resolution" and item["status"] == "complete"
                                for item in result["summary"]["coverage"]))
            self.assertFalse(any(item["check"] == "int-unparsable" for item in result["findings"]))


if __name__ == "__main__":
    unittest.main()
