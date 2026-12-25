"""Engraving-look card art: soft grey shapes -> variable-width line screen + ink outlines + hand tint."""
import cairo, numpy as np, math, random
from PIL import Image, ImageFilter
import os
W,H=1300,1000; S=int(os.environ.get("ART_S",2)); PI=math.pi
yy,xx=np.mgrid[0:H*S,0:W*S].astype(np.float32)/S
wob=3*np.sin(xx/97+yy/61)+2*np.sin(yy/43-xx/131)
def surf():
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*S,H*S); c=cairo.Context(s); c.scale(S,S)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); return s,c
def arr(s): return np.ndarray((H*S,W*S,4),np.uint8,s.get_data()).astype(np.float32)/255
class Art:
    def __init__(self): self.ink=np.zeros((H*S,W*S),np.float32); self.tint=np.ones((H*S,W*S,3),np.float32)
    def tone(self,fn,ang=20,pitch=9,gain=1.0,center=None):
        s,c=surf(); fn(c); a=arr(s); al=a[...,3]; g=np.where(al>0,a[...,0]/np.maximum(al,1e-3),1); d=np.clip((1-g)*gain,0,1)
        def scr(an,p):
            if center: u=np.hypot(xx-center[0],yy-center[1])+wob*.5
            else:
                t=math.radians(an); u=xx*math.sin(t)+yy*math.cos(t)+wob
            return np.abs((u/p)%1-.5)*2
        k=np.clip((d*.92-scr(ang,pitch))*pitch*S/3+.5,0,1)*(d>.05)
        d2=np.clip((d-.5)*1.7,0,1); center=None
        k=np.maximum(k,np.clip((d2*.8-scr(ang+62,pitch))*pitch*S/3+.5,0,1)*(d2>.04))
        self.ink=self.ink*(1-al)+k*al
    def line(self,fn):
        s,c=surf(); c.set_source_rgb(0,0,0); fn(c); al=arr(s)[...,3]; self.ink=np.maximum(self.ink,al)
    def erase(self,fn):
        s,c=surf(); c.set_source_rgb(0,0,0); fn(c); self.ink*=1-arr(s)[...,3]
    def wash(self,fn,blur=5):
        s,c=surf(); fn(c); a=arr(s); im=Image.fromarray((np.dstack([a[...,2],a[...,1],a[...,0],a[...,3]])*255).astype(np.uint8)).resize((W,H)).filter(ImageFilter.GaussianBlur(blur)).resize((W*S,H*S))
        a=np.asarray(im).astype(np.float32)/255; self.tint*=(1-a[...,3:])+a[...,:3]
    def save(self,name,paper=(243,231,203)):
        rng=np.random.default_rng(sum(map(ord,name)))
        n=np.asarray(Image.fromarray((rng.random((60,78))*255).astype(np.uint8)).resize((W,H),3)).astype(np.float32)/255-.5
        f=rng.normal(0,1,(H,W)).astype(np.float32)
        ink=np.asarray(Image.fromarray((self.ink*255).astype(np.uint8)).resize((W,H),Image.LANCZOS)).astype(np.float32)/255
        t=np.asarray(Image.fromarray((self.tint*255).clip(0,255).astype(np.uint8)).resize((W,H),Image.LANCZOS)).astype(np.float32)/255
        p=np.array(paper,np.float32)*(1+n[...,None]*.09+f[...,None]*.012)*t
        ink=np.clip(ink*(1+f*.06),0,1)[...,None]*.94
        Image.fromarray((p*(1-ink)+np.array([38,24,16])*ink).clip(0,255).astype(np.uint8)).save(f'art/{name}.png')
# helpers
def poly(c,p):
    c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path()
def lin(c,x0,y0,x1,y1,*st):
    g=cairo.LinearGradient(x0,y0,x1,y1); [g.add_color_stop_rgb(o,v,v,v) for o,v in st]; c.set_source(g)
def rad(c,x,y,r,lx=-.35,ly=-.4,a=.98,b=.12):
    g=cairo.RadialGradient(x+lx*r,y+ly*r,r*.05,x+lx*r*.4,y+ly*r*.4,r*1.15); g.add_color_stop_rgb(0,a,a,a); g.add_color_stop_rgb(1,b,b,b); c.set_source(g)
