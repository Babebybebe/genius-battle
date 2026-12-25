"""Portrait -> clear classic tone. Only crop, light, colour and edge fade; faces are never altered."""
import glob,sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,H=870,1246; A=W/H; PAPER=np.array([250,243,226],np.float32); DARK=np.array([44,31,25],np.float32)
PITCH=7.5
GLOW=dict(phy=(255,84,58),mat=(64,146,255),bio=(84,214,104),chem=(255,74,190),ast=(158,104,255),eng=(255,170,52),art=(36,214,198))
FIELD={k:f for f,n in dict(phy='newton einstein faraday schrodinger hooke alhazen',mat='euclid gauss noether fibonacci cantor turing',bio='darwin pasteur mendel',chem='mendeleev lavoisier dalton nobel',ast='copernicus galileo kepler halley leavitt',eng='archimedes tesla lovelace watt wright wright2',art='davinci michelangelo vangogh durer hokusai').items() for k in n.split()}
FIELD['curie']=('phy','chem')  # two fields: left half / right half
# face centre x,y and head height, as fractions of the source
B=dict(turing=(.52,.37,.56),alhazen=(.50,.23,.30),archimedes=(.71,.28,.24),cantor=(.52,.27,.37),dalton=(.51,.42,.52),lavoisier=(.41,.30,.38),nobel=(.51,.25,.41),copernicus=(.45,.38,.46),curie=(.47,.32,.42),darwin=(.62,.22,.30),davinci=(.53,.345,.40),durer=(.49,.26,.40),einstein=(.58,.33,.46),euclid=(.53,.26,.19),faraday=(.47,.28,.37),fibonacci=(.42,.38,.45),galileo=(.48,.22,.30),gauss=(.53,.33,.38),halley=(.48,.34,.36),hokusai=(.50,.20,.17),hooke=(.43,.25,.25),kepler=(.46,.17,.27),leavitt=(.54,.31,.32),lovelace=(.53,.25,.40),mendel=(.46,.29,.38),mendeleev=(.50,.35,.50),michelangelo=(.55,.45,.75),newton=(.56,.27,.40),noether=(.50,.18,.25),pasteur=(.51,.27,.30),schrodinger=(.50,.46,.66),tesla=(.48,.31,.46),vangogh=(.54,.40,.56),watt=(.60,.30,.25),wright=(.50,.35,.42),wright2=(.50,.35,.42))
def tone(k,W=W,H=H,head=.27,fyt=.335):
    p=[x for x in glob.glob(f'portraits/{k}.*')][0]; im=Image.open(p).convert('RGB')
    if k=='davinci':  # faint red chalk: even out the paper, deepen the lines
        g=np.asarray(im).astype(np.float32)[...,1:].mean(-1); f=lambda r:np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
        q=np.clip((f(1.6)/np.maximum(f(110),1)-.42)/.58,0,1); h_,w_=g.shape; yy,xx=np.mgrid[0:h_,0:w_]
        e=np.hypot((xx/w_-.50)/.43,(yy/h_-.47)/.36); m=np.clip((1.0-e)/.22,0,1); m=m*m*(3-2*m)  # paper stains outside the head fade out
        e2=np.hypot((xx/w_-.62)/.20,(yy/h_-.215)/.040); m2=np.clip((1.15-e2)/.5,0,1)*.75          # and on the bare forehead
        z=np.clip((1.28-np.hypot((xx/w_-.51)/.47,(yy/h_-.45)/.37))/.75,0,1); z=z*z*(3-2*z)       # dark ground, light gathers on the head
        q=(1-np.clip((1-q)*1.75-.04,0,1)*m*(1-m2*.8))*(.10+.84*z); im=Image.fromarray((q*255).astype(np.uint8)).convert('RGB')
    if k=='hokusai': im=im.crop((int(im.width*.05),int(im.height*.035),int(im.width*.95),int(im.height*.965)))
    if k=='euclid': im=im.crop((25,25,im.width-25,im.height-25))
    w,h=im.size; fx,fy,hh=B[k]; ch=min(hh*h/head,w*H/W); cw=ch*W/H
    x=min(max(fx*w-cw/2,0),w-cw); y=max(fy*h-fyt*ch,0)
    if y+ch>h: y=max(0,min(y,h-ch*.86))
    crop=im.crop((int(x),int(y),int(x+cw),int(min(y+ch,h)))); nh=round(crop.height*W/crop.width); crop=crop.resize((W,nh),Image.LANCZOS)
    a=np.asarray(crop).astype(np.float32)/255; L=a@np.array([.299,.587,.114],np.float32)
    lo,hi=np.percentile(L,(.5,99.5)); s=lambda v:np.clip((v-lo)/(hi-lo),0,1); a,L=s(a),s(L)
    fcy=(fy*h-y)/ch*H; fcx=(fx*w-x)/cw*W; r=hh*h/ch*H*.22; f=L[max(0,int(fcy-r)):int(fcy+r),max(0,int(fcx-r)):int(fcx+r)]
    g=float(np.clip(np.log(.60)/np.log(max(f.mean(),.02)),.5,1.15)); a,L=a**g,L**g
    # black and white, halftone dots, then a soft glow in the field colour
    med=float(np.median(L)); L=L**float(np.clip(np.log(.42)/np.log(max(med,.05)),1,1.9)); L=np.clip((L-.03)*1.06,0,1); L=L*L*(3-2*L)*.45+L*.55
    full=np.zeros((H,W),np.float32); full[:min(nh,H)]=L[:H]
    if nh<H: full*=np.clip((nh-np.arange(H,dtype=np.float32))/170.,0,1)[:,None]
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u,v=(xx+yy)*.7071/PITCH,(xx-yy)*.7071/PITCH
    scr=.5+.25*(np.cos(2*np.pi*u)+np.cos(2*np.pi*v)); dots=np.clip((full-scr)*4.5+.5,0,1)
    g=(full*.45+dots*.55)[...,None]; bw=np.array([13,13,16],np.float32)+np.array([238,238,234],np.float32)*g
    blur=lambda m,r:np.asarray(Image.fromarray((m*255).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
    bloom=np.clip(blur(full**1.5,16)*.45+blur(full**1.5,60)*.65,0,1)
    d=np.minimum(np.minimum(xx,W-1-xx),yy); edge=np.exp(-d/70.)
    F2=FIELD[k]
    if isinstance(F2,tuple):
        c1,c2=(np.array(GLOW[f],np.float32) for f in F2); mix=np.clip((xx-W/2)/36+.5,0,1)[...,None]; c=c1*(1-mix)+c2*mix
    else: c=np.array(GLOW[F2],np.float32)
    add=np.clip(bloom*.5+edge*.38,0,.85)[...,None]
    o=255-(255-bw)*(1-c/255*add)                       # screen: light spills into the dark parts
    t=(edge*.36)[...,None]; o=o*(1-t)+o*(c/255*.75+.25)*t  # tint light backgrounds near the frame
    return Image.fromarray(o.clip(0,255).astype(np.uint8))
def make(k):
    if k=='wright':
        o=Image.new('RGB',(W,H),(255,214,150)); w2=W//2-4
        for i,n in enumerate(('wright2','wright')): o.paste(tone(n,w2,H,.30,.30),(i*(w2+8),0))
    else: o=tone(k,fyt=.29 if k=='michelangelo' else .335)
    o.save(f'art/p_{k}.jpg',quality=92); return o
if __name__=='__main__':
    K=[k for k in B if k!='wright2']; s=Image.new('RGB',(8*240,4*344),'white')
    from multiprocessing import Pool
    with Pool(5) as q: R=q.map(make,K)
    for i,k in enumerate(K): s.paste(R[i].resize((236,338),Image.LANCZOS),(i%8*240,i//8*344))
    s.save('art/_people.png')
