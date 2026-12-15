"""Compare the return types in api-index.tsv with what the compiler accepts: value use and statement use.
COUNT, VOID-BUT-VALUE without +stmt and TYPED-BUT-STMT lines are errors in the index."""
import csv,re,subprocess,sys,concurrent.futures as cf,os
if len(sys.argv)!=4: sys.exit('usage: check_signatures.py <compile.exe> <api-index.tsv> <scratch folder>')
C,I=[os.path.abspath(a) for a in sys.argv[1:3]]
os.makedirs(sys.argv[3],exist_ok=True); os.chdir(sys.argv[3])
def ok(tag,body):
    os.makedirs('rt',exist_ok=True); f=f'{tag}.ssl'; open('rt/'+f,'w').write('procedure start;\nprocedure start begin\n variable x;\n'+body+'\nend\n')
    r=subprocess.run([C,'-q','-l','-p',f,'-o',f'{tag}.int'],cwd='rt',stdin=subprocess.DEVNULL,capture_output=True,timeout=30); return r.returncode==0
def one(r):
    m=re.match(r'\((.*)\) -> ?(\S*)$',r['args']); 
    if not m: return r['name'],None,'no signature',r['args']
    a=[p for p in m[1].split(',') if p.strip()]; n=len(a); ty=m[2]
    for k in [n]+[i for i in range(0,9) if i!=n]:
        call=r['name']+('('+','.join(['1']*k)+')' if k else '')
        v=ok(r['name']+'_v',f' x := {call};'); s=ok(r['name']+'_s',f' {call};')
        if v or s: return r['name'],(k==n),('value' if v else '')+('+stmt' if s else ''),ty
    return r['name'],None,'not compiled',r['args']
rows=[r for r in csv.DictReader(open(I,encoding='utf-8'),delimiter='\t') if r['kind'] in('vanilla','sfall opcode')]
with cf.ThreadPoolExecutor(8) as ex: res=list(ex.map(one,rows))
from collections import Counter
print(Counter((x[2],'void' if x[3]=='void' else 'typed') for x in res if x[1] is not None))
for n,c,u,ty in res:
    if c is None: print('?',n,u,ty)
    elif not c: print('COUNT',n,u,ty)
    elif ty=='void' and 'value' in u: print('VOID-BUT-VALUE',n,u)
    elif ty!='void' and 'value' not in u: print('TYPED-BUT-STMT',n,ty)
