"""Check that every function, hook, macro and engine procedure named in a reference exists.

Looks at `backticked` names and at calls inside ```ssl code blocks. Compares them with api-index.tsv,
macro-index.tsv and the engine procedure names in the CE source. Exit code 1 when a name is unknown.

Not checked: names in plain text, and names that look like files, flags or placeholders.

Run: python skill-build/tools/check_names.py <file.md> [more files] [--allow name,name]
F2_WORKSPACE is the folder with the source clones. Default: the folder above this repo.
"""
import argparse
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WORKSPACE = Path(os.environ.get("F2_WORKSPACE") or REPO.parent)
ASSETS = REPO / ".agents/skills/jookoi-fallout2-modder/assets"
KEYWORDS = set("""procedure begin end if then else while do for foreach switch case default break continue return variable
import export call not and or andalso orelse in bwand bwor bwxor bwnot div mod start true false null when critical stdin
exit noop debug playmovie include define ifdef ifndef endif undef pragma""".split())
# words of the file formats and tools, not functions
OTHER = {"local_vars", "sfall_funcn", "lvar0", "lvarn"}


def known_names():
    names = set()
    for tsv in ("api-index.tsv", "macro-index.tsv"):
        for line in (ASSETS / tsv).read_text(encoding="utf-8").splitlines()[1:]:
            names.add(line.split("\t")[0].lower())
    source = (WORKSPACE / "fallout2-ce/src/scripts.cc").read_text(encoding="utf-8", errors="ignore")
    block = re.search(r"gScriptProcNames\[[^\]]*\]\s*=\s*\{(.*?)\};", source, re.S)
    if not block:
        sys.exit("gScriptProcNames not found in fallout2-ce/src/scripts.cc. Did the source change?")
    return names | {n.lower() for n in re.findall(r'"(\w+)"', block[1])}


def names_in(text):
    """Names with the line of first use."""
    found = {}
    declared = set()
    in_code = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code and "ssl" in line
            continue
        if in_code:
            code = re.sub(r'"[^"]*"', '""', line.split("//")[0])
            declared |= {m.lower() for m in re.findall(r"\b(?:procedure|variable|#define)\s+(\w+)", code)}
            candidates = re.findall(r"\b([A-Za-z_]\w*)\s*\(", code) + re.findall(r"\bHOOK_\w+", code)
        else:
            candidates = []
            for span in re.findall(r"`([^`]+)`", line):
                if span.startswith("#define"):
                    continue
                if re.fullmatch(r"[a-z]\w*_\w+|HOOK_[A-Z0-9_]+", span):
                    candidates.append(span)
                candidates += re.findall(r"\b([a-z]\w*)\(", span)
        for name in candidates:
            found.setdefault(name.lower(), (name, number))
    return {k: v for k, v in found.items() if k not in declared}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--allow", default="", help="comma separated names to accept, for example a config key")
    args = ap.parse_args()
    known = known_names() | KEYWORDS | OTHER | {n.strip().lower() for n in args.allow.split(",") if n.strip()}
    bad = 0
    for path in args.files:
        found = names_in(path.read_text(encoding="utf-8"))
        unknown = [v for k, v in found.items() if k not in known]
        print(f"{path.name}: {len(found)} names, {len(unknown)} unknown")
        for name, line in sorted(unknown, key=lambda x: x[1]):
            print(f"  line {line}: {name}")
        bad += len(unknown)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
