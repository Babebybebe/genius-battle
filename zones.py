"""Table zones (one scene per character, same engraving look as the cards) and the card back. python zones.py [names|back]"""
import sys,os
os.environ.setdefault('ART_S','1')
from art_deck import *
import json,re
KANIT=os.path.expanduser('~/AppData/Local/Microsoft/Windows/Fonts/Kanit-BlackItalic.ttf')
R=random.Random
def leaf(x,y,s,a): return lambda c:(c.save(),c.translate(x,y),c.rotate(a),c.scale(s,s),c.move_to(0,0),c.curve_to(30,-46,90,-46,130,0),c.curve_to(90,46,30,46,0,0),c.close_path(),c.restore())
def ground(A,y,a=.8,b=.3,col=None): shp(A,RR(-20,y,1340,1040-y),(0,y,0,1000),((0,a),(1,b)),col,0,12,6)
def hill(A,pts,st=((0,.9),(1,.45)),col=None,ang=15,p=12): shp(A,lambda c:(c.move_to(-20,1020),c.line_to(-20,pts[0][1]),[c.curve_to(x0+(x1-x0)*.4,y0,x0+(x1-x0)*.6,y1,x1,y1) for (x0,y0),(x1,y1) in zip([(-20,pts[0][1])]+pts,pts+[(1320,pts[-1][1])])],c.line_to(1320,1020),c.close_path()),(0,min(y for _,y in pts),0,1000),st,col,ang,p,7)
def lite(A,f,w): A.erase(lambda c:(c.set_line_width(w),f(c),c.stroke()))      # pale line on a dark sky
GRN=(.58,.78,.48); YEL=(1,.84,.42); BLU=(.58,.76,.95); RED=(.95,.50,.42); SKN=(.86,.70,.52); VIO=(.72,.62,.92); STN=(.90,.84,.74)
def mendel():      # the abbey garden: rows of peas, yellow three to one green
    A=Art(); night(A,.05,.3); shp(A,RR(820,210,380,520),(820,0,1200,0),((0,.95),(1,.5)),STN,0,11,8); shp(A,G((790,215),(1010,70),(1230,215)),(0,70,0,215),((0,.8),(1,.45)),RED,30,10,8); [shp(A,P(f'M {x} {y+120} L {x} {y+40} C {x} {y-10} {x+80} {y-10} {x+80} {y+40} L {x+80} {y+120} Z'),(x,0,x+80,0),((0,.3),(1,.7)),BLU,50,8,6) for x in(870,1060) for y in(300,510)]
    ground(A,700,.75,.35,(.80,.62,.44))
    for i in range(6):
        x=90+i*200+(i%2)*20; top=250+(i*37)%90; stroke(A,[(x,960),(x,top-40)],12); pts=[(x+34*SIN(t*.9+i),960-t*(960-top)/12) for t in range(13)]; stroke(A,pts,13)
        for t in range(1,12): s=1 if t%2 else -1; a=-.35 if s>0 else PI+.35; shp(A,leaf(pts[t][0],pts[t][1],.78,a),(pts[t][0]-90,0,pts[t][0]+90,0),((0,.95),(1,.5)),GRN,40,9,5)
        for t in(3,7): px,py=pts[t][0]+(56 if (i+t)%2 else -56),pts[t][1]+70; shp(A,E(px,py,26,84,.15),(px-26,0,px+26,0),((0,.95),(1,.5)),(.66,.86,.46),60,8,6)
    for i,(x,y) in enumerate(((330,905),(470,915),(610,905),(750,915))): shp(A,E(x,y,50),(x-50,y-50,x+50,y+50),((0,1),(1,.5)),YEL if i<3 else GRN,20,9,7)
    A.save('z_mendel')
