import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import f2checks as C
import f2resources as R
from test_resources import write_dat


class ResolvedMessageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.archive = self.root / "base.dat"

    def tearDown(self):
        self.tmp.cleanup()

    def _check(self, layers, refs, lang="english", comparison_layers=None):
        with R.ResourceResolver(layers) as resolver:
            if comparison_layers:
                with R.ResourceResolver(comparison_layers) as comparison:
                    return C.check_msg_refs_resolved(refs, "FOO", resolver, lang, file="FOO.int",
                                                     comparison_resolver=comparison)
            return C.check_msg_refs_resolved(refs, "FOO", resolver, lang, file="FOO.int")

    def _lst(self):
        return {"kind": "directory", "path": str(self.root / "mod"), "label": "mod"}

    def test_archive_fallback_resolves_missing_mod_copy(self):
        mod = self.root / "mod"
        (mod / "scripts").mkdir(parents=True)
        (mod / "scripts" / "scripts.lst").write_bytes(b"FOO.int\n")
        write_dat(self.archive, {"text/english/dialog/foo.msg": b"{10}{}{hello}"})
        findings, _ = self._check([self._lst(), {"kind": "dat2", "path": str(self.archive), "label": "base"}],
                                  [{"list": 1, "id": 10, "op": "message_str"}])
        self.assertFalse(any(f["check"] in ("msg-file-missing", "msg-id-missing") for f in findings))

    def test_higher_same_path_english_file_is_whole_file_override(self):
        mod = self.root / "mod"
        (mod / "scripts").mkdir(parents=True)
        (mod / "text" / "english" / "dialog").mkdir(parents=True)
        (mod / "scripts" / "scripts.lst").write_bytes(b"FOO.int\n")
        (mod / "text" / "english" / "dialog" / "foo.msg").write_bytes(b"{10}{}{only local}")
        write_dat(self.archive, {"text/english/dialog/foo.msg": b"{10}{}{base}\n{20}{}{base only}"})
        findings, _ = self._check([self._lst(), {"kind": "dat2", "path": str(self.archive), "label": "base"}],
                                  [{"list": 1, "id": 20, "op": "message_str"}])
        missing = [f for f in findings if f["check"] == "msg-id-missing"]
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0]["message_id"], 20)
        self.assertEqual(missing[0]["winner"]["layer"], "mod")

    def test_localized_file_falls_back_to_english_for_missing_ids(self):
        mod = self.root / "mod"
        (mod / "scripts").mkdir(parents=True)
        (mod / "text" / "french" / "dialog").mkdir(parents=True)
        (mod / "scripts" / "scripts.lst").write_bytes(b"FOO.int\n")
        (mod / "text" / "french" / "dialog" / "foo.msg").write_bytes(b"{10}{}{bonjour}")
        write_dat(self.archive, {"text/english/dialog/foo.msg": b"{10}{}{hello}\n{20}{}{fallback}"})
        findings, _ = self._check([self._lst(), {"kind": "dat2", "path": str(self.archive), "label": "base"}],
                                  [{"list": 1, "id": 10, "op": "message_str"}, {"list": 1, "id": 20, "op": "message_str"}], "french")
        self.assertFalse(any(f["check"] == "msg-id-missing" for f in findings))

    def test_missing_original_install_copy_does_not_clear_runtime_error(self):
        mod = self.root / "mod"
        (mod / "scripts").mkdir(parents=True)
        (mod / "scripts" / "scripts.lst").write_bytes(b"FOO.int\n")
        comparison = self.root / "steam-master.dat"
        write_dat(comparison, {"text/english/dialog/foo.msg": b"{10}{}{vanilla}"})
        with R.ResourceResolver([{"kind": "dat2", "path": str(comparison), "label": "comparison-only"}]) as resolver:
            self.assertEqual(resolver.resolve("text/english/dialog/foo.msg").status, "found")
        # A match in a separate comparison archive is evidence only; it is not
        # passed to the runtime resolver and therefore cannot satisfy the call.
        findings, _ = self._check([self._lst()], [{"list": 1, "id": 10, "op": "message_str"}])
        self.assertTrue(any(f["check"] == "msg-file-missing" for f in findings))

    def test_comparison_match_is_attached_but_does_not_clear_runtime_error(self):
        mod = self.root / "mod"
        (mod / "scripts").mkdir(parents=True)
        (mod / "scripts" / "scripts.lst").write_bytes(b"FOO.int\n")
        comparison = self.root / "steam-master.dat"
        write_dat(comparison, {"text/english/dialog/foo.msg": b"{10}{}{vanilla}"})
        findings, _ = self._check([self._lst()], [{"list": 1, "id": 10, "op": "message_str"}],
                                  comparison_layers=[{"kind": "dat2", "path": str(comparison), "label": "comparison:master.dat"}])
        missing = next(f for f in findings if f["check"] == "msg-file-missing")
        self.assertEqual(missing["severity"], "error")
        self.assertEqual(missing["comparison"]["winner"]["layer"], "comparison:master.dat")
        self.assertIn("comparison only", missing["comparison"]["scope"])

    def test_comparison_message_id_is_reported_without_satisfying_runtime_id(self):
        mod = self.root / "mod"
        (mod / "scripts").mkdir(parents=True)
        (mod / "scripts" / "scripts.lst").write_bytes(b"FOO.int\n")
        write_dat(self.archive, {"text/english/dialog/foo.msg": b"{10}{}{runtime}"})
        comparison = self.root / "steam-master.dat"
        write_dat(comparison, {"text/english/dialog/foo.msg": b"{20}{}{vanilla}"})
        findings, _ = self._check([self._lst(), {"kind": "dat2", "path": str(self.archive), "label": "runtime"}],
                                  [{"list": 1, "id": 20, "op": "message_str"}],
                                  comparison_layers=[{"kind": "dat2", "path": str(comparison), "label": "comparison:master.dat"}])
        missing = next(f for f in findings if f["check"] == "msg-id-missing")
        self.assertEqual(missing["severity"], "error")
        self.assertEqual(missing["comparison"]["message_id_status"], "present")

    def test_unreadable_higher_layer_downgrades_id_absence_to_not_checked(self):
        mod = self.root / "mod"
        (mod / "scripts").mkdir(parents=True)
        (mod / "text" / "english" / "dialog").mkdir(parents=True)
        (mod / "scripts" / "scripts.lst").write_bytes(b"FOO.int\n")
        (mod / "text" / "english" / "dialog" / "foo.msg").write_bytes(b"{10}{}{local}")
        broken = self.root / "broken.dat"
        broken.write_bytes(b"bad")
        findings, _ = self._check([{"kind": "dat2", "path": str(broken), "label": "unknown high"}, self._lst()],
                                  [{"list": 1, "id": 20, "op": "message_str"}])
        self.assertTrue(any(f["severity"] == "not-checked" for f in findings))
        self.assertFalse(any(f["check"] == "msg-id-missing" for f in findings))

    def test_missing_id_reports_list_op_and_nearby_lines_and_optional_lint_suppression(self):
        mod = self.root / "mod"
        (mod / "scripts").mkdir(parents=True)
        (mod / "text" / "english" / "dialog").mkdir(parents=True)
        (mod / "scripts" / "scripts.lst").write_bytes(b"FOO.int\n")
        (mod / "text" / "english" / "dialog" / "foo.msg").write_bytes(
            b"#comment before 10\n{10}{}{before}\n{10}{}{dup}\n\n#comment before 30\n{30}{}{after}\n"
        )
        ref = [{"list": 1, "id": 20, "op": "giq_option", "procedure": "node001", "offset": 0x40}]
        with R.ResourceResolver([self._lst()]) as resolver:
            with_lint, _ = C.check_msg_refs_resolved(ref, "FOO", resolver, "english", file="FOO.int")
            without_lint, _ = C.check_msg_refs_resolved(ref, "FOO", resolver, "english", file="FOO.int", emit_lint=False)
        self.assertTrue(any(f["check"] == "msg-duplicate-id" for f in with_lint))
        self.assertFalse(any(f["check"] == "msg-duplicate-id" for f in without_lint))
        missing = next(f for f in without_lint if f["check"] == "msg-id-missing")
        self.assertEqual(missing["message_list"], 1)
        self.assertEqual(missing["op"], "giq_option")
        self.assertEqual(missing["nearby_lines"], ["3: {10}{}{dup}", "6: {30}{}{after}"])

    def test_validate_mod_markdown_handles_absent_comparison_winner_and_orders_errors_first(self):
        import validate_mod as VM
        report = {
            "summary": {
                "engine": "ce", "language": "english", "release_root": "fixture",
                "scripts": 1, "message_files_checked": 1, "errors": 1, "warnings": 2,
                "not_checked": 0, "coverage": [], "layers": [],
            },
            "findings": [
                {"check": "msg-non-ascii", "severity": "warning", "file": "text/english/dialog/foo.msg",
                 "line": 1, "message": "non-ascii", "winner": {"layer": "mod:mr", "path": "text/english/dialog/foo.msg"}},
                {"check": "msg-duplicate-id", "severity": "warning", "file": "text/english/dialog/foo.msg",
                 "line": 2, "message": "dup id"},
                {"check": "msg-id-missing", "severity": "error", "file": "FOO.int",
                 "procedure": "node001", "offset": 0x40, "op": "message_str",
                 "msg_file": "foo.msg", "message_list": 1, "message_id": 20,
                 "message": "message id 20 (message_str) is absent from effective foo.msg",
                 "nearby_lines": ["3: {10}{}{before}", "6: {30}{}{after}"],
                 "comparison": {"status": "absent", "winner": None}},
            ],
        }
        md = VM.render_markdown(report)
        self.assertIn("no archive match", md)
        self.assertIn("@ 0x40", md)
        self.assertIn("Nearby `.msg` lines:", md)
        self.assertLess(md.index("### Missing message IDs"), md.index("### Duplicate message IDs"))
        self.assertIn("## Bulk / informational findings (collapsed)", md)
        self.assertNotIn("#### 3. warning", md)


if __name__ == "__main__":
    unittest.main()
