#!/usr/bin/env python3
"""int_describe.py: describe a compiled Fallout 2 script (.int) from its opcodes and strings.

Use it when the decompiler fails on a script. Per procedure it prints the instruction count, the
named opcodes called (from the API index), the sfall_funcN metarule names and the string
constants. With --at OFFSET it prints the instructions around one file offset (the decompiler's
error message names such an offset, for example "Expression required for 1602", in hex).

  int_describe.py X.int [--at 1602] [--index api-index.tsv] [--scripts-dir DIR] [--json]

The shared parser is f2checks.py of the skill. Find it with --scripts-dir, the environment
variable F2_SKILL_SCRIPTS, or by looking in ../../.agents/skills/*/scripts relative to this file.
Reads only the files you name. Output goes to stdout.
"""
import argparse
import json
import os
import sys
from pathlib import Path


def find_scripts_dir(explicit):
    cands = [explicit, os.environ.get("F2_SKILL_SCRIPTS")]
    here = Path(__file__).resolve()
    cands += [str(p) for p in (here.parents[2] / ".agents" / "skills").glob("*/scripts")]
    for c in cands:
        if c and (Path(c) / "f2checks.py").is_file():
            return Path(c)
    sys.exit("f2checks.py not found. Pass --scripts-dir (the skill's scripts folder).")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("int_file")
    ap.add_argument("--at", help="hex file offset to show instructions around")
    ap.add_argument("--index", help="api-index.tsv (default: next to the scripts folder)")
    ap.add_argument("--scripts-dir")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    sd = find_scripts_dir(a.scripts_dir)
    sys.path.insert(0, str(sd))
    import f2checks as F

    index_path = a.index or str(sd.parent / "assets" / "api-index.tsv")
    index = F.ApiIndex(index_path)
    intf = F.load_int(a.int_file)
    toks, _t, remap, _s = F.tokenize(intf, fold=False)
    ins = intf.instrs
    # procedure ranges by body offset
    procs = sorted((p for p in intf.procs if not F._is_pseudo_name(p["name"])), key=lambda p: p["body"])
    out = {"file": a.int_file, "size": intf.size, "procedures": [], "instructions": len(ins)}
    for i, p in enumerate(procs):
        lo = intf.offset_to_index.get(p["body"], 0)
        hi = intf.offset_to_index.get(procs[i + 1]["body"], len(ins)) if i + 1 < len(procs) else len(ins)
        ops, strs, metas = {}, [], []
        prev_str = None
        for k in range(lo, hi):
            off, op, v = ins[k]
            if op == F.OP_CONST_STRING:
                s = intf.strings.get(v, "?")
                strs.append(s)
                prev_str = s
                continue
            if op > F.CORE_LAST and op not in F.OPERAND_OPS:
                nm = index.op_name(op)
                ops[nm] = ops.get(nm, 0) + 1
                if nm.startswith("sfall_func") and prev_str:
                    metas.append(prev_str)
            prev_str = None if op not in (F.OP_CONST_INT,) else prev_str
        out["procedures"].append({"name": p["name"], "argc": p["argc"], "offset": "0x%x" % p["body"],
                                  "instructions": hi - lo, "opcodes": ops, "metarules": sorted(set(metas)),
                                  "strings": sorted(set(strs))[:40]})
    if a.at:
        off = int(a.at, 16)
        idx = intf.offset_to_index.get(off)
        if idx is None:
            idx = min(range(len(ins)), key=lambda k: abs(ins[k][0] - off))
        out["around"] = [{"offset": "0x%x" % ins[k][0], "token": F.render_token(toks[k], index),
                          "mark": "<--" if k == idx else "", "proc": intf.proc_for_offset(ins[k][0])}
                         for k in range(max(0, idx - 12), min(len(ins), idx + 8))]
    if a.json:
        print(json.dumps(out, indent=1))
        return
    print("%s: %d bytes, %d instructions, %d procedures" % (a.int_file, intf.size, len(ins), len(procs)))
    for p in out["procedures"]:
        print("  %-28s argc=%d at %s, %d instr" % (p["name"], p["argc"], p["offset"], p["instructions"]))
        if p["opcodes"]:
            print("      calls: " + ", ".join("%s x%d" % kv for kv in sorted(p["opcodes"].items())))
        if p["metarules"]:
            print("      metarules: " + ", ".join(p["metarules"]))
        if p["strings"]:
            print("      strings: " + " | ".join(s[:50] for s in p["strings"][:12]))
    for r in out.get("around", []):
        print("  %s %-34s %s %s" % (r["offset"], r["token"], r["mark"], r["proc"]))


if __name__ == "__main__":
    main()
