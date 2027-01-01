"""อัจฉริยะเดือด - free-for-all rules engine. Each player has 2 characters, last one standing wins.
bot='rand': plays legal cards at whim.  bot='smart': same rules, simple sensible priorities."""
import random
from collections import Counter
SY=['phy','mat','bio','chem','ast','eng','art']
CH=dict(newton=(4,'phy'),einstein=(3,'phy'),faraday=(3,'phy'),schrodinger=(3,'phy'),hooke=(4,'phy'),alhazen=(4,'phy'),
 euclid=(3,'mat'),gauss=(3,'mat'),noether=(3,'mat'),fibonacci=(4,'mat'),cantor=(3,'mat'),darwin=(4,'bio'),pasteur=(3,'bio'),mendel=(4,'bio'),
 mendeleev=(3,'chem'),curie=(3,'phy','chem'),copernicus=(4,'ast'),galileo=(4,'ast'),kepler=(3,'ast'),halley=(4,'ast'),leavitt=(3,'ast'),
 archimedes=(3,'eng'),tesla=(3,'eng'),lovelace=(3,'eng'),watt=(4,'eng'),wright=(4,'eng'),davinci=(4,'art'),michelangelo=(4,'art'),vangogh=(3,'art'),durer=(3,'art'),hokusai=(4,'art'))
WEAP=dict(press=1,microscope=1,vacuum=2,compass=2,kite=2,coil=3,claw=3,babbage=3,telescope=4)
import os
if os.environ.get('BLANK'): CH.update(blank3=(3,'chem'),blank4=(4,'bio'))   # no-skill reference characters
BAL=set((os.environ.get('BAL') or '').split(','))-{''}   # names of characters whose balanced version is on ('all' = every one)
if BAL:
    if 'all' in BAL: BAL=set('wright newton michelangelo davinci curie einstein fibonacci tesla pasteur hooke faraday alhazen galileo copernicus noether leavitt lovelace kepler hokusai darwin archimedes euclid vangogh gauss mendeleev mendel watt durer schrodinger cantor halley'.split())
if BAL: CH.update(lavoisier=(4,'chem'),dalton=(3,'chem'),nobel=(4,'chem')); BAL|={'lavoisier','dalton','nobel'}   # chemists added later, balanced rules only
if BAL: CH.update(turing=(3,'mat')); BAL|={'turing'}   # added 2026-12-25, balanced rules only
TUR=[int(x) for x in os.environ.get('TUR','3,1,2,1').split(',')]   # symbols named, cards drawn on a miss, end-of-turn: below this many cards, draw this many
KEP=[int(x) for x in os.environ.get('KEP','1,3').split(',')]   # Kepler: hits per turn that draw, cards each
KEPB=int(os.environ.get('KEPB','1'))   # Kepler: cards when the attack is blocked instead (shares the once a turn)
LEV=[int(x) for x in os.environ.get('LEV','0,4').split(',')]   # Archimedes: 1 = every lever draws, cards each
COP=int(os.environ.get('COP','1'))   # Copernicus: blocked attacks per turn that draw
PRESS=int(os.environ.get('PRESS','99'))   # printing press: attacks per turn
BOOM=('chem','phy')
ARTISTS={c:v for c,v in CH.items() if v[1]=='art'}       # set aside for now; put back with ARTISTS=1
if BAL and not os.environ.get('ARTISTS'):
    for c in ARTISTS: del CH[c]
    SY.remove('art')                                      # their symbol leaves the command deck too
# extra text on fragile characters: while 3+ players are left, others count +1 distance to them
FAR=set((os.environ.get('FAR') or 'einstein curie lovelace archimedes gauss faraday noether leavitt mendeleev schrodinger euclid dalton turing').split()) if BAL else set()
GUESS=4
PAS=[int(x) for x in os.environ.get('PAS','2,1').split(',')]   # Pasteur: cards drawn for one bio card, lab distance
if PAS[1] and BAL: FAR.add('pasteur')
START=int(os.environ.get('START','0'))
LIFE=os.environ.get('LIFE','max')
SLOT={**{w:'weapon' for w in WEAP},'cage':'armour','flask':'armour','beagle':'far','rocket':'near'}
TOOLS=['press']*2+['microscope','vacuum','compass','kite','coil','claw','babbage','telescope']+['cage']*2+['flask']+['beagle']*3+['rocket']*3
TRICKS=dict(dismantle=6,steal=5,grant=4,negate=4,debate=3,revolt=3,suspend=3,oral=2,meeting=2,joint=2,prize=1,bomb=1)
def deck():
    k=['A']*32+['P']*16+['H']*9+TOOLS+[t for t,n in TRICKS.items() for _ in range(n)]
    assert len(k)==112
    return [(t,SY[i%len(SY)],i) for i,t in enumerate(k)]          # 16 of every symbol, spread over all card types
