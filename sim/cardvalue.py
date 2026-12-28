"""What one extra copy of a card in the opening hand is worth: change in win rate against no extra card. BAL=all python cardvalue.py <games>"""
import sys,random,os
from multiprocessing import Pool
from game import *
def seats(r,n): c=list(CH); r.shuffle(c); return [(c[2*i],c[2*i+1]) for i in range(n)]
def job(a):
    k,n,lo,hi=a; w=0
    for s in range(lo,hi):
        r=random.Random(s); g=Game(seats(r,n),r.random(),'smart'); i=s%n
        if k: c=next((c for c in g.d if c[0]==k),None); c and (g.d.remove(c),g.p[i].hand.append(c))
        w+=g.play(cap=300)==i
    return k,n,w,hi-lo
if __name__=='__main__':
    N=int(sys.argv[1]); K=['']+sorted({c[0] for c in deck()}); J=[(k,n,s,min(s+250,m)) for n,m in((2,N),(5,N//2)) for k in K for s in range(0,m,250)]; T={}
    random.Random(1).shuffle(J)
    with Pool(int(os.environ.get('PROCS','12'))) as p:
        for k,n,w,m in p.imap_unordered(job,J): a=T.setdefault((k,n),[0,0]); a[0]+=w; a[1]+=m
    v=lambda k,n:100*T[k,n][0]/T[k,n][1]
    for k in sorted(K[1:],key=lambda k:v(k,2)+v(k,5)): print(f'{k:12} 2p {v(k,2)-v("",2):+5.1f}   5p {v(k,5)-v("",5):+5.1f}')