def sky(A,lo=.93,hi=.62,ang=0,pitch=13):
    def f(c): lin(c,0,0,0,H,(0,hi),(.6,lo),(1,lo)); c.paint()
    A.tone(f,ang,pitch)
def ball(A,x,y,r,ang=25,pitch=8,w=4,**k):
    A.tone(lambda c:(rad(c,x,y,r,**k),c.arc(x,y,r,0,7),c.fill()),ang,pitch)
    A.line(lambda c:(c.set_line_width(w),c.arc(x,y,r,0,7),c.stroke()))
def stroke(A,pts,w=4,close=False,dash=None):
    def f(c):
        c.set_line_width(w); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
        if close: c.close_path()
        if dash: c.set_dash(dash)
        c.stroke()
    A.line(f)
def quad(A,p,st,axis,ang=0,pitch=8,w=4):
    A.tone(lambda c:(lin(c,*axis,*st),poly(c,p),c.fill()),ang,pitch); stroke(A,p,w,True)
def tube(A,x0,y0,x1,y1,r0,r1,pitch=8,w=4):
    a=math.atan2(y1-y0,x1-x0); nx,ny=-math.sin(a),math.cos(a); r=max(r0,r1); mx,my=(x0+x1)/2,(y0+y1)/2
    p=[(x0+nx*r0,y0+ny*r0),(x1+nx*r1,y1+ny*r1),(x1-nx*r1,y1-ny*r1),(x0-nx*r0,y0-ny*r0)]
    quad(A,p,[(0,.08),(.3,.45),(.68,.98),(1,.4)],(mx+nx*r,my+ny*r,mx-nx*r,my-ny*r),-math.degrees(a),pitch,w)
def table(A,y):
    quad(A,[(-20,y),(W+20,y),(W+20,H+20),(-20,H+20)],[(0,.75),(1,.3)],(0,y,0,H),0,12,5)

def newton():
    A=Art(); A.tone(lambda c:(lin(c,0,0,0,H,(0,.18),(1,.4)),c.paint()),0,11)
    ap,bl,br=(650,215),(410,655),(890,655)
    A.erase(lambda c:(c.set_line_width(30),c.move_to(-20,640),c.line_to(545,440),c.stroke()))
    cols=[(.86,.16,.13),(.95,.5,.1),(.98,.85,.2),(.25,.62,.3),(.15,.55,.75),(.2,.28,.65),(.48,.22,.6)]
    for i,cl in enumerate(cols):
        q=[(745,408+i*9),(1330,330+i*68),(1330,398+i*68),(745,417+i*9)]
        A.erase(lambda c:(poly(c,q),c.fill())); A.wash(lambda c:(c.set_source_rgb(*cl),poly(c,q),c.fill()),3)
        stroke(A,[q[0],q[1]],2.5)
    stroke(A,[(745,471),(1330,806)],2.5)
    quad(A,[ap,bl,br],[(0,.97),(.5,.8),(1,.35)],(460,300,860,660),62,10,7)
    quad(A,[ap,br,(965,600),(727,175)],[(0,.5),(1,.12)],(700,300,930,600),-60,8,6)
    A.wash(lambda c:(c.set_source_rgba(.75,.88,.92,1),poly(c,[ap,bl,br,(965,600),(727,175)]),c.fill()))
    A.erase(lambda c:(c.set_line_width(9),c.move_to(545,440),c.line_to(747,440),c.stroke()))
    table(A,790); quad(A,[(560,655),(740,655),(720,730),(580,730)],[(0,.3),(.4,.95),(1,.2)],(560,0,740,0),90,8)
    quad(A,[(470,730),(830,730),(870,800),(430,800)],[(0,.25),(.4,.9),(1,.15)],(430,0,870,0),0,8)
    ball(A,215,800,82,w=6); stroke(A,[(215,728),(222,690),(240,668)],9)
    A.tone(lambda c:(lin(c,240,660,320,700,(0,.9),(1,.3)),c.move_to(228,690),c.curve_to(250,640,310,640,335,672),c.curve_to(300,700,260,705,228,690),c.fill()),40,7)
    A.line(lambda c:(c.set_line_width(4),c.move_to(228,690),c.curve_to(250,640,310,640,335,672),c.curve_to(300,700,260,705,228,690),c.stroke()))
    A.wash(lambda c:(c.set_source_rgb(.88,.42,.32),c.arc(215,800,82,0,7),c.fill()))
    A.save('newton')
