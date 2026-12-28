"""How far one turn can run, and what the printing press is worth. BAL=all KEP=.. COP=.. PRESS=.. python chain.py <seconds>"""
import sys,time,random,os
from collections import Counter
from multiprocessing import Pool
from game import *
class G2(Game):
    def __init__(g,*a,**k): g.seen=set(); g.mx=Counter(); g.runs=Counter(); super().__init__(*a,**k)
    def do(g,a,x):
        r=super().do(a,x)
        if g.weapon(a)=='press': g.seen.add(a.i)
        g.mx[a.i]=max(g.mx[a.i],a.shots); return r
def work(z):
    bot,n,sec,seed=z; r=random.Random(seed); t=time.time(); T=Counter(); W=Counter(); C=Counter()
    while time.time()-t<sec:
        s=seats(r,n)
        if not any('kepler' in c for c in s) and r.random()<.5:
            i=r.randrange(n); s[i]=('kepler',next(c for c in s[i] if c!='kepler'))
        g=G2(s,r.random(),bot); w=g.play(cap=300)
        for i,c in enumerate(s):
            pr=i in g.seen; tags=['press' if pr else 'nopress']+[k+('+press' if pr else '') for k in c if k in('kepler','copernicus')]+[k+' all' for k in c if k in('kepler','copernicus')]
            for q in tags: T[q]+=1; W[q]+=w==i; C[q]+=g.mx[i]>=4
    return (bot,n),T,W,C
if __name__=='__main__':
    M=[('smart',2),('smart',5),('rand',5)]; P=int(os.environ.get('PROCS','4'))
    with Pool(P) as q: R=q.map(work,[(b,n,float(sys.argv[1])/3,i*10+j) for j in range(P) for i,(b,n) in enumerate(M)],chunksize=3)
    for m in M:
        T,W,C=[sum((x[k] for x in R if x[0]==m),Counter()) for k in(1,2,3)]
        print(os.environ.get('TAG',''),*m,' | '.join(f'{k} win {100*W[k]/T[k]:.1f} (4+hits {100*C[k]/T[k]:.1f}, n{T[k]})' for k in('nopress','press','kepler all','kepler','kepler+press','copernicus all','copernicus+press') if T[k]))
