#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["PyYAML"]
# ///
"""Generate api-index.tsv and macro-index.tsv for the jookoi-fallout2-modder skill.

Usage:  uv run skill-build/ce_matrix.py <workspace-root> [--check]

<workspace-root> is the folder holding the source clones (fallout2-ce, sfall,
sslc, sfall_script_editor, fallout2-docs, fallout2-re, fo2-mutantsrising,
_research). Output paths come from this script's own location:
  <repo>/.agents/skills/jookoi-fallout2-modder/assets/{api-index,macro-index}.tsv
Hand decisions live in <repo>/skill-build/matrix_overrides.csv.

Only facts (names, numbers, arity, short notes) are written. No source text is copied.
"""
import csv
import collections
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ASSETS = os.path.join(REPO, ".agents", "skills", "jookoi-fallout2-modder", "assets")
OVERRIDES = os.path.join(HERE, "matrix_overrides.csv")
CE_DIR = "jookoi-fallout2-ce-forked"

COLUMNS = ["name", "kind", "opcode", "args", "sfall", "ce", "dual", "alternative", "note", "source"]
KIND_ORDER = {"vanilla": 0, "sfall opcode": 1, "metarule": 2, "macro": 3, "hook": 4}
SFALL_FIRST = 0x8156  # first sfall opcode


def read(path):
    with open(path, encoding="utf-8", errors="replace", newline="") as handle:
        return handle.read().replace("\r\n", "\n")


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


# --------------------------------------------------------------------------- sslc (vanilla names)

def parse_sslc(root):
    d = os.path.join(root, "sslc")
    enum, cur = {}, 0
    for fname in ("opcodes.h", "oplib.h", "opextra.h"):
        text = strip_comments(read(os.path.join(d, fname)))
        lines, stack = [], []
        for line in text.split("\n"):
            s = line.strip()
            if s.startswith("#if"):
                stack.append(True if s.startswith(("#ifndef", "#ifdef")) else ("==" in s and "2" in s))
                continue
            if s.startswith("#else"):
                stack[-1] = not stack[-1]
                continue
            if s.startswith("#endif"):
                if stack:
                    stack.pop()
                continue
            if s.startswith("#"):
                continue
            if all(stack):
                lines.append(line)
        for m in re.finditer(r"enum\s*\{(.*?)\}", "\n".join(lines), re.S):
            for entry in m.group(1).split(","):
                entry = entry.strip()
                if not entry:
                    continue
                if "=" in entry:
                    name, val = [x.strip() for x in entry.split("=")]
                    cur = 0x8000 if val == "O_OPERATOR" else enum[val] if val in enum else int(val, 0)
                else:
                    name = entry
                    cur += 1
                enum[name] = cur
    names = {}  # name -> (opcode, file, line)
    arity = {}
    for fname in sorted(os.listdir(d)):
        if not fname.endswith(".c"):
            continue
        text = read(os.path.join(d, fname))
        for m in re.finditer(r'^\s*lexAddToken\(\s*(\w+)\s*,\s*"([^"]+)"', text, re.M):
            token, name = m.group(1), m.group(2)
            op = enum.get("O_" + token[2:])
            if op is not None:  # later registration wins (non-backward-compat branch)
                names[name] = (op, "sslc/" + fname, line_of(text, m.start()))
        for m in re.finditer(r"\b(?:PARSE|PARSEEXP)\(\s*(\w+)\s*,\s*(\d+)\s*\)", text):
            op = enum.get("O_" + m.group(1))
            if op is not None:
                arity.setdefault(op, int(m.group(2)))
        if fname == "extra.c":
            for m in re.finditer(r'SFALL(?:EXPRSTMT|EXPR|STMTPROC|STMT)\(\s*"?(\w+)"?\s*,\s*(\w+)\s*,\s*(\d+)', text):
                op = enum.get("O_" + m.group(2))
                if op is not None and m.group(1) != "0":
                    names.setdefault(m.group(1), (op, "sslc/extra.c", line_of(text, m.start())))
                    arity.setdefault(op, int(m.group(3)))
    return enum, names, arity


def parse_script_editor_signatures(root):
    path = os.path.join(root, "sfall_script_editor", "ScriptEditor", "opcodes.txt")
    sigs = {}
    for line in read(path).split("\n"):
        if line.startswith("// SFALL OPCODES"):
            break
        m = re.match(r"^\s*([A-Za-z_|][\w| ]*?)\s+(\w+)\s*(\(([^)]*)\))?\s*(?:-|$)", line)
        if m and not line.startswith("//"):
            sigs[m.group(2).lower()] = (m.group(1).strip(), (m.group(4) or "").strip())
    return sigs


def parse_docs_int_table(root):
    text = read(os.path.join(root, "fallout2-docs", "content", "pages", "int.md"))
    table = {}
    for m in re.finditer(r"^\| `0x([0-9A-Fa-f]{4})` \| `([^`]+)` \|", text, re.M):
        if not re.match(r"op[A-Z]", m.group(2)):  # lib rows list handler names, only game-operation rows list script names
            table[int(m.group(1), 16)] = m.group(2)
    return table


# --------------------------------------------------------------------------- CE opcodes