def euclid():
    A=Art(); sky(A,.97,.8,0,15); r=250; a,b=(525,560),(775,560); t=(650,560-r*math.sqrt(3)/2)
    A.tone(lambda c:(lin(c,400,300,800,600,(0,1),(1,.78)),poly(c,[a,b,t]),c.fill()),55,11)
    A.wash(lambda c:(c.set_source_rgba(.62,.76,.88,1),c.arc(*a,r,0,7),c.fill()),3); A.wash(lambda c:(c.set_source_rgba(.95,.7,.62,1),c.arc(*b,r,0,7),c.fill()),3)
    s_,c_=surf(); poly(c_,[a,b,t]); c_.fill(); m_=arr(s_)[...,3:]; A.tint=A.tint*(1-m_)+np.array([.97,.82,.42],np.float32)*m_
    for p in(a,b): A.line(lambda c:(c.set_line_width(6),c.arc(*p,r,0,7),c.stroke()))
    stroke(A,[a,b,t],9,True)
    for p in(a,b,t): A.line(lambda c:(c.arc(*p,13,0,7),c.fill()))
    # compass: hinge above, needle at a, pen on circle
    hx,hy=470,95; tube(A,hx,hy,a[0],a[1]-20,20,5,7); tube(A,hx,hy,(a[0]-r*.94),a[1]-r*.34,20,5,7); ball(A,hx,hy,40); tube(A,hx,hy-35,hx,hy-90,13,13,7)
    quad(A,[(60,860),(1240,810),(1250,890),(70,940)],[(0,.95),(1,.45)],(0,820,0,940),2,9,6)
    for i in range(48): 
        x=95+i*24; y=858-(x-60)*50/1180; stroke(A,[(x,y+3),(x+1,y+(34 if i%4==0 else 18))],3)
    A.wash(lambda c:(c.set_source_rgb(.85,.68,.42),poly(c,[(60,860),(1240,810),(1250,890),(70,940)]),c.fill()))
    A.save('euclid')