def hooke():       # cork cells under the glass, springs with weights
    A=Art(); night(A,.1,.4)
    for j in range(8):
        for i in range(11):
            x,y=i*135+(j%2)*67-20,j*128+10
            if math.hypot(x-430,y-470)<350: shp(A,G(*[(x+70*COS(k*PI/3+.5),y+70*SIN(k*PI/3+.5)) for k in range(6)]),(x-70,y-70,x+70,y+70),((0,.95),(1,.55)),(.92,.74,.50),25,10,8)
    out(A,E(430,470,415),30); out(A,E(430,470,372),8); stroke(A,[(725,765),(860,900)],60)
    for x,n,m in((930,9,80),(1130,13,120)):
        stroke(A,[(x-90,70),(x+90,70)],22); y1=110+n*42; pts=[(x+(46 if k%2 else -46),110+k*21) for k in range(n*2+1)]; stroke(A,[(x,70),(x,110)]+pts+[(x,y1+40)],13); shp(A,RR(x-m/2-16,y1+40,m+32,m+50,12),(x-m/2,0,x+m/2,0),((0,.3),(.35,.95),(1,.25)),(.95,.74,.38),0,9,8)
    ground(A,900,.6,.3); A.save('z_hooke')
def faraday():     # field lines round a magnet, the coil, the candle
    A=Art(); night(A,.1,.25); cx,cy=650,470
    for k in range(1,7): r=k*88; [A.erase(lambda c,s=s:(c.set_line_width(9),c.move_to(cx-210,cy),c.curve_to(cx-210-r*.9,cy-s*r*1.35,cx+210+r*.9,cy-s*r*1.35,cx+210,cy),c.stroke())) for s in(-1,1)]
    for s in(-1,1): [lite(A,lambda c,s=s,q=q:(c.move_to(cx+s*250,cy+q*14),c.line_to(cx+s*690,cy+q*62)),9) for q in(-2,0,2)]
    shp(A,RR(cx-250,cy-62,250,124),(0,cy-62,0,cy+62),((0,.9),(1,.4)),RED,0,9,10); shp(A,RR(cx,cy-62,250,124),(0,cy-62,0,cy+62),((0,.95),(1,.5)),BLU,0,9,10)
    ground(A,830,.7,.35); shp(A,RR(1040,640,70,200),(1040,0,1110,0),((0,.95),(1,.5)),STN,0,9,7); shp(A,P('M 1075 640 C 1020 590 1060 540 1075 470 C 1100 540 1130 590 1075 640 Z'),(0,470,0,640),((0,1),(1,.7)),YEL,20,10,7); rays(A,1075,560,90,150,18,6)
    for x in range(140,420,34): out(A,E(x,790,26,92),11)
    stroke(A,[(120,790),(60,700),(60,560)],11); A.save('z_faraday')
def galileo():     # Pisa, two balls, Jupiter and its four moons
    A=Art(); night(A,.45,.1); rr=R(4); [fil(A,E(0,0,1)) for _ in()]
    for _ in range(46): x,y=rr.uniform(0,1300),rr.uniform(0,640); cut(A,E(x,y,rr.uniform(3,8)))
    shp(A,E(330,300,150),(180,150,480,450),((0,1),(1,.35)),(.96,.76,.52),0,11,9); [A.line(lambda c,y=y,w=w:(c.set_line_width(w),c.move_to(330-math.sqrt(max(0,22000-(y-300)**2)),y),c.curve_to(280,y+14,380,y-10,330+math.sqrt(max(0,22000-(y-300)**2)),y),c.stroke())) for y,w in((240,16),(290,26),(350,14))]
    for x,r in((70,22),(560,26),(660,18),(780,24)): shp(A,E(x,300,r),(x-r,0,x+r,0),((0,1),(1,.5)),YEL,0,9,6)
    hill(A,[(200,820),(700,760),(1200,830)],((0,.8),(1,.3)),GRN)
    def rt(f): return lambda c:(c.save(),c.translate(980,850),c.rotate(.09),f(c),c.restore())
    for j in range(7):
        w=132-j*6; y=-95*(j+1); shp(A,rt(RR(-w,y,2*w,92)),(850,0,1110,0),((0,.98),(1,.4)),STN,0,10,7)
        for i in range(6): X=-w+18+i*(2*w-36)/5.4; cut(A,rt(RR(X,y+22,w*.22,62,8))); A.tone(lambda c,X=X,y=y,w=w:(c.set_source_rgb(.25,.25,.25),rt(RR(X,y+22,w*.22,62,8))(c),c.fill()),0,8); out(A,rt(RR(X,y+22,w*.22,62,8)),4)
        out(A,rt(RR(-w-12,y-8,2*w+24,16)),7)
    for x,r,y in((800,34,560),(725,20,560)): shp(A,E(x,y,r),(x-r,y-r,x+r,y+r),((0,.7),(1,.1)),None,0,8,7); [stroke(A,[(x+q*r*.6,y-r-20),(x+q*r*.6,y-r-110)],6) for q in(-1,0,1)]
    A.save('z_galileo')