def parse_ce_opcodes(root):
    src = os.path.join(root, CE_DIR, "src")
    ih = read(os.path.join(src, "interpreter.h"))
    enum = {n: int(v, 16) for n, v in re.findall(r"(OPCODE_\w+)\s*=\s*(0x[0-9A-Fa-f]+)", ih)}
    regs = {}
    funcs = {}  # handler name -> (file, line, body, leading comment)
    for fname in sorted(os.listdir(src)):
        if not fname.endswith(".cc"):
            continue
        text = read(os.path.join(src, fname))
        if fname in ("interpreter.cc", "interpreter_lib.cc", "interpreter_extra.cc", "sfall_opcodes.cc"):
            for m in re.finditer(r"^([^\n]*?)interpreterRegisterOpcode\(\s*(\w+)\s*,\s*(\w+)\s*\)", text, re.M):
                if "//" in m.group(1):
                    continue
                key = m.group(2)
                op = enum[key] if key in enum else int(key, 16)
                regs[op] = (m.group(3), fname, line_of(text, m.start()))
        for m in re.finditer(r"(?m)^(?:static\s+)?(?:inline\s+)?void\s+(\w+)\s*\(\s*Program\*\s*\w*\s*\)\s*\n?\{", text):
            i, depth = m.end(), 1
            while depth and i < len(text):
                depth += (text[i] == "{") - (text[i] == "}")
                i += 1
            before = text[max(0, m.start() - 400):m.start()].split("\n")[-4:]
            lead = " ".join(l for l in before if l.strip().startswith("//"))
            funcs.setdefault(m.group(1), (fname, line_of(text, m.start()), text[m.end():i - 1], lead))
    # commented-out sfall opcodes (not implemented) with CE remarks
    text = read(os.path.join(src, "sfall_opcodes.cc"))
    absent = {}
    init_line = line_of(text, text.index("void sfallOpcodesInit"))
    for m in re.finditer(r"^\s*//\s*(\^)?\s*(0x[0-9A-Fa-f]{4})\s*-\s*([^\n]*)", text, re.M):
        absent.setdefault(int(m.group(2), 16), (line_of(text, m.start()), bool(m.group(1)), m.group(3)))
    return regs, funcs, absent, init_line


def handler_status(handler, funcs):
    """Auto status from handler body. Returns (status, why) with status in yes/stub/None."""
    info = funcs.get(handler)
    if not info:
        return "yes", ""
    fname, line, body, lead = info
    if re.search(r"not implemented", body, re.I):
        return "stub", "handler only prints a not-implemented error"
    if re.search(r"SCRIPT_ERROR_NOT_IMPLEMENTED", body, re.I):
        return "stub", "handler reports not implemented and returns a fixed result"
    if re.search(r"always returns|stubbed|does nothing|no-op", lead + " " + " ".join(re.findall(r"//[^\n]*", body)), re.I):
        return "stub", "handler is a stub (comment in CE source says it does nothing or returns a fixed value)"
    code = re.sub(r"//[^\n]*", "", body)
    stm = [s.strip() for s in code.split(";") if s.strip()]
    rest = []
    for s in stm:
        t = re.sub(r"programStackPop\w*(<[^>]*>)?\(\s*\w*\s*\)", "", s)
        if re.search(r"\w\s*\(", t) and not t.startswith("(void)"):
            rest.append(s)
    if not rest:
        return "empty", "handler body is empty"
    return "yes", ""


# --------------------------------------------------------------------------- metarules

def parse_ce_metarules(root):
    text = read(os.path.join(root, CE_DIR, "src", "sfall_metarules.cc"))
    active, commented = {}, {}
    for m in re.finditer(r'^\s*\{ ?"(\w+)", (\w+), (\d+), (\d+)', text, re.M):
        active[m.group(1)] = (int(m.group(3)), int(m.group(4)), line_of(text, m.start()), m.group(2))
    for m in re.finditer(r'^\s*//\s*\{ ?"(\w+)",\s*(\w+),\s*(\d+),\s*(\d+)', text, re.M):
        commented[m.group(1)] = (int(m.group(3)), int(m.group(4)), line_of(text, m.start()), m.group(2))
    return active, commented


def parse_sfall_metarules(root):
    path = os.path.join(root, "sfall", "sfall", "Modules", "Scripting", "Handlers", "Metarule.cpp")
    text = read(path)
    table = {}
    for m in re.finditer(r'^\s*\{"(\w+)",\s*(\w+),\s*(\d+),\s*(\d+)', text, re.M):
        table[m.group(1)] = (int(m.group(3)), int(m.group(4)), line_of(text, m.start()))
    return table


# --------------------------------------------------------------------------- sfall yml, headers, hooks

class LineLoader(yaml.SafeLoader):
    pass


def _construct_mapping(loader, node):
    mapping = yaml.SafeLoader.construct_mapping(loader, node, deep=True)
    mapping["__line__"] = node.start_mark.line + 1
    return mapping


LineLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


def parse_functions_yml(root):
    data = yaml.load(read(os.path.join(root, "sfall", "artifacts", "scripting", "functions.yml")), Loader=LineLoader)
    items = []
    for category in data:
        for item in category.get("items", []) or []:
            item["__category__"] = category["name"]
            items.append(item)
    return items


def parse_opcode_list(root):
    out = {}
    path = os.path.join(root, "sfall", "artifacts", "scripting", "sfall opcode list.txt")
    for n, line in enumerate(read(path).split("\n"), 1):
        m = re.match(r"\s*\*?\s*(0x[0-9A-Fa-f]+)\s*-\s*(.*)", line)
        if m:
            out[int(m.group(1), 16)] = (m.group(2).strip(), n)
    return out


