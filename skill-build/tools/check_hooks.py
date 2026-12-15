#!/usr/bin/env python3
"""Check that the hook TSV and machine-readable API details agree."""

import argparse
import csv
import json
from pathlib import Path
import sys


EXPECTED_COLUMNS = [
    "number",
    "name",
    "when",
    "arguments",
    "return values",
    "CE difference",
    "source",
]


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "repo_root",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="jookoi-fallout2-modder repository root (defaults to this tool's repo)",
    )
    parser.add_argument(
        "--expected-count",
        type=int,
        help="also require this number of hook rows",
    )
    args = parser.parse_args()
    root = args.repo_root.resolve()
    table_path = root / ".agents/skills/jookoi-fallout2-modder/assets/hooks.tsv"
    details_path = root / "skill-build/api-details.json"

    try:
        with table_path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, delimiter="\t")
            if reader.fieldnames != EXPECTED_COLUMNS:
                fail(f"unexpected columns in {table_path}: {reader.fieldnames!r}")
            rows = list(reader)
        details = json.loads(details_path.read_text(encoding="utf-8"))["hooks"]
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError) as error:
        fail(str(error))

    numbers = [row["number"] for row in rows]
    names = [row["name"] for row in rows]
    if args.expected_count is not None and len(rows) != args.expected_count:
        fail(f"expected {args.expected_count} rows, found {len(rows)}")
    if len(set(numbers)) != len(numbers):
        fail("duplicate hook number")
    if len(set(names)) != len(names):
        fail("duplicate hook name")
    for row in rows:
        if not row["source"].strip():
            fail(f"missing source for {row['name']}")
        try:
            detail = details[row["name"]]
        except KeyError:
            fail(f"{row['name']} is missing from api-details.json")
        if str(detail.get("number")) != row["number"]:
            fail(f"hook number differs for {row['name']}")
    if set(names) != set(details):
        fail("hook names differ between hooks.tsv and api-details.json")

    use_obj_on = next(row for row in rows if row["name"] == "HOOK_USEOBJON")
    if "arg2 Obj:" not in use_obj_on["arguments"]:
        fail("HOOK_USEOBJON arg2 must be recorded as Obj")
    std_end = next(row for row in rows if row["name"] == "HOOK_STDPROCEDURE_END")
    if std_end["return values"].strip().lower() != "none":
        fail("HOOK_STDPROCEDURE_END must have no return values")

    print(f"PASS: {len(rows)} hook rows match api-details.json")


if __name__ == "__main__":
    main()
