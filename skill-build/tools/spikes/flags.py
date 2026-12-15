import sys,os,random,subprocess,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sce import ops
from concurrent.futures import ThreadPoolExecutor
M,CC=sys.argv[1:3]; N=int(sys.argv[3])
idx={f.lower():f for f in os.listdir(M)}
names=sorted(os.listdir('mr/ssl')); random.seed(1); names=random.sample(names,N)
F=[['-O0'],['-O0','-s'],[],['-s'],['-O2'],['-O2','-s']]
def one(n):
    b=n[:-4]; a=ops(os.path.join(M,idx[(b+'.int').lower()])); hit=[]
    for i,f in enumerate(F):
        o=f'tmp_{i}_{b}.int'
        subprocess.run([CC,'-q','-l','-p',*f,n,'-o',o],cwd='mr/ssl',stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        p='mr/ssl/'+o
        try:
            if ops(p)==a: hit.append(' '.join(f) or 'none')
        except Exception: pass
        if os.path.exists(p): os.remove(p)
    return (a[0x803E]+a[0x803F]>0, tuple(hit))
with ThreadPoolExecutor(8) as ex: r=collections.Counter(ex.map(one,names))
for k,v in r.most_common(): print('orig has and/or ops' if k[0] else 'no and/or ops     ',k[1] or 'NO EXACT MATCH',v)