def darwin():
    A=Art(); sky(A,.96,.55,0,13)
    A.tone(lambda c:(rad(c,1010,250,130,0,0,1,.8),c.arc(1010,250,110,0,7),c.fill()),0,13); A.line(lambda c:(c.set_line_width(3),c.arc(1010,250,110,0,7),c.stroke()))
    quad(A,[(-20,760),(200,640),(330,610),(420,700),(620,735),(1320,745),(1320,850),(-20,850)],[(0,.85),(1,.35)],(0,600,0,850),15,10,4)
    quad(A,[(-20,830),(1320,830),(1320,1020),(-20,1020)],[(0,.8),(1,.3)],(0,820,0,1000),0,14,3)
    # branch
    def br(c): c.move_to(-20,800); c.curve_to(300,700,700,760,1320,640); c.line_to(1320,700); c.curve_to(760,820,340,770,-20,880); c.close_path()
    A.tone(lambda c:(lin(c,0,680,0,850,(0,.85),(1,.05)),br(c),c.fill()),-8,8); A.line(lambda c:(c.set_line_width(5),br(c),c.stroke()))
    # finch
    def body(c):
        c.move_to(420,330); c.curve_to(450,210,620,190,680,300); c.curve_to(740,400,860,440,930,560); c.line_to(1180,690); c.line_to(1130,745); c.line_to(880,665); c.curve_to(760,730,560,720,480,620); c.curve_to(410,530,400,430,420,330); c.close_path()
    A.erase(lambda c:(body(c),c.fill()))
    A.tone(lambda c:(lin(c,470,640,760,330,(0,.98),(.45,.75),(1,.2)),body(c),c.fill()),48,9); A.line(lambda c:(c.set_line_width(6),body(c),c.stroke()))
    def wing(c): c.move_to(640,400); c.curve_to(760,410,900,520,1040,665); c.curve_to(880,665,720,650,650,560); c.curve_to(620,510,615,450,640,400); c.close_path()
    A.tone(lambda c:(lin(c,640,600,850,470,(0,.6),(1,.08)),wing(c),c.fill()),28,9); A.line(lambda c:(c.set_line_width(5),wing(c),c.stroke()))
    for i in range(6): stroke(A,[(675+i*22,470+i*25),(1000-i*38,655-i*2)],4)
    def beak(c,k): 
        if k: c.move_to(425,285); c.curve_to(370,270,300,310,268,385); c.curve_to(330,392,380,392,428,385)
        else: c.move_to(290,392); c.curve_to(330,440,390,450,432,425); c.line_to(428,385)
        c.close_path()
    for k in(1,0): A.erase(lambda c:(beak(c,k),c.fill())); A.tone(lambda c:(lin(c,0,280,0,450,(0,.95),(1,.25)),beak(c,k),c.fill()),70,7); A.line(lambda c:(c.set_line_width(5),beak(c,k),c.stroke()))
    A.erase(lambda c:(c.arc(500,310,29,0,7),c.fill())); A.line(lambda c:(c.arc(500,310,21,0,7),c.fill(),c.set_line_width(4),c.arc(500,310,29,0,7),c.stroke())); A.erase(lambda c:(c.arc(493,302,6,0,7),c.fill()))
    rnd=random.Random(3)
    for _ in range(70):
        x=rnd.uniform(470,640); y=rnd.uniform(420,640); stroke(A,[(x,y),(x+14,y+18)],3)
    for x in(610,720): stroke(A,[(x,700),(x+8,745)],11); [stroke(A,[(x+8,745),(x+8+d,768)],8) for d in(-38,-8,28)]
    for x,y,r in((130,720,-1),(1130,600,-1),(260,820,1),(1010,790,1)):
        def lf(c): c.move_to(x,y); c.curve_to(x+20,y+70*r,x+100,y+90*r,x+150,y+70*r); c.curve_to(x+120,y+10*r,x+60,y-10*r,x,y); c.close_path()
        A.erase(lambda c:(lf(c),c.fill())); A.tone(lambda c:(lin(c,x,y,x+100,y+80*r,(0,.9),(1,.35)),lf(c),c.fill()),35,8); A.line(lambda c:(c.set_line_width(4),lf(c),c.stroke())); stroke(A,[(x,y),(x+145,y+68*r)],3)
        A.wash(lambda c:(c.set_source_rgb(.6,.75,.45),lf(c),c.fill()))
    A.wash(lambda c:(c.set_source_rgb(.86,.7,.5),body(c),c.fill()))
    A.save('darwin')
