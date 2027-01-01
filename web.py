"""One self-contained page: the 30 characters in play, new skills, win rates, pair checker. python web.py"""
import base64,io,json,re,os
from PIL import Image
import cards_common as C
from cards_people import P
from skill_sources import W,LEAD,LIFE
L='หลบในแล็บ'
FAR='pasteur einstein curie lovelace archimedes gauss faraday noether leavitt mendeleev schrodinger euclid dalton turing'.split()
S=dict(
newton='รอบละครั้ง เมื่อถูกโจมตี เปิดไพ่บนกอง 1 ใบ เก็บเข้ามือ ถ้าเป็นฟิสิกส์หรือดาราศาสตร์ ถือว่ากันได้ด้วย',
einstein='หักล้างครั้งแรกของตาแรงขึ้น 1|หักล้างแล้วถูกกัน ถ้ามือน้อยกว่า 3 ใบ จั่ว 1',
faraday='ใครลงเครื่องมือก็ตาม รวมถึงคุณ จั่ว 1 ไม่เกิน 4 ครั้งต่อรอบ',
schrodinger='ใช้ไพ่หักล้างกับไพ่พิสูจน์แทนกันได้ ใช้แทนเมื่อไร จั่ว 1',
hooke='รอบละครั้ง เสียชีวิตเท่าไร จั่วเท่านั้น ถ้ามือน้อยกว่า 2 ใบ จั่วเพิ่มอีก 1',
alhazen='ต้นตา เปิดไพ่บนกอง 1 ใบ เก็บได้ถ้าไม่ใช่วิศวกร',
euclid='ใช้ไพ่คณิตใบใดก็ได้แทนไพ่พิสูจน์ ใช้ไพ่คณิตกันเมื่อไร จั่ว 3|จบตา มือน้อยกว่า 3 ใบ จั่ว 2',
gauss='ต้นตา ดู 3 ใบบนกอง เลือกเก็บ 1 ใบ ทิ้งที่เหลือ ถ้ามือน้อยกว่า 2 ใบ เก็บ 2 ใบแทน',
noether='หลังทิ้งไพ่ท้ายตา จั่ว 1 ถ้ามือน้อยกว่า 3 ใบ จั่ว 2 แทน',
fibonacci='ใช้ไพ่ใบที่ 3 ของตา จั่ว 1 ถ้ามือน้อยกว่า 4 ใบ จั่ว 2 แทน',
cantor='เก็บไพ่ในมือได้ไม่จำกัด|จบตา มือน้อยกว่า 3 ใบ จั่ว 2',
turing='ต้นตา เลือก 1 คน ทาย 3 สัญลักษณ์ แล้วสุ่มเปิดไพ่ในมือเขา 1 ใบ ถ้าตรง เก็บเข้ามือคุณ ถ้าไม่ตรง จั่ว 1|จบตา มือน้อยกว่า 2 ใบ จั่ว 1',
darwin='ตาละครั้ง ทิ้งไพ่ 1 ถึง 4 ใบ จั่วเท่าที่ทิ้ง บวกอีก 1 ถ้าทิ้ง 4 ใบ บวก 2 แทน',
pasteur='กลยุทธ์ชนิดเดียวกับที่โดนครั้งล่าสุด ใช้กับคุณไม่ได้|ตาละครั้ง ทิ้งไพ่ชีวะ 1 ใบ ฟื้น 1 ชีวิต แล้วจั่ว 2',
mendel='จั่วต้นตาได้ 2 ใบสัญลักษณ์เดียวกัน จั่วเพิ่ม 5',
mendeleev='ต้นตา ทาย 4 สัญลักษณ์ แล้วเปิด 2 ใบล่างกอง เก็บใบที่ตรง ถ้าไม่ตรงเลย จั่ว 2',
lavoisier='จบตา ถ้าไพ่ในมือน้อยกว่าตอนเริ่มลงไพ่ จั่วคืนส่วนที่หายไป ไม่เกิน 2 ใบ',
dalton='จั่วต้นตา 3 ใบแทน 2|เก็บไพ่ในมือได้เกินชีวิต 1 ใบ',
nobel='ตาละครั้ง ทิ้งไพ่ 1 ใบ เลือก 1 คนในระยะโจมตี แล้วเปิดไพ่บนกอง 1 ใบ|ได้เคมีหรือฟิสิกส์ ระเบิดโดน เขาเสีย 1 ชีวิต กันไม่ได้|ไม่ได้ คุณจั่ว 1',
curie='ชีวิตเต็ม ตาละครั้ง ยอมเสีย 1 ชีวิต จั่ว 3|รอบละครั้ง เสียชีวิตจากเหตุอื่น จั่ว 2|ถูกหักล้างโดน เปิดไพ่ 1 ใบ ถ้าเป็นเคมีหรือฟิสิกส์ คนโจมตีเสีย 1 ชีวิต',
copernicus='ตาละครั้ง หักล้างใครก็ได้ไม่จำกัดระยะ ถ้าเป้าอยู่นอกระยะ จั่ว 1|ตาละครั้ง หักล้างแล้วถูกกัน จั่ว 2',
galileo='ต้นตา สุ่มดูมือผู้เล่นอื่น 1 คน ทิ้งไพ่ดาราศาสตร์หรือฟิสิกส์ของเขา 1 ใบ ถ้าไม่มี และมือคุณน้อยกว่า 2 ใบ จั่ว 1',
kepler='ระยะจากคุณไปหาทุกคนลดลง 1|หักล้างครั้งแรกของตา ถ้าโดน จั่ว 3 ถ้าถูกกัน จั่ว 1',
halley='หักล้างแล้วถูกกัน ไพ่กลับขึ้นมือ และตาละครั้ง จั่ว 1 กับหักล้างเพิ่มได้อีกหน',
leavitt='ใช้กลยุทธ์ได้ไม่จำกัดระยะ|ใช้กลยุทธ์แล้วจั่ว 1 ถ้าเป็นไพ่ดาราศาสตร์และมือน้อยกว่า 4 ใบ จั่ว 2 แทน',
archimedes='ทิ้งเครื่องมือ 1 ใบ โจมตีได้ทุกระยะ ต้องใช้ไพ่พิสูจน์ 2 ใบจึงกันได้ ครั้งแรกของตาจั่ว 4 นับเป็นการหักล้างของตานี้|จบตาไม่มีเครื่องมือ จั่ว 2 ถ้ามือน้อยกว่า 3 ใบ จั่ว 3 แทน',
tesla='ตาละครั้ง สลับเครื่องมือกับผู้เล่นอื่น แล้วจั่ว 2 ใช้ไม่ได้ถ้ามีเครื่องมือครบ 4 ชิ้น',
lovelace='ท้ายตา คว่ำกลยุทธ์ไว้ 1 ใบ เปิดใช้ในตาคนอื่น แล้วจั่ว 4|ไม่มีกลยุทธ์ให้คว่ำ จั่ว 2',
watt='จบตา จั่วจนมือครบ 4 ใบ แต่ไม่เกิน 3 ใบ',
wright='มีเครื่องมือไม่เกิน 1 ชิ้น ระยะจากคนอื่นมาหาคุณเพิ่มขึ้น 1|จบตา มือน้อยกว่า 3 ใบ จั่ว 1 ถ้าน้อยกว่า 2 ใบ จั่ว 2 แทน')
# only for the character who is the leader (hidden roles), one in every field: name, what it does, work, year, why
LD=dict(
newton=('แรงโน้มถ่วงสากล','ระยะจากคุณไปหาทุกคนลดลง 1','Principia','ค.ศ. 1687','แรงโน้มถ่วงดึงทุกสิ่งเข้าหากัน ทุกคนจึงอยู่ใกล้ผู้นำขึ้น'),
euclid=('ขอบทพิสูจน์','รอบละครั้ง ต้องลงพิสูจน์แต่ไม่มี ขอผู้เล่นอื่น 1 คนลงแทนได้','Elements','ราว 300 ปีก่อน ค.ศ.','รวมบทพิสูจน์ของคนอื่นไว้ในเล่มเดียว'),
darwin=('ผู้อยู่รอด','ต้นตา ถ้าเหลือ 1 ชีวิต ฟื้น 1 ชีวิต','กำเนิดสปีชีส์','ค.ศ. 1859','ผู้ที่ปรับตัวได้อยู่รอดต่อ'),
mendeleev=('ช่องว่างในตาราง','จบตา มือน้อยกว่า 2 ใบ จั่ว 2','ตารางธาตุฉบับทำนายธาตุ','ค.ศ. 1871','เว้นช่องไว้ให้ธาตุที่ยังไม่พบ แล้วมีคนพบมาเติมจริง'),
copernicus=('วงโคจร','ต้นตา ถ้าคนที่นั่งติดคุณมีไพ่ในมือมากกว่าคุณ จั่ว 1','De revolutionibus','ค.ศ. 1543','ดาวเคราะห์โคจรรอบศูนย์กลาง คนข้างๆ จึงส่งไพ่ให้ผู้นำ'),
archimedes=('จุดหมุน','ตาละครั้ง ลงเครื่องมือ จั่ว 1','ว่าด้วยสมดุลของระนาบ','ศตวรรษที่ 3 ก่อน ค.ศ.','มีจุดหมุนที่ถูกที่ เครื่องมือก็ออกแรงแทน'))
# measured with life = the higher of the two and the stronger cards
SRC=[json.load(open(f'sim/pairs-goal{x}.json')) for x in('kepler',)]
M=['rand2','smart2','rand5','smart5']; K=list(S)
kk=lambda a,b:'+'.join(sorted((a,b)))
def pr(m,a,b):
    s=[x for x in SRC if m in x and b in x[m].get(a,{})]; n=[x['n'][m][kk(a,b)] for x in s]; return sum(x[m][a][b]*c for x,c in zip(s,n))/sum(n)
