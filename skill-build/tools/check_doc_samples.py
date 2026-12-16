#!/usr/bin/env python3
"""Compile the SSL samples exactly as they are printed in the references.

The files in skill-build/samples/ can be right while the printed copy is wrong.
Complete scripts (blocks with a procedure body) are compiled as they are.
Blocks without one are fragments and are wrapped in a procedure.
sfall.h is included when the block does not include it.
"""

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / ".agents/skills/jookoi-fallout2-modder"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path, help="default: every reference")
    parser.add_argument("--engine", default="dual", choices=["ce", "sfall", "dual"])
    args = parser.parse_args()
    files = args.files or sorted((SKILL / "references").glob("*.md"))

    failed = total = 0
    with tempfile.TemporaryDirectory() as folder:
        for path in files:
            text = path.read_text(encoding="utf-8")
            for match in re.finditer(r"^```ssl\n(.*?)^```", text, re.S | re.M):
                code = match[1]
                line = text[: match.start()].count("\n") + 1
                kind = "script"
                if not re.search(r"^\s*(procedure|variable|#define|import|export)\b", code, re.M) or not re.search(r"\bprocedure\b", code):
                    kind = "fragment"
                    code = "procedure start begin\n" + code + "end\n"
                if "sfall.h" not in code:
                    code = '#include "sfall.h"\n' + code
                sample = Path(folder) / f"s{total}.ssl"
                sample.write_text(code, encoding="latin-1", errors="replace")
                run = subprocess.run(
                    [sys.executable, str(SKILL / "scripts/check_ssl.py"), "--engine", args.engine, str(sample)],
                    capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120,
                )
                total += 1
                if run.returncode:
                    failed += 1
                    reason = (run.stderr.strip().splitlines() or ["no message"])[0]
                    print(f"FAIL {path.name}:{line} ({kind}) {reason}")
    print(f"{total} printed samples, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
