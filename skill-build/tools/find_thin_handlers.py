"""List CE opcode and metarule handlers that do little or nothing, with their status in api-index.tsv.

Finds stubs that carry no "not implemented" text. Expect false positives (one-line handlers that work).
Read each hit in the CE source before changing a status.

Run: python skill-build/tools/find_thin_handlers.py <folder with the source clones>
"""
import re,csv,sys
R=sys.argv[1]; src=R+'/fallout2-ce/src/'
rows=list(csv.DictReader(open(R+'/jookoi-fallout2-modder/.agents/skills/jookoi-fallout2-modder/assets/api-index.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
print(len(rows)); ce={}
for r in rows: ce.setdefault(r['opcode'].split('/')[0].lower(),[]).append(r)
files={f:open(src+f,encoding='utf-8').read() for f in('interpreter_lib.cc','interpreter_extra.cc','sfall_opcodes.cc','sfall_metarules.cc')}
body={}
for f,t in files.items():
    for m in re.finditer(r'^(?:static )?void (\w+)\([^)]*\)\s*\{(.*?)^\}',t,re.M|re.S): body[m[1]]=(f,t[:m.start()].count('\n')+1,m[2])
def thin(b):
    L=[x.strip() for x in b.split('\n') if x.strip() and not x.strip().startswith('//')]
    real=[x for x in L if not re.search(r'programStackPop|^(int|const|Object|float|char|ProgramValue|auto)\b[^(]*(=.*programStackPop.*|;)$|programStackPushInteger\(program, -?\d+\)|ctx\.setReturn\(-?\d+\)|^[{}]+$|^return;$|^\(void\)',x)]
    return len(real)<=0
seen=0
for f in('interpreter_lib.cc','interpreter_extra.cc','sfall_opcodes.cc'):
    for op,h in re.findall(r'interpreterRegisterOpcode\((0x[0-9A-Fa-f]+), (\w+)\)',files[f]):
        seen+=1
        if h in body and thin(body[h][2]):
            for r in ce.get(op.lower(),[]): print('OP',op,h,body[h][1],r['name'],'ce='+r['ce'],'|',r['note'][:90])
        if h not in body: print('nobody',op,h)
for n,h in re.findall(r'^\s*\{ ?"(\w+)", (mf_\w+)',files['sfall_metarules.cc'],re.M):
    if h in body and thin(body[h][2]): print('MR',n,h,body[h][1],[ (r['name'],r['ce']) for r in ce.get(n,[])])
print('registered',seen)
T=files['sfall_opcodes.cc']+files['sfall_metarules.cc']
for m in re.finditer(r'//.*\b(not supported|ignored|ignore[sd]?|unlike sfall|differs|does nothing|no-op|noop|incomplete|partial)\b.*',T,re.I): print('NOTE',m[0][:170])