R={kk(a,b):[round(pr(m,a,b)) for m in M] for a in K for b in K if a<b}
nb=lambda x:re.sub(r'(?<=\d) (?=ใบ|คน|ชีวิต|ครั้ง|ชิ้น|สัญลักษณ์)',chr(160),re.sub(r' (?=\d)',chr(160),x))
def img(k):
    i=Image.open(f'art/p_{k}.jpg').convert('RGB'); i=i.crop((0,0,870,1010)).resize((600,697),Image.LANCZOS); b=io.BytesIO(); i.save(b,'JPEG',quality=80,optimize=True); return base64.b64encode(b.getvalue()).decode()
def skills(k):
    o=[]; x=S[k].split('|'); assert len(x)==len(W[k]),k
    for t,w in zip(x,W[k]):
        if w: o.append(dict(t=w[0],x=[nb(t)],w=w[1],y=nb(w[2]),r=w[3]))
        else: o[-1]['x'].append(nb(t))
    if k in LD: t,x,w,y,r=LD[k]; o.append(dict(t=t,x=[nb(x)],w=w,y=nb(y),r=r,lead=1))
    return o
I={x['key']:x for x in json.load(open('portraits/sources.json',encoding='utf-8'))}
D=[]
for k,f,nm,en,hp,sk,src in P:
    if k not in S: continue
    f=list(f) if isinstance(f,tuple) else [f]; lead=next(((t[1:],x) for t,x in sk if t[0]=='*'),None)
    D.append(dict(k=k,f=f,n=re.sub('<.*?>','',nm),e=en,hp=hp,s=skills(k),yr=LIFE[k],g=round(sum(x['n'][m][kk(k,b)] for x in SRC for m in M[:2] if m in x for b in K if b!=k),-3),pic=dict(f=I[k]['file'],l=I[k]['license'],u=I[k]['page']),far=k in FAR,lead=None,w=[round(sum(pr(m,k,b) for b in K if b!=k)/(len(K)-1),1) for m in M],img=img(k)))
