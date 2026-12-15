#!/usr/bin/env python3
"""Compile the ssl-language samples and compare with the expectations written in each file.

Usage: python run_samples.py [compiler.exe] [sample.ssl ...]
Compiler path: first argument ending in .exe, else env F2_COMPILER.
Runs the compiler with the folder of the sample as working directory.
Output goes to a temp folder, nothing is written next to the samples.

Also runs two tables when present: expr_pairs.tsv (operator precedence, compared by opcode sequence)
and messages.tsv (snippet, expected compiler message). See the header line of each table.

Directives, as `// KEY: value` lines anywhere in a sample:
  FLAGS: extra compiler flags (default flags are -q -l -p -O0, -O0 is dropped when FLAGS has an -O flag. -Onone means no -O flag at all)
  EXPECT: ok | error | warn            outcome (default ok)
  MSG: text                            output must contain text (repeatable)
  SAME-OPS: other.ssl                  opcode sequence of the two must be equal
  DIFF-OPS: other.ssl                  opcode sequence of the two must differ
  OPS-CONTAIN: NAME NAME ...           opcode names must appear in this order (gaps allowed)
  PROCS-HAVE: a b c                    these procedures must be in the compiled procedure table
  PROCS-LACK: a b c                    these must have been stripped
Samples whose file name starts with _ are helpers and are not run alone.
"""
import os, re, struct, subprocess, sys, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {}

def load_names(opcodes_h=None):
    """Core opcode names in enum order, starting at 0x8000. Falls back to a built-in list."""
    core = ("NOOP CONST CRITICAL_START CRITICAL_DONE JMP CALL CALL_AT CALL_CONDITION CALLSTART EXEC SPAWN FORK "
            "A_TO_D D_TO_A EXIT DETACH EXIT_PROG STOP_PROG FETCH_GLOBAL STORE_GLOBAL FETCH_EXTERNAL STORE_EXTERNAL "
            "EXPORT_VAR EXPORT_PROC SWAP SWAPA POP DUP POP_RETURN POP_EXIT POP_ADDRESS POP_FLAGS POP_FLAGS_RETURN "
            "POP_FLAGS_EXIT POP_FLAGS_RETURN_EXTERN POP_FLAGS_EXIT_EXTERN POP_FLAGS_RETURN_VAL_EXTERN "
            "POP_FLAGS_RETURN_VAL_EXIT POP_FLAGS_RETURN_VAL_EXIT_EXTERN CHECK_ARG_COUNT LOOKUP_STRING_PROC POP_BASE "
            "POP_TO_BASE PUSH_BASE SET_GLOBAL FETCH_PROC_ADDRESS DUMP IF WHILE STORE FETCH EQUAL NOT_EQUAL "
            "LESS_EQUAL GREATER_EQUAL LESS GREATER ADD SUB MUL DIV MOD AND OR BWAND BWOR BWXOR BWNOT FLOOR NOT "
            "NEGATE WAIT CANCEL CANCELALL STARTCRITICAL ENDCRITICAL").split()
    for i, n in enumerate(core):
        NAMES[0x8000 + i] = n

def dump_ops(path):
    d = open(path, 'rb').read()
    u32 = lambda o: struct.unpack_from('>I', d, o)[0]
    n = u32(0x2A)
    o = 0x2E + 24 * n
    o += 4 + u32(o) + 4            # identifier table
    s = u32(o)
    o += 4 if s == 0xFFFFFFFF else 4 + s + 4   # string table
    out = []
    while o + 2 <= len(d):
        w = struct.unpack_from('>H', d, o)[0]
        o += 2
        if w in (0xC001, 0xA001, 0x9001, 0x9801):
            v = struct.unpack_from('>f' if w == 0xA001 else '>i', d, o)[0]
            o += 4
            out.append({0xC001: 'int', 0xA001: 'float', 0x9001: 'str', 0x9801: 'str'}[w] + ':' + str(v))
        else:
            out.append(NAMES.get(w, '%04x' % w))
    return out

def proc_names(path):
    d = open(path, 'rb').read()
    n = struct.unpack_from('>I', d, 0x2A)[0]
    idoff = 0x2E + 24 * n
    names = []
    for i in range(n):
        no = struct.unpack_from('>I', d, 0x2E + 24 * i)[0]
        b = idoff + no
        names.append(d[b:d.index(b'\0', b)].decode('latin1'))
    return names

def directives(text):
    r = {}
    for m in re.finditer(r'^//\s*([A-Z-]+):\s*(.*?)\s*$', text, re.M):
        r.setdefault(m.group(1), []).append(m.group(2))
    return r