def parse_headers(root):
    """All #define lines of the sfall headers plus CE's ce.h. Returns list of dicts."""
    out = []
    dirs = [(os.path.join(root, "sfall", "artifacts", "scripting", "headers"), "sfall/artifacts/scripting/headers/"),
            (os.path.join(root, CE_DIR, "files"), f"{CE_DIR}/files/")]
    for directory, rel in dirs:
        for fname in sorted(os.listdir(directory)):
            if not fname.endswith(".h"):
                continue
            lines = read(os.path.join(directory, fname)).split("\n")
            i = 0
            while i < len(lines):
                line = lines[i]
                m = re.match(r"\s*#\s*define\s+(\w+)(\(([^)]*)\))?[ \t]*(.*)", line)
                start = i + 1
                if m:
                    value = m.group(4)
                    while value.rstrip().endswith("\\") and i + 1 < len(lines):
                        i += 1
                        value = value.rstrip()[:-1] + " " + lines[i].strip()
                    value = re.sub(r"/\*.*?\*/", "", value)
                    value = re.sub(r"//.*", "", value)
                    value = re.sub(r"\s+", " ", value).strip()
                    name = m.group(1)
                    if not (value == "" and name.endswith("_H")) and not (value == "" and name.startswith("_")):
                        out.append({"name": name, "params": (m.group(3) or "").strip() if m.group(2) is not None else "",
                                    "function": m.group(2) is not None, "value": value,
                                    "file": fname, "line": start, "path": rel + fname})
                i += 1
    return out


def parse_hooks(root, headers):
    hooks_yml = yaml.load(read(os.path.join(root, "sfall", "artifacts", "scripting", "hooks.yml")), Loader=LineLoader)
    numbers = {}
    for h in headers:
        if h["file"] == "sfall.h" and h["name"].startswith("HOOK_") and re.fullmatch(r"\(\d+\)", h["value"]):
            numbers[h["name"]] = (int(h["value"][1:-1]), h["line"])
    ce_enum = {}
    text = read(os.path.join(root, CE_DIR, "src", "sfall_script_hooks.h"))
    for m in re.finditer(r"^\s*(//\s*)?(HOOK_\w+)\s*=\s*(\d+)", text, re.M):
        ce_enum[m.group(2)] = (int(m.group(3)), bool(m.group(1)), line_of(text, m.start()))
    sites = {}
    srcdir = os.path.join(root, CE_DIR, "src")
    for fname in sorted(os.listdir(srcdir)):
        if not fname.endswith((".cc", ".h")) or fname in ("scan_unimplemented_opcodes.h",):
            continue
        t = read(os.path.join(srcdir, fname))
        for m in re.finditer(r"ScriptHookCall\b[^;{]{0,160}", t):
            for h in re.findall(r"\bHOOK_[A-Z0-9_]+\b", m.group(0)):
                sites.setdefault(h, (fname, line_of(t, m.start())))
    scan = read(os.path.join(srcdir, "scan_unimplemented_opcodes.h"))
    body = scan[scan.index("bool is_implemented_hook"):]
    body = body[:body.index("return false")]
    impl_scan = {int(n) for n in re.findall(r"case (\d+):", body)}
    return hooks_yml, numbers, ce_enum, sites, impl_scan


# --------------------------------------------------------------------------- compat doc

def expand_compat_name(token):
    token = token.strip().strip("`")
    if not token or " " in token:
        return []
    opts = [token]
    m = re.search(r"\{([^}]*)\}", token)
    if m:
        opts = [token.replace(m.group(0), ""), token.replace(m.group(0), m.group(1))]
    out = []
    for o in opts:
        parts = o.split("_")
        combos = [[]]
        for p in parts:
            alts = p.split("/")
            combos = [c + [a] for c in combos for a in alts]
        out += ["_".join(c) for c in combos]
    return out


def parse_compat(root, known):
    compat_path = os.path.join(root, CE_DIR, "docs", "SFALL_COMPATIBILITY.md")
    if not os.path.exists(compat_path):
        compat_path = os.path.join(root, CE_DIR, "SFALL_COMPATIBILITY.md")
    text = read(compat_path)
    start = text.index("## Opcodes / Metarules")
    end = text.index("### CE-only metarules")
    verdicts = {}  # name -> (status, group, line)
    unmatched = []
    base = text[:start].count("\n")
    for i, row in enumerate(text[start:end].split("\n")):
        if not row.startswith("|") or row.startswith("| ---") or row.startswith("| Group"):
            continue
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        group, names_cell, verdict = cells[0], cells[1], cells[2]
        names = []
        for token in re.split(r"<br>|,", names_cell):
            token = token.strip()
            if re.fullmatch(r"short|int|string", token):
                names += ["read_" + token, "write_" + token]
                continue
            names += expand_compat_name(token)
        full = []
        for n in names:
            if n.endswith("*"):
                full += [k for k in known if k.startswith(n[:-1])]
            else:
                full.append(n)
        except_names = set()
        listed = set()
        v = verdict
        lineno = base + i + 1
        if "🚫" in v or v.startswith("not implemented"):
            status = {n: "no" for n in full}
        elif v.startswith("stub"):
            stubs = {x for t in re.findall(r"`([^`]+)`", v) for x in expand_compat_name(t)}
            status = {n: ("stub" if n in stubs else "no") for n in full}
        elif v.startswith("implemented"):
            tail = v.split(":", 1)[1]
            tail = tail.replace("only", "")
            for t in re.split(r",", tail):
                for x in expand_compat_name(t.strip().split(" ")[0]):
                    if x.endswith("*"):
                        listed |= {k for k in known if k.startswith(x[:-1])}
                    else:
                        listed.add(x)
            status = {n: ("yes" if n in listed else "no") for n in full}
        elif "✅" in v:
            if "except" in v:
                tail = v.split("except", 1)[1]
                for t in re.split(r",|<br>", tail):
                    t = t.strip().strip(":").strip()
                    if t:
                        except_names |= set(expand_compat_name(t.split(" ")[0]))
            status = {n: ("no" if n in except_names else "yes") for n in full}
        else:
            continue
        for n, s in status.items():
            verdicts.setdefault(n, (s, group, lineno))
            if n not in known:
                unmatched.append(n)
    hooks = {}
    hstart = text.index("## Hooks")
    for m in re.finditer(r"^\| [^|]+\| `(HOOK_\w+)` \| ([^|]+)\|", text[hstart:], re.M):
        hooks[m.group(1)] = ("yes" if "✅" in m.group(2) else "no", text[:hstart].count("\n") + text[hstart:][:m.start()].count("\n") + 1)
    return verdicts, sorted(set(unmatched)), hooks


