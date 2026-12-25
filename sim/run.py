"""python run.py <bot> <players> <seconds> <procs> [seed] -> results-<bot>-<players>.json"""
import os,sys,time,random,json
from collections import Counter
from multiprocessing import Pool
from game import *
def work(a):
    bot,n,sec,seed=a; r=random.Random(seed); t=time.time(); o=dict(g=0,app=Counter(),win=Counter(),papp=Counter(),pwin=Counter(),rank=Counter(),draw=0,dapp=Counter(),turns=[],first=Counter(),cause=Counter())
    while time.time()-t<sec:
        s=seats(r,n); g=Game(s,r.random(),bot); w=g.play(); o['g']+=1; o['turns'].append(g.turns/n); o['cause']+=g.cause
        for i,c in enumerate(s):
            for x in c: o['app'][x]+=1; o['rank'][x]+=(g.order.index(i) if i in g.order else n-1)
            k='+'.join(sorted(c)); o['papp'][k]+=1
            if w==i:
                for x in c: o['win'][x]+=1
                o['pwin'][k]+=1; o['first'][(i-g.first)%n]+=1
        if w is None:
            o['draw']+=1
            for p in g.p:
                if p.alive: o['dapp'].update(p.names)
    return o
if __name__=='__main__':
    bot,n,sec,pr=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); seed=int(sys.argv[5]) if len(sys.argv)>5 else 1
    with Pool(pr) as q: R=q.map(work,[(bot,n,sec,seed*1000+i) for i in range(pr)])
    T={k:sum((x[k] for x in R[1:]),R[0][k]) for k in R[0]}
    ts=sorted(T.pop('turns')); T['rounds']=dict(median=ts[len(ts)//2],p10=ts[len(ts)//10],p90=ts[len(ts)*9//10]); json.dump(T,open(f'results-{bot}-{n}{os.environ.get("TAG","")}.json','w'),default=dict)
    G=T['g']; print(bot,n,'players games',G,'unfinished',T['draw'],T['rounds'],'seat',[round(T['first'][i]/G*100,1) for i in range(n)])
    print(' ',' '.join(f"{c}:{T['win'][c]/T['app'][c]*100:.1f}" for c in sorted(CH,key=lambda c:-T['win'][c]/T['app'][c])))
    print('  unfinished survivors',T['dapp'].most_common(5)); print('  damage',T['cause'].most_common(9))
