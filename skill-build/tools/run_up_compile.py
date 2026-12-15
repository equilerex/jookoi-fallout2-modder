#!/usr/bin/env python3
"""run_up_compile.py: compile a random sample of Unofficial Patch scripts through the wrapper's compile step.

Uses the same compile function as check_ssl.py (compile.exe -q -l -p, no -s). The Unofficial Patch
itself preprocesses with `gcc -E -x c -P` and compiles without -p, so for every script that fails
the wrapper compile this tool tries the gcc route too and says whether gcc fixes it.
Works on a copy of scripts_src in OUT; the clone is only read. The UP build expects the sfall headers
in scripts_src/sfall (it downloads them); the copy gets the headers from the configured headers folder.

Run:
  python run_up_compile.py --scripts-src <UP clone>/scripts_src --n 50 --seed 1 --out <scratch dir>
  (with F2_WORKSPACE set: --scripts-src %F2_WORKSPACE%/_research/corpus/Fallout2_Unofficial_Patch/scripts_src)

Compiler location: the skill's local config (scripts/f2_local.json), environment or --compiler.
Writes OUT/summary.json and prints it as JSON.
"""
import argparse
import json
import os
import random
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import f2lib as L  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scripts-src", required=True)
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--extra-flags", default="", help="extra compiler flags as one quoted string, for example \"-O2 -s\" to mimic the UP build")
    L.add_path_options(ap)
    args = ap.parse_args()
    args.extra_flags = args.extra_flags.split()
    paths = L.paths_from_args(args)
    compiler = L.need_tool(paths, "compiler", "compiler")
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    work = out / "scripts_src"
    shutil.copytree(args.scripts_src, work)
    # the UP build downloads the sfall headers into scripts_src/sfall (extra/prepare.sh); use the configured headers
    hdr = paths["headers"]["path"]
    if hdr and Path(hdr).is_dir() and not (work / "sfall").exists():
        shutil.copytree(hdr, work / "sfall")
    files = sorted(p for p in work.glob("*/*.ssl"))
    random.seed(args.seed)
    sample = random.sample(files, min(args.n, len(files)))
    gcc = shutil.which("gcc")

    def job(f):
        r = {"script": str(f.relative_to(work))}
        c = L.run_compiler(compiler, None, f, flags=list(args.extra_flags), debug=False, timeout=120)
        r["wrapper_ok"] = c.ok
        if c.ok:
            return r
        r["wrapper_problem"] = c.problem
        r["wrapper_first_error"] = (c.errors[0]["message"][:140] + " (line %s)" % c.errors[0]["line"]) if c.errors else None
        if not gcc:
            r["gcc"] = "gcc not available"
            return r
        tmp = f.with_name(f.name + ".tmp")
        p = subprocess.run([gcc, "-E", "-x", "c", "-P", "-o", str(tmp.name), f.name], cwd=str(f.parent), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        if p.returncode != 0:
            r["gcc"] = "preprocess failed: " + p.stdout.decode("utf-8", "replace").strip().splitlines()[-1][:140]
            return r
        outint = out / "gcc_out" / (f.stem + ".int")
        outint.parent.mkdir(parents=True, exist_ok=True)
        cmd = [compiler, "-q", "-l", *args.extra_flags, tmp.name, "-o", str(outint)]
        q = subprocess.run(cmd, cwd=str(f.parent), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        text = q.stdout.decode("utf-8", "replace")
        ok = q.returncode == 0 and outint.is_file() and "[Error]" not in text
        r["gcc"] = "gcc preprocessing fixes it" if ok else "still fails after gcc"
        if not ok:
            errs = [l for l in text.splitlines() if "[Error]" in l]
            r["gcc_first_error"] = errs[0][:160] if errs else text.strip()[-160:]
        return r

    with ThreadPoolExecutor(max_workers=args.jobs) as ex:
        results = list(ex.map(job, sample))
    fails = [r for r in results if not r["wrapper_ok"]]
    summary = {
        "sample": len(results),
        "seed": args.seed,
        "wrapper_compile_ok": sum(1 for r in results if r["wrapper_ok"]),
        "wrapper_compile_failed": len(fails),
        "failures_fixed_by_gcc": sum(1 for r in fails if r.get("gcc") == "gcc preprocessing fixes it"),
        "failures_not_fixed_by_gcc": sum(1 for r in fails if r.get("gcc") != "gcc preprocessing fixes it"),
        "extra_flags": args.extra_flags,
        "failures": fails,
        "first_error_causes": Counter((r.get("wrapper_first_error") or "").split(" (line")[0][:80] for r in fails).most_common(10),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
