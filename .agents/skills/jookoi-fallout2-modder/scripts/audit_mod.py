#!/usr/bin/env python3
"""Run the release-aware validator and graph scan, then join findings to placement data."""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def run(command, cwd):
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    return result


def graph_issues(graph):
    out = []
    for node in graph.get("nodes", []):
        if node.get("kind") != "script":
            continue
        attachment = node.get("props", {}).get("attachment", "unknown")
        for finding in node.get("findings", []):
            if finding.get("severity") == "not-checked":
                continue
            out.append({
                "script": node.get("label", "unknown"),
                "attachment": attachment,
                "severity": finding.get("severity", "unknown"),
                "check": finding.get("check", "unknown"),
                "procedure": finding.get("procedure", ""),
                "message": finding.get("message", ""),
                "file": node.get("props", {}).get("file", ""),
            })
    return sorted(out, key=lambda x: (x["severity"], x["script"].lower(), x["check"]))


def join_validator_findings(validator, issues):
    placements = {row["script"].lower(): row["attachment"] for row in issues}
    targets = validator.get("targets") or {validator.get("summary", {}).get("engine", ""): validator}
    joined = list(issues)
    for engine, report in targets.items():
        for finding in report.get("findings", []):
            file = finding.get("file", "")
            script = Path(file.replace("\\", "/")).stem if file else "(project)"
            joined.append({
                "script": script,
                "attachment": placements.get(script.lower(), "unknown"),
                "severity": finding.get("severity", "unknown"),
                "check": finding.get("check", "unknown"),
                "procedure": finding.get("procedure", ""),
                "message": "[%s validator] %s" % (engine, finding.get("message", "")),
            })
    return sorted(joined, key=lambda x: (x["severity"], x["script"].lower(), x["check"]))


def render(validator, issues, engine):
    summaries = validator.get("targets") or {validator.get("summary", {}).get("engine", engine): validator}
    lines = ["# Fallout 2 release audit", "", "Engine: `%s`" % engine, "",
             "The validator report uses the selected release's effective resource chain. The graph pass supplies script placement context. Graph attachment is static evidence: runtime assignments, saved games, and maps outside the scanned inputs can change reachability.", "",
             "## Validator coverage", ""]
    for target, report in summaries.items():
        summary = report.get("summary", {})
        lines.append("- **%s:** %d errors, %d warnings, %d not checked; %d scripts scanned." % (
            target, summary.get("errors", 0), summary.get("warnings", 0),
            summary.get("not_checked", 0), summary.get("scripts", 0)))
        for coverage in summary.get("coverage", []):
            if coverage.get("status", "complete") not in ("complete", "available"):
                lines.append("  - Coverage gap: %s (%s). %s" % (
                    coverage.get("domain", "unknown"), coverage.get("status"), coverage.get("detail", "")))
    lines += ["", "## Graph findings joined to placement", ""]
    if not issues:
        lines.append("No graph findings were exported.")
    else:
        lines += ["| Severity | Script | Placement | Check | Procedure | Finding |",
                  "|---|---|---|---|---|---|"]
        for issue in issues:
            placement = issue["attachment"] or "unknown"
            reach = ("placement found: " + placement if placement not in ("no use found", "not in scripts.lst", "unknown")
                     else "no static placement found; reachability unresolved")
            cells = [issue["severity"], issue["script"], reach, issue["check"],
                     issue["procedure"], issue["message"]]
            lines.append("| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in cells) + " |")
    lines += ["", "## Triage rule", "",
              "Review findings attached to placed scripts first. A placement makes a finding potentially reachable, not proven reachable. For scripts with no placement found, check dynamic script assignment and the scan's map/prototype coverage before dismissing the finding. Do not edit `scripts.lst` to silence an audit result.", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mod-dir", required=True, help="mod folder to scan")
    parser.add_argument("--release-dir", required=True, help="installed release root, including active archives and loose files")
    parser.add_argument("--engine", required=True, choices=("ce", "sfall", "dual"))
    parser.add_argument("--lang", default="english")
    parser.add_argument("--out-dir", required=True, help="directory for reports; created if needed")
    parser.add_argument("--python", default=sys.executable, help="Python executable")
    parser.add_argument("--node", default="node", help="Node.js executable")
    args = parser.parse_args(argv)

    skill_dir = Path(__file__).resolve().parent.parent
    mod = Path(args.mod_dir).resolve()
    release = Path(args.release_dir).resolve()
    out = Path(args.out_dir).resolve()
    if not mod.is_dir() or not release.is_dir():
        parser.error("--mod-dir and --release-dir must be existing directories")
    out.mkdir(parents=True, exist_ok=True)
    validator_json, validator_md = out / "validate-mod.json", out / "validate-mod.md"
    graph_json, triage_md = out / "graph.json", out / "audit-triage.md"
    validate = run([args.python, str(skill_dir / "scripts" / "validate_mod.py"),
                    "--mod-dir", str(mod), "--release-dir", str(release), "--engine", args.engine,
                    "--lang", args.lang, "--out", str(validator_json), "--report-md", str(validator_md)], skill_dir)
    if validate.returncode not in (0, 1) or not validator_json.is_file():
        print("audit_mod: validator did not produce a complete report", file=sys.stderr)
        return validate.returncode or 2
    graph_cmd = [args.node, str(skill_dir / "scripts" / "build-dependency-graph.js"), str(mod),
                 "--engine", "ce" if args.engine == "dual" else args.engine,
                 "--game-dir", str(release), "--export", str(graph_json)]
    graph_run = run(graph_cmd, skill_dir)
    if graph_run.returncode != 0 or not graph_json.is_file():
        print("audit_mod: graph export failed; validator reports are available", file=sys.stderr)
        return graph_run.returncode or 2
    validator = json.loads(validator_json.read_text(encoding="utf-8"))
    issues = join_validator_findings(validator, graph_issues(json.loads(graph_json.read_text(encoding="utf-8"))))
    triage_md.write_text(render(validator, issues, args.engine), encoding="utf-8", newline="\n")
    print("Joined audit report: %s" % triage_md)
    print("Validator details: %s and %s" % (validator_md, validator_json))
    print("Graph export: %s" % graph_json)
    return validate.returncode


if __name__ == "__main__":
    raise SystemExit(main())