# --------------------------------------------------------------------------- overrides

def load_overrides():
    rows = []
    if os.path.exists(OVERRIDES):
        with open(OVERRIDES, encoding="utf-8", newline="") as handle:
            for r in csv.DictReader(handle):
                if r.get("name"):
                    rows.append(r)
    return rows


# --------------------------------------------------------------------------- build

def clean(value):
    return re.sub(r"\s+", " ", str(value if value is not None else "")).strip()


def combine(statuses):
    for s in ("no", "stub", "partial"):
        if s in statuses:
            return s
    return "yes"


def build(root):
    sslc_enum, sslc_names, sslc_arity = parse_sslc(root)
    sigs = parse_script_editor_signatures(root)
    docs_int = parse_docs_int_table(root)
    regs, funcs, absent, init_line = parse_ce_opcodes(root)
    ce_active, ce_commented = parse_ce_metarules(root)
    sf_meta = parse_sfall_metarules(root)
    yml_items = parse_functions_yml(root)
    oplist = parse_opcode_list(root)
    headers = parse_headers(root)
    hooks_yml, hook_numbers, ce_hook_enum, ce_hook_sites, scan_hooks = parse_hooks(root, headers)
    defs = collections.defaultdict(list)
    for h in headers:
        defs[h["name"]].append(h)
    proc_bodies = {}
    hdir = os.path.join(root, "sfall", "artifacts", "scripting", "headers")
    for fname in sorted(os.listdir(hdir)):
        if fname.endswith(".h"):
            body = strip_comments(read(os.path.join(hdir, fname)))
            for m in re.finditer(r"^procedure\s+(\w+)\s*\(.*?(?=^procedure\s|\Z)", body, re.M | re.S):
                proc_bodies[m.group(1)] = m.group(0)

    rows = {}      # (name, kind) -> dict
    diag = collections.defaultdict(list)  # diagnostics for --check and report

    def rel(path):
        return path

    def ce_opcode_status(op):
        if op in regs:
            handler, fname, line = regs[op]
            status, why = handler_status(handler, funcs)
            src = f"fallout2-ce/src/{fname}:{line}"
            if status == "empty":
                diag["empty_handlers"].append((op, handler, src))
                return "stub", "handler body is empty in CE (needs override review)", src
            if status == "stub":
                return "stub", why, src
            return "yes", "", src
        if op in absent:
            line, impossible, remark = absent[op]
            if re.search(r"deprecated|obsolete|do not implement|will not", remark, re.I):
                why = "CE source marks it deprecated or obsolete and does not implement it"
            elif impossible:
                why = "not registered in CE (CE source lists it as not possible or not done)"
            else:
                why = "not registered in CE"
            return "no", why, f"fallout2-ce/src/sfall_opcodes.cc:{line}"
        return "no", "not registered in CE", f"fallout2-ce/src/sfall_opcodes.cc:{init_line} (no registration)"

    def add(name, kind, **kw):
        key = (name, kind)
        row = rows.get(key)
        if row is None:
            row = {c: "" for c in COLUMNS}
            row.update(name=name, kind=kind)
            rows[key] = row
        for k, v in kw.items():
            if v not in (None, ""):
                if k in ("note",) and row[k]:
                    row[k] = row[k] + "; " + clean(v)
                elif k == "source" and row[k]:
                    row[k] = row[k] + "; " + clean(v)
                else:
                    row[k] = clean(v)
        return row

    # ---- vanilla
    vanilla_by_op = {}
    for name, (op, fl, ln) in sorted(sslc_names.items(), key=lambda kv: kv[1][0]):
        if not (0x804C <= op < SFALL_FIRST):
            continue
        vanilla_by_op.setdefault(op, []).append(name)
    for op, names in vanilla_by_op.items():
        for name in sorted({n.lower() for n in names}):
            _, fl, ln = sslc_names.get(name) or sslc_names[next(n for n in names if n.lower() == name)]
            ce, why, ce_src = ce_opcode_status(op) if op in regs else ("no", "not registered in CE", "")
            sig = sigs.get(name.lower())
            if sig:
                args = f"({sig[1]}) -> {sig[0]}"
            elif op in sslc_arity:
                args = f"({sslc_arity[op]} args)"
            else:
                args = ""
            doc_name = docs_int.get(op)
            note = why
            if doc_name and doc_name != name:
                diag["vanilla_name_mismatch"].append((hex(op), name, doc_name))
            elif op not in docs_int:
                diag["vanilla_not_in_docs"].append((hex(op), name))
            add(name, "vanilla", opcode=f"0x{op:04x}", args=args, sfall="yes", ce=ce, note=note,
                source="; ".join(x for x in (ce_src, f"{fl}:{ln}") if x))
    docs_only = [(hex(op), n) for op, n in docs_int.items() if SFALL_FIRST > op >= 0x804C and op not in vanilla_by_op]
    diag["vanilla_docs_only"] = docs_only
    diag["vanilla_ce_only"] = [(hex(op)) for op in regs if 0x804C <= op < SFALL_FIRST and op not in vanilla_by_op]

    # ---- sfall opcodes from functions.yml (+ opcode list for the two entries yml lacks)
    yml_by_name = {i["name"]: i for i in yml_items}
    name_op = {}
    for i in yml_items:
        if "opcode" in i:
            name_op[i["name"]] = i["opcode"]
    list_names = {}
    for op, (text, ln) in oplist.items():
        m = re.search(r"(\^) operator|\b(\w+)\s*\(", text)
        if m:
            list_names[op] = m.group(1) or m.group(2)
    for op, nm in list_names.items():
        if nm in yml_by_name and "opcode" not in yml_by_name[nm]:
            name_op[nm] = op
        if nm == "^" and "^" in yml_by_name:
            name_op["^"] = op
    sfall_op_names = {}
    for item in yml_items:
        nm = item["name"]
        if nm in name_op:
            op = name_op[nm]
            sfall_op_names[op] = nm
            ce, why, ce_src = ce_opcode_status(op)
            args = ""
            if "args" in item:
                parts = []
                for a in item["args"]:
                    parts.append(f"{a.get('type', '')} {a.get('name', '')}".strip() + (f"={a['default']}" if "default" in a else ""))
                args = f"({', '.join(parts)}) -> {item.get('type', '')}"
            elif "detail" in item:
                args = clean(item["detail"])
            else:
                args = f"() -> {item.get('type', '')}"
            notes = [why]
            if item.get("unsafe"):
                notes.append("sfall: needs AllowUnsafeScripting")
            if item.get("deprecated"):
                notes.append("sfall: deprecated" + (f" ({clean(item['deprecated'])})" if item["deprecated"] is not True else ""))
            src = f"{ce_src}; sfall/artifacts/scripting/functions.yml:{item['__line__']}"
            if item["name"] in ("^", "register_hook_proc_spec"):
                src += "; sfall/artifacts/scripting/sfall opcode list.txt:%d" % oplist[op][1]
            add(nm, "sfall opcode", opcode=f"0x{op:04x}", args=args, sfall="yes", ce=ce,
                note="; ".join(n for n in notes if n), source=src)
    # CE-registered sfall opcodes that yml does not know
    for op in sorted(regs):
        if op >= SFALL_FIRST and op not in sfall_op_names:
            handler, fname, line = regs[op]
            nm = (sslc_names and next((n for n, v in sslc_names.items() if v[0] == op), None)) or handler
            diag["ce_opcode_unknown_to_yml"].append((hex(op), nm))
            ce, why, ce_src = ce_opcode_status(op)
            add(nm, "sfall opcode", opcode=f"0x{op:04x}", sfall="no", ce=ce,
                note="registered in CE but absent from functions.yml and the sfall opcode list; sfall status not confirmed in docs", source=ce_src)
            diag["sfall_unconfirmed"].append(nm)

    # ---- metarules
    def metarule_arity_status(metarule, arity):
        if metarule in ce_active:
            lo, hi, line, _ = ce_active[metarule]
            src = f"fallout2-ce/src/sfall_metarules.cc:{line}"
            if arity is not None and not (lo <= arity <= hi):
                return "no", f"CE accepts {lo} to {hi} args, this form passes {arity}: CE prints an error and returns the error value", src
            return "yes", "", src
        if metarule in ce_commented:
            line = ce_commented[metarule][2]
            return "no", "metarule is commented out in the CE table (not implemented)", f"fallout2-ce/src/sfall_metarules.cc:{line}"
        return "no", "metarule is not in the CE table", "fallout2-ce/src/sfall_metarules.cc:854"

    def sfall_has_metarule(m):
        return "yes" if m in sf_meta else "no"

    macro_meta = {}
    for h in headers:
        mm = re.search(r'\bsfall_func(\d)\(\s*"(\w+)"', h["value"])
        if mm:
            macro_meta.setdefault(h["name"], (mm.group(2), int(mm.group(1)), h))
    meta_names = set(ce_active) | set(ce_commented) | set(sf_meta)
    metarule_rows_for_macro = {}
    for mname, (meta, arity, h) in sorted(macro_meta.items()):
        status, why, src = metarule_arity_status(meta, arity)
        sf = sfall_has_metarule(meta)
        sfl = f"sfall/sfall/Modules/Scripting/Handlers/Metarule.cpp:{sf_meta[meta][2]}" if meta in sf_meta else ""
        if sf == "yes" and not (sf_meta[meta][0] <= arity <= sf_meta[meta][1]):
            diag["sfall_arity_anomaly"].append((mname, meta, arity, sf_meta[meta][:2]))
        params = f"({h['params']})" if h["function"] else "()"
        row = add(mname, "metarule", opcode=f"{meta}/{arity}", args=params, sfall=sf, ce=status,
                  note=("; ".join(x for x in (f"macro for sfall_func{arity}(\"{meta}\")", why) if x)),
                  source="; ".join(x for x in (src, sfl, f"{h['path']}:{h['line']}") if x))
        metarule_rows_for_macro[mname] = row
    # raw metarule names
    for meta in sorted(meta_names | {i["metarule"] for i in yml_items if "metarule" in i}):
        if (meta, "metarule") in rows:
            # same name as a macro: widen the note with CE arity range
            continue
        lo = hi = None
        if meta in ce_active:
            lo, hi = ce_active[meta][:2]
        status, why, src = metarule_arity_status(meta, None)
        sf = sfall_has_metarule(meta)
        sfl = f"sfall/sfall/Modules/Scripting/Handlers/Metarule.cpp:{sf_meta[meta][2]}" if meta in sf_meta else ""
        yi = yml_by_name.get(meta)
        ysrc = f"sfall/artifacts/scripting/functions.yml:{yi['__line__']}" if yi else ""
        arity_txt = ""
        if meta in ce_active:
            arity_txt = f"{ce_active[meta][0]}-{ce_active[meta][1]}"
        elif meta in sf_meta:
            arity_txt = f"{sf_meta[meta][0]}-{sf_meta[meta][1]}"
        args = ""
        if yi and "args" in yi:
            args = "(" + ", ".join(f"{a.get('type', '')} {a.get('name', '')}".strip() for a in yi["args"]) + f") -> {yi.get('type', '')}"
        note = "raw metarule name, no header macro of this name: call as sfall_funcN(\"%s\", ...)" % meta
        if sf == "no" and status == "yes":
            note += "; CE-only (not in sfall metarule table)"
        add(meta, "metarule", opcode=f"{meta}/{arity_txt}" if arity_txt else f"{meta}/*", args=args, sfall=sf, ce=status,
            note="; ".join(x for x in (note, why) if x), source="; ".join(x for x in (src, sfl, ysrc) if x))
    # header macro whose name equals a raw metarule: add its CE range to note (kept simple)
    # ---- other macros listed in yml (library macros, dispatchers, opcode wrappers)
    def resolve_macro(name, seen=()):
        """Return (list of (dep_name, dep_kind)) for the identifiers in the macro body that are index rows."""
        deps = []
        for h in defs.get(name, []):
            for ident in set(re.findall(r"[A-Za-z_]\w*", h["value"])):
                if ident == name or ident in seen:
                    continue
                for kind in ("metarule", "sfall opcode", "vanilla", "macro"):
                    if (ident, kind) in rows:
                        deps.append((ident, kind))
                        break
                else:
                    if ident in defs and ident != name and any(d["value"] for d in defs[ident]):
                        deps += resolve_macro(ident, seen + (name,))
                    elif ident in proc_bodies and ident not in seen:
                        for sub in set(re.findall(r"[A-Za-z_]\w*", proc_bodies[ident])):
                            for kind in ("metarule", "sfall opcode", "vanilla", "macro"):
                                if sub != ident and (sub, kind) in rows:
                                    deps.append((sub, kind))
                                    break
        return deps

    pending = []
    for item in yml_items:
        nm = item["name"]
        if any((nm, k) in rows for k in ("sfall opcode", "metarule")):
            continue
        pending.append(item)
    unresolved = []
    for item in pending:
        nm = item["name"]
        hs = defs.get(nm, [])
        if hs:
            deps = resolve_macro(nm)
            h = hs[0]
            status = combine([rows[d]["ce"] for d in deps]) if deps else None
            if status is None:
                unresolved.append(nm)
                continue
            add(nm, "macro", opcode="", args=f"({h['params']})" if h["function"] else "()", sfall="yes", ce=status,
                note="header macro built on: " + ", ".join(sorted({d[0] for d in deps})),
                source=f"{h['path']}:{h['line']}; sfall/artifacts/scripting/functions.yml:{item['__line__']}")
        else:
            unresolved.append(nm)
    for nm in unresolved:
        item = yml_by_name[nm]
        add(nm, "sfall opcode", sfall="no", ce="no",
            note="listed in functions.yml but has no opcode, metarule or header macro; cannot be called as written [unverified: probably a doc typo]",
            source=f"sfall/artifacts/scripting/functions.yml:{item['__line__']}")
        diag["yml_unresolvable"].append(nm)
    # remaining header macros that wrap an opcode row and are not in yml (sfall.h only)
    # (kept out: they appear in macro-index.tsv)

    # ---- hooks
    for hk in hooks_yml:
        if not hk.get("id"):
            continue
        hid = hk.get("id") or "HOOK_" + re.sub(r"\W", "", hk["name"]).upper()
        num = hook_numbers.get(hid)
        if num is None:
            diag["hook_no_number"].append(hid)
            continue
        number, hline = num
        enum_info = ce_hook_enum.get(hid)
        if enum_info and enum_info[0] != number:
            diag["hook_number_mismatch"].append((hid, number, enum_info[0]))
        site = ce_hook_sites.get(hid)
        in_scan = number in scan_hooks
        if site and (in_scan or CE_DIR != "fallout2-ce"):
            ce, note, src = "yes", "CE has a call site; register it from a global script", f"{CE_DIR}/src/{site[0]}:{site[1]}"
            if not in_scan:
                diag["hook_site_vs_scan"].append((hid, True, False))
        elif not site and not in_scan:
            if enum_info and not enum_info[1]:
                note = "in CE enum but no call site: never runs"
                src = f"fallout2-ce/src/sfall_script_hooks.h:{enum_info[2]}"
            elif enum_info:
                note = "commented out in the CE enum, no call site"
                src = f"fallout2-ce/src/sfall_script_hooks.h:{enum_info[2]}"
            else:
                note = "not in the CE enum, no call site"
                src = "fallout2-ce/src/sfall_script_hooks.h:22"
            ce = "no"
        else:
            diag["hook_site_vs_scan"].append((hid, bool(site), in_scan))
            ce, note, src = "no", "CE call site and is_implemented_hook disagree: not trusted", ""
        add(hid, "hook", opcode=str(number), args="", sfall="yes", ce=ce, note=note,
            source="; ".join(x for x in (src, f"sfall/artifacts/scripting/hooks.yml:{hk['__line__']}", f"sfall/artifacts/scripting/headers/sfall.h:{hline}") if x))
    diag["hook_scan_numbers"] = sorted(scan_hooks)

    # ---- compat cross-check + overrides
    known = {n for (n, k) in rows}
    verdicts, unmatched, compat_hooks = parse_compat(root, known)
    diag["compat_unmatched"] = unmatched
    disagreements = []
    for (name, kind), row in sorted(rows.items()):
        if kind == "hook":
            cv = compat_hooks.get(name)
            if cv and cv[0] != ("yes" if row["ce"] == "yes" else "no"):
                disagreements.append((name, kind, row["ce"], cv[0], f"SFALL_COMPATIBILITY.md:{cv[1]}"))
            continue
        cv = verdicts.get(name)
        if not cv:
            continue
        mine = row["ce"]
        if (cv[0] == "yes" and mine not in ("yes", "partial")) or (cv[0] == "no" and mine in ("yes", "partial")) \
                or (cv[0] == "stub" and mine != "stub"):
            disagreements.append((name, kind, mine, cv[0], f"SFALL_COMPATIBILITY.md:{cv[2]}"))
    overrides = load_overrides()
    acked = set()
    for ov in overrides:
        key = (ov["name"], ov["kind"])
        row = rows.get(key)
        if row is None:
            diag["override_unknown_row"].append(key)
            continue
        field, value = ov["field"], ov["value"]
        if field == "ack":
            acked.add(key)
            continue
        if field == "note":
            row["note"] = (row["note"] + "; " if row["note"] else "") + clean(value)
        elif field in ("ce", "sfall", "alternative", "args"):
            row[field] = clean(value)
        else:
            diag["override_bad_field"].append(key)
        if ov.get("source"):
            row["source"] = row["source"] + "; " + clean(ov["source"])
        acked.add(key)
    diag["disagreements"] = disagreements
    diag["unacked_disagreements"] = [d for d in disagreements if (d[0], d[1]) not in acked]
    diag["unreviewed_empty"] = [h for h in diag["empty_handlers"] if not any(
        (r["opcode"] == f"0x{h[0]:04x}") and (r["name"], r["kind"]) in acked for r in rows.values())]

    # ---- finish: derive dual, validate
    for row in rows.values():
        if row["sfall"] == "yes" and row["ce"] == "yes":
            row["dual"] = "yes"
        elif row["sfall"] == "yes" and row["ce"] == "partial":
            row["dual"] = "partial"
        else:
            row["dual"] = "no"
        if row["ce"] in ("partial", "stub") and not row["note"]:
            diag["partial_without_note"].append(row["name"])
    return rows, headers, diag, dict(yml_items=yml_items, ce_active=ce_active, ce_commented=ce_commented,
                                     sf_meta=sf_meta, regs=regs, sslc_names=sslc_names)


