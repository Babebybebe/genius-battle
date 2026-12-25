import random,time
from collections import Counter
from game import *
def fresh(a,b=('watt','wright'),bot='smart'):
    g=Game([a,b,('cantor','leavitt')],1,bot); 
    for p in g.p: g.dis+=p.hand; p.hand=[]
    for p in g.p: p.shots=p.cnt=0; p.cop=p.dar=p.cur=p.men=p.tes=p.dur=p.e2=False; p.seen=p.top=None
    g.d=sorted(g.d+g.dis,key=lambda c:c[2]); g.dis=[]; return g
def give(g,p,f):
    c=next(c for c in g.d if f(c)); g.d.remove(c); p.hand.append(c); return c
def top(g,s): c=next(c for c in g.d if c[1]==s and c[0] in SLOT); g.d.remove(c); g.d.append(c)
A=lambda c:c[0]=='A'
n=0
def ok(x,m):
    global n; assert x,m; n+=1
c=Counter(x[1] for x in deck()); ok(set(c.values())=={16},'16 per symbol')
g=fresh(('watt','hooke')); a,b=g.p[:2]; x=give(g,a,A); l=b.life; a.hand.remove(x); g.dis.append(x); g.attack(a,[b],[x]); ok(b.life==l-1,'plain hit')
g=fresh(('watt','hooke')); a,b=g.p[:2]; x=give(g,a,A); g.drop(a,x); give(g,b,lambda c:c[0]=='P'); l=b.life; g.attack(a,[b],[x]); ok(b.life==l and not b.hand,'block')
g=fresh(('watt','hooke')); a,b=g.p[:2]; x=give(g,a,A); g.drop(a,x); q=give(g,b,lambda c:c[0]=='P'); give(g,a,lambda c:c[1]==q[1]); l=b.life; g.attack(a,[b],[x]); ok(b.life==l-1 and g.use['push']==1,'push on')
for s,h in(('phy',0),('art',0),('bio',1)):
    g=fresh(('watt','hooke'),('newton','wright')); a,b=g.p[:2]; x=give(g,a,A); g.drop(a,x); top(g,s); l=b.life; g.attack(a,[b],[x]); ok(b.life==l-h and len(b.hand)==1-h,'prism '+s)
for s,h in(('eng',0),('mat',1)):
    g=fresh(('watt','hooke')); a,b=g.p[:2]; k=give(g,b,lambda c:c[0]=='cage'); b.hand=[]; b.eq['armour']=k; x=give(g,a,A); g.drop(a,x); top(g,s); l=b.life; g.attack(a,[b],[x]); ok(b.life==l-h,'cage '+s)
g=fresh(('watt','hooke')); a,b=g.p[:2]; give(g,b,lambda c:c[0]=='P'); l=b.life; g.attack(a,[b],[],need=2); ok(b.life==l-1,'lever needs two')
g=fresh(('watt','hooke'),('euclid','wright')); a,b=g.p[:2]; give(g,b,lambda c:c[1]=='mat' and c[0]=='A'); l=b.life; g.attack(a,[b],[]); ok(b.life==l,'euclid')
g=fresh(('watt','hooke')); a=g.p[0]; g.hurt(a,2,'x'); ok(len(a.hand)==2,'hooke')
g=fresh(('watt','hooke')); a=g.p[0]; a.life=1; give(g,a,lambda c:c[0]=='H'); g.hurt(a,1,'x'); ok(a.alive and a.life==1,'saved by heal')
g=fresh(('curie','watt')); a=g.p[0]; l=a.life; g.do(a,('curie',None)); ok(a.life==l-1 and len(a.hand)==2,'curie')
g=fresh(('einstein','watt')); a,b=g.p[:2]; [give(g,a,A) for _ in range(4)]; l=b.life; g.attack(a,[b],[]); ok(b.life==l-2 and len(a.hand)==2,'einstein')
g=fresh(('fibonacci','watt')); a=g.p[0]; a.cnt=2; x=give(g,a,lambda c:c[0]=='beagle'); g.do(a,('T',x)); ok(len(a.hand)==1,'fibonacci third card')
g=fresh(('watt','hooke')); a,b,c=g.p; ok(g.dist(a,b)==2 and g.dist(b,a)==1,'wright distance')
g=fresh(('kepler','hooke')); ok(g.dist(g.p[0],g.p[1])==1,'kepler distance')
g=fresh(('watt','hooke'),('pasteur','cantor')); a,b=g.p[:2]; l=b.life; g.trick(a,'revolt'); g.trick(a,'revolt'); ok(b.life==l-1 and g.p[2].life==g.p[2].max-2,'pasteur')
g=fresh(('watt','hooke')); a,b=g.p[:2]; k=give(g,b,lambda c:c[0]=='flask'); b.hand=[]; b.eq['armour']=k; l=b.life; g.trick(a,'oral'); ok(b.life==l and g.p[2].life==g.p[2].max-1,'flask')
g=fresh(('halley','watt')); a,b=g.p[:2]; x=give(g,a,A); g.drop(a,x); give(g,b,lambda c:c[0]=='P'); g.attack(a,[b],[x]); ok(a.back==[x],'halley')
print('rule tests passed:',n)
t=time.time(); use=Counter(); tn=0; none=0; r=random.Random(5)
for i in range(500):
    b=['rand','smart'][i%2]; m=3+i%6; g=Game(seats(r,m),i,b,check=True); w=g.play(); none+=w is None; use+=g.use; tn+=g.turns
print('500 checked games ok, unfinished',none,'avg turns',round(tn/500,1),'sec',round(time.time()-t,1)); 
print('never fired:',[c for c in CH if not use[c] and c not in('kepler','wright','alhazen')]); print(use)
