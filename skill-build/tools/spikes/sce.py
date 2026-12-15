import struct,sys,os,glob,collections
def ops(path):
    d=open(path,'rb').read()
    u32=lambda o:struct.unpack_from('>I',d,o)[0]
    n=u32(0x2A); o=0x2E+24*n
    first=min([u32(0x2E+24*i+16) for i in range(n) if u32(0x2E+24*i+16)] or [0])
    idsz=u32(o); o+=4+idsz+4
    s=u32(o)
    if s==0xFFFFFFFF: o+=4
    else: o+=4+s+4
    c=collections.Counter()
    while o+2<=len(d):
        w=struct.unpack_from('>H',d,o)[0]; o+=2
        if w in(0xC001,0xA001,0x9001,0x9801): o+=4
        elif not 0x8000<=w<0x8400: raise ValueError(f'bad {w:04x} at {o-2:x}/{len(d):x}')
        c[w]+=1
    return c
if __name__=='__main__':
    orig,re=sys.argv[1:3]; AND,OR=int(sys.argv[3],16),int(sys.argv[4],16)
    res=collections.Counter(); ex=collections.defaultdict(list); tot=collections.Counter()
    idx={f.lower():f for f in os.listdir(orig)}
    for f in sorted(os.listdir(re)):
        try:a=ops(os.path.join(orig,idx[f.lower()]));b=ops(os.path.join(re,f))
        except Exception as e: res['err']+=1; ex['err'].append(f+':'+str(e)); continue
        x=a[AND]+a[OR]; y=b[AND]+b[OR]
        k='no-and-or' if y==0 and x==0 else 'plain' if x==y else 'all-sce' if x==0 else 'mixed' if x<y else 'odd'
        res[k]+=1; ex[k].append(f'{f}({x}/{y})'); tot[k]+=y-x
    for k in res: print(k,res[k],'lost short-circuits:',tot[k],ex[k][:8])