def write_outputs(rows, headers):
    os.makedirs(ASSETS, exist_ok=True)

    def sort_key(r):
        op = r["opcode"]
        m = re.fullmatch(r"0x([0-9a-f]+)", op)
        num = int(m.group(1), 16) if m else (int(op) if op.isdigit() else 10**6)
        return (KIND_ORDER[r["kind"]], num, r["name"])

    path = os.path.join(ASSETS, "api-index.tsv")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\t".join(COLUMNS) + "\n")
        for row in sorted(rows.values(), key=sort_key):
            handle.write("\t".join(clean(row[c]).replace("\t", " ") for c in COLUMNS) + "\n")
    path = os.path.join(ASSETS, "macro-index.tsv")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\t".join(["name", "params", "value", "file", "line"]) + "\n")
        for h in sorted(headers, key=lambda h: (h["path"], h["line"])):
            handle.write("\t".join(clean(x).replace("\t", " ") for x in
                                   [h["name"], h["params"] if h["function"] else "", h["value"], h["path"], h["line"]]) + "\n")


# --------------------------------------------------------------------------- checks

def read_tsv(name):
    with open(os.path.join(ASSETS, name), encoding="utf-8", newline="") as handle:
        lines = handle.read().split("\n")
    header = lines[0].split("\t")
    return [dict(zip(header, line.split("\t"))) for line in lines[1:] if line]