def euclid():      # the first construction, compass on paper
    A=Art(); A.tone(lambda c:(rad(c,600,400,900,0,0,1,.55),c.paint()),20,13); [stroke(A,[(i*130,0),(i*130,1000)],2) for i in range(11)]; [stroke(A,[(0,i*130),(1300,i*130)],2) for i in range(9)]
    a,b=(430,590),(830,590); t=(630,590-400*.866); [out(A,E(*p,400),9) for p in(a,b)]; A.wash(lambda c:(c.set_source_rgb(*BLU),poly(c,(a,b,t)),c.fill()),2); stroke(A,[a,b,t],17,True); [fil(A,E(*p,17)) for p in(a,b,t)]; stroke(A,[t,(630,936)],6,dash=[22,20])
    for p,q in(((1010,60),(830,590)),((1010,60),(1180,640))): tube(A,*p,*q,26,9)
    shp(A,E(1010,70,48),(960,0,1060,0),((0,1),(1,.35)),YEL,0,8,8); stroke(A,[(1010,24),(1010,-30)],30)
    shp(A,G((90,900),(520,900),(90,640)),(90,0,520,0),((0,.95),(1,.55)),(.95,.78,.52),30,10,10); cut(A,G((150,860),(360,860),(150,736))); out(A,G((150,860),(360,860),(150,736)),8); A.save('z_euclid')
def tesla():       # coil and lightning
    A=Art(); night(A,.1,.02); cx=650; shp(A,RR(cx-260,820,520,130,14),(0,820,0,950),((0,.8),(1,.3)),(.72,.52,.38),0,10,9); shp(A,RR(cx-90,400,180,430),(cx-90,0,cx+90,0),((0,.3),(.35,1),(1,.2)),(.95,.64,.36),0,10,8); [stroke(A,[(cx-92,y),(cx+92,y+10)],6) for y in range(420,820,22)]; [out(A,E(cx,y,190,34),11) for y in(740,775,810)]
    shp(A,E(cx,360,240,76),(cx-240,300,cx+240,420),((0,1),(.6,.7),(1,.25)),(.80,.84,.92),0,9,10); rr=R(5)
    for s,(ex,ey) in enumerate(((60,120),(240,560),(420,40),(880,30),(1090,540),(1240,130),(1200,880),(90,900))):
        x0=cx+(-210 if ex<cx else 210); pts=[(x0+(ex-x0)*k/7+rr.uniform(-46,46)*(0<k<7),350+(ey-350)*k/7+rr.uniform(-46,46)*(0<k<7)) for k in range(8)]; bolt(A,pts,20,(.66,.84,1)); k=4; bolt(A,[pts[k],(pts[k][0]+rr.uniform(-120,120),pts[k][1]+110)],11,(.66,.84,1))
    A.save('z_tesla')
