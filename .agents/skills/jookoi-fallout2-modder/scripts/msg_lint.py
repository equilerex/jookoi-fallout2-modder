#!/usr/bin/env python3
"""msg_lint.py: lint Fallout 2 .msg files without changing them.

  msg_lint.py FILE_OR_FOLDER [--summary-only]

Checks (ids in f2checks.CHECKS): duplicate ids (the last one wins), stray '}' outside a field,
missing or unterminated fields and braces, fields of 1024 bytes or more (the engine limit),
ids that are not plain decimal numbers, and non-ASCII bytes (information only).

The files are read as bytes and never written, so encoding and line endings cannot change.
The tool prints the SHA-256 of every file before and after the run so you can see that.
Folders are searched recursively for *.msg (case-insensitive).

Output: JSON on stdout (schema 1), diagnostics on stderr.
Exit code: 0 no errors, 1 at least one error finding, 2 bad call.
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import f2lib as L  # noqa: E402
import f2checks as C  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="a .msg file or a folder")
    ap.add_argument("--summary-only", action="store_true", help="leave the individual findings out of the JSON (counts per check stay)")
    args = ap.parse_args(argv)
    t = Path(args.target)
    if not t.exists():
        L.eprint("msg_lint: %s does not exist. Pass a .msg file or a folder." % t)
        return 2
    files = L.find_files(t, ".msg")
    if not files:
        L.eprint("msg_lint: no .msg files under %s. Pass a .msg file or a folder that holds them." % t)
        return 2
    findings, per_file = [], []
    before = {}
    for f in files:
        data = f.read_bytes()
        before[f] = L.sha256_file(f)
        fnd, summary = C.lint_msg(data, str(f))
        findings += fnd
        per_file.append(dict(summary, file=str(f), findings=len(fnd)))
    changed = [str(f) for f in files if L.sha256_file(f) != before[f]]
    counts = Counter(f["check"] for f in findings)
    files_by_check = {}
    for f in findings:
        files_by_check.setdefault(f["check"], set()).add(f["file"])
    report = C.make_report(
        "msg_lint",
        L.VERSION,
        str(t),
        [] if args.summary_only else findings,
        files_checked=len(files),
        findings_by_check={k: {"findings": v, "files": len(files_by_check[k])} for k, v in sorted(counts.items())},
        line_endings=dict(Counter(p["line_endings"] for p in per_file)),
        files_changed_by_tool=changed,
        sha256_before_equals_after=not changed,
        files=per_file if len(files) <= 50 else [p for p in per_file if p["findings"]][:200],
    )
    if args.summary_only:
        # counts must still reflect the findings
        report["counts"] = {s: sum(1 for f in findings if f["severity"] == s) for s in C.SEVERITIES}
        report["ok"] = report["counts"]["error"] == 0
    L.emit_json(report)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