def mod_usage(root):
    """Opcodes (>= 0x8156) and metarule-name candidates used by the Mutants Rising scripts (audit.py logic)."""
    import struct
    base = os.path.join(root, "fo2-mutantsrising", "MutantsRising-v0.0.3", "mods", "mr", "scripts")
    used = collections.defaultdict(set)
    strings = collections.defaultdict(set)
    if not os.path.isdir(base):
        return None, None, 0
    count = 0
    func_ops = set(range(0x8276, 0x827D)) | {0x8280, 0x8281}
    for fname in sorted(os.listdir(base)):
        if not fname.lower().endswith(".int"):
            continue
        d = open(os.path.join(base, fname), "rb").read()
        u32 = lambda o: struct.unpack_from(">I", d, o)[0]
        try:
            n = u32(0x2A)
            o = 0x2E + 24 * n
            idsz = u32(o)
            o += 4 + idsz + 4
            size = u32(o)
            sbase = o + 4
            if size == 0xFFFFFFFF:
                o += 4
                table = b""
            else:
                table = d[sbase:sbase + size]
                o += 4 + size + 4
            seq = []
            while o + 2 <= len(d):
                w = struct.unpack_from(">H", d, o)[0]
                o += 2
                if w in (0xC001, 0xA001, 0x9001, 0x9801):
                    seq.append((w, u32(o)))
                    o += 4
                else:
                    seq.append((w, None))
        except Exception:
            continue
        count += 1
        for i, (w, arg) in enumerate(seq):
            if SFALL_FIRST <= w < 0x9000:
                used[w].add(fname)
            if w in func_ops:
                nargs = (w - 0x8276) if w < 0x8280 else (w - 0x8280 + 7)
                for back in range(max(0, i - 2 * nargs - 8), i):
                    bw, barg = seq[back]
                    if bw == 0x9001 and barg is not None and 4 <= barg <= len(table):
                        # string offsets count from the size field: text starts 4 bytes before the offset seen here (offsets include the size field and length prefix)
                        s = table[barg - 4:].split(b"\0")[0].decode("latin1", "replace")
                        if re.fullmatch(r"[a-z][a-z0-9_]*", s):
                            strings[s].add(fname)
                            break
    return used, strings, count