def darwin():      # a Galapagos shore: finch beaks, tortoise, cones
    A=Art(); sky(A,.95,.6); hill(A,[(200,430),(430,210),(620,420),(900,300),(1150,440)],((0,.85),(1,.5)),(.72,.62,.56),40); A.tone(lambda c:(lin(c,0,470,0,700,(0,.9),(1,.5)),c.rectangle(0,470,1300,230),c.fill()),0,13); A.wash(lambda c:(c.set_source_rgb(.56,.80,.90),c.rectangle(0,470,1300,230),c.fill())); [stroke(A,[(x,y),(x+50,y-12),(x+100,y)],5) for x,y in((90,540),(360,590),(700,530),(1000,600),(1120,530))]
    hill(A,[(200,690),(700,660),(1150,720)],((0,.95),(1,.5)),(.94,.82,.58))
    x,y=840,800; [shp(A,RR(x+d,y+40,70,110,26),(x+d,0,x+d+70,0),((0,.85),(1,.4)),(.70,.66,.46),40,9,8) for d in(-190,110)]; shp(A,P(f'M {x+190} {y+20} C {x+250} {y-130} {x+330} {y-170} {x+370} {y-130} C {x+410} {y-90} {x+330} {y-40} {x+290} {y+60} Z'),(x+190,0,x+380,0),((0,.95),(1,.45)),(.70,.66,.46),40,9,8); fil(A,E(x+345,y-118,9)); shp(A,P(f'M {x-250} {y+60} C {x-250} {y-220} {x+250} {y-220} {x+250} {y+60} Z'),(x-200,y-160,x+200,y+60),((0,.98),(1,.3)),(.62,.58,.36),25,10,10)
    for px,py in((x-130,y-40),(x,y-90),(x+130,y-40),(x-60,y+20),(x+70,y+20)): out(A,G(*[(px+46*COS(k*PI/3),py+36*SIN(k*PI/3)) for k in range(6)]),7)
    stroke(A,[(40,600),(520,560)],22)
    for i,(bx,bl) in enumerate(((130,70),(280,44),(430,96))): by=520-i*8; shp(A,P(f'M {bx-86} {by+34} C {bx-60} {by-30} {bx-6} {by-50} {bx+14} {by-54} C {bx+40} {by-90} {bx+90} {by-70} {bx+80} {by-26} C {bx+80} {by+40} {bx+10} {by+60} {bx-40} {by+46} Z'),(bx-80,by-60,bx+70,by+50),((0,.8),(1,.3)),(.74,.56,.42),30,8,8); shp(A,G((bx+74,by-62),(bx+78+bl,by-36),(bx+78,by-20)),(0,0,1,0),((0,.9),(1,.9)),YEL,0,9,7); fil(A,E(bx+48,by-48,7))
    A.save('z_darwin')
def einstein():    # bent space, a star in the dip, a clock
    A=Art(); night(A,.1,.3); f=lambda x,y:(x,y+250*math.exp(-((x-520)**2/52000+(y-610)**2/30000)))
    for y in range(380,1010,58): lite(A,lambda c,y=y:[c.line_to(*f(x,y)) for x in range(-20,1330,22)],6)
    for k in range(-8,30): lite(A,lambda c,k=k:[c.line_to(*f(520+(k*74-780)*(1+(y-380)/700),y)) for y in range(380,1020,20)],6)
    shp(A,E(520,640,135),(390,510,650,770),((0,1),(1,.45)),YEL,20,10,9); lite(A,lambda c:[(c.move_to(520+160*COS(i*PI/13),640+160*SIN(i*PI/13)),c.line_to(520+215*COS(i*PI/13),640+215*SIN(i*PI/13))) for i in range(26)],8); A.erase(lambda c:(c.set_line_width(7),c.set_dash([24,20]),E(520,660,390,120)(c),c.stroke())); shp(A,E(900,690,36),(864,654,936,726),((0,1),(1,.3)),BLU,20,8,7)
    shp(A,E(1060,230,170),(890,60,1230,400),((0,1),(1,.7)),(.98,.94,.84),0,12,14); [stroke(A,[(1060+140*COS(k*PI/6),230+140*SIN(k*PI/6)),(1060+156*COS(k*PI/6),230+156*SIN(k*PI/6))],9) for k in range(12)]; stroke(A,[(1060,230),(1060,120)],13); stroke(A,[(1060,230),(1136,272)],17); fil(A,E(1060,230,16))
    for x,y in((120,90),(300,200),(620,90),(760,240),(90,290),(440,120)): cut(A,E(x,y,9)); out(A,E(x,y,9),5)
    A.save('z_einstein')
