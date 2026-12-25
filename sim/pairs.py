"""Every one of the 465 pairs gets the same number of scheduled games. python pairs.py <seconds>
A character's rate = plain mean over its 30 partners, so no partner counts more than another."""
import os,sys,time,random,json,itertools
from collections import Counter
from multiprocessing import Pool
from game import *
PAIRS=list(itertools.combinations(CH,2)); MODES=[(m.split(':')[0],int(m.split(':')[1])) for m in os.environ['MODES'].split()] if 'MODES' in os.environ else [('rand',2),('rand',3),('rand',5),('rand',8),('smart',5)]
def work(a):
    (bot,n),sec,seed=a; r=random.Random(seed); t=time.time(); app=Counter(); win=Counter(); G=rounds=nd=0
    while time.time()-t<sec:                       # whole rounds only: 465 games, each pair scheduled once
        rounds+=1
        for f in r.sample(PAIRS,len(PAIRS)):
            rest=[c for c in CH if c not in f]; r.shuffle(rest)
            s=[tuple(r.sample(f,2))]+[(rest[2*i],rest[2*i+1]) for i in range(n-1)]; r.shuffle(s)
            w=Game(s,r.random(),bot).play(cap=300); G+=1; nd+=w is None
            for i,c in enumerate(s): k='+'.join(sorted(c)); app[k]+=1; win[k]+=w==i
    return (bot,n),app,win,G,rounds,nd
if __name__=='__main__':
    sec=float(sys.argv[1]); jobs=[(m,sec,int(os.environ.get("SEED","0"))+100*i+j) for i,m in enumerate(MODES) for j in range(int(os.environ.get('PROCS','10'))//len(MODES))]
    with Pool(int(os.environ.get('PROCS','10'))) as q: R=q.map(work,jobs,chunksize=1)
    out={}
    for m in MODES:
        X=[x for x in R if x[0]==m]; app=sum((x[1] for x in X),Counter()); win=Counter()
        for x in X: win.update(x[2])
        N=len(CH); assert len(app)==len(PAIRS)
        ch={c:{(set(k.split('+'))-{c}).pop():win[k]/app[k]*100 for k in app if c in k.split('+')} for c in CH}
        assert all(len(v)==N-1 for v in ch.values())
        out[f'{m[0]}{m[1]}']=ch; print(m,'games',sum(x[3] for x in X),'min games per pair',min(app.values()),'unfinished',sum(x[5] for x in X),'mean',round(sum(sum(v.values())/(N-1) for v in ch.values())/N,2))
    out['n']={f'{m[0]}{m[1]}':dict(sum((x[1] for x in R if x[0]==m),Counter())) for m in MODES}; json.dump(out,open('pairs'+os.environ.get('TAG','')+'.json','w'))
    for m in out:
        if m!='n':
            v={c:sum(d.values())/len(d) for c,d in out[m].items()}; mu=sum(v.values())/len(v); print(m,'sd',round((sum((x-mu)**2 for x in v.values())/len(v))**.5,2),' '.join(f'{c}:{x:.1f}' for c,x in sorted(v.items(),key=lambda z:-z[1])))