def run_checks(root, rows, diag, parsed):
    ok = True

    def check(cond, text):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + text)
        ok &= bool(cond)

    tsv = read_tsv("api-index.tsv")
    idx = collections.defaultdict(list)
    for r in tsv:
        idx[r["name"]].append(r)

    def one(name, kind=None):
        c = [r for r in idx[name] if kind is None or r["kind"] == kind]
        return c[0] if c else None

    r = one("init_hook")
    check(r and r["ce"] == "no", "init_hook ce=no")
    for n in ("set_fake_trait", "fs_create", "set_hero_style", "set_hero_race", "eax_available", "skill_contest", "roll_dice"):
        r = one(n)
        check(r and r["ce"] == "stub", f"{n} ce=stub")
    r = one("get_sfall_arg_at")
    check(r and r["dual"] == "yes", "get_sfall_arg_at dual=yes")
    r = one("set_rest_option")
    check(r and r["sfall"] == "no" and r["ce"] == "yes" and r["dual"] == "no", "set_rest_option CE-only")
    check(len(parsed["ce_active"]) == 84 and len(parsed["ce_commented"]) == 26,
          f"CE metarules {len(parsed['ce_active'])} active (want 84), {len(parsed['ce_commented'])} commented (want 26)")
    missing = [i["name"] for i in parsed["yml_items"] if i["name"] not in idx]
    check(len(parsed["yml_items"]) == 421 and not missing, f"all {len(parsed['yml_items'])} functions.yml items have a row (missing: {missing[:5]})")
    blanks = [(r["name"], c) for r in tsv for c in ("sfall", "ce", "dual") if not r[c]]
    check(not blanks, f"no blank sfall/ce/dual cells ({len(blanks)} blank)")
    bad_values = [r["name"] for r in tsv if r["sfall"] not in ("yes", "no") or r["ce"] not in ("yes", "partial", "stub", "no")
                  or r["dual"] not in ("yes", "partial", "no") or r["kind"] not in KIND_ORDER]
    check(not bad_values, f"cell values in allowed sets ({bad_values[:5]})")
    nodoc = [r["name"] for r in tsv if r["ce"] in ("partial", "stub") and not r["note"]]
    check(not nodoc, f"partial/stub rows have notes ({nodoc[:5]})")
    dup = [k for k, v in collections.Counter((r["name"], r["kind"]) for r in tsv).items() if v > 1]
    check(not dup, f"no duplicate (name, kind) rows ({dup[:5]})")
    nosrc = [r["name"] for r in tsv if not r["source"]]
    check(not nosrc, f"every row has a source ({nosrc[:5]})")
    check(not diag["unacked_disagreements"],
          f"every CE-source vs SFALL_COMPATIBILITY.md disagreement is in matrix_overrides.csv ({len(diag['unacked_disagreements'])} missing: {[d[0] for d in diag['unacked_disagreements']][:8]})")
    check(not diag["unreviewed_empty"], f"empty CE handlers reviewed in overrides ({[h[1] for h in diag['unreviewed_empty']]})")
    check(not diag["hook_number_mismatch"] and not diag["hook_site_vs_scan"] and not diag["hook_no_number"],
          f"hooks: numbers match CE enum, call sites match is_implemented_hook ({diag['hook_number_mismatch']} {diag['hook_site_vs_scan']} {diag['hook_no_number']})")
    check(not diag["override_unknown_row"] and not diag["override_bad_field"],
          f"overrides all point at real rows ({diag['override_unknown_row']} {diag['override_bad_field']})")
    # every fatal-error site in CE script code must be cited by an override (reviewed by hand)
    cited = " ".join(o.get("source", "") for o in load_overrides())
    unreviewed = []
    for fname in ("sfall_metarules.cc", "sfall_opcodes.cc", "sfall_script_hooks.cc"):
        text = read(os.path.join(root, CE_DIR, "src", fname))
        for m in re.finditer(r"programFatalError\(", text):
            ref = f"fallout2-ce/src/{fname}:{line_of(text, m.start())}"
            if ref not in cited:
                unreviewed.append(ref)
    check(not unreviewed, f"every programFatalError site in CE sfall code is cited in matrix_overrides.csv ({unreviewed})")
    # audit.py usage logic
    used, strings, nfiles = mod_usage(root)
    if used is None:
        check(False, "mod .int folder found for audit usage check")
    else:
        by_op = {int(r["opcode"], 16): r for r in tsv if r["opcode"].startswith("0x")}
        unresolved = [hex(k) for k in used if k not in by_op]
        check(not unresolved, f"audit.py usage: {len(used)} sfall opcodes in {nfiles} mod scripts, all resolve to a name (unresolved {unresolved})")
        meta_names = {r["opcode"].split("/")[0] for r in tsv if r["kind"] == "metarule"} | {r["name"] for r in tsv if r["kind"] == "metarule"}
        miss = [s for s in strings if s not in meta_names]
        print(f"INFO metarule name strings found before sfall_func calls: {len(strings)}: {sorted(strings)}")
        check(not miss, f"audit.py usage: every metarule name found resolves ({miss})")
    return ok


def main(argv):
    global CE_DIR
    args = []
    i = 1
    while i < len(argv):
        if argv[i] == "--ce-dir" and i + 1 < len(argv):
            CE_DIR = argv[i + 1]
            i += 2
            continue
        if not argv[i].startswith("--"):
            args.append(argv[i])
        i += 1
    if not args:
        print(__doc__)
        return 2
    root = os.path.abspath(args[0])
    rows, headers, diag, parsed = build(root)
    write_outputs(rows, headers)
    counts = collections.Counter((r["kind"], r["ce"]) for r in rows.values())
    print(f"wrote {len(rows)} api rows, {len(headers)} macro rows")
    for kind in KIND_ORDER:
        print("  ", kind, {ce: counts[(kind, ce)] for ce in ("yes", "partial", "stub", "no") if counts[(kind, ce)]})
    if "--diag" in argv:
        for k, v in sorted(diag.items()):
            print(k, len(v), v[:12] if isinstance(v, list) else v)
    if "--check" in argv:
        return 0 if run_checks(root, rows, diag, parsed) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
