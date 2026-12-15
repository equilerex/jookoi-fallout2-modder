import sys,os,re,collections,yaml
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sce import ops
R=sys.argv[1]; M=R+'/fo2-mutantsrising/MutantsRising-v0.0.3/mods/mr/scripts'
src=R+'/fallout2-ce/src/'
reg=set()
for f in ('interpreter.cc','interpreter_lib.cc','interpreter_extra.cc','sfall_opcodes.cc'):
    t=open(src+f,encoding='utf-8').read(); reg|={int(x,16) for x in re.findall(r'interpreterRegisterOpcode\((0x[0-9A-Fa-f]+)',t)}
ih=open(src+'interpreter.h',encoding='utf-8').read(); reg|={int(x,16) for x in re.findall(r'OPCODE_\w+ = (0x[0-9A-Fa-f]+)',ih)}
y=yaml.safe_load(open(R+'/sfall/artifacts/scripting/functions.yml',encoding='utf-8'))
nm={i['opcode']:i['name'] for c in y for i in c.get('items',[]) if 'opcode' in i}
use=collections.defaultdict(set); err=[]
for f in os.listdir(M):
    if not f.lower().endswith('.int'): continue
    try:
        for k in ops(M+'/'+f):
            if k<0xC000 and k>=0x8156 and k not in(0x9001,0x9801,0xA001): use[k].add(f)
    except Exception as e: err.append((f,str(e)))
print('parse errors',len(err),err[:6]); print('sfall opcodes used',len(use),'scripts using any',len(set().union(*use.values())))
print('NOT REGISTERED IN CE:'); [print(' ',hex(k),nm.get(k),len(v),sorted(v)[:4]) for k,v in sorted(use.items()) if k not in reg]
print('used stubs:',[(nm.get(k),len(v)) for k,v in use.items() if nm.get(k) in('set_fake_trait','fs_create','set_hero_style','set_hero_race','eax_available')])
mr=open(src+'sfall_metarules.cc',encoding='utf-8').read(); act=set(re.findall(r'^\s*\{ ?"(\w+)", mf_',mr,re.M)); off=set(re.findall(r'^\s*//\s*\{ ?"(\w+)"',mr,re.M))
print('metarules active',len(act),'commented',len(off)); mu=collections.defaultdict(set); hk=collections.defaultdict(set)
for f in os.listdir('mr/ssl'):
    t=open('mr/ssl/'+f,encoding='latin1').read()
    for m in re.findall(r'sfall_func\d\("(\w+)"',t): mu[m].add(f)
    for m in re.findall(r'register_hook(?:_proc(?:_spec)?)?\((\d+)',t): hk[int(m)].add(f)
print('metarules used',{k:(len(v),'ok' if k in act else 'COMMENTED' if k in off else 'ABSENT') for k,v in mu.items()})
print('hooks used',{k:len(v) for k,v in sorted(hk.items())})