VAL=dict(H=9,grant=8,P=6,A=5,steal=7,negate=6,dismantle=6,joint=6,suspend=6,debate=4,revolt=5,oral=5,meeting=4,prize=2,bomb=1)
val=lambda c:VAL.get(c[0],5)
class Over(Exception): pass
class P:
    def __init__(s,i,chars):
        s.i=i; s.ch=set(chars); s.names=chars; s.f={f for c in chars for f in CH[c][1:]}
        s.max=sum(CH[c][0] for c in chars)-3 if LIFE=='sum' else max(CH[c][0] for c in chars); s.life=s.max; s.hand=[]; s.eq={}; s.judge=[]; s.imm=set(); s.back=[]; s.down=[]; s.alive=True; s.pri=False; s.lv=s.fa=s.kep=s.cpb=0; s.once=set()
class Game:
    def __init__(g,seats,seed,bot='rand',log=False,check=False):
        g.r=random.Random(seed); g.d=deck(); g.r.shuffle(g.d); g.dis=[]; g.p=[P(i,c) for i,c in enumerate(seats)]
        g.bots=[bot]*len(seats) if isinstance(bot,str) else bot; g.L=[] if log else None; g.check=check; g.use=Counter(); g.turns=0; g.order=[]; g.cause=Counter()
        for p in g.p: g.draw(p,4+(START*sum(CH[c][0]==3 for c in p.ch) if BAL else 0))   # 3-life characters start with extra cards
    def smart(g,p): return g.bots[p.i]=='smart'
    def yes(g,p,pr=.85): return True if g.smart(p) else g.r.random()<pr
    def say(g,*a):
        if g.L is not None: g.L.append(a)
    def alive(g,start=0): n=len(g.p); return [g.p[(start+k)%n] for k in range(n) if g.p[(start+k)%n].alive]
    def pop(g):
        if not g.d:
            if not g.dis: return None
            g.d,g.dis=g.dis,[]; g.r.shuffle(g.d)
        return g.d.pop()
    def draw(g,p,n):
        o=[]
        for _ in range(n):
            c=g.pop()
            if c is None: break
            p.hand.append(c); o.append(c)
        return o
    def drop(g,p,c): p.hand.remove(c); g.dis.append(c)
    def worst(g,p,n,keep=()):
        h=[c for c in p.hand if c not in keep]
        if len(h)<n: return None
        if g.smart(p): h.sort(key=val)
        else: g.r.shuffle(h)
        return h[:n]
    def flip(g,p,why):                       # ทดลอง
        c=g.pop()
        if c is None: return None
        g.say('flip',p.i,why,c); return c
    def dist(g,a,b):
        l=[x.i for x in g.p if x.alive]; k=abs(l.index(a.i)-l.index(b.i)); k=min(k,len(l)-k)
        return max(1,k+(1 if FAR&b.ch and sum(x.alive for x in g.p)>2 else 0)+('far' in b.eq)+('wright' in b.ch and not('wright' in BAL and len(b.eq)>1))-('near' in a.eq)-('kepler' in a.ch))
    def rng(g,p): return WEAP[p.eq['weapon'][0]] if 'weapon' in p.eq else 1
    def weapon(g,p): return p.eq['weapon'][0] if 'weapon' in p.eq else None
    def isA(g,p,c): return c[0]=='A' or(c[0]=='P' and 'schrodinger' in p.ch)
    def isP(g,p,c): return c[0]=='P' or(c[0]=='A' and 'schrodinger' in p.ch)or(c[1]=='mat' and 'euclid' in p.ch)or(c[1] in(('ast','art') if 'vangogh' in BAL else('ast',)) and 'vangogh' in p.ch)
    # ---- damage and death
    def hurt(g,p,n,why,src=None):
        if not p.alive: return
        p.life-=n; g.say('hurt',p.i,n,why,p.life); g.cause[why]+=n
        while p.life<1:
            h=[c for c in p.hand if c[0]=='H']
            if not h: return g.die(p)
            g.drop(p,h[0]); p.life+=1; g.say('save',p.i,p.life)
        if 'curie' in BAL and 'curie' in p.ch and why!='curie' and 'curie' not in p.once: p.once.add('curie'); g.draw(p,2)
        if 'vangogh' in BAL and 'vangogh' in p.ch: g.draw(p,1)
        if 'hooke' in p.ch and not('hooke' in BAL and('hooke' in p.once or why=='curie')): p.once.add('hooke'); g.draw(p,n+('hooke' in BAL and len(p.hand)<2)); g.use['hooke']+=1
    def die(g,p):
        p.alive=False; g.order.append(p.i); g.say('die',p.i)
        g.dis+=p.hand+list(p.eq.values())+p.judge+p.back+p.down; p.hand=[];p.eq={};p.judge=[];p.back=[];p.down=[]
        if sum(x.alive for x in g.p)==1: raise Over
    def respond(g,p,f,why,pr=.85):
        h=[c for c in p.hand if f(p,c)]
        if not h or not g.yes(p,pr): return None
        c=min(h,key=lambda c:(c[0]=='H',val(c))) if g.smart(p) else g.r.choice(h)
        if c[0]!='P' and f==g.isP: g.use['schrodinger' if c[0]=='A' and 'schrodinger' in p.ch else 'euclid' if c[1]=='mat' and 'euclid' in p.ch else 'vangogh']+=1
        if c[0]=='P' and f==g.isA: g.use['schrodinger']+=1
        g.drop(p,c); g.say('resp',p.i,c,why)
        if why=='block' and 'vangogh' in BAL and 'vangogh' in p.ch and c[1] in('ast','art') and c[0]!='P': g.draw(p,2)
        if 'schrodinger' in BAL and 'schrodinger' in p.ch and c[0]==('A' if f==g.isP else 'P'): g.draw(p,1)
        if 'euclid' in BAL and 'euclid' in p.ch and f==g.isP and c[1]=='mat': g.draw(p,3)
        return c
    # ---- attack
    def block(g,a,b,ign):
        if 'newton' in b.ch and not('newton' in BAL and b.pri):
            b.pri=True
            c=g.flip(b,'newton'); g.use['newton_try']+=1
            if c:
                if c[1] in(('phy','ast') if 'newton' in BAL and 'art' not in SY else('phy','art')): b.hand.append(c); g.use['newton']+=1; return True
                (b.hand if 'newton' in BAL else g.dis).append(c)
        if 'armour' in b.eq and b.eq['armour'][0]=='cage' and not ign:
            c=g.flip(b,'cage')
            if c:
                g.dis.append(c)
                if c[1] in('phy','eng'): return True
        return g.respond(b,g.isP,'block')
    def attack(g,a,ts,cards,need=1,free=False,why='attack',pierce=False):
        w=g.weapon(a); extra=0; g.say('attack',a.i,[t.i for t in ts],cards,why)
        if 'einstein' in BAL and 'einstein' in a.ch:
            if not a.e2: a.e2=True; extra=1; g.use['einstein']+=1
        elif 'einstein' in a.ch and not a.e2 and len(a.hand)>=(1 if 'einstein' in BAL else 2) and g.yes(a,.5):
            if not g.smart(a) or len(a.hand)>=4 or ts[0].life==2:
                for c in g.worst(a,1 if 'einstein' in BAL else 2): g.drop(a,c)
                a.e2=True; extra=1; g.use['einstein']+=1; g.say('skill',a.i,'einstein')
        returned=False
        for b in ts:
            if not b.alive or not a.alive: continue
            ok=True; push=0; left=max(need,2 if w=='microscope' else 1)
            if w=='telescope' and b.hand:                   # look at one card, a blocking card is thrown away
                c=g.r.choice(b.hand); c[0]=='P' and g.drop(b,c)
            while left:
                k=g.block(a,b,w=='microscope')
                if not k: ok=False; break
                left-=1
                if left==0 and k is not True and push<2:       # แก้กลับ
                    h=[c for c in a.hand if c[1]==k[1]]
                    if h and g.yes(a,.5): c=min(h,key=val); g.drop(a,c); push+=1; left=1; g.use['push']+=1; g.say('push',a.i,c)
            if ok and w=='claw' and a.hand and g.yes(a,.5) and(not g.smart(a) or len(a.hand)>=2 or b.life==1):
                for c in g.worst(a,1): g.drop(a,c)
                ok=False; g.say('claw',a.i)
            if ok:
                g.say('blocked',b.i)
                if KEPB and 'kepler' in BAL and 'kepler' in a.ch and a.kep<KEP[0]: a.kep+=1; g.draw(a,KEPB)
                if 'copernicus' in BAL and 'copernicus' in a.ch and a.cpb<COP: a.cpb+=1; g.draw(a,2)
                if 'einstein' in BAL and 'einstein' in a.ch and len(a.hand)<3: g.draw(a,1)
                if 'halley' in BAL and 'halley' in a.ch and cards and not returned and 'halley' not in a.once: a.once.add('halley'); a.shots=max(0,a.shots-1); g.draw(a,1)
                if 'halley' in a.ch and not returned:
                    for c in cards:
                        if c in g.dis: g.dis.remove(c); (a.hand if 'halley' in BAL else a.back).append(c); returned=True
                    g.use['halley']+=returned
                continue
            n=1+extra+(w=='vacuum' and len(b.hand)<2)
            if w=='kite':
                c=g.flip(a,'kite')
                if c: g.dis.append(c); n+=c[1]=='phy'
            if w=='coil':
                if b.eq: s=g.r.choice(list(b.eq)); g.dis.append(b.eq.pop(s))
                elif b.hand: g.drop(b,g.r.choice(b.hand))
            l=g.alive(); j=l.index(b); nb=[x for x in {l[j-1],l[(j+1)%len(l)]} if x is not b and x is not a]; nb.sort(key=lambda x:x.i)
            g.hurt(b,n,why)
            if 'curie' in BAL and 'curie' in b.ch:              # radiation: whoever hits curie may lose 1
                c=g.flip(b,'curie')
                if c: g.dis.append(c); c[1] in('chem','phy') and g.hurt(a,1,'radiation')
            if 'kepler' in BAL and 'kepler' in a.ch and a.alive and a.kep<KEP[0]: a.kep+=1; g.draw(a,KEP[1])
            if 'hokusai' in BAL and 'hokusai' in a.ch and a.alive and not nb and 'hokusai' not in a.once: a.once.add('hokusai'); g.draw(a,2)
            if 'hokusai' in a.ch and a.alive and nb and(a.hand or 'hokusai' in BAL) and not('hokusai' in BAL and 'hokusai' in a.once) and g.yes(a,.5):
                if not g.smart(a) or len(a.hand)>1 or 'hokusai' in BAL:
                    t=min(nb,key=lambda x:x.life) if g.smart(a) else g.r.choice(nb)
                    a.once.add('hokusai'); 'hokusai' in BAL or g.drop(a,g.worst(a,1)[0]); g.use['hokusai']+=1; g.say('skill',a.i,'hokusai'); g.hurt(t,1,'hokusai')
    # ---- tricks
    def negated(g,src,t,kind,bad):
        for q in g.alive(src.i+1):
            h=[c for c in q.hand if c[0]=='negate']
            if not h or q is src: continue
            if (g.smart(q) and bad and q is t) or(not g.smart(q) and(bad and q is t and g.r.random()<.7 or q is not t and g.r.random()<.15)):
                g.drop(q,h[0]); g.say('negate',q.i,kind)
                k=[c for c in src.hand if c[0]=='negate']
                if k and g.yes(src,.5): g.drop(src,k[0]); g.say('negate',src.i,'negate'); continue
                return True
        return False
    def immune(g,t,kind,src=None):
        if 'pasteur' in t.ch and t is not src:
            if kind in t.imm:
                g.use['pasteur']+=1; return True
            t.imm.add(kind)
            if 'pasteur' in BAL: t.imm={kind}               # only the latest kind
        return False
    def take(g,t,a,steal):
        opts=[('h',None)]*bool(t.hand)+[('e',s) for s in t.eq]+([('j',c) for c in t.judge] if t is a else [])
        if not opts: return
        if g.smart(a) and t.eq and g.r.random()<.5: opts=[o for o in opts if o[0]=='e']
        k,s=g.r.choice(opts)
        c=t.hand.pop(g.r.randrange(len(t.hand))) if k=='h' else t.eq.pop(s)
        (a.hand if steal else g.dis).append(c)
    def trick(g,a,kind,t=None,card=None):
        g.say('trick',a.i,kind,None if t is None else t.i); O=[x for x in g.alive(a.i+1) if x is not a]
        one=kind in('dismantle','steal','debate','suspend')
        if one:
            if g.immune(t,kind) or g.negated(a,t,kind,True): return
        if kind=='grant':
            if not g.negated(a,a,kind,False): g.draw(a,2)
        elif kind=='joint':
            f=[x for x in O if x.f&a.f]
            if g.negated(a,a,kind,False): return
            g.draw(a,2)
            if f: g.draw(max(f,key=lambda x:-len(x.hand)) if g.smart(a) else g.r.choice(f),2)
        elif kind in('dismantle','steal'): g.take(t,a,kind=='steal')
        elif kind=='debate':
            x,y=t,a
            while x.alive and y.alive:
                if not g.respond(x,g.isA,'debate'): g.hurt(x,1,'debate'); break
                x,y=y,x
        elif kind in('revolt','oral'):
            for x in O:
                if not x.alive: continue
                if 'armour' in x.eq and x.eq['armour'][0]=='flask' or g.immune(x,kind) or g.negated(a,x,kind,True): continue
                if not g.respond(x,g.isA if kind=='revolt' else g.isP,kind): g.hurt(x,1,kind)
        elif kind=='meeting':
            o=[c for c in(g.pop() for _ in range(len(O)+2)) if c]
            for x in [a]+O:
                if o: c=max(o,key=val) if g.smart(x) else g.r.choice(o); o.remove(c); x.hand.append(c)
            a.hand+=o                                       # one more than people: the last one is the player's too
        elif kind=='prize':
            for x in [a]+O: x.life=min(x.max,x.life+1)
    def usetrick(g,a,c,t):
        k=c[0]
        if c in a.hand: a.hand.remove(c)
        if k=='bomb': g.alive(a.i+1)[0].judge.append(c); g.say('trick',a.i,k,None); return
        if k=='suspend':
            g.say('trick',a.i,k,t.i)
            if g.immune(t,k) or g.negated(a,t,k,True): g.dis.append(c)
            else: t.judge.append(c)
        else: g.dis.append(c); g.trick(a,k,t)
        if a.alive and 'leavitt' in BAL and 'leavitt' in a.ch and a.lv<99: a.lv+=1; g.draw(a,1+(c[1]=='ast' and len(a.hand)<4))
        if a.alive and 'durer' in a.ch and not a.dur and k!='suspend' and(a.hand or 'durer' in BAL) and(t is None or t.alive) and g.yes(a,.85 if 'durer' in BAL else .5):
            if k in('dismantle','steal') and not(t.hand or t.eq): return
            if g.smart(a) and k in('prize','meeting','debate'): return
            a.dur=True; 'durer' in BAL or g.drop(a,g.worst(a,1)[0]); g.use['durer']+=1; g.say('skill',a.i,'durer'); 'durer' in BAL and g.draw(a,1); g.trick(a,k,t)
    def targets(g,a,k):
        O=[x for x in g.p if x.alive and x is not a]
        if 'pasteur' in BAL: O=[x for x in O if not('pasteur' in x.ch and k in x.imm)] or(O if a.down and a.down[0][0]==k else [])   # no use on someone immune
        if k=='steal': return [x for x in O if(x.hand or x.eq) and('leavitt' in a.ch or g.dist(a,x)<=1)]
        if k=='dismantle': return [x for x in O if x.hand or x.eq]
        if k=='suspend': return [x for x in O if not any(c[0]=='suspend' for c in x.judge)]
        return O
    def pick(g,a,ts,k='A'):
        if not g.smart(a): return g.r.choice(ts)
        def sc(t):
            s=t.life*2+len(t.hand)*.6+g.r.random()
            if 'galileo' in a.ch and t.i==a.seen and k=='A': s+=-3 if not any(g.isP(t,c) for c in t.hand) else 3
            return s
        return min(ts,key=sc) if k!='suspend' else max(ts,key=lambda t:len(t.hand)+g.r.random())
    # ---- play phase
    def acts(g,a):
        o=[]; w=g.weapon(a); O=[x for x in g.p if x.alive and x is not a]
        near=[x for x in O if g.dist(a,x)<=g.rng(a)]; can=a.shots<(PRESS if w=='press' else 1)
        ts=O if 'copernicus' in a.ch and not a.cop else near
        for c in a.hand:
            k=c[0]
            if g.isA(a,c) and can and ts: o.append(('A',c))
            if k=='H' and a.life<a.max: o.append(('H',c))
            if k in SLOT: o.append(('T',c))
            if k in TRICKS and k!='negate':
                if k in('dismantle','steal','debate','suspend') and not g.targets(a,k): continue
                o.append(('K',c))
        if w=='compass' and can and near and a.hand: o.append(('two',None))
        if 'archimedes' in a.ch and (can and O if 'archimedes' in BAL else near) and(a.eq or any(c[0] in SLOT for c in a.hand)): o.append(('lever',None))
        if 'darwin' in a.ch and not a.dar and a.hand: o.append(('darwin',None))
        if 'pasteur' in a.ch and 'pasteur' in BAL and 'pasteur' not in a.once and any(c[1]=='bio' for c in a.hand): o.append(('pasteur',None))
        if 'nobel' in a.ch and 'nobel' not in a.once and a.hand and near: o.append(('nobel',None))
        if 'curie' in a.ch and not a.cur and a.life>(a.max-1 if 'curie' in BAL else 1): o.append(('curie',None))
        if 'mendeleev' in a.ch and 'mendeleev' not in BAL and not a.men: o.append(('mendeleev',None))
        if 'tesla' in a.ch and not a.tes and any(x.eq for x in g.p if x.alive and not('tesla' in BAL and x is a)) and not('tesla' in BAL and len(a.eq)>3): o.append(('tesla',None))
        return o
    def choose(g,a,o):
        if not g.smart(a): return None if g.r.random()<.1 else g.r.choice(o)
        def s(x):
            k,c=x; low=min(t.life for t in g.p if t.alive and t is not a)
            if k=='H': return 60 if a.life<=2 or len(a.hand)>a.life else 0
            if k=='mendeleev': return 95
            if k=='T': return 80 if SLOT[c[0]] not in a.eq else(0 if 'davinci' not in a.ch else 40)
            if k=='curie': return 90 if a.life>=3 or(a.life==2 and any(c[0]=='H' for c in a.hand)) else 0
            if k=='tesla': return 78 if any(set(t.eq)-set(a.eq) for t in g.p if t.alive and t is not a) else 0
            if k=='K' and c[0] in('revolt','oral') and all('armour' in t.eq and t.eq['armour'][0]=='flask' for t in g.p if t.alive and t is not a): return 0
            if k=='K': return dict(grant=92,joint=88,steal=75,dismantle=74,suspend=72,revolt=58,oral=58,meeting=85,prize=45 if a.life<a.max else 0,bomb=56,debate=54 if sum(g.isA(a,c) for c in a.hand)>=2 else 0)[c[0]]
            if k=='A': return 65 if c[0]=='A' else 35 if sum(q[0]=='P' for q in a.hand)>=(1 if 'schrodinger' in BAL else 2) else 0
            if k=='lever': return(66 if 'archimedes' in BAL else 56) if any(c[0] in SLOT for c in a.hand) else 0
            if k=='two': return 40 if min(val(c) for c in a.hand)<=6 else 0
            if k=='pasteur': return 70 if a.life<a.max else 64
            if k=='nobel': return 45 if min(val(c) for c in a.hand)<=6 else 0
            if k=='darwin': return 30 if sum(val(c)<=5 for c in a.hand)>=1 else 0
        b=max(o,key=lambda x:(s(x),g.r.random())); return b if s(b)>0 else None
    def do(g,a,x):
        k,c=x; played=True
        if k in('A','two'):
            O=[t for t in g.p if t.alive and t is not a]; near=[t for t in O if g.dist(a,t)<=g.rng(a)]
            ts=O if k=='A' and 'copernicus' in a.ch and not a.cop else near; t=g.pick(a,ts)
            if t not in near: a.cop=True; g.use['copernicus']+=1; 'copernicus' in BAL and g.draw(a,1)
            cs=[c] if k=='A' else g.worst(a,1)
            if k=='A' and c[0]=='P': g.use['schrodinger']+=1; 'schrodinger' in BAL and g.draw(a,1)
            for q in cs: g.drop(a,q)
            a.shots+=1; T=[t]
            if g.weapon(a)=='babbage': e=[q for q in near if q is not t]; g.r.shuffle(e); T+=e[:1]
            g.attack(a,T,cs)
        elif k=='H':
            g.drop(a,c); a.life+=1; g.say('heal',a.i,a.life)
        elif k=='T':
            a.hand.remove(c); s=SLOT[c[0]]; new=s not in a.eq
            if s in a.eq: g.dis.append(a.eq[s])
            a.eq[s]=c; g.say('tool',a.i,c)
            if 'davinci' in a.ch and not('davinci' in BAL and not new): a.once.add('davinci'); g.draw(a,1); g.use['davinci']+=1
            for q in g.p:
                if q.alive and(q is not a or 'faraday' in BAL) and 'faraday' in q.ch and('phy' in a.f or 'faraday' in BAL) and not('faraday' in BAL and q.fa>3): q.fa+=1; g.draw(q,1); g.use['faraday']+=1
        elif k=='K':
            t=None
            if c[0] in('dismantle','steal','debate','suspend'):
                ts=g.targets(a,c[0]); t=g.pick(a,ts,c[0])
                if c[0]=='steal' and g.dist(a,t)>1: g.use['leavitt']+=1
            g.usetrick(a,c,t)
        elif k=='lever':
            played=False; h=[q for q in a.hand if q[0] in SLOT]; ts=[t for t in g.p if t.alive and t is not a and('archimedes' in BAL or g.dist(a,t)<=g.rng(a))]; t=g.pick(a,ts)
            if h: q=g.r.choice(h); g.drop(a,q)
            else: q=a.eq.pop(g.r.choice(list(a.eq))); g.dis.append(q)
            a.shots+='archimedes' in BAL; g.use['archimedes']+=1; g.attack(a,[t],[],need=2,why='lever'); 'archimedes' in BAL and a.alive and 'lever' not in a.once and(LEV[0] or a.once.add('lever') or 1) and g.draw(a,LEV[1])
        else:
            played=False; g.say('skill',a.i,k)
            if k=='pasteur':
                a.once.add(k); h=[q for q in a.hand if q[1]=='bio']; g.drop(a,min(h,key=val) if g.smart(a) else g.r.choice(h)); a.life=min(a.max,a.life+1); g.draw(a,PAS[0])
            elif k=='nobel':
                a.once.add(k); g.use[k]+=1; ts=[t for t in g.p if t.alive and t is not a and g.dist(a,t)<=g.rng(a)]; t=g.pick(a,ts); g.drop(a,g.worst(a,1)[0])
                c=g.flip(a,'nobel')
                if c: g.dis.append(c); g.hurt(t,1,'nobel') if c[1] in BOOM else g.draw(a,1)
            elif k=='darwin':
                a.dar=True; h=[q for q in a.hand if val(q)<=5] if g.smart(a) else g.r.sample(a.hand,g.r.randint(1,len(a.hand)))
                if 'darwin' in BAL: h=sorted(h,key=val)[:4]
                for q in h: g.drop(a,q)
                g.draw(a,len(h)+('darwin' in BAL)*(1+(len(h)==4))); g.use[k]+=1
            elif k=='curie': a.cur=True; g.hurt(a,1,'curie'); a.alive and g.draw(a,3 if 'curie' in BAL else 2); g.use[k]+=1
            elif k=='mendeleev':
                a.men=True; g.use['mendeleev_try']+=1
                q=g.pop()
                if q:
                    t=q[1] if a.top==q else g.r.choice(SY)
                    if q[1]==t: a.hand.append(q); g.use[k]+=1
                    else: g.d.append(q)
            elif k=='tesla':
                a.tes=True; L=[t for t in g.p if t.alive]
                if g.smart(a): op=[(t,a,s) for t in L if t is not a for s in t.eq if s not in a.eq]
                elif 'tesla' in BAL: op=[(x,a,s) for x in L if x is not a for s in x.eq] or[(a,x,s) for x in L if x is not a for s in a.eq]
                else: op=[(x,y,s) for x in L for y in L if x is not y for s in x.eq]
                x,y,s=g.r.choice(op); u,v=x.eq.pop(s),y.eq.pop(s,None); y.eq[s]=u; g.use[k]+=1
                if v: x.eq[s]=v
                if 'tesla' in BAL: g.draw(a,2)
        if played and a.alive:
            a.cnt+=1
            if 'fibonacci' in a.ch and a.cnt in((3,) if 'fibonacci' in BAL else(3,5)): g.draw(a,(1+(len(a.hand)<4) if 'fibonacci' in BAL else 1) if a.cnt==3 else 2); g.use['fibonacci']+=1
    def turn(g,a):
        g.turns+=1; a.shots=a.cnt=a.lv=a.fa=a.kep=a.cpb=0; a.cop=a.dar=a.cur=a.men=a.tes=a.dur=a.e2=a.pri=False; a.once=set(); a.seen=None; a.top=None; g.say('turn',a.i,a.life,len(a.hand))
        for q in g.alive(a.i+1):                       # เลิฟเลซ: face-down trick, opened in someone else's turn
            if q is not a and q.down and g.r.random()<(1 if 'lovelace' in BAL else .5):
                c=q.down[0]; ts=g.targets(q,c[0]) if c[0] in('dismantle','steal','debate','suspend') else [None]
                if ts:
                    q.down.pop(); q.dur=True; g.use['lovelace']+=1; 'lovelace' in BAL and g.draw(q,4); g.say('skill',q.i,'lovelace'); g.usetrick(q,c,g.pick(q,ts,c[0]) if ts[0] else None)
                    if not a.alive: return
        if a.back: a.hand+=a.back; a.back=[]
        if 'galileo' in a.ch: a.seen=g.r.choice([x for x in g.p if x.alive and x is not a]).i; g.use['galileo']+=1
        if 'alhazen' in BAL and 'alhazen' in a.ch:
            c=g.flip(a,'alhazen'); c and(a.hand if c[1]!='eng' else g.dis).append(c)
        if 'mendeleev' in BAL and 'mendeleev' in a.ch:       # names GUESS symbols, turns 2 cards from the BOTTOM (gauss cannot see them)
            got=0; said=g.r.sample(SY,GUESS)
            for _ in range(2):
                q=g.d.pop(0) if g.d else None
                if q: hit=q[1] in said; (a.hand if hit else g.dis).append(q); g.use['mendeleev']+=hit; got+=hit
            if not got: g.draw(a,2)
        if 'galileo' in BAL and 'galileo' in a.ch:
            t=g.p[a.seen]; h=[c for c in t.hand if c[1] in('ast','phy')]
            if h: c=max(h,key=val) if g.smart(a) else g.r.choice(h); t.hand.remove(c); g.dis.append(c)
            elif len(a.hand)<2: g.draw(a,1)
        if 'turing' in a.ch:                                 # names symbols, turns over one random card of someone's hand: a match is taken
            l=[x for x in g.p if x.alive and x is not a and x.hand]; said=g.r.sample(SY,TUR[0]); c=None
            if l: t=max(l,key=lambda x:len(x.hand)) if g.smart(a) else g.r.choice(l); c=g.r.choice(t.hand)
            if c and c[1] in said: t.hand.remove(c); a.hand.append(c); g.use['turing']+=1
            else: g.draw(a,TUR[1])
        if 'gauss' in a.ch and len(g.d)>=3:
            t=[g.d.pop() for _ in range(3)]; g.use['gauss']+=1
            if g.smart(a): t.sort(key=val)               # best last
            else: g.r.shuffle(t)
            a.hand.append(t.pop())
            if len(a.hand)<3: a.hand.append(t.pop())
            g.dis+=t                                     # the rest go to the discard pile
        skip=False
        for c in a.judge[::-1]:
            a.judge.remove(c)
            if c[0]=='suspend':
                g.dis.append(c); f=[q for q in(g.flip(a,'suspend'),g.flip(a,'suspend')) if q]; g.dis+=f; skip=not any(q[1] in a.f for q in f)
            else:
                q=g.flip(a,'bomb'); q and g.dis.append(q)
                if q and q[1]=='chem': g.dis.append(c); g.hurt(a,3,'bomb')
                else:
                    for x in g.alive(a.i+1):
                        if not any(z[0]=='bomb' for z in x.judge): x.judge.append(c); break
                    else: g.dis.append(c)
            if not a.alive: return
        n=2
        if 'michelangelo' in BAL and 'michelangelo' in a.ch:
            z=[c for c in g.dis[-4:] if c[1]=='art']
            if z: c=max(z,key=val); g.dis.remove(c); a.hand.append(c); g.use['michelangelo']+=1
        elif 'michelangelo' in a.ch and g.dis and g.yes(a,.5):
            z=g.dis
            if z: c=max(z,key=val) if g.smart(a) else g.r.choice(z); g.dis.remove(c); a.hand.append(c); n=1; g.use['michelangelo']+=1
        got=g.draw(a,n)
        if 'mendel' in a.ch and len(got)==2 and got[0][1]==got[1][1]: g.draw(a,5 if 'mendel' in BAL else 1); g.use['mendel']+=1
        if 'dalton' in a.ch: g.draw(a,1); g.use['dalton']+=1
        a.m0=len(a.hand)
        if not skip:
            for _ in range(60):
                o=g.acts(a)
                x=g.choose(a,o) if o else None
                if x is None: break
                g.do(a,x); g.check and g.verify()
                if not a.alive: return
        else: g.say('skip',a.i)
        if 'lovelace' in a.ch and not a.down:
            h=[c for c in a.hand if c[0] in TRICKS and c[0] not in('negate','bomb')]
            if h and g.yes(a,.85 if 'lovelace' in BAL else .5): c=g.r.choice(h); a.hand.remove(c); a.down=[c]
            elif not h and 'lovelace' in BAL: g.draw(a,2)
        if 'watt' in BAL and 'watt' in a.ch and len(a.hand)<4: g.draw(a,min(3,4-len(a.hand)))
        if 'lavoisier' in a.ch and len(a.hand)<a.m0: g.use['lavoisier']+=1; g.draw(a,min(2,a.m0-len(a.hand)))
        if 'euclid' in BAL and 'euclid' in a.ch and len(a.hand)<3: g.draw(a,2)
        if 'cantor' in BAL and 'cantor' in a.ch and len(a.hand)<3: g.draw(a,2)
        if 'turing' in a.ch and len(a.hand)<TUR[2]: g.draw(a,TUR[3])
        if 'archimedes' in BAL and 'archimedes' in a.ch and not a.eq: g.draw(a,2+(len(a.hand)<3))
        if 'wright' in BAL and 'wright' in a.ch and len(a.hand)<3: g.draw(a,1+(len(a.hand)<2))
        if 'cantor' in a.ch:
            g.use['cantor']+=len(a.hand)>a.life
            if 'noether' in BAL and 'noether' in a.ch: g.draw(a,1+(len(a.hand)<3))
            return
        lim=a.life+2*('watt' in a.ch and 'watt' not in BAL)+('dalton' in a.ch); g.use['watt']+='watt' in a.ch and len(a.hand)>a.life
        x=len(a.hand)-lim
        if x>0:
            out=g.worst(a,x)
            for c in out: g.drop(a,c)
            if 'noether' in a.ch and not g.smart(a) and g.r.random()<.5:
                f=[q for q in g.p if q.alive and q is not a and 'mat' in q.f]
                if f: g.dis.remove(out[0]); g.r.choice(f).hand.append(out[0]); g.use['noether']+=1
        if 'noether' in BAL and 'noether' in a.ch: g.draw(a,1+(len(a.hand)<3))      # after discarding
    def verify(g):
        a=g.d+g.dis+[c for p in g.p for c in p.hand+list(p.eq.values())+p.judge+p.back+p.down]
        assert len(a)==112 and len({c[2] for c in a})==112,(len(a))
        for p in g.p:
            assert p.life<=p.max and(not p.alive or p.life>=1)
            assert all(SLOT[c[0]]==s for s,c in p.eq.items())
    def play(g,cap=600):
        i=g.r.randrange(len(g.p)); g.first=i
        try:
            while g.turns<cap:
                if g.p[i].alive: g.turn(g.p[i]); g.check and g.verify()
                i=(i+1)%len(g.p)
        except Over: g.check and g.verify(); return next(p.i for p in g.p if p.alive)
        return None
def seats(r,n):
    c=list(CH); r.shuffle(c); return [(c[2*i],c[2*i+1]) for i in range(n)]