def copernicus():
    A=Art(); A.tone(lambda c:(rad(c,650,500,820,0,0,.95,.3),c.paint()),0,12); cx,cy=650,500
    rnd=random.Random(5)
    for _ in range(60):
        x,y=rnd.uniform(20,1280),rnd.uniform(20,980)
        if abs(math.hypot(x-cx,y-cy)-0)>470: A.erase(lambda c:(c.arc(x,y,rnd.choice([4,6,9]),0,7),c.fill()))
    A.erase(lambda c:(c.arc(cx,cy,468,0,7),c.fill()))
    A.line(lambda c:[(c.set_line_width(w),c.arc(cx,cy,r,0,7),c.stroke()) for r,w in((466,7),(440,3),(385,3),(325,3),(262,3),(200,3),(145,3))])
    for i in range(72):
        t=i*PI/36; stroke(A,[(cx+440*math.cos(t),cy+440*math.sin(t)),(cx+(466 if i%6 else 440)*math.cos(t),cy+(466 if i%6 else 440)*math.sin(t))],3)
    def ray(c):
        for i in range(24):
            t=i*PI/12; R=118 if i%2==0 else 98; c.move_to(cx+62*math.cos(t-.1),cy+62*math.sin(t-.1)); c.line_to(cx+R*math.cos(t),cy+R*math.sin(t)); c.line_to(cx+62*math.cos(t+.1),cy+62*math.sin(t+.1)); c.close_path()
    A.line(lambda c:(ray(c),c.fill())); A.erase(lambda c:(c.arc(cx,cy,66,0,7),c.fill())); ball(A,cx,cy,64,b=.55)
    A.wash(lambda c:(c.set_source_rgb(.97,.78,.3),c.arc(cx,cy,112,0,7),c.fill()),12)
    for r,t,s,cl in((145,.6,15,(.8,.7,.6)),(200,2.5,21,(.95,.8,.55)),(262,5.3,27,(.55,.75,.9)),(325,3.7,22,(.9,.5,.4)),(385,1.2,42,(.9,.75,.55)),(440,4.6,34,(.9,.82,.6))):
        x,y=cx+r*math.cos(t),cy+r*math.sin(t); A.erase(lambda c:(c.arc(x,y,s+8,0,7),c.fill())); ball(A,x,y,s,pitch=6); A.wash(lambda c:(c.set_source_rgb(*cl),c.arc(x,y,s,0,7),c.fill()),2)
        if r==262: ball(A,x+42,y-22,9,pitch=5,w=3)
        if r==440: A.line(lambda c:(c.save(),c.translate(x,y),c.rotate(-.4),c.scale(1,.28),c.arc(0,0,60,0,7),c.restore(),c.set_line_width(5),c.stroke()))
    A.save('copernicus')
def archimedes():
    A=Art(); sky(A,.95,.5,0,13)
    table(A,850)
    quad(A,[(700,560),(850,850),(550,850)],[(0,.95),(1,.15)],(560,0,850,0),70,9,6)
    import cmath
    x0,y0,x1,y1=130,745,1240,398; tube(A,x0,y0,x1,y1,15,22,7,5)
    ball(A,1030,215,218,ang=15,pitch=9,w=7)
    def land(c):
        c.move_to(900,120); c.curve_to(980,60,1080,90,1060,150); c.curve_to(1120,170,1110,240,1040,230); c.curve_to(1010,300,960,300,960,230); c.curve_to(890,220,870,170,900,120); c.close_path()
        c.move_to(1080,290); c.curve_to(1150,260,1200,300,1160,350); c.curve_to(1110,390,1060,350,1080,290); c.close_path()
    A.tone(lambda c:(c.set_source_rgb(.4,.4,.4),land(c),c.fill()),65,8); A.line(lambda c:(c.set_line_width(4),land(c),c.stroke()))
    A.wash(lambda c:(c.set_source_rgb(.62,.8,.88),c.arc(1030,215,216,0,7),c.fill()),3); A.wash(lambda c:(c.set_source_rgb(.85,.85,.5),land(c),c.fill()),3)
    # hand pressing from left
    def hand(c):
        c.move_to(-20,470); c.line_to(120,540); c.curve_to(190,560,270,590,300,640); c.curve_to(320,680,290,720,250,712)
        c.curve_to(240,745,200,755,178,738); c.curve_to(150,760,110,755,100,725); c.curve_to(70,720,50,690,40,660); c.line_to(-20,640); c.close_path()
    A.erase(lambda c:(hand(c),c.fill())); A.tone(lambda c:(lin(c,60,740,160,540,(0,.35),(.5,.85),(1,.95)),hand(c),c.fill()),50,8); A.line(lambda c:(c.set_line_width(6),hand(c),c.stroke()))
    stroke(A,[(250,712),(236,672),(200,650)],5); stroke(A,[(178,738),(168,694),(135,668)],5); stroke(A,[(100,725),(100,695),(80,668)],5)
    def cuff(c): c.move_to(-20,410); c.line_to(70,480); c.curve_to(100,560,80,640,50,700); c.line_to(-20,720); c.close_path()
    A.erase(lambda c:(cuff(c),c.fill())); A.tone(lambda c:(lin(c,0,430,0,700,(0,.9),(1,.25)),cuff(c),c.fill()),80,10); A.line(lambda c:(c.set_line_width(5),cuff(c),c.stroke()))
    A.wash(lambda c:(c.set_source_rgb(.78,.5,.42),cuff(c),c.fill())); A.wash(lambda c:(c.set_source_rgb(.82,.68,.45),poly(c,[(700,560),(850,850),(550,850)]),c.fill()))
    A.save('archimedes')
