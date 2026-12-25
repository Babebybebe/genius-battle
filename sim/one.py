"""Win rate of one character with every partner, in duels and at 5 players. BAL=all python one.py <character> <games per partner>"""
import sys,random
from game import *
def rate(k,bot,n,N,seed=1):
    r=random.Random(seed); w=t=0
    for b in [c for c in CH if c!=k]:
        rest=[c for c in CH if c not in(k,b)]
        for _ in range(N):
            r.shuffle(rest); s=[(k,b)]+[(rest[2*i],rest[2*i+1]) for i in range(n-1)]; i=r.randrange(n); s[0],s[i]=s[i],s[0]
            w+=Game(s,r.random(),bot,check=N<20).play(cap=300)==i; t+=1
    return round(100*w/t,1)
if __name__=='__main__':
    k,N=sys.argv[1],int(sys.argv[2]); print(os.environ.get('TUR',''),k,*(f'{b}{n}:{rate(k,b,n,N)}' for b,n in(('rand',2),('smart',2),('rand',5),('smart',5))))
