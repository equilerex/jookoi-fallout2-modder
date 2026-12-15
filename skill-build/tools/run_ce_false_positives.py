#!/usr/bin/env python3
"""run_ce_false_positives.py: run check_ssl on the CE test scripts (valid CE code) with --engine ce.

Every error the tool reports on valid CE code is either a real problem in the script or a bug
in check_ssl. This tool lists them (check id, procedure, message) so they can be judged one by one.
Scripts that do not compile with the wrapper are listed separately with the compiler message.

Run:
  python run_ce_false_positives.py --tests-dir <fallout2-ce clone>/sfall_testing --out <scratch dir> [--engine ce]
  (with F2_WORKSPACE set: --tests-dir %F2_WORKSPACE%/fallout2-ce/sfall_testing)

The CE tests include headers by relative path (for example ../sfall/*.h); the tool compiles from a
copy of the test folder in OUT, with the configured headers folder copied to OUT/tests/sfall.
Writes OUT/summary.json and prints it as JSON.
"""
import argparse
import json
import shutil
import sys
from argparse import Namespace
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import f2lib as L  # noqa: E402
import f2checks as C  # noqa: E402
import check_ssl  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tests-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--engine", default="ce", choices=["ce", "sfall", "dual"])
    L.add_path_options(ap)
    args = ap.parse_args()
    paths = L.paths_from_args(args)
    index = C.ApiIndex(L.ASSETS_DIR / "api-index.tsv")
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    work = out / "tests"
    shutil.copytree(args.tests_dir, work)
    hdr = paths["headers"]["path"]
    if not (work / "sfall").exists():
        shutil.copytree(hdr, work / "sfall")
    files = sorted(work.rglob("*.ssl"))
    rows = []
    for f in files:
        ns = Namespace(source=str(f), engine=args.engine, msg_dir=None, scripts_lst=None, output=None, timeout=120, includes=[str(work / "sfall")])
        rep = check_ssl.mode_new(ns, paths, index)
        errs = [x for x in rep["findings"] if x["severity"] == "error"]
        warns = [x for x in rep["findings"] if x["severity"] == "warning"]
        rows.append(
            {
                "script": str(f.relative_to(work)),
                "compiled": rep["compile"]["ok"],
                "errors": [{"check": e["check"], "procedure": e.get("procedure"), "message": e["message"][:260]} for e in errs],
                "warnings": [{"check": e["check"], "procedure": e.get("procedure"), "message": e["message"][:200]} for e in warns],
            }
        )
    summary = {
        "engine": args.engine,
        "scripts": len(rows),
        "compiled": sum(1 for r in rows if r["compiled"]),
        "not_compiled": [r["script"] for r in rows if not r["compiled"]],
        "scripts_with_errors_among_compiled": sum(1 for r in rows if r["compiled"] and r["errors"]),
        "errors_by_check": dict(Counter(e["check"] for r in rows if r["compiled"] for e in r["errors"])),
        "warnings_by_check": dict(Counter(e["check"] for r in rows if r["compiled"] for e in r["warnings"])),
        "rows": rows,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=1))
    for r in rows:
        for e in r["errors"]:
            if r["compiled"]:
                print("%s | %s | %s | %s" % (r["script"], e["check"], e["procedure"], e["message"]))


if __name__ == "__main__":
    main()