def refute():
    A=Art(); A.tone(lambda c:(rad(c,650,480,820,0,0,1,.25),c.paint()),0,12,center=(650,480))
    pg=[(330,190),(930,130),(990,800),(390,865)]
    A.erase(lambda c:(poly(c,pg),c.fill())); quad(A,pg,[(0,1),(.75,.95),(1,.6)],(330,200,990,800),-6,12,6)
    for i in range(13):
        y=265+i*42; x=385+i*4; L=(480,500,430,490,300)[i%5]; stroke(A,[(x+k,y-k*.1+4*math.sin(k/9+i*2)) for k in range(0,L,5)],4)
    for d in(1,-1):
        L=[(650-d*250,235),(650+d*250,725)]; 
        A.line(lambda c:(c.set_line_width(24),c.move_to(*L[0]),c.line_to(*L[1]),c.stroke()))
        A.wash(lambda c:(c.set_source_rgb(.8,.15,.1),c.set_line_width(30),c.move_to(*L[0]),c.line_to(*L[1]),c.stroke()),2)
        A.erase(lambda c:(c.set_line_width(20),c.move_to(*L[0]),c.line_to(*L[1]),c.stroke()))
        A.tone(lambda c:(c.set_source_rgb(.55,.55,.55),c.set_line_width(20),c.move_to(*L[0]),c.line_to(*L[1]),c.stroke()),45,7)
    # quill
    def fe(c): c.move_to(870,640); c.curve_to(860,430,960,180,1220,50); c.curve_to(1240,300,1130,520,905,665); c.close_path()
    A.erase(lambda c:(fe(c),c.fill())); A.tone(lambda c:(lin(c,900,350,1160,480,(0,.97),(.5,.8),(.52,.5),(1,.25)),fe(c),c.fill()),-15,9); A.line(lambda c:(c.set_line_width(5),fe(c),c.stroke()))
    stroke(A,[(1190,90),(1050,330),(890,650),(800,775)],8); stroke(A,[(806,768),(780,808)],13)
    for p in((925,470),(1190,330)): A.erase(lambda c:(c.set_line_width(8),c.move_to(*p),c.line_to(1010 if p[0]<1000 else 1075,430 if p[0]<1000 else 330),c.stroke()))
    A.line(lambda c:[(c.arc(x,y,r,0,7),c.fill()) for x,y,r in((770,830,12),(735,860,7),(800,870,16),(850,850,6))])
    A.save('refute')
