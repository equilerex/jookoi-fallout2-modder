#!/usr/bin/env python3
"""Build a grep-friendly TSV of the scripts of a Fallout 2 mod: number, name, kind, description, maps, area, text file, in use.

Reads, all read only, from MODDIR (the folder that holds scripts/, MAPS/, proto/, data/, text/, for example mods/mr):
  scripts/scripts.lst        number = line number (from 1), name, description (the comment), local_vars
  MAPS/*.map, proto/*/*.pro  which maps and prototypes use each script (via script_refs.py in this folder)
  data/MAPS.TXT, data/city.txt   map file name -> map lookup name -> area name
  text/<language>/dialog/    <name>.msg of the script, if it exists
  scripts/*.int              compiled scripts that scripts.lst does not list (global scripts gl*.int and others)

Rows: every scripts.lst line after --vanilla-lines (the lines the mod appended), and every earlier line
that the mod ships a compiled .int for. Unlisted .int files follow with an empty number.

kind: critter, item (also scenery: the map record type is the same), scenery (from a prototype),
map (map script), spatial, global (gl*.int), unknown (no map or prototype uses it), or several joined by +.
in_use: yes when a map or prototype of MODDIR refers to it, or when it is a global script.
Scripts made at run time (create_object_sid with an explicit number) are not seen.

Usage: build_mod_script_table.py MODDIR --out FILE.tsv [--vanilla-lines N] [--language english]
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import script_refs  # noqa: E402

COLUMNS = ["number", "name", "kind", "description", "maps", "area", "text_file", "in_use", "local_vars", "origin"]


def find_dir(root, name):
    for p in root.iterdir():
        if p.is_dir() and p.name.lower() == name.lower():
            return p
    return None


def read_text(path):
    return Path(path).read_bytes().decode("latin-1")


def read_sections(path, header):
    """INI-like file with [Header NN] sections. Returns [(title, {key: value})]."""
    out, cur = [], None
    for raw in read_text(path).splitlines():
        line = raw.split(";")[0].strip()
        m = re.match(r"\[(%s[^\]]*)\]" % header, line)
        if m:
            cur = {}
            out.append((m.group(1), cur))
        elif cur is not None and "=" in line:
            k, v = line.split("=", 1)
            cur.setdefault(k.strip().lower(), v.strip())
    return out


def map_areas(data_dir):
    """map file base name (lower case) -> list of area names that have an entrance to it."""
    lookup_to_file = {}
    for _, sec in read_sections(data_dir / "MAPS.TXT", "Map"):
        if "lookup_name" in sec and "map_name" in sec:
            lookup_to_file[sec["lookup_name"].lower()] = sec["map_name"].lower()
    result = {}
    for _, sec in read_sections(data_dir / "city.txt", "Area"):
        area = sec.get("area_name", "")
        for key, val in sec.items():
            if key.startswith("entrance_"):
                parts = [p.strip() for p in val.split(",")]
                if len(parts) >= 4:
                    f = lookup_to_file.get(parts[3].lower())
                    if f:
                        names = result.setdefault(f, [])
                        if area not in names:
                            names.append(area)
    return result


def lst_rows(path):
    rows = []
    for number, raw in enumerate(read_text(path).splitlines(), 1):
        m = re.match(r"\s*([^\s;]+?)(?:\.int)?\s*(?:;(.*))?$", raw, re.I)
        name, rest = (m.group(1), m.group(2) or "") if m else (raw.strip(), "")
        lv = re.search(r"local_vars\s*=\s*(-?\d+)", rest)
        rows.append((number, name, rest.split("#")[0].strip(), int(lv.group(1)) if lv else 0))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("moddir", help="folder with scripts/, MAPS/, proto/, data/, text/")
    ap.add_argument("--out", required=True, help="TSV file to write")
    ap.add_argument("--vanilla-lines", type=int, default=0,
                    help="number of lines at the top of scripts.lst that come from the base game (later lines are always listed)")
    ap.add_argument("--language", default="english")
    a = ap.parse_args()
    root = Path(a.moddir)
    scripts_dir, maps_dir, proto_dir = find_dir(root, "scripts"), find_dir(root, "MAPS"), find_dir(root, "proto")
    data_dir = find_dir(root, "data")
    if not scripts_dir or not (scripts_dir / "scripts.lst").is_file():
        sys.exit("no scripts/scripts.lst under %s" % root)
    lst = lst_rows(scripts_dir / "scripts.lst")
    compiled = {p.stem.lower(): p.stem for p in scripts_dir.glob("*.[iI][nN][tT]")}

    uses = {number: {"maps": set(), "kinds": set()} for number, _, _, _ in lst}
    problems = []
    if maps_dir:
        for mp in sorted(maps_dir.glob("*.[mM][aA][pP]")):
            try:
                for kind, idx in script_refs.live_refs(mp):
                    if 0 <= idx < len(lst):
                        u = uses[idx + 1]
                        u["maps"].add(mp.stem)
                        u["kinds"].add(kind)
            except Exception as exc:  # keep going, report at the end
                problems.append("%s: %s" % (mp.name, exc))
    proto_kind = {"items": "item", "critters": "critter", "scenery": "scenery", "walls": "scenery"}
    proto_hits = {}
    if proto_dir:
        for sub, kind in proto_kind.items():
            sd = find_dir(proto_dir, sub)
            if not sd:
                continue
            for pp in sorted(sd.glob("*.[pP][rR][oO]")):
                try:
                    r = script_refs.parse_pro_sid(pp)
                except Exception as exc:
                    problems.append("%s: %s" % (pp.name, exc))
                    continue
                if r:
                    idx = (r[1] & 0xFFFF) - 1
                    if 0 <= idx < len(lst):
                        proto_hits.setdefault(idx + 1, set()).add(kind)

    areas = map_areas(data_dir) if data_dir else {}
    msg_files = {}
    text_dir = find_dir(root, "text")
    lang_dir = find_dir(text_dir, a.language) if text_dir else None
    dialog_dir = find_dir(lang_dir, "dialog") if lang_dir else None
    if dialog_dir:
        msg_files = {p.stem.lower(): p.name for p in dialog_dir.iterdir() if p.suffix.lower() == ".msg"}

    type_names = {"system": "map", "spatial": "spatial", "item": "item", "critter": "critter"}

    def kind_of(name, number):
        kinds = {type_names.get(k, "unknown") for k in uses[number]["kinds"]}
        protos = proto_hits.get(number, set())
        if "item" in kinds and "scenery" in protos and "item" not in protos:
            kinds.discard("item")
            kinds.add("scenery")
        if not kinds:
            kinds = set(protos)
        if not kinds:
            return "unknown"
        return "+".join(sorted(kinds))

    lines = ["\t".join(COLUMNS)]
    for number, name, desc, lv in lst:
        mod_made = number > a.vanilla_lines
        if not mod_made and name.lower() not in compiled:
            continue
        u = uses[number]
        map_names = sorted(u["maps"], key=str.lower)
        area_list = []
        for m in map_names:
            for ar in areas.get(m.lower(), []):
                if ar not in area_list:
                    area_list.append(ar)
        lines.append("\t".join([
            str(number), name, kind_of(name, number), desc.replace("\t", " "), ",".join(map_names),
            "|".join(area_list), msg_files.get(name.lower(), ""),
            "yes" if (u["maps"] or proto_hits.get(number)) else "no", str(lv),
            "mod" if mod_made else "base-game name, mod ships its own .int"]))
    listed = {n.lower() for _, n, _, _ in lst}
    for low, stem in sorted(compiled.items()):
        if low in listed:
            continue
        is_global = low.startswith("gl")
        lines.append("\t".join(["", stem, "global" if is_global else "unknown", "", "", "", msg_files.get(low, ""),
                                "yes" if is_global else "no", "", "mod, not in scripts.lst"]))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("rows %d, problems %d" % (len(lines) - 1, len(problems)))
    for p in problems[:10]:
        print("problem:", p)


if __name__ == "__main__":
    main()
