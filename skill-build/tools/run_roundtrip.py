#!/usr/bin/env python3
"""run_roundtrip.py: decompile a random sample of .int files, recompile, compare with the original.

For every sampled .int: decompile.py logic (int2ssl with timeout), then check_ssl.py --original
logic (flag detection, opcode-by-opcode compare). Counts verdicts and lists the top causes of
"different". Works on copies in OUT; the input folders are only read.

Run (workspace = the fallout-mods folder, or set F2_WORKSPACE):
  python run_roundtrip.py --int-dir <folder with .int files> --n 100 --seed 1 --out <scratch dir> [--workspace DIR]
Examples:
  python run_roundtrip.py --int-dir %F2_WORKSPACE%/_research/corpus/Fallout-Sonora-English --n 100 --seed 1 --out %F2_WORKSPACE%/_research/phase2/rt_sonora
  python run_roundtrip.py --int-dir %F2_WORKSPACE%/fo2-mutantsrising/MutantsRising-v0.0.3/mods/mr/scripts --n 100 --seed 1 --out %F2_WORKSPACE%/_research/phase2/rt_mod

Tool locations come from the skill's local config (scripts/f2_local.json), environment or --compiler/--decompiler/--headers.
Writes OUT/summary.json and OUT/results.jsonl. Prints the summary as JSON.
"""
import argparse
import json
import os
import random
import sys
from argparse import Namespace
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import f2lib as L  # noqa: E402
import f2checks as C  # noqa: E402
import check_ssl  # noqa: E402


def cause_of(result):
    if result.get("verdict") != "different":
        return None
    cmp_ = result.get("compare") or {}
    first = (result.get("first_difference") or {})
    if first.get("type") == "procedure-table":
        return "procedure table differs: " + first.get("message", "")[:60]
    if result.get("compile_failed"):
        return "decompiled source does not compile: " + result["compile_failed"][:80]
    if first:
        return "code: original %s | recompiled %s" % (" ".join(first.get("original", [])[:3]), " ".join(first.get("recompiled", [])[:3]))
    return "unknown"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--int-dir", required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=30)
    ap.add_argument("--workspace", default=os.environ.get("F2_WORKSPACE"))
    L.add_path_options(ap)
    args = ap.parse_args()
    paths = L.paths_from_args(args)
    decompiler = L.need_tool(paths, "decompiler", "decompiler")
    index = C.ApiIndex(L.ASSETS_DIR / "api-index.tsv")
    files = sorted(L.find_files(args.int_dir, ".int"))
    random.seed(args.seed)
    sample = random.sample(files, min(args.n, len(files)))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    def work(i_f):
        i, f = i_f
        ssl = out / "ssl" / ("%03d_%s.ssl" % (i, f.stem))
        d = L.run_decompiler(decompiler, f, ssl, timeout=args.timeout)
        r = {"script": str(f), "decompile_ok": d.ok, "decompile_problem": d.problem}
        if not d.ok:
            r["verdict"] = "decompile-failed"
            return r
        ns = Namespace(source=str(ssl), original=str(f), engine=None, fix_out=None, includes=[], timeout=args.timeout, **{})
        try:
            rep = check_ssl.mode_original(ns, paths, index)
        except Exception as exc:  # parse problems of odd .int files
            r["verdict"] = "tool-error"
            r["problem"] = "%s: %s" % (type(exc).__name__, exc)
            return r
        r["verdict"] = rep.get("verdict")
        r["flags"] = rep.get("flags")
        r["and_or_class"] = rep.get("and_or_class")
        r["compare"] = {k: rep.get("compare", {}).get(k) for k in ("difference_count", "diff_tokens", "unexplained_count", "original_instructions", "recompiled_instructions")}
        diffs = [f_ for f_ in rep["findings"] if f_["check"] in ("compare-different", "compile-failed")]
        if any(f_["check"] == "compile-failed" for f_ in diffs):
            r["compile_failed"] = next(f_["message"] for f_ in diffs if f_["check"] == "compile-failed")
        if diffs:
            r["first_finding"] = diffs[0]["message"][:300]
        if r["verdict"] == "different" and "compile_failed" not in r:
            # first difference in structured form
            r["first_difference"] = None
        if rep.get("fix"):
            r["fix"] = {k: rep["fix"].get(k) for k in ("applied", "verified_identical")}
        return r

    with ThreadPoolExecutor(max_workers=args.jobs) as ex:
        results = list(ex.map(work, enumerate(sample)))
    # causes: rerun the compare detail cheaply from first_finding text
    causes = Counter()
    for r in results:
        if r["verdict"] == "different":
            if "compile_failed" in r:
                causes["decompiled source does not compile: " + r["compile_failed"][:70]] += 1
            else:
                ff = r.get("first_finding", "")
                causes[ff.split(". original")[0][:60] + " | " + ff.split(". original")[-1][:90]] += 1
    summary = {
        "sample": len(sample),
        "seed": args.seed,
        "verdicts": dict(Counter(r["verdict"] for r in results)),
        "and_or_class": dict(Counter(r.get("and_or_class") for r in results if r.get("and_or_class"))),
        "flags_used": dict(Counter(" ".join(r["flags"]) or "(default)" for r in results if r.get("flags"))),
        "top_causes_of_different": causes.most_common(8),
        "decompile_failures": [(Path(r["script"]).name, r["decompile_problem"]) for r in results if not r["decompile_ok"]],
        "tool_errors": [(Path(r["script"]).name, r["problem"]) for r in results if r["verdict"] == "tool-error"],
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    with open(out / "results.jsonl", "w") as fh:
        for r in results:
            fh.write(json.dumps(r) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