def curie():       # the shed at night, glowing tubes
    A=Art(); night(A,.1,.12); [shp(A,RR(x,70,210,250),(0,70,0,320),((0,.35),(1,.6)),BLU,0,11,10) for x in(90,380)]; [stroke(A,p,9) for x in(90,380) for p in([(x+105,70),(x+105,320)],[(x,195),(x+210,195)])]
    shp(A,RR(-20,760,1340,60),(0,760,0,820),((0,.9),(1,.5)),(.74,.56,.40),0,10,9); ground(A,820,.35,.15)
    gl=lambda x,y,r:(A.erase(lambda c:(E(x,y,r)(c),c.fill())),A.wash(lambda c:(c.set_source_rgba(.62,1,.70,1),E(x,y,r)(c),c.fill()),40),lite(A,lambda c:[(c.move_to(x+r*1.06*COS(i*PI/15),y+r*1.06*SIN(i*PI/15)),c.line_to(x+r*1.3*COS(i*PI/15),y+r*1.3*SIN(i*PI/15))) for i in range(30)],6))
    for x,y,r in((330,600,150),(960,560,185)): gl(x,y,r)
    shp(A,P('M 285 400 L 375 400 L 375 530 L 480 740 C 480 760 180 760 180 740 L 285 530 Z'),(180,0,480,0),((0,.75),(.3,1),(1,.6)),(.88,.98,.92),60,12,10); shp(A,P('M 232 640 L 428 640 L 478 740 C 478 758 182 758 182 740 Z'),(180,0,480,0),((0,.8),(.4,1),(1,.5)),(.50,.95,.60),0,9,7)
    for i,x in enumerate((760,870,980,1090)): h=200+(i%2)*50; shp(A,P(f'M {x} {740-h} L {x} 700 C {x} 758 {x+76} 758 {x+76} 700 L {x+76} {740-h} Z'),(x,0,x+76,0),((0,.75),(.3,1),(1,.6)),(.88,.98,.92),60,12,9); shp(A,P(f'M {x} {640-i*14} L {x} 700 C {x} 758 {x+76} 758 {x+76} 700 L {x+76} {640-i*14} Z'),(x,0,x+76,0),((0,.8),(.4,1),(1,.5)),(.50,.95,.60),0,9,7)
    shp(A,RR(720,600,500,26),(0,600,0,626),((0,.9),(1,.5)),(.74,.56,.40),0,9,8); A.save('z_curie')
def newton():      # apple tree and the split light
    A=Art(); sky(A,.96,.6); cols=[(.92,.28,.22),(.98,.60,.20),(1,.90,.36),(.40,.74,.40),(.36,.62,.90),(.52,.38,.78)]
    hill(A,[(300,800),(900,770)],((0,.9),(1,.45)),GRN); shp(A,P('M 250 830 C 290 700 270 600 230 500 L 330 540 L 400 450 L 410 580 C 400 700 420 760 460 830 Z'),(240,0,450,0),((0,.9),(1,.25)),(.66,.46,.34),80,10,9)
    for x,y,r in((170,330,170),(480,320,180),(320,210,200)): shp(A,lambda c,x=x,y=y,r=r:([(c.line_to if k else c.move_to)(x+(r+16*SIN(k*1.9))*COS(k*PI/20),y+(r*.84+16*COS(k*2.3))*SIN(k*PI/20)) for k in range(40)],c.close_path()),(x-r,y-r,x+r,y+r),((0,.98),(1,.35)),GRN,35,10,9)
    for x,y in((130,340),(300,150),(420,350),(560,290),(260,330),(600,640)): shp(A,E(x,y,38),(x-38,y-38,x+38,y+38),((0,1),(1,.4)),RED,20,8,7); stroke(A,[(x,y-34),(x+12,y-62)],8)
    [stroke(A,[(600+q*22,580),(600+q*22,500)],6) for q in(-1,0,1)]
    A.erase(lambda c:(c.set_line_width(26),c.move_to(620,90),c.line_to(880,330),c.stroke())); [stroke(A,[(620+d,90-d),(880+d,330-d)],5) for d in(-10,10)]
    for i,cl in enumerate(cols): q=G((960,330+i*9),(1320,360+i*88),(1320,448+i*88),(960,339+i*9)); cut(A,q); clr(A,lambda c,q=q:(c.set_source_rgb(0,0,0),q(c),c.fill())); A.wash(lambda c,q=q,cl=cl:(c.set_source_rgb(*cl),q(c),c.fill()),1)
    shp(A,G((920,180),(800,450),(1040,450)),(800,0,1040,0),((0,.7),(.5,1),(1,.5)),(.86,.95,1),60,12,12); A.save('z_newton')
