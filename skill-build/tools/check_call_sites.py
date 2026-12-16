#!/usr/bin/env python3
"""Show what the RMOBJ_* constants are: return addresses of calls in fallout2.exe.

sfall passes the return address of the call to item_remove_mult_ as arg3 of
HOOK_REMOVEINVENOBJ. This reads the original executable (read only) and checks
that the bytes before each constant are a call to that function, and whether
the CE enum holds the same number. It then lists every call to that function,
so call sites without a constant show up too.

A number in the CE enum does not prove that CE sends it for the same event.
That needs reading the CE callers.
"""

import argparse
import re
import struct
from pathlib import Path

ITEM_REMOVE_MULT = 0x477490


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exe", type=Path, help="original fallout2.exe, read only")
    parser.add_argument("header", type=Path, help="sfall define_extra.h")
    parser.add_argument("ce_header", type=Path, help="CE sfall_script_hooks.h")
    args = parser.parse_args()

    data = args.exe.read_bytes()
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    section_count = struct.unpack_from("<H", data, pe + 6)[0]
    optional_size = struct.unpack_from("<H", data, pe + 20)[0]
    image_base = struct.unpack_from("<I", data, pe + 52)[0]
    sections = [
        struct.unpack_from("<8sIIII", data, pe + 24 + optional_size + 40 * i)
        for i in range(section_count)
    ]

    def file_offset(address: int):
        relative = address - image_base
        for _, _, start, raw_size, raw_offset in sections:
            if start <= relative < start + raw_size:
                return relative - start + raw_offset
        return None

    header = args.header.read_text(encoding="latin-1")
    constants = {
        name: int(value)
        for name, value in re.findall(r"^#define (RMOBJ_\w+)\s+(\d+)", header, re.M)
    }
    ce_values = set(map(int, re.findall(r"= (\d{7}),", args.ce_header.read_text(encoding="utf-8"))))
    if not constants:
        print("no RMOBJ_ constants found")
        return 1

    wrong = 0
    for name, value in sorted(constants.items(), key=lambda pair: pair[1]):
        offset = file_offset(value)
        target = None
        if offset is not None and offset >= 5 and data[offset - 5] == 0xE8:
            target = value + struct.unpack_from("<i", data, offset - 4)[0]
        ok = target == ITEM_REMOVE_MULT
        wrong += not ok
        print(f"{name:28}{value:9} 0x{value:X} {'call' if ok else 'NOT A CALL'} CE:{'yes' if value in ce_values else 'no'}")
    print(f"{len(constants)} constants, {wrong} not a return address")

    names = {value: name for name, value in constants.items()}
    callers = []
    for section, (_, _, start, raw_size, raw_offset) in enumerate(sections):
        flags = struct.unpack_from("<I", data, pe + 24 + optional_size + 40 * section + 36)[0]
        if not flags & 0x20000000:  # not executable
            continue
        for offset in range(raw_offset, min(raw_offset + raw_size, len(data)) - 4):
            if data[offset] != 0xE8:
                continue
            value = image_base + start + offset - raw_offset + 5
            if value + struct.unpack_from("<i", data, offset + 1)[0] == ITEM_REMOVE_MULT:
                callers.append(value)
    print("\ncalls without an active constant:")
    for value in callers:
        if value not in names:
            print(f"{value:9} 0x{value:X}")
    print(f"{len(callers)} calls in total")
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
