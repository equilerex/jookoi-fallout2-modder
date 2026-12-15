"""Count text ids used more than once, with a reader that works like the engine and shares no code with msg_lint.py."""
import collections
import glob
import os
import sys

if len(sys.argv) != 2:
    sys.exit("usage: duplicate_text_ids.py <mod folder>")
MOD = sys.argv[1].replace("\\", "/").rstrip("/") + "/"


def entries(text):
    position, found = 0, []

    def field(i):
        while i < len(text) and text[i] != "{":
            if text[i] == "}":
                return None, i
            i += 1
        if i >= len(text):
            return None, len(text)
        end = text.find("}", i + 1)
        return (None, i) if end < 0 else (text[i + 1:end].replace("\n", ""), end + 1)

    while True:
        triple = []
        for _ in range(3):
            value, position = field(position)
            if value is None:
                return found, bool(triple) or position < len(text)
            triple.append(value)
        found.append((triple[0], triple[2]))


total, files, seen = 0, {}, set()
for path in sorted(glob.glob(MOD + "**/*", recursive=True)):
    real = os.path.realpath(path).lower()
    if not real.endswith(".msg") or real in seen:
        continue
    seen.add(real)
    with open(path, encoding="latin-1") as handle:
        rows, stopped = entries(handle.read())
    by_id = collections.defaultdict(list)
    short = path[len(MOD):].replace("\\", "/")
    for number, text in rows:
        try:
            by_id[int(number)].append(text)
        except ValueError:
            print("id is not a number:", short, repr(number[:40]))
    repeated = {k: v for k, v in by_id.items() if len(v) > 1}
    if repeated:
        files[short] = (len(repeated), sum(len(set(v)) == 1 for v in repeated.values()))
        total += len(repeated)
    if stopped:
        print("reading stops early:", short, "after id", rows[-1][0] if rows else None)
print("ids used more than once:", total, "in files:", len(files))
for name, (count, same) in files.items():
    print(f"  {name}: {count}, of these with identical text: {same}")