def compile_one(compiler, src, outdir, flags):
    out = os.path.join(outdir, os.path.splitext(os.path.basename(src))[0] + '.int')
    if os.path.exists(out):
        os.remove(out)
    base = ['-q', '-l', '-p'] + ([] if any(f.startswith('-O') for f in flags) else ['-O0'])
    flags = [f for f in flags if f != '-Onone']   # -Onone: pass no -O flag at all (compiler default)
    cmd = [compiler] + base + flags + [os.path.basename(src), '-o', out]
    p = subprocess.run(cmd, cwd=os.path.dirname(src), stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
    text = (p.stdout + p.stderr).decode('latin1')
    return p.returncode, text, (out if os.path.exists(out) else None)

def argv_files(argv):
    return [a for a in argv if not a.lower().endswith('.exe')]

def read_table(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path): return []
    rows = []
    for line in open(path, encoding='utf-8').read().splitlines():
        if line.strip() and not line.startswith('#'):
            rows.append(line.split('\t'))
    return rows[1:]   # first row is the column header

def build_text(compiler, tmp, text, tag):
    src = os.path.join(tmp, tag + '.ssl')
    open(src, 'w', encoding='latin1', newline='\n').write(text)
    return compile_one(compiler, src, tmp, [])

def run_tables(compiler, tmp):
    fails = 0
    head = 'procedure start;\nprocedure start begin\n variable a := 1, b := 2, c := 3, d := 4, r;\n r := %s;\nend\n'
    n = 0
    for row in read_table('expr_pairs.tsv'):
        kind, ea = row[0], row[1]
        eb = row[2] if len(row) > 2 else ''
        n += 1
        rca, ta, oa = build_text(compiler, tmp, head % ea, 'ea%d' % n)
        if kind == 'err':
            ok = rca != 0 or 'error' in ta.lower()
        else:
            rcb, tb, ob = build_text(compiler, tmp, head % eb, 'eb%d' % n)
            if not oa or not ob: ok = False
            else:
                same = dump_ops(oa) == dump_ops(ob)
                ok = same if kind == 'same' else not same
        if not ok:
            fails += 1; print('FAIL expr_pairs: %s | %s | %s' % (kind, ea, eb))
    print('expr_pairs: %d rows' % n)
    m = 0
    for row in read_table('messages.tsv'):
        name, body, expect = row[0], row[1].replace('\\n', '\n').replace('\\r', '\r'), row[2]
        m += 1
        text = body[2:] if body.startswith('@@') else 'procedure start;\nprocedure start begin\n%s\nend\n' % body
        rc, t, out = build_text(compiler, tmp, text, 'm%d' % m)
        low = t.lower()
        if expect == 'OK': ok = rc == 0 and 'error' not in low and 'warning' not in low
        else: ok = expect.lower() in low and (rc != 0 or expect.lower().startswith('warning') or 'warning' in low)
        if not ok:
            fails += 1; print('FAIL messages: %s | wanted %r | got %r' % (name, expect, t.strip()[:160]))
    print('messages: %d rows' % m)
    return fails

def main(argv):
    compiler = os.environ.get('F2_COMPILER')
    files = []
    for a in argv:
        if a.lower().endswith('.exe'):
            compiler = a
        else:
            files.append(os.path.abspath(a))
    if not compiler or not os.path.exists(compiler):
        print('compiler not found: pass the path or set F2_COMPILER'); return 2
    load_names()
    if not files:
        files = sorted(os.path.join(HERE, f) for f in os.listdir(HERE) if f.endswith('.ssl') and not f.startswith('_'))
    tmp = tempfile.mkdtemp(prefix='ssl-samples-')
    cache = {}
    def build(src):
        if src not in cache:
            flags = []
            for f in directives(open(src, encoding='latin1').read()).get('FLAGS', []):
                flags += f.split()
            cache[src] = compile_one(compiler, src, tmp, flags)
        return cache[src]
    fails = 0
    for src in files:
        name = os.path.basename(src)
        dr = directives(open(src, encoding='latin1').read())
        rc, text, out = build(src)
        problems = []
        low = text.lower()
        expect = (dr.get('EXPECT') or ['ok'])[0]
        has_err = rc != 0 or 'error' in low
        has_warn = 'warning' in low
        if expect == 'ok' and (has_err or has_warn): problems.append('expected clean compile: ' + text.strip()[:200])
        if expect == 'warn' and (has_err or not has_warn): problems.append('expected warning only: ' + text.strip()[:200])
        if expect == 'error' and not has_err: problems.append('expected an error, compile passed')
        for m in dr.get('MSG', []):
            if m.lower() not in low: problems.append('message missing: ' + m + ' | got: ' + text.strip()[:200])
        for kind in ('SAME-OPS', 'DIFF-OPS'):
            for other in dr.get(kind, []):
                osrc = os.path.join(os.path.dirname(src), other)
                orc, otext, oout = build(osrc)
                if not out or not oout:
                    problems.append(kind + ': missing .int'); continue
                same = dump_ops(out) == dump_ops(oout)
                if (kind == 'SAME-OPS') != same: problems.append(kind + ' failed against ' + other)
        for kind in ('PROCS-HAVE', 'PROCS-LACK'):
            for line in dr.get(kind, []):
                if not out: problems.append(kind + ': no .int'); continue
                have = set(x.lower() for x in proc_names(out))
                for w in line.split():
                    if (w.lower() in have) != (kind == 'PROCS-HAVE'): problems.append('%s: %s' % (kind, w))
        for seq in dr.get('OPS-CONTAIN', []):
            if not out: problems.append('OPS-CONTAIN: no .int'); continue
            ops = dump_ops(out); i = 0
            for w in seq.split():
                try: i = ops.index(w, i) + 1
                except ValueError: problems.append('OPS-CONTAIN: %s not found after position %d' % (w, i)); break
        print(('FAIL ' if problems else 'ok   ') + name)
        for p in problems: print('     ' + p)
        fails += bool(problems)
    if not argv_files(argv):
        fails += run_tables(compiler, tmp)
    shutil.rmtree(tmp, ignore_errors=True)
    print('%d samples, %d failed' % (len(files), fails))
    return 1 if fails else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
