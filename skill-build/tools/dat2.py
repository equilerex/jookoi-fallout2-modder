#!/usr/bin/env python3
"""dat2.py: read-only reader for Fallout 2 .dat archives (DAT2 format, e.g. master.dat, patch000.dat).

  dat2.py list ARCHIVE [--match GLOB] [--long]       list entries (names use / in the output)
  dat2.py extract ARCHIVE --out DIR [--match GLOB]   extract matching entries under DIR
  dat2.py cat ARCHIVE NAME                           write one entry to stdout (bytes)
  dat2.py check ARCHIVE NAME [NAME ...]              exit 0 only when every name exists

Names are matched case-insensitively and may use / or \\. Several archives can be given as
ARCHIVE1,ARCHIVE2 in the order the game searches them (the first one that has the name wins).
Layout: the last 8 bytes are tree size and archive size, the directory sits before them,
entries are name, compressed flag, real size, packed size, offset. Compression is zlib.
The archive is never modified. Extract only into a work folder, never into a repository:
the contents of the game's archives are copyrighted. Python standard library only.
"""
import argparse
import fnmatch
import struct
import sys
import zlib
from pathlib import Path


class DatArchive:
    def __init__(self, path):
        self.path = Path(path)
        self.fh = open(self.path, "rb")
        self.fh.seek(0, 2)
        size = self.fh.tell()
        if size < 16:
            raise ValueError("%s: too small for a DAT2 archive" % path)
        self.fh.seek(size - 8)
        tree_size, data_size = struct.unpack("<II", self.fh.read(8))
        if data_size != size:
            raise ValueError("%s: size field %d does not match file size %d (not DAT2?)" % (path, data_size, size))
        dir_start = size - 8 - tree_size
        self.fh.seek(dir_start)
        count = struct.unpack("<I", self.fh.read(4))[0]
        blob = self.fh.read(tree_size - 4)
        self.entries = {}
        pos = 0
        for _ in range(count):
            n = struct.unpack_from("<I", blob, pos)[0]
            pos += 4
            name = blob[pos:pos + n].decode("latin-1")
            pos += n
            comp, real, packed, off = struct.unpack_from("<BIII", blob, pos)
            pos += 13
            self.entries[name.replace("\\", "/").lower()] = (name.replace("\\", "/"), comp, real, packed, off)

    def names(self):
        return [v[0] for v in self.entries.values()]

    def has(self, name):
        return name.replace("\\", "/").lower() in self.entries

    def read(self, name):
        _n, comp, real, packed, off = self.entries[name.replace("\\", "/").lower()]
        self.fh.seek(off)
        raw = self.fh.read(packed)
        return zlib.decompress(raw) if comp else raw

    def close(self):
        self.fh.close()


def open_all(spec):
    return [DatArchive(p) for p in spec.split(",") if p]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("list", "extract"):
        s = sub.add_parser(c)
        s.add_argument("archive")
        s.add_argument("--match", default="*", help="glob on the full path, case-insensitive (default *)")
        if c == "list":
            s.add_argument("--long", action="store_true")
        else:
            s.add_argument("--out", required=True)
    s = sub.add_parser("cat")
    s.add_argument("archive")
    s.add_argument("name")
    s = sub.add_parser("check")
    s.add_argument("archive")
    s.add_argument("names", nargs="+")
    a = ap.parse_args()
    arcs = open_all(a.archive)
    if a.cmd in ("list", "extract"):
        seen = set()
        pat = a.match.lower()
        for ar in arcs:
            for key, (name, comp, real, packed, off) in sorted(ar.entries.items()):
                if key in seen or not fnmatch.fnmatch(key, pat):
                    continue
                seen.add(key)
                if a.cmd == "list":
                    print("%s\t%d\t%s" % (name, real, ar.path.name) if a.long else name)
                else:
                    dest = Path(a.out) / name
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(ar.read(name))
    elif a.cmd == "cat":
        for ar in arcs:
            if ar.has(a.name):
                sys.stdout.buffer.write(ar.read(a.name))
                return
        sys.exit("not found: %s" % a.name)
    else:
        missing = [n for n in a.names if not any(ar.has(n) for ar in arcs)]
        for n in missing:
            print("missing: %s" % n)
        sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
