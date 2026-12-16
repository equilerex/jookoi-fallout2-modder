import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

SCRIPTS = Path(__file__).resolve().parents[2] / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts"
TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(TESTS))
import check_ssl as CS
from test_resources import write_dat


class CheckSslProfileTests(unittest.TestCase):
    def test_single_script_profile_uses_effective_archive_and_script_list(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            mod = root / "mods" / "mr"
            (mod / "scripts").mkdir(parents=True)
            (root / "mods" / "mods_order.txt").write_text("mr\n")
            (mod / "scripts" / "scripts.lst").write_bytes(b"FOO.int # local_vars=1\n")
            (root / "fallout2.cfg").write_text(
                "[system]\nmaster_dat=master.dat\ncritter_dat=critter.dat\nf2_res_dat=f2_res.dat\n"
            )
            (root / "fallout2-ce.exe").write_bytes(b"fixture")
            for name in ("ce.dat", "critter.dat", "f2_res.dat"):
                write_dat(root / name, {"fixture.dat": b"placeholder"})
            write_dat(root / "master.dat", {
                "scripts/scripts.lst": b"FOO.int # local_vars=1\n",
                "text/english/dialog/foo.msg": b"{10}{}{hello}",
            })
            profile = root / "profile.json"
            profile.write_text(json.dumps({
                "schema_version": 1,
                "release_dir": ".",
                "mod_dir": "mods/mr",
                "engine": "ce",
                "languages": ["english"],
            }), encoding="utf-8")
            scan = SimpleNamespace(msg_refs=[{"list": 1, "id": 10, "op": "message_str"}],
                                   local_var_max=0, local_var_not_literal=False, registers_hooks=[])
            args = SimpleNamespace(profile=str(profile), engine="ce", msg_dir=None,
                                   scripts_lst=None, lang="english", release_dir=None)
            findings, assumptions = CS.message_checks(scan, "FOO", args, "FOO.ssl")
            self.assertFalse([x for x in findings if x["severity"] in ("error", "not-checked")])
            self.assertTrue(any(x.get("resource", "").lower().endswith("/foo.msg") for x in assumptions))


if __name__ == "__main__":
    unittest.main()
