#!/usr/bin/env python3
"""script_refs.py: which scripts.lst entries are used by the maps and prototypes of a Fallout 2 mod.

  script_refs.py MODDIR [--lst scripts/scripts.lst] [--tsv OUT.tsv] [--json]

MODDIR is the folder that holds MAPS/, proto/ and scripts/ (for example mods/mr). It reads:
  - every MAPS/*.map: the header script index and the five script lists (the records of every
    script instance placed on the map, including the ones attached to objects)
  - every proto/{items,critters,scenery,walls}/*.pro: the script id field
It prints, per scripts.lst entry, how many maps and prototypes use it, and lists compiled scripts
that no map or prototype uses. What it cannot see: scripts created at run time (create_object_sid,
set_script), scripts of maps stored in an archive and not in MODDIR, and the vanilla maps and
prototypes in master.dat. A script unused here can still be used from there, so "unused" means
"not referenced by the files in MODDIR".
Formats (big-endian): fallout2-docs pages map.md, pro.md, scripts_lst.md. Read only. Python
standard library only.
"""
import argparse
import json
import struct
import sys
from pathlib import Path

TYPES = ["system", "spatial", "timed", "item", "critter"]


def parse_lst(path):
    out = []
    for line in Path(path).read_bytes().decode("latin-1").splitlines():
        base = line.split(".int")[0].split(";")[0].strip() if ".int" in line.lower() else line.split()[0] if line.split() else ""
        low = line.lower().find(".int")
        base = line[:low] if low >= 0 else base
        lv = 0
        if "#" in line and "local_vars=" in line:
            tail = line.split("local_vars=", 1)[1]
            digits = "".join(c for c in tail if c.isdigit() or c == "-")
            lv = int(digits) if digits.lstrip("-").isdigit() else 0
        out.append((base.strip(), lv))
    return out


def live_refs(path):
    """Script references of one map: [(script type, scripts.lst index)] for the live records.

    Every extent holds 16 slots, then the live count of the extent and a pointer slot. The size
    of a slot depends on the type in its own sid (spatial 18 ints, timed 17, others 16), and an
    unused slot holds the fill value 0xCCCCCCCC, so it is read with the default size of 16."""
    d = Path(path).read_bytes()
    u = lambda o: struct.unpack_from(">i", d, o)[0]
    version = u(0)
    if version not in (19, 20):
        raise ValueError("map version %d" % version)
    local_vars, header_script, flags, global_vars = u(0x20), u(0x24), u(0x28), u(0x30)
    o = 0xEC + 4 * (global_vars + local_vars)
    for bit in (2, 4, 8):
        if not flags & bit:
            o += 40000
    refs = []
    if header_script > 0:
        refs.append(("system", header_script - 1))
    for t in range(5):
        count = u(o)
        o += 4
        remaining = count
        while remaining > 0:
            n = min(16, remaining)
            for s in range(16):
                sid = struct.unpack_from(">I", d, o)[0]
                kind = sid >> 24
                size = {1: 18, 2: 17}.get(kind, 16)
                extra = {1: 2, 2: 1}.get(kind, 0)
                if s < n:
                    refs.append((TYPES[kind] if kind < 5 else "?", u(o + 4 * (3 + extra))))
                o += 4 * size
            o += 8
            remaining -= n
    return refs


def parse_pro_sid(path):
    d = Path(path).read_bytes()
    if len(d) < 0x20:
        return None
    sid = struct.unpack_from(">I", d, 0x1C)[0]
    pid = struct.unpack_from(">I", d, 0)[0]
    if sid == 0xFFFFFFFF:
        return None
    return pid, sid


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("moddir")
    ap.add_argument("--lst")
    ap.add_argument("--tsv")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = Path(a.moddir)
    lst_path = Path(a.lst) if a.lst else root / "scripts" / "scripts.lst"
    lst = parse_lst(lst_path)
    use = {i: {"maps": set(), "protos": set(), "kinds": set()} for i in range(len(lst))}
    bad_index = []
    problems = []
    maps_dir = next((p for p in root.iterdir() if p.is_dir() and p.name.lower() == "maps"), None)
    for mp in sorted(maps_dir.glob("*.[mM][aA][pP]")) if maps_dir else []:
        try:
            for kind, idx in live_refs(mp):
                if 0 <= idx < len(lst):
                    use[idx]["maps"].add(mp.name)
                    use[idx]["kinds"].add(kind)
                else:
                    bad_index.append((mp.name, kind, idx))
        except Exception as exc:
            problems.append("%s: %s" % (mp.name, exc))
    proto_dir = next((p for p in root.iterdir() if p.is_dir() and p.name.lower() == "proto"), None)
    if proto_dir:
        for sub in ("items", "critters", "scenery", "walls"):
            sd = proto_dir / sub
            if not sd.is_dir():
                continue
            for pp in sorted(sd.glob("*.[pP][rR][oO]")):
                try:
                    r = parse_pro_sid(pp)
                except Exception as exc:
                    problems.append("%s: %s" % (pp.name, exc))
                    continue
                if r:
                    pid, sid = r
                    idx = sid & 0xFFFF
                    if idx - 1 < len(lst) and idx >= 1:
                        use[idx - 1]["protos"].add("%s/%s" % (sub, pp.name))
                        use[idx - 1]["kinds"].add("proto")
                    else:
                        bad_index.append((pp.name, "proto", sid))
    sd = root / "scripts"
    compiled = {p.stem.lower() for p in sd.glob("*.int")} if sd.is_dir() else set()
    rows = []
    for i, (name, lv) in enumerate(lst):
        u = use[i]
        rows.append({"index": i, "line": i + 1, "name": name, "local_vars": lv, "maps": len(u["maps"]), "protos": len(u["protos"]),
                     "compiled_in_mod": name.lower() in compiled, "kinds": sorted(u["kinds"]),
                     "map_names": sorted(u["maps"])[:6]})
    in_lst = {n.lower() for n, _ in lst}
    unlisted = sorted(c for c in compiled if c not in in_lst)
    if a.tsv:
        with open(a.tsv, "w", encoding="utf-8", newline="") as fh:
            fh.write("index\tline\tname\tlocal_vars\tmaps\tprotos\tcompiled_in_mod\tkinds\tmap_names\n")
            for r in rows:
                fh.write("%d\t%d\t%s\t%d\t%d\t%d\t%s\t%s\t%s\n" % (r["index"], r["line"], r["name"], r["local_vars"], r["maps"], r["protos"],
                                                                   "yes" if r["compiled_in_mod"] else "no", ",".join(r["kinds"]), ",".join(r["map_names"])))
    summary = {"lst_entries": len(lst), "maps_read": sum(1 for r in rows if r["maps"]), "problems": problems,
               "bad_index": bad_index[:50], "compiled_not_in_lst": unlisted,
               "compiled_listed_unused": [r["name"] for r in rows if r["compiled_in_mod"] and not r["maps"] and not r["protos"]]}
    if a.json or not a.tsv:
        print(json.dumps(summary, indent=1))
    else:
        print("entries %d, compiled but unlisted %d, compiled+listed but unreferenced in MODDIR %d, problems %d" % (
            len(lst), len(unlisted), len(summary["compiled_listed_unused"]), len(problems)))


if __name__ == "__main__":
    main()
