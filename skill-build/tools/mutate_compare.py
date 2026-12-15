"""Attack the compare verdict: change one thing in a decompiled script and see if check_ssl --original notices.

Seven kinds of change (constant, and/or, comparison, deleted call, sign, string, swapped lines).
Every change must give "different". Writes the changed scripts to ./mut in the current folder.

Run: python mutate_compare.py <skill scripts folder> <folder with decompiled .ssl> <folder with original .int> <changes per kind>
"""
import sys,re,random,subprocess,json,os,collections
from concurrent.futures import ThreadPoolExecutor
SK,SSL,ORI,N=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
random.seed(7); idx={f.lower():f for f in os.listdir(ORI)}
def m_const(t):
    c=[m for m in re.finditer(r'(?<![\w"])(\d{1,6})(?![\w"])',t) if m.start()>t.find('\nbegin')]
    if not c: return
    m=random.choice(c); return t[:m.start()]+str(int(m[1])+1)+t[m.end():]
def m_andor(t):
    c=list(re.finditer(r'\) (and|or) \(',t))
    if not c: return
    m=random.choice(c); return t[:m.start(1)]+('or' if m[1]=='and' else 'and')+t[m.end(1):]
def m_cmp(t):
    c=list(re.finditer(r' (==|!=|>=|<=) ',t))
    if not c: return
    m=random.choice(c); return t[:m.start(1)]+{'==':'!=','!=':'==','>=':'>','<=':'<'}[m[1]]+t[m.end(1):]
def m_del(t):
    c=list(re.finditer(r'^\t+(?!variable|return|if|while|else|end|begin)[\w ]+\(.*\);\r?\n',t,re.M))
    if not c: return
    m=random.choice(c); return t[:m.start()]+t[m.end():]
def m_neg(t):
    c=list(re.finditer(r'(?<=[(, ])-(\d+)',t))
    if not c: return
    m=random.choice(c); return t[:m.start()]+m[1]+t[m.end():]
def m_str(t):
    c=list(re.finditer(r'"([^"\n]{2,})"',t))
    if not c: return
    m=random.choice(c); return t[:m.start(1)]+'x'+t[m.start(1)+1:]
def m_swap(t):
    L=t.split('\n'); c=[i for i in range(len(L)-1) if re.match(r'^\t+(?!variable|return|if|while|else|end|begin)\S.*;\r?$',L[i]) and re.match(r'^\t+(?!variable|return|if|while|else|end|begin)\S.*;\r?$',L[i+1]) and L[i]!=L[i+1]]
    if not c: return
    i=random.choice(c); L[i],L[i+1]=L[i+1],L[i]; return '\n'.join(L)
M={'const':m_const,'and/or':m_andor,'compare':m_cmp,'delete call':m_del,'negative':m_neg,'string':m_str,'swap lines':m_swap}
jobs=[]; names=sorted(os.listdir(SSL)); random.shuffle(names); os.makedirs('mut',exist_ok=True)
for k,f in M.items():
    n=0
    for s in names:
        if n>=N: break
        if not s.endswith('.ssl') or (s[:-4]+'.int').lower() not in idx: continue
        r=f(open(f'{SSL}/{s}',encoding='latin1',newline='').read())
        if r is None: continue
        p=f'mut/{k.replace("/","_").replace(" ","_")}_{n}'; os.makedirs(p,exist_ok=True)
        open(f'{p}/{s}','w',encoding='latin1',newline='').write(r); jobs.append((k,f'{p}/{s}',f'{ORI}/{idx[(s[:-4]+".int").lower()]}')); n+=1
def run(j):
    r=subprocess.run([sys.executable,SK+'/check_ssl.py',j[1],'--original',j[2]],capture_output=True,text=True,timeout=120)
    try: d=json.loads(r.stdout); v=d.get('verdict') or d.get('compare',{}).get('verdict') or str([x for x in d if 'verd' in x])
    except Exception: v='NOJSON '+r.stderr[:80]
    return j[0],v,r.returncode,j[1]
with ThreadPoolExecutor(8) as ex: R=list(ex.map(run,jobs))
c=collections.Counter((k,v,rc) for k,v,rc,_ in R)
for x,n in sorted(c.items()): print(x,n)
print('MISSED',[p for k,v,rc,p in R if rc==0][:12])
