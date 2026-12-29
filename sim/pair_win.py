"""python sim/pair_win.py <folder>: adds up the files of pair_win.js and writes win.js for the page.
A pair is seen a few hundred times only, so its own result is pulled towards what its two characters do on average; how far depends on how noisy it is."""
import json,sys,glob,math
import numpy as np
O={};K=None;tot={}
for f in glob.glob(sys.argv[1]+'/*.json'):
    j=json.load(open(f)); assert K in(None,j['K']); K=j['K']; tot[j['n']]=tot.get(j['n'],0)+j['G']
    for r,t in j['T'].items():
        q=O.setdefault(j['n'],{}).setdefault(r,[0,0]); q[0]=q[0]+np.array(t['w'],float); q[1]=q[1]+np.array(t['n'],float)
N=len(K); I=[(a,b) for a in range(N) for b in range(a+1,N)]; X=np.zeros((len(I),N)); out={}
for i,(a,b) in enumerate(I): X[i,a]=X[i,b]=1
for n in sorted(O):
    out[n]={}; print(n,'players',tot[n],'games')
    for r,(w,c) in O[n].items():
        w=np.array([w[a*N+b] for a,b in I]); c=np.array([c[a*N+b] for a,b in I]); m=w.sum()/c.sum(); y=w/np.maximum(c,1)
        W=np.sqrt(c)[:,None]; fit=X@np.linalg.lstsq(X*W,y*W[:,0],rcond=None)[0]; noise=m*(1-m)/np.maximum(c,1)
        syn=max(np.average((y-fit)**2-noise,weights=c),1e-6)*len(I)/(len(I)-N); k=syn/(syn+noise); est=np.clip(fit+k*(y-fit),0,.99); err=np.sqrt(k*noise+m*(1-m)*N/c.sum())
        out[n][r]=''.join(f'{round(100*v):02d}' for v in est); o=np.argsort(-est)
        print(f'  {r:6} avg {100*m:4.1f}  times/pair {c.mean():5.0f}  error +-{100*err.mean():.1f}  best',' '.join(f'{K[I[i][0]]}+{K[I[i][1]]} {100*est[i]:.0f}' for i in o[:3]),' worst',' '.join(f'{K[I[i][0]]}+{K[I[i][1]]} {100*est[i]:.0f}' for i in o[-2:]))
        out[n][r]=[round(100*m),out[n][r]]
open('win.js','w',encoding='utf-8').write('const WIN='+json.dumps(dict(k=K,**{str(n):v for n,v in out.items()}),separators=(',',':'))+';\n')
