#!/usr/bin/env python3
"""Cross-references findings/fork-session-ledger.tsv with the skill and docs.

The ledger lists what a work session found that the skill may need. Hand-edited columns: everything except skill_files.
Usage: index_findings.py [repo_root] [--refs NAME]
  (no flag)    rewrite the skill_files column (files in the skill and docs that mention any name of the row)
  --refs NAME  print every line in the skill and docs that mentions NAME
skill_status: ok = the skill says the same, stale = the skill says something different, missing = not in the skill, n/a.
"""
import re, sys
from pathlib import Path

args = sys.argv[1:]
refs_name = args[args.index('--refs') + 1] if '--refs' in args else None
positional = [a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or args[i - 1] != '--refs')]
root = Path(positional[0]) if positional else Path(__file__).resolve().parents[2]
SEARCH = ['.agents/skills', 'docs', 'README.md']
SUFFIX = {'.md', '.tsv', '.csv', '.json'}

def files():
    for entry in SEARCH:
        base = root / entry
        for f in ([base] if base.is_file() else base.rglob('*') if base.exists() else []):
            if f.is_file() and f.suffix in SUFFIX and 'vendor' not in f.parts and f.stat().st_size < 3_000_000:
                yield f

texts = {f.relative_to(root).as_posix(): f.read_text(encoding='utf-8', errors='ignore') for f in files()}

if refs_name:
    needle = refs_name.lower()
    for name, text in texts.items():
        for number, line in enumerate(text.splitlines(), 1):
            if needle in line.lower():
                print(f'{name}:{number}: {line.strip()[:170]}')
    sys.exit(0)

path = root / 'findings/fork-session-ledger.tsv'
lines = path.read_text(encoding='utf-8').splitlines()
header = [c for c in lines[0].split('\t') if c != 'skill_files']
out = ['\t'.join(header + ['skill_files'])]
for line in lines[1:]:
    cells = line.split('\t')[:len(header)]
    row = dict(zip(header, cells))
    hits = sorted(n for n, t in texts.items() if any(w.lower() in t.lower() for w in row['names'].split() if len(w) > 5))
    out.append('\t'.join(cells + [' '.join(hits)]))
path.write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')
print(len(out) - 1, 'rows')