def flask():
    A=Art(); sky(A,.95,.45,0,12); table(A,820); cx,cy,r=560,610,215
    def out(c):
        c.arc(cx,cy,r,-PI/2+.27,PI*1.5-.27); c.line_to(cx-50,300); c.curve_to(cx-50,110,cx+190,60,cx+290,190); c.curve_to(cx+370,310,cx+440,420,cx+560,330)
        c.line_to(cx+580,365); c.curve_to(cx+440,480,cx+330,360,cx+250,220); c.curve_to(cx+170,110,cx+50,170,cx+55,300); c.close_path()
    A.erase(lambda c:(out(c),c.fill())); A.tone(lambda c:(rad(c,cx,cy,r*1.5,-.3,-.3,1,.45),out(c),c.fill()),20,11); 
    def liq(c): c.arc(cx,cy,r-14,.12,PI-.12); c.close_path()
    A.tone(lambda c:(lin(c,cx-r,0,cx+r,0,(0,.2),(.35,.85),(1,.15)),liq(c),c.fill()),0,9)
    A.line(lambda c:(c.set_line_width(4),c.save(),c.translate(cx,cy+24),c.scale(1,.12),c.arc(0,0,r-14,0,7),c.restore(),c.stroke()))
    A.wash(lambda c:(c.set_source_rgb(.93,.7,.35),liq(c),c.fill())); A.wash(lambda c:(c.set_source_rgb(.8,.9,.9),out(c),c.fill()))
    A.line(lambda c:(c.set_line_width(7),out(c),c.stroke()))
    A.erase(lambda c:(c.set_line_width(16),c.arc(cx,cy,r-45,PI*1.05,PI*1.35),c.stroke()))
    rnd=random.Random(2)
    for _ in range(26):
        x,y=cx+rnd.uniform(395,470),0; t=(x-cx-395)/75; y=402-8*t+rnd.uniform(-12,12); A.line(lambda c:(c.arc(x,y,rnd.uniform(3,6),0,7),c.fill()))
    for _ in range(18):
        x,y=rnd.uniform(1090,1280),rnd.uniform(240,460); A.line(lambda c:(c.arc(x,y,rnd.uniform(4,8),0,7),c.fill())); stroke(A,[(x,y),(x+rnd.uniform(-14,14),y+14)],3)
    A.tone(lambda c:(c.set_source_rgb(.25,.25,.25),c.save(),c.translate(cx+30,850),c.scale(1,.12),c.arc(0,0,260,0,7),c.restore(),c.fill()),0,9)
    quad(A,[(980,690),(1220,690),(1220,850),(980,850)],[(0,.35),(.35,.95),(1,.25)],(980,0,1220,0),90,9,5); quad(A,[(965,665),(1235,665),(1235,700),(965,700)],[(0,.9),(1,.4)],(0,665,0,700),0,7,5)
    A.save('flask')
def telescope():
    A=Art(); A.tone(lambda c:(lin(c,0,0,0,H,(0,.1),(.7,.5),(1,.8)),c.paint()),0,11); rnd=random.Random(9)
    for _ in range(45):
        x,y=rnd.uniform(20,1280),rnd.uniform(20,600); A.erase(lambda c:(c.arc(x,y,rnd.choice([4,5,8]),0,7),c.fill()))
    A.erase(lambda c:(c.arc(235,230,140,0,7),c.fill())); ball(A,235,230,138,ang=60,pitch=11,w=5,b=.45)
    for x,y,r in((200,190,26),(270,270,34),(290,170,16),(180,290,18)): A.line(lambda c:(c.set_line_width(4),c.arc(x,y,r,0,7),c.stroke())); A.tone(lambda c:(c.set_source_rgb(.55,.55,.55),c.arc(x,y,r-4,0,7),c.fill()),30,8)
    quad(A,[(-20,860),(400,800),(800,830),(1320,790),(1320,1020),(-20,1020)],[(0,.6),(1,.15)],(0,800,0,1000),5,10,5)
    tube(A,690,590,500,930,14,11); tube(A,690,590,900,930,14,11); tube(A,690,590,700,950,14,11)
    A.erase(lambda c:(c.set_line_width(120),c.move_to(420,400),c.line_to(1090,720),c.stroke()))
    tube(A,330,358,640,506,74,74,9,6); tube(A,620,497,880,621,58,58,9,6); tube(A,860,612,1080,717,42,42,8,6); tube(A,1070,712,1120,736,52,52,7,6)
    for x,y,r in((345,365,82),(625,499,80),(868,616,60)): tube(A,x,y,x+27,y+13,r,r,7,6)
    A.tone(lambda c:(c.save(),c.translate(338,362),c.rotate(.445),c.scale(.3,1),rad(c,0,0,82,b=.4),c.arc(0,0,82,0,7),c.restore(),c.fill()),30,8)
    A.line(lambda c:(c.save(),c.translate(338,362),c.rotate(.445),c.scale(.3,1),c.arc(0,0,82,0,7),c.restore(),c.set_line_width(6),c.stroke()))
    ball(A,690,590,34,pitch=7)
    def tb(c): poly(c,[(362,292),(655,428),(885,572),(1145,695),(1100,782),(840,670),(600,570),(300,432)]); c.fill()
    A.wash(lambda c:(c.set_source_rgb(.9,.72,.4),tb(c)),2); A.wash(lambda c:(c.set_source_rgb(.97,.92,.7),c.arc(235,230,138,0,7),c.fill()))
    A.save('telescope')
