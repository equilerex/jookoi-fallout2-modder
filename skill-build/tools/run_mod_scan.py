#!/usr/bin/env python3
"""run_mod_scan.py: run the compiled-script checks of check_ssl on every .int of a mod.

Checks per script (no compile, no source): opcodes, metarules, hooks against the API index for the
chosen engine, scripts.lst entry and local_vars, message ids against the .msg files.
Use it on a finished mod to get one table of findings per check id, and to look for false
positives of the lst and msg checks (a shipped mod should be mostly clean).

Run:
  python run_mod_scan.py --mod-dir <mod folder with scripts/ and text/> --engine ce|sfall|dual [--lang english] [--out result.json]
  (the mod folder can come from the skill's local config instead of --mod-dir)

Output: JSON summary on stdout (counts per check id and severity, examples), optional full list in --out.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import f2lib as L  # noqa: E402
import f2checks as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--engine", required=True, choices=["ce", "sfall", "dual"])
    ap.add_argument("--lang", default="english")
    ap.add_argument("--out")
    L.add_path_options(ap)
    args = ap.parse_args()
    paths = L.paths_from_args(args)
    mod = paths["mod_dir"]["path"]
    if not mod or not Path(mod).is_dir():
        raise SystemExit("mod folder not found: pass --mod-dir")
    mod = Path(mod)
    index = C.ApiIndex(L.ASSETS_DIR / "api-index.tsv")
    lst_path = next((p for p in (mod / "scripts" / "scripts.lst", mod / "Scripts" / "scripts.lst") if p.is_file()), None)
    lst = L.parse_scripts_lst(lst_path) if lst_path else None
    msg_dir = next((p for p in (mod / "text" / args.lang / "dialog", mod / "text" / args.lang / "Dialog") if p.is_dir()), None)
    rows, failures = [], []
    hook_scripts = {}
    for f in sorted(L.find_files(mod / "scripts", ".int")):
        try:
            intf = L.load_int(f)
        except Exception as exc:
            failures.append((f.name, str(exc)))
            continue
        scan = C.scan_int(intf, index, args.engine, file=f.name)
        for hook, op_name in scan.hooks:
            hook_scripts.setdefault(hook, {}).setdefault(f.name, set()).add(op_name)
        fnd = list(scan.findings) + C.check_script_name_rules(f.stem, args.engine, scan.registers_hooks, file=f.name)
        if lst is not None:
            lf, _e = C.check_lst(lst, f.stem, scan.local_var_max, scan.local_var_not_literal, file=f.name, engine=args.engine, registers_hooks=scan.registers_hooks)
            fnd += lf
        mf, _a = C.check_msg_refs(scan.msg_refs, f.stem, msg_dir, lst, file=f.name)
        fnd += mf
        rows += fnd
    # CE and sfall call scripts registered to one hook in opposite order. The
    # bytecode scan is per-file, so join registrations here and flag only hooks
    # shared by distinct scripts for human review.
    hook_order = []
    for hook, by_script in sorted(hook_scripts.items()):
        if len(by_script) < 2:
            continue
        scripts = sorted(by_script)
        finding = C.finding(
            "hook-order-engine-difference", "warning",
            "hook %s is registered by multiple scripts (%s); CE calls the first registered script first, while sfall calls the last registered script first. Review whether return values or argument changes make the result engine-dependent" % (hook, ", ".join(scripts)),
            file=", ".join(scripts), hook=hook, scripts=scripts,
        )
        rows.append(finding)
        hook_order.append({"hook": hook, "scripts": scripts})
    by = Counter((x["check"], x["severity"]) for x in rows)
    examples = {}
    for x in rows:
        examples.setdefault(x["check"], [])
        if len(examples[x["check"]]) < 3:
            examples[x["check"]].append("%s: %s" % (x.get("file"), x["message"][:160]))
    summary = {
        "engine": args.engine,
        "scripts": len(list(L.find_files(mod / "scripts", ".int"))),
        "unparsable": failures,
        "scripts_lst": str(lst_path),
        "msg_dir": str(msg_dir),
        "multiple_script_hooks": hook_order,
        "by_check": {"%s (%s)" % k: v for k, v in sorted(by.items())},
        "examples": examples,
    }
    if args.out:
        Path(args.out).write_text(json.dumps({"summary": summary, "findings": rows}, indent=1, default=str))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
