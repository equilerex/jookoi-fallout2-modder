"""Tests for the phase 2 validators. Standard library only.

Run from anywhere:   python skill-build/tests/test_validators.py        (or: python -m unittest discover skill-build/tests)

Fixtures are in skill-build/tests/fixtures (written for this repo, nothing copied from mods).
Tests that need compile.exe / int2ssl.exe use the same discovery as the scripts (f2_local.json,
environment, auto-detect) and skip cleanly when a tool is missing.
Tests that use local clones (CE test scripts, Unofficial Patch) need the F2_WORKSPACE environment
variable (the fallout-mods folder) and skip when it is not set or the clone is missing.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"
SCRIPTS = HERE.parent.parent / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import f2lib as L  # noqa: E402
import f2checks as C  # noqa: E402

PATHS = L.resolve_paths()
HAVE_COMPILER = PATHS["compiler"]["exists"] and PATHS["headers"]["exists"]
HAVE_DECOMPILER = PATHS["decompiler"]["exists"]
WORKSPACE = os.environ.get("F2_WORKSPACE")


def run(script, *args):
    p = subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out = p.stdout.decode("utf-8", "replace")
    data = json.loads(out) if out.strip().startswith("{") else None
    return p.returncode, data, p.stderr.decode("utf-8", "replace")


def checks(report, severity=None):
    return {f["check"] for f in report["findings"] if severity is None or f["severity"] == severity}


@unittest.skipUnless(HAVE_COMPILER, "compile.exe or headers not found (see f2_info.py)")
class CheckSslNewScript(unittest.TestCase):
    def check(self, name, engine, *extra):
        return run("check_ssl.py", FIX / name, "--engine", engine, *extra)

    def test_clean_script_passes_everywhere(self):
        for eng in ("ce", "sfall", "dual"):
            rc, rep, _ = self.check("clean_dual.ssl", eng)
            self.assertEqual(rc, 0, (eng, rep and rep["findings"]))
            self.assertTrue(rep["ok"])

    def test_registered_but_unimplemented_native_opcode_is_flagged(self):
        rc, rep, _ = self.check("skill_contest_stub.ssl", "ce")
        self.assertEqual(rc, 1)
        self.assertIn("opcode-stub-on-engine", checks(rep, "error"))
        rc, rep, _ = self.check("skill_contest_stub.ssl", "sfall")
        self.assertEqual(rc, 1)
        self.assertIn("opcode-missing-on-engine", checks(rep, "error"))

    def test_syntax_error_fails(self):
        rc, rep, _ = self.check("syntax_error.ssl", "dual")
        self.assertEqual(rc, 1)
        self.assertIn("compile-failed", checks(rep, "error"))

    def test_unknown_function_fails(self):
        rc, rep, _ = self.check("unknown_function.ssl", "dual")
        self.assertEqual(rc, 1)
        self.assertIn("compile-failed", checks(rep, "error"))

    def test_misspelled_entry_fails(self):
        rc, rep, _ = self.check("misspelled_entry.ssl", "dual")
        self.assertEqual(rc, 1)
        self.assertIn("entry-procedure-misspelled", checks(rep, "error"))

    def test_ce_missing_opcode_fails_on_ce_and_dual_not_sfall(self):
        for eng, expect_fail in (("ce", True), ("dual", True), ("sfall", False)):
            rc, rep, _ = self.check("ce_missing_opcode.ssl", eng)
            self.assertEqual(rc == 1, expect_fail, (eng, rep["findings"]))
            if expect_fail:
                self.assertIn("opcode-missing-on-engine", checks(rep, "error"))

    def test_stub_fails_on_ce_and_dual(self):
        for eng, expect_fail in (("ce", True), ("dual", True), ("sfall", False)):
            rc, rep, _ = self.check("stub_opcode.ssl", eng)
            self.assertEqual(rc == 1, expect_fail, (eng, rep["findings"]))
            if expect_fail:
                self.assertIn("opcode-stub-on-engine", checks(rep, "error"))

    def test_missing_msg_id_fails(self):
        rc, rep, _ = self.check("missing_msg_id.ssl", "dual", "--msg-dir", FIX, "--scripts-lst", FIX / "scripts.lst")
        self.assertEqual(rc, 1)
        missing = [f for f in rep["findings"] if f["check"] == "msg-id-missing"]
        self.assertEqual(len(missing), 1)
        self.assertIn("999", missing[0]["message"])

    def test_msg_not_checked_is_reported_not_silent(self):
        rc, rep, _ = self.check("missing_msg_id.ssl", "dual")
        self.assertIn("msg-not-checked", checks(rep, "not-checked"))
        self.assertIn("lst-not-checked", checks(rep, "not-checked"))

    def test_stripped_procedure_warns(self):
        rc, rep, _ = self.check("stripped_proc.ssl", "dual")
        self.assertEqual(rc, 0)
        self.assertIn("procedure-stripped", checks(rep, "warning"))

    def test_string_call_to_stripped_procedure_fails(self):
        rc, rep, _ = self.check("call_string_stripped.ssl", "dual")
        self.assertEqual(rc, 1)
        self.assertIn("call-target-stripped", checks(rep, "error"))

    def test_unguarded_and_warns(self):
        rc, rep, _ = self.check("unguarded_and.ssl", "dual")
        self.assertEqual(rc, 0)
        self.assertIn("and-or-unguarded", checks(rep, "warning"))

    def test_andalso_is_not_flagged(self):
        rc, rep, _ = self.check("clean_dual.ssl", "dual")
        self.assertNotIn("and-or-unguarded", checks(rep))

    def test_probe_guard_is_a_warning_on_sfall_and_clean_on_ce(self):
        rc, rep, _ = self.check("probe_guard.ssl", "sfall")
        self.assertEqual(rc, 0, rep["findings"])
        self.assertIn("engine-call-in-probe", checks(rep, "warning"))
        rc, rep, _ = self.check("probe_guard.ssl", "ce")
        self.assertEqual(rc, 0)
        self.assertNotIn("engine-call-in-probe", checks(rep))

    def test_call_in_string_and_header_procedure_are_not_flagged(self):
        rc, rep, _ = self.check("uses_header.ssl", "dual")
        self.assertEqual(rc, 0, rep["findings"])
        self.assertNotIn("procedure-computed-name", checks(rep))
        self.assertNotIn("procedure-stripped", checks(rep))

    def test_usage_errors_exit_2(self):
        rc, rep, err = run("check_ssl.py", FIX / "clean_dual.ssl")
        self.assertEqual(rc, 2)
        self.assertIn("--engine", err)
        rc, rep, err = run("check_ssl.py", FIX / "nope.ssl", "--engine", "ce")
        self.assertEqual(rc, 2)

    def test_output_int_option(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "x.int"
            rc, rep, _ = self.check("clean_dual.ssl", "dual", "-o", out)
            self.assertEqual(rc, 0)
            self.assertTrue(out.is_file())
        # failed compile leaves no .int
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "y.int"
            rc, rep, _ = self.check("syntax_error.ssl", "dual", "-o", out)
            self.assertEqual(rc, 1)
            self.assertFalse(out.exists())


@unittest.skipUnless(HAVE_COMPILER, "compile.exe or headers not found")
class IntScanOnCompiled(unittest.TestCase):
    def test_scan_of_compiled_int_flags_ce_missing(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "gl_fixture.int"
            rc, rep, _ = run("check_ssl.py", FIX / "ce_missing_opcode.ssl", "--engine", "sfall", "-o", out)
            self.assertEqual(rc, 0)
            rc, rep, _ = run("check_ssl.py", out, "--engine", "ce")
            self.assertEqual(rc, 1)
            self.assertIn("opcode-missing-on-engine", checks(rep, "error"))
            self.assertIn("source-not-checked", checks(rep, "not-checked"))
            self.assertNotIn("compile-failed", checks(rep, "not-checked"))


@unittest.skipUnless(HAVE_COMPILER and HAVE_DECOMPILER, "compiler or decompiler not found")
class OriginalComparison(unittest.TestCase):
    def build(self, td, name, flags):
        src = FIX / name
        out = Path(td) / (src.stem + ".int")
        res = L.run_compiler(PATHS["compiler"]["path"], PATHS["headers"]["path"], src, flags=flags, out_path=out, debug=False)
        self.assertTrue(res.ok, res.problem)
        dec = Path(td) / (src.stem + ".ssl")
        d = L.run_decompiler(PATHS["decompiler"]["path"], out, dec)
        self.assertTrue(d.ok, d.problem)
        return out, dec

    def test_identical_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            orig, dec = self.build(td, "clean_dual.ssl", ["-O0"])
            rc, rep, _ = run("check_ssl.py", dec, "--original", orig)
            self.assertEqual(rep["verdict"], "identical", rep["findings"])
            self.assertEqual(rc, 0)

    def test_all_short_circuit_script_needs_s_flag(self):
        with tempfile.TemporaryDirectory() as td:
            orig, dec = self.build(td, "mixed_andor.ssl", ["-O0", "-s"])
            rc, rep, _ = run("check_ssl.py", dec, "--original", orig)
            self.assertEqual(rep["verdict"], "identical", rep.get("tried"))
            self.assertIn("-s", rep["flags"])

    def test_mixed_script_lists_spots_and_verifies_fix(self):
        with tempfile.TemporaryDirectory() as td:
            orig, dec = self.build(td, "mixed_andor.ssl", ["-O0"])
            fix = Path(td) / "fixed.ssl"
            rc, rep, _ = run("check_ssl.py", dec, "--original", orig, "--fix-out", fix)
            self.assertEqual(rep["and_or_class"], "mixed")
            self.assertEqual(rep["verdict"], "equivalent-explained", rep.get("fix"))
            self.assertTrue(rep["fix"]["verified_identical"])
            self.assertIn("andAlso", fix.read_text())
            self.assertTrue(rep["compare"]["sce_spots"])
            self.assertEqual(rc, 0)

    def test_changed_code_is_different(self):
        with tempfile.TemporaryDirectory() as td:
            orig, dec = self.build(td, "clean_dual.ssl", ["-O0"])
            text = dec.read_text()
            self.assertIn("hello", text)
            dec.write_text(text.replace('"hello"', '"HELLO"'))
            rc, rep, _ = run("check_ssl.py", dec, "--original", orig)
            self.assertEqual(rep["verdict"], "different")
            self.assertEqual(rc, 1)

    def test_changed_external_variable_is_different(self):
        # external variable names are in the name table: a wrong lookup made every name look equal
        with tempfile.TemporaryDirectory() as td:
            orig, dec = self.build(td, "external_variable.ssl", ["-O0"])
            rc, rep, _ = run("check_ssl.py", dec, "--original", orig)
            self.assertEqual(rep["verdict"], "identical")
            dec.write_text(dec.read_text().replace("shared_door_ptr", "shared_gate_ptr"))
            rc, rep, _ = run("check_ssl.py", dec, "--original", orig)
            self.assertEqual(rep["verdict"], "different")


@unittest.skipUnless(HAVE_COMPILER and HAVE_DECOMPILER, "compiler or decompiler not found")
class DecompileTool(unittest.TestCase):
    def test_folder_mode_and_failure_exit(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "in"
            src.mkdir()
            for name, flags in (("clean_dual.ssl", ["-O0"]), ("mixed_andor.ssl", ["-O0"])):
                res = L.run_compiler(PATHS["compiler"]["path"], PATHS["headers"]["path"], FIX / name, flags=flags, out_path=src / (Path(name).stem + ".int"), debug=False)
                self.assertTrue(res.ok)
            (src / "broken.int").write_bytes(b"this is not a script")
            out = Path(td) / "out"
            rc, rep, _ = run("decompile.py", src, "-o", out, "--mod-dir", FIX)
            self.assertEqual(rc, 1)
            self.assertEqual(rep["summary"]["scripts"], 3)
            self.assertEqual(rep["summary"]["decompiled"], 2)
            self.assertTrue(any(f["check"] in ("decompile-failed", "decompile-timeout") for f in rep["findings"]))
            self.assertEqual(rep["summary"]["flag_class"].get("mixed"), 1)
            self.assertTrue((out / "clean_dual.names.json").is_file())

    def test_global_variables_are_numbered_by_position(self):
        import decompile as D

        text = "GAME_GLOBAL_VARS:\n//GLOBAL  NUMBER\n\nGVAR_A :=0; // (0)\nGVAR_B :=5; // (0)\n\n// note\nGVAR_C :=1; // (7)\n"
        self.assertEqual(D._gam_names(text, "GAME_GLOBAL_VARS:"), ["GVAR_A", "GVAR_B", "GVAR_C"])

    def test_output_inside_input_is_refused(self):
        with tempfile.TemporaryDirectory() as td:
            rc, rep, err = run("decompile.py", td, "-o", td)
            self.assertEqual(rc, 2)


class MsgLint(unittest.TestCase):
    def lint(self, name):
        rc, rep, _ = run("msg_lint.py", FIX / name)
        return rc, rep

    def test_good_file_is_clean(self):
        rc, rep = self.lint("good.msg")
        self.assertEqual(rc, 0, rep["findings"])

    def test_duplicate_stray_long_missing_brace(self):
        rc, rep = self.lint("bad_dup.msg")
        self.assertIn("msg-duplicate-id", checks(rep))
        rc, rep = self.lint("bad_stray.msg")
        self.assertEqual(rc, 1)
        self.assertIn("msg-stray-brace", checks(rep, "error"))
        rc, rep = self.lint("bad_long.msg")
        self.assertEqual(rc, 1)
        self.assertIn("msg-field-too-long", checks(rep, "error"))
        rc, rep = self.lint("bad_missing_brace.msg")
        self.assertIn("msg-possible-missing-brace", checks(rep))

    def test_non_ascii_information_and_bytes_untouched(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "t.msg"
            data = (FIX / "non_ascii_crlf.msg").read_bytes()
            p.write_bytes(data)
            rc, rep, _ = run("msg_lint.py", p)
            self.assertEqual(rc, 0)
            self.assertIn("msg-non-ascii", checks(rep))
            self.assertEqual(p.read_bytes(), data)
            self.assertTrue(rep["sha256_before_equals_after"])
            self.assertEqual(rep["files"][0]["line_endings"], "crlf")

    def test_parse_recovers_after_bad_id_and_keeps_scanning(self):
        data = b"""{bad}{}{broken}
{1}{}{valid}
{also bad}{}{later}
"""
        entries, findings = C.parse_msg(data)
        self.assertEqual([entry.id for entry in entries], [1])
        self.assertEqual([finding["type"] for finding in findings], ["bad_id", "bad_id"])

    def test_parse_recovers_after_stray_brace_and_keeps_scanning(self):
        data = b"""noise }
{1}{}{valid}
{bad}{}{later}
"""
        entries, findings = C.parse_msg(data)
        self.assertEqual([entry.id for entry in entries], [1])
        self.assertEqual([finding["type"] for finding in findings], ["stray_brace", "recovery", "bad_id"])

    def test_parse_recovers_from_missing_brace_before_next_entry(self):
        data = b"""{1}{}{unfinished text
{2}{}{later valid}
{bad}{}{later bad}
"""
        entries, findings = C.parse_msg(data)
        self.assertEqual([entry.id for entry in entries], [2])
        self.assertIn("possible_missing_brace", [finding["type"] for finding in findings])
        self.assertIn("recovery", [finding["type"] for finding in findings])
        self.assertIn("bad_id", [finding["type"] for finding in findings])

    def test_parse_recovers_from_missing_brace_in_audio_field(self):
        data = b"""{1}{audio starts but never closes
{2}{}{later valid}
"""
        entries, findings = C.parse_msg(data)
        self.assertEqual([entry.id for entry in entries], [2])
        self.assertIn("possible_missing_brace", [finding["type"] for finding in findings])
        self.assertIn("recovery", [finding["type"] for finding in findings])

    def test_field_limit_is_1024(self):
        ok = b"{1}{}{" + b"x" * 1023 + b"}"
        bad = b"{1}{}{" + b"x" * 1024 + b"}"
        self.assertFalse([f for f in C.lint_msg(ok)[0] if f["check"] == "msg-field-too-long"])
        self.assertTrue([f for f in C.lint_msg(bad)[0] if f["check"] == "msg-field-too-long"])

    def test_newline_bytes_do_not_count_but_cr_does(self):
        data = b"{1}{}{" + (b"x" * 1000 + b"\n") * 2 + b"}"  # 2000 bytes without newline
        self.assertTrue([f for f in C.lint_msg(data)[0] if f["check"] == "msg-field-too-long"])

    def test_markdown_report_has_source_context_and_rerun_guidance(self):
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "bad.msg"
            report = Path(td) / "report.md"
            source.write_bytes(b"""{bad}{}{broken}
{1}{}{valid}
""")
            rc, rep, _ = run("msg_lint.py", source, "--report-md", report)
            self.assertEqual(rc, 1)
            markdown = report.read_text(encoding="utf-8")
            self.assertIn("{bad}{}{broken}", markdown)
            self.assertIn("message id", markdown)
            self.assertIn("Run the checker again after fixing", markdown)

    def test_folder_target_finds_nested_message_files(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "mod" / "text"
            (root / "english" / "dialog").mkdir(parents=True)
            (root / "english" / "game").mkdir(parents=True)
            (root / "english" / "dialog" / "a.msg").write_bytes(b"{1}{}{One}")
            (root / "english" / "game" / "b.msg").write_bytes(b"{2}{}{Two}")
            rc, rep, _ = run("msg_lint.py", root)
            self.assertEqual(rc, 0, rep)
            self.assertEqual(rep["files_checked"], 2)

    def test_bad_call(self):
        rc, rep, err = run("msg_lint.py", FIX / "does_not_exist.msg")
        self.assertEqual(rc, 2)


class MsgCompare(unittest.TestCase):
    def test_missing_translation_ids_and_files_are_reported(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "text"
            (root / "english" / "dialog").mkdir(parents=True)
            (root / "french" / "dialog").mkdir(parents=True)
            (root / "english" / "dialog" / "npc.msg").write_bytes(b"{1}{}{One}{2}{}{Two}\n")
            (root / "english" / "dialog" / "other.msg").write_bytes(b"{8}{}{Eight}\n")
            (root / "french" / "dialog" / "npc.msg").write_bytes(b"{1}{}{Un}{3}{}{Trois}\n")
            md = Path(td) / "translation-report.md"
            rc, rep, _ = run("msg_compare.py", root, "--report-md", md)
            self.assertEqual(rc, 0)
            missing = {f["check"] for f in rep["findings"]}
            self.assertEqual(missing, {"msg-translation-file-missing", "msg-translation-id-missing"})
            self.assertIn(2, {f.get("message_id") for f in rep["findings"]})
            self.assertTrue(rep["ok"])
            missing_id = next(f for f in rep["findings"] if f.get("message_id") == 2)
            self.assertEqual(missing_id["reference_text"], "Two")
            report_text = md.read_text(encoding="utf-8")
            self.assertIn("ID 2", report_text)
            self.assertIn("Two", report_text)
            self.assertIn("other.msg", report_text)

    def test_bad_reference_file_is_an_error(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "text"
            (root / "english").mkdir(parents=True)
            (root / "french").mkdir()
            (root / "english" / "bad.msg").write_bytes(b"{1}{}{")
            md = Path(td) / "parse-report.md"
            rc, rep, _ = run("msg_compare.py", root, "--report-md", md)
            self.assertEqual(rc, 1)
            self.assertIn("msg-parse-problem", checks(rep, "error"))
            report_text = md.read_text(encoding="utf-8")
            self.assertIn("{1}{}{", report_text)
            self.assertIn("Source context", report_text)

    def test_translation_comparison_keeps_entries_after_parse_recovery(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "text"
            (root / "english").mkdir(parents=True)
            (root / "french").mkdir()
            (root / "english" / "npc.msg").write_bytes(b"""{bad}{}{broken}
{1}{}{One}
{2}{}{Two}
""")
            (root / "french" / "npc.msg").write_bytes(b"{1}{}{Un}")
            md = Path(td) / "report.md"
            rc, rep, _ = run("msg_compare.py", root, "--report-md", md)
            self.assertEqual(rc, 1)
            missing = [item for item in rep["findings"] if item.get("message_id") == 2]
            self.assertEqual(len(missing), 1)
            self.assertTrue(missing[0].get("provisional"))
            self.assertIn("Provisional", md.read_text(encoding="utf-8"))

    def test_missing_reference_is_a_bad_call(self):
        with tempfile.TemporaryDirectory() as td:
            rc, _rep, err = run("msg_compare.py", td)
            self.assertEqual(rc, 2)
            self.assertIn("reference language folder not found", err)


class ModuleLevel(unittest.TestCase):
    def test_every_check_id_documented_and_findings_have_schema(self):
        f = C.finding("opcode-unknown", "error", "x", file="a", procedure="p", line=3)
        self.assertEqual(f["schema"], C.SCHEMA_VERSION)
        with self.assertRaises(ValueError):
            C.finding("not-a-check", "error", "x")
        with self.assertRaises(ValueError):
            C.finding("opcode-unknown", "fatal", "x")

    def test_entry_names(self):
        names = ["start", "talk_p_proc", "helper"]
        self.assertFalse(C.check_entry_names(names))
        self.assertTrue(C.check_entry_names(["start", "talk_p_prc"]))
        self.assertTrue(C.check_entry_names(["start", "map_enter_p_proc2"]))
        self.assertTrue(C.check_entry_names(["strat"]))
        self.assertFalse(C.check_entry_names(["start", "stat"]))

    def test_called_helper_is_not_a_misspelled_entry(self):
        src = "procedure drp_proc;\nprocedure start begin call drp_proc; end\nprocedure drp_proc begin end\n"
        used = C.referenced_names(src, ["drp_proc", "start"])
        self.assertFalse(C.check_entry_names(["start", "drp_proc"], referenced=used))
        dead = "procedure look_p_proc;\nprocedure start begin end\nprocedure look_p_proc begin end\n"
        self.assertTrue(C.check_entry_names(["look_p_proc"], referenced=C.referenced_names(dead, ["look_p_proc"])))

    def test_only_quoted_call_reports_stripped_target(self):
        gone = [{"name": "Node005"}]
        self.assertFalse(C.check_stripped_call_targets("call Node005;", gone))
        self.assertTrue(C.check_stripped_call_targets('call "Node005";', gone))

    def test_unguarded_andor_source_check(self):
        src = "procedure start begin\n if (o and obj_pid(o) == 1) then begin end\n if (o andAlso obj_pid(o) == 1) then begin end\n if (a and b) then begin end\nend\n"
        found = C.check_unguarded_andor(src)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["line"], 2)
        found = C.check_unguarded_andor("procedure start begin\n if (o != 0 or critter_inven_obj(o, 1)) then begin end\nend\n")
        self.assertEqual(len(found), 1)
        self.assertFalse(C.check_unguarded_andor("// if (o and obj_pid(o))\nprocedure start begin end\n"))

    def test_computed_call(self):
        procs = C.source_procedures('procedure a; procedure start begin call a; call "a"; call someVar; end')
        found = C.check_computed_calls('procedure a; procedure start begin call a; call "a"; call someVar; end', procs)
        self.assertEqual(len(found), 2)

    def test_scripts_lst(self):
        entries = L.parse_scripts_lst(FIX / "scripts.lst")
        self.assertEqual(entries[0]["base"], "fixt_msg")
        self.assertEqual(entries[0]["local_vars"], 0)
        f, e = C.check_lst(entries, "fixt_msg", 2, False)
        self.assertEqual([x["check"] for x in f], ["lst-local-vars-too-low"])
        f, e = C.check_lst(entries, "not_listed", None, False)
        self.assertEqual([x["check"] for x in f], ["lst-entry-missing"])
        f, e = C.check_lst(entries, "a_very_long_script_name", None, False)
        self.assertIn("lst-name-too-long", [x["check"] for x in f])

    def test_global_script_rules(self):
        entries = L.parse_scripts_lst(FIX / "scripts.lst")
        f, e = C.check_lst(entries, "gl_not_listed", None, False)
        self.assertEqual(f, [])
        entries = [{"index": 0, "base": "gl_listed", "local_vars": 0, "raw": "", "has_int": True}]
        f, e = C.check_lst(entries, "gl_listed", None, False, engine="ce", registers_hooks=True)
        self.assertEqual([x["check"] for x in f], ["global-script-in-scripts-lst"])
        self.assertEqual(f[0]["severity"], "error")

    def test_foreign_msg_file_is_not_checked_not_error(self):
        entries = [{"index": 0, "base": "fixt_msg", "local_vars": 0}, {"index": 1, "base": "from_master_dat", "local_vars": 0}]
        refs = [{"list": 2, "id": 5, "op": "message_str", "procedure": "start", "offset": 0}]
        f, _ = C.check_msg_refs(refs, "fixt_msg", FIX, entries)
        self.assertEqual([(x["check"], x["severity"]) for x in f], [("msg-file-missing", "not-checked")])
        refs = [{"list": 1, "id": 5, "op": "message_str", "procedure": "start", "offset": 0}]
        f, _ = C.check_msg_refs(refs, "fixt_msg", FIX, entries)
        self.assertEqual([(x["check"], x["severity"]) for x in f], [("msg-id-missing", "error")])

    def test_index_loads_and_known_rows(self):
        ix = C.ApiIndex(L.ASSETS_DIR / "api-index.tsv")
        self.assertEqual(C.row_cause(ix.by_opcode[0x81EA][0], "ce")[0], "missing")
        self.assertIsNone(C.row_cause(ix.by_opcode[0x81EA][0], "sfall")[0])
        rows, how = ix.metarule_rows("intface_redraw", 1)
        self.assertEqual(C.row_cause(rows[0], "ce")[0], "stub")
        skill_contest = next(r for r in ix.rows if r["name"] == "skill_contest")
        self.assertEqual(C.row_cause(skill_contest, "ce")[0], "stub")
        self.assertEqual(C.row_cause(skill_contest, "sfall")[0], "missing")


@unittest.skipUnless(HAVE_COMPILER and WORKSPACE and (Path(WORKSPACE) / "fallout2-ce" / "sfall_testing").is_dir(), "needs F2_WORKSPACE with fallout2-ce clone")
class CeTestScripts(unittest.TestCase):
    def test_a_few_ce_test_scripts_do_not_produce_unexplained_errors(self):
        d = Path(WORKSPACE) / "fallout2-ce" / "sfall_testing"
        with tempfile.TemporaryDirectory() as td:
            for name in ("gl_test_arrays.ssl", "gl_terrain_name.ssl"):
                src = d / name
                if not src.is_file():
                    continue
                rc, rep, _ = run("check_ssl.py", src, "--engine", "ce", "-I", d / "headers" if (d / "headers").is_dir() else d)
                self.assertIsNotNone(rep)
                if rep["compile"]["ok"]:
                    self.assertEqual(checks(rep, "error"), set(), (name, rep["findings"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