def prize():
    A=Art(); A.tone(lambda c:(rad(c,650,430,850,0,0,1,.45),c.paint()),0,13); cx,cy=650,430
    A.line(lambda c:[(c.set_line_width(4),c.move_to(cx+330*math.cos(i*PI/24),cy+330*math.sin(i*PI/24)),c.line_to(cx+(560 if i%2 else 450)*math.cos(i*PI/24),cy+(560 if i%2 else 450)*math.sin(i*PI/24)),c.stroke()) for i in range(48)])
    for d in(-1,1):
        rb=[(cx+d*60,cy+190),(cx+d*230,cy+140),(cx+d*330,940),(cx+d*215,875),(cx+d*150,965)]
        A.erase(lambda c:(poly(c,rb),c.fill())); quad(A,rb,[(0,.9),(.5,.5),(1,.2)],(cx+d*230,0,cx+d*80,0),75,9,6); A.wash(lambda c:(c.set_source_rgb(.55,.62,.85),poly(c,rb),c.fill()),3)
    A.erase(lambda c:(c.arc(cx,cy,268,0,7),c.fill())); ball(A,cx,cy,265,ang=30,pitch=9,w=8,b=.35)
    A.line(lambda c:[(c.set_line_width(w),c.arc(cx,cy,r,0,7),c.stroke()) for r,w in((245,4),(175,4))])
    for d in(-1,1):
        for i in range(9):
            t=PI/2+d*(.25+i*.3); x,y=cx+210*math.cos(t),cy+210*math.sin(t)
            def lf(c): c.save(); c.translate(x,y); c.rotate(t+d*PI/2+d*(-.5)); c.move_to(-34,0); c.curve_to(-10,-22,18,-16,34,0); c.curve_to(18,16,-10,22,-34,0); c.restore()
            A.erase(lambda c:(lf(c),c.fill())); A.tone(lambda c:(c.set_source_rgb(.45,.45,.45),lf(c),c.fill()),70,6); A.line(lambda c:(c.set_line_width(3.5),lf(c),c.stroke()))
    # lamp of knowledge: open book + flame
    A.erase(lambda c:(c.arc(cx,cy,170,0,7),c.fill()))
    for d in(-1,1):
        p=[(cx,cy+100),(cx+d*130,cy+62),(cx+d*130,cy-28),(cx,cy+8)]; quad(A,p,[(0,.45),(.4,.98),(1,.8)],(cx,0,cx+d*130,0),d*16,8,5)
        for k in range(4): stroke(A,[(cx+d*18,cy+24+k*17),(cx+d*112,cy-4+k*17)],3)
    def fl(c): c.move_to(cx,cy-15); c.curve_to(cx-62,cy-45,cx-30,cy-95,cx-4,cy-150); c.curve_to(cx+8,cy-105,cx+62,cy-60,cx,cy-15); c.close_path()
    A.tone(lambda c:(rad(c,cx,cy-45,80,0,0,1,.3),fl(c),c.fill()),80,7); A.line(lambda c:(c.set_line_width(5),fl(c),c.stroke())); A.wash(lambda c:(c.set_source_rgb(.95,.5,.2),fl(c),c.fill()))
    A.wash(lambda c:(c.set_source_rgb(.95,.78,.38),c.arc(cx,cy,265,0,7),c.fill()),3)
    A.save('prize')
if __name__=='__main__':
    import sys
    L=['newton','euclid','darwin','copernicus','archimedes','refute','flask','telescope','prize']
    for n in sys.argv[1:] or L: globals()[n]()
    ims=[Image.open(f'art/{n}.png').resize((650,500)) for n in L]
    sh=Image.new('RGB',(1950,1500))
    for i,m in enumerate(ims): sh.paste(m,(i%3*650,i//3*500))
    sh.save(sys.path[0]+'/art/_sheet.png')