assert len(D)==30 and all(43<=x<=61 for d in D for x in d['w'][:2])   # goal 45-60; a few 4-life characters sit just under it since life = the higher of the two
print('outside 45-60:',[d['k'] for d in D if not all(45<=x<=60 for x in d['w'][:2])])
Q=[('พื้นฐาน',[('หักล้าง',32,'','โจมตี 1 คนในระยะ เสีย 1 ชีวิต ถ้าไม่ใช้พิสูจน์กัน ถูกกันแล้วลงไพ่สัญลักษณ์เดียวกับใบที่กัน เพื่อดันต่อได้สูงสุด 2 ครั้ง'),('พิสูจน์',16,'','กันหักล้าง 1 ครั้ง'),('แรงบันดาลใจ',9,'','ฟื้น 1 ชีวิตให้ตัวเองหรือคนอื่น หรือช่วยคนที่ชีวิตหมด')]),
('เครื่องมือ: อาวุธ',[('แท่นพิมพ์กูเทนเบิร์ก',2,'ระยะ 1','หักล้างได้ไม่จำกัดครั้ง'),('กล้องจุลทรรศน์',1,'ระยะ 1','โจมตีทะลุเกราะ และต้องกัน 2 ใบจึงพ้น'),('ปั๊มสุญญากาศ',1,'ระยะ 2','เป้าหมายมีไพ่ในมือไม่เกิน 1 ใบ แรงขึ้น 1'),('วงเวียนกับสันตรง',1,'ระยะ 2','ใช้ไพ่ใบใดก็ได้เป็นหักล้าง'),('ว่าวแฟรงคลิน',1,'ระยะ 2','ตีโดนแล้วเปิดไพ่ 1 ใบ ได้ฟิสิกส์ แรงขึ้น 1'),('ขดลวดเทสลา',1,'ระยะ 3','ตีโดนแล้วทำลายเครื่องมือเป้าหมาย 1 ใบ ถ้าไม่มี ทิ้งไพ่ในมือเขา 1 ใบ'),('กรงเล็บอาร์คิมิดีส',1,'ระยะ 3','ถูกกันแล้วทิ้งไพ่ 1 ใบ ให้โดนอยู่ดี'),('เครื่องวิเคราะห์แบบเบจ',1,'ระยะ 3','หักล้าง 1 ครั้ง ตีได้ 2 คนในระยะ'),('กล้องโทรทรรศน์',1,'ระยะ 4','ก่อนตี สุ่มดูไพ่ในมือเป้าหมาย 1 ใบ ถ้าเป็นพิสูจน์ เขาต้องทิ้ง')]),
('เครื่องมือ: เกราะและพาหนะ',[('กรงฟาราเดย์',2,'เกราะ','ถูกโจมตีแล้วเปิดไพ่ 1 ใบ ได้ฟิสิกส์หรือวิศวกร ถือว่ากันได้'),('ขวดคอหงส์',1,'เกราะ','กลยุทธ์ที่โดนทั้งวงไม่มีผลกับคุณ'),('เรือบีเกิล',3,'พาหนะ','ระยะจากคนอื่นมาหาคุณเพิ่มขึ้น 1'),('จรวด',3,'พาหนะ','ระยะจากคุณไปหาคนอื่นลดลง 1')]),
('กลยุทธ์',[('จับผิดงานวิจัย',6,'','ทิ้งไพ่ของคนอื่น 1 ใบ'),('ขโมยสมุดบันทึก',5,'','หยิบไพ่ของคนในระยะ 1 มา 1 ใบ'),('ได้ทุนวิจัย',4,'','จั่ว 2'),('คัดค้าน',4,'','ยกเลิกกลยุทธ์ 1 ใบ'),('ดีเบต',3,'','ผลัดกันลงหักล้างกับอีก 1 คน ใครหมดก่อนเสีย 1 ชีวิต'),('ปฏิวัติความคิด',3,'','คนอื่นทุกคนลงหักล้าง ใครไม่มีเสีย 1 ชีวิต'),('สั่งพักงาน',3,'','ต้นตาเป้าหมายเปิดไพ่ 2 ใบ ไม่มีสัญลักษณ์สายตัวเองเลย ข้ามช่วงลงไพ่'),('สอบปากเปล่า',2,'','คนอื่นทุกคนลงพิสูจน์ ใครไม่มีเสีย 1 ชีวิต'),('ประชุมวิชาการ',2,'','เปิดไพ่มากกว่าจำนวนคน 1 ใบ เลือกคนละใบ เริ่มจากคุณ ใบสุดท้ายเป็นของคุณ'),('ร่วมวิจัย',2,'','คุณจั่ว 2 เพื่อนสายเดียวกัน 1 คนจั่ว 2'),('รางวัลใหญ่',1,'','ทุกคนฟื้น 1 ชีวิต'),('แล็บระเบิด',1,'','วางไว้หน้าคนถัดไป ต้นตาเขาเปิดไพ่ 1 ใบ ได้เคมีเสีย 3 ชีวิต ไม่ได้ก็ส่งต่อคนถัดไป')])]
Q=[(t,[(*c[:3],nb(c[3])) for c in l]) for t,l in Q]
AF={'A':'refute','P':'proof','H':'idea'}
def deckart(k):
    b=io.BytesIO(); Image.open(f'art/{AF.get(k,k)}.png').convert('RGB').resize((338,260),Image.LANCZOS).save(b,'JPEG',quality=80); return base64.b64encode(b.getvalue()).decode()
