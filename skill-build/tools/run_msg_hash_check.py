#!/usr/bin/env python3
"""run_msg_hash_check.py: prove that msg_lint.py leaves every .msg file byte-identical.

Hashes every *.msg under a folder (SHA-256, own code, not the tool's), runs msg_lint.py on the
folder, hashes again and compares. Also prints findings per check id.

Run:
  python run_msg_hash_check.py --dir <mod folder or dialog folder>
  (with F2_WORKSPACE set the mod is <workspace>/fo2-mutantsrising/MutantsRising-v0.0.3/mods/mr)
Output: JSON with file count, number of changed files (must be 0) and findings per check id.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINT = HERE.parent.parent / ".agents" / "skills" / "jookoi-fallout2-modder" / "scripts" / "msg_lint.py"


def hashes(root):
    out = {}
    for p in Path(root).rglob("*"):
        if p.is_file() and p.suffix.lower() == ".msg":
            out[str(p)] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", required=True)
    args = ap.parse_args()
    before = hashes(args.dir)
    p = subprocess.run([sys.executable, str(LINT), args.dir, "--summary-only"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    after = hashes(args.dir)
    rep = json.loads(p.stdout.decode("utf-8"))
    changed = [k for k in before if before[k] != after.get(k)]
    print(json.dumps({"files": len(before), "changed": len(changed), "changed_files": changed, "msg_lint_exit": p.returncode, "findings_by_check": rep["findings_by_check"], "line_endings": rep["line_endings"]}, indent=1))


if __name__ == "__main__":
    main()