def back():        # the card back: turns round to itself; guilloche rosette, six fields, a mind on fire
    from web import F
    w,h=870,1246; s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); c=cairo.Context(s); c.set_line_cap(1); c.set_line_join(1); g=cairo.RadialGradient(w/2,h/2,40,w/2,h/2,760); g.add_color_stop_rgb(0,.17,.34,.29); g.add_color_stop_rgb(1,.06,.11,.10); c.set_source(g); c.paint(); Y=(.96,.83,.37); CR=(.98,.95,.86)
    def rose(R0,a,n,m,k,al,lw=1.5):
        for j in range(k):
            for i in range(721): t=i*PI/360; r=R0+a*SIN(n*t+j*2*PI/k)+a*.35*COS(m*t-j*2*PI/k); (c.line_to if i else c.move_to)(w/2+r*COS(t),h/2+r*SIN(t)*1.0)
            c.close_path(); c.set_source_rgba(*Y,al); c.set_line_width(lw); c.stroke()
    for y in range(-40,h+60,30): [c.line_to(x,y+13*SIN(x/38+(y//30)*PI)) for x in range(0,w+10,6)]; c.set_source_rgba(.60,.78,.68,.17); c.set_line_width(2); c.stroke()
    c.save(); c.arc(w/2,h/2,372,0,7); c.set_source_rgba(.06,.12,.11,.94); c.fill(); c.restore(); rose(300,56,12,24,14,.55); rose(214,34,16,8,10,.50)
    for r,l in((372,9),(356,3),(176,7),(164,2.5)): c.arc(w/2,h/2,r,0,7); c.set_source_rgb(*Y); c.set_line_width(l); c.new_path(); c.arc(w/2,h/2,r,0,7); c.stroke()
    c.arc(w/2,h/2,160,0,7); c.set_source_rgb(.10,.20,.18); c.fill()
    for q in(0,1):   # bulb and its double
        c.save(); c.translate(w/2,h/2); c.rotate(q*PI); c.rectangle(-170,-170,340,170); c.clip()
        c.move_to(-46,0); c.curve_to(-52,-34,-84,-50,-84,-92); c.curve_to(-84,-150,84,-150,84,-92); c.curve_to(84,-50,52,-34,46,0); c.set_source_rgb(*CR); c.fill_preserve(); c.set_source_rgb(.12,.10,.10); c.set_line_width(8); c.stroke()
        c.move_to(0,-10); c.curve_to(-56,-36,-44,-70,-20,-92); c.curve_to(-22,-74,-8,-72,-4,-78); c.curve_to(2,-100,-6,-112,4,-124); c.curve_to(14,-96,50,-80,42,-48); c.curve_to(38,-26,20,-16,0,-10); c.set_source_rgb(.88,.34,.20); c.fill_preserve(); c.set_source_rgb(.12,.10,.10); c.set_line_width(6); c.stroke(); c.restore()
    c.set_source_rgb(*Y); c.set_line_width(8); c.move_to(w/2-158,h/2); c.line_to(w/2+158,h/2); c.stroke()
    # no words: corner fans and a small star-and-dots ornament above and below the medallion
    for q in(0,1):
        c.save(); c.translate(w/2,h/2); c.rotate(q*PI); c.translate(-w/2,-h/2)
        for sx in(1,-1):
            c.save(); c.translate(46 if sx>0 else w-46,46); c.scale(sx,1); c.rectangle(0,0,400,400); c.clip(); c.new_path()
            c.move_to(0,0); c.arc(0,0,190,0,PI/2); c.close_path(); c.set_source_rgba(.06,.12,.11,.94); c.fill()
            for j in range(13): t=j*PI/24; c.move_to(62*COS(t),62*SIN(t)); c.line_to(150*COS(t),150*SIN(t))
            c.set_source_rgba(*Y,.55); c.set_line_width(2); c.stroke()
            for j in range(12): t=(j+.5)*PI/24; c.new_path(); c.arc(168*COS(t),168*SIN(t),4.5,0,7); c.set_source_rgb(*Y); c.fill()
            for r,l in((190,7),(150,3),(62,5)): c.new_path(); c.arc(0,0,r,0,PI/2); c.set_source_rgb(*Y); c.set_line_width(l); c.stroke()
            c.restore()
        y0=150; c.new_path()
        for j in range(16): t=j*PI/8-PI/2; r=(54 if j%4==0 else 30) if j%2==0 else 15; (c.line_to if j else c.move_to)(w/2+r*COS(t),y0+r*SIN(t))
        c.close_path(); c.set_source_rgb(*Y); c.fill(); c.new_path(); c.arc(w/2,y0,8,0,7); c.set_source_rgb(.88,.34,.20); c.fill()
        for sx in(1,-1):
            for x,r in((76,7),(100,5),(120,3.5)): c.new_path(); c.arc(w/2+sx*x,y0,r,0,7); c.set_source_rgb(*Y); c.fill()
        c.restore()
    K=[k for k in F if k!='art'][:6]; import re
    for m,l in((26,12),(46,3)): c.rectangle(m,m,w-2*m,h-2*m); c.set_source_rgb(*Y); c.set_line_width(l); c.stroke()
    s.write_to_png('art/_back0.png'); im=Image.open('art/_back0.png').convert('RGB')
    from PIL import ImageDraw,ImageFont; from pathlib import Path; import cards_common
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L);
    for i,k in enumerate(K[:6]):
        q=cairo.ImageSurface(cairo.FORMAT_ARGB32,62,62); k_=cairo.Context(q); k_.scale(62/24,62/24); k_.set_line_cap(1); k_.set_line_join(1); k_.set_line_width(1.9); k_.set_source_rgb(.89,.95,.98)   # swapped below: cairo is BGR
        def parse_path(d,_):
            t=re.findall(r'[A-Za-z]|-?\d*\.?\d+',d); i=0; X=Yq=0; o=''
            while i<len(t):
                if t[i].isalpha(): o=t[i]; i+=1
                if o in 'Zz': k_.close_path(); continue
                n=dict(M=2,L=2,H=1,V=1,Q=4,C=6,A=7)[o.upper()]; v=list(map(float,t[i:i+n])); i+=n
                if o.islower(): v=[x+(X if (j%2==0 and o!='v') else Yq) for j,x in enumerate(v)]
                u=o.upper(); p=(v[0],Yq) if u=='H' else (X,v[0]) if u=='V' else tuple(v[-2:])
                if u=='M': k_.move_to(*p); o='L' if o=='M' else 'l'
                elif u=='Q': k_.curve_to(X+2/3*(v[0]-X),Yq+2/3*(v[1]-Yq),p[0]+2/3*(v[0]-p[0]),p[1]+2/3*(v[1]-p[1]),*p)
                elif u=='C': k_.curve_to(*v)
                else: k_.line_to(*p)
                X,Yq=p
        Pen=lambda _:0
        for m_ in re.finditer(r'<(path|circle)([^>]*)>',F[k]['g']):
            at=dict(re.findall(r'([\w-]+)="([^"]*)"',m_[2])); k_.new_path(); k_.set_line_width(float(at.get('stroke-width',1.9)))
            parse_path(at['d'],Pen(None)) if m_[1]=='path' else k_.arc(float(at['cx']),float(at['cy']),float(at['r']),0,7); 'fill' in at and k_.fill_preserve(); k_.stroke()
        ic=Image.frombuffer('RGBA',(62,62),bytes(q.get_data()),'raw','RGBA',0,1); x=0
        t=-PI/2+(i-2.5)*PI/6; X,Yy=w/2+264*COS(t),h/2+264*SIN(t); d.ellipse((X-44,Yy-44,X+44,Yy+44),fill=tuple(int(F[k]['c'][j:j+2],16) for j in(1,3,5)),outline=(250,214,92),width=5); L.alpha_composite(ic,(int(X-31),int(Yy-31)))
    im=im.convert('RGBA'); im.alpha_composite(L); im.alpha_composite(L.rotate(180)); im=im.convert('RGB'); im.save('art/back.png'); im.resize((290,415),Image.LANCZOS).save('art/back.jpg',quality=88)
L='mendel hooke faraday galileo euclid tesla darwin einstein curie newton'.split()
def one(n): globals()[n]()
if __name__=='__main__':
    from multiprocessing import Pool
    a=sys.argv[1:] or L
    with Pool(4) as q: q.map(one,a,chunksize=1)
    sh=Image.new('RGB',(5*420,-(-len(a)//5)*323)); [sh.paste(Image.open(f'art/z_{n}.png').resize((420,323)),(i%5*420,i//5*323)) for i,n in enumerate(a)]; sh.save('art/_zones.png')