import re as _re
CN=dict(_re.findall(r"(\w+):'([^']+)'",_re.search(r'const CN=\{(.*?)\};',open('play_engine.js',encoding='utf-8').read())[1])); assert sorted(CN.values())==sorted(c[0] for _,l in Q for c in l)
A={v:deckart(k) for k,v in CN.items()}   # art of the 28 command cards by name
assert sum(c[1] for _,l in Q for c in l)==112 and sum(len(l) for _,l in Q)==28
import sys; sys.path.insert(0,'sim'); os.environ['BAL']='all'; import game; from collections import Counter
assert sorted(Counter(c[0] for c in game.deck()).values())==sorted(c[1] for _,l in Q for c in l)      # same counts as the tested deck
Z=[dict(n=nm,e=en,hp=hp,img=img(k)) for k,f,nm,en,hp,sk,src in P if f=='art']; assert len(Z)==5
F={k:dict(n=v[0],c=v[1],g=C.G[k]) for k,v in C.F.items() if k!='art'}
font=lambda w:base64.b64encode(open(next(p for p in(f'C:/Windows/Fonts/Kanit-{w}.ttf',os.path.expanduser(f'~/AppData/Local/Microsoft/Windows/Fonts/Kanit-{w}.ttf')) if os.path.exists(p)),'rb').read()).decode()
h=open('web_template.html',encoding='utf-8').read()
for a,b in(('/*FONT400*/',font('Regular')),('/*FONT600*/',font('SemiBold')),('/*DATA*/',json.dumps(dict(D=D,F=F,R=R,Q=Q,Z=Z,A=A),ensure_ascii=False))): assert h.count(a)==1; h=h.replace(a,b)
h=h.replace('@N@',str(len(D))).replace('@M@',str(len(D)-1)).replace('@G@',f"{round(sum(sum(x['n'][m].values()) for x in SRC for m in M[:2] if m in x)/2,-4):,.0f}")
if '@' in re.sub(r'(?s)<style>.*?</style>','',h).split('<script')[0]: raise SystemExit('placeholder left')
md=['# สกิลล่าสุด','','สร้างจาก web.py อัตโนมัติ','','| ตัวละคร | สาย | ชีวิต | สกิล |','|---|---|---|---|']+[f"| {d['n']} | {' + '.join(F[f]['n'] for f in d['f'])} | {d['hp']} | {' / '.join('**'+s['t']+'** '+' '.join(s['x'])+' (ที่มา: '+s['w']+' '+s['y']+')' for s in d['s'])}{' / หลบในแล็บ' if d['far'] else ''} |" for d in D]+['','หลบในแล็บ: เหลือผู้เล่น 3 คนขึ้นไป คนอื่นนับระยะมาหาคุณเพิ่มขึ้น 1 (มีสองตัวก็ยังเพิ่มแค่ 1)','','พักไว้: ดาวินชี มีเกลันเจโล แวนโก๊ะ ดูเรอร์ โฮคุไซ']
open('สกิลล่าสุด.md','w',encoding='utf-8').write('\n'.join(md)+'\n')
open('อัจฉริยะเดือด.html','w',encoding='utf-8').write(h); print(len(h)//1024,'KB')
