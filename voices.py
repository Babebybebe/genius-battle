"""Spoken words of the game, made once with edge-tts (Microsoft voices): python voices.py -> voice/words.json, python voices.py en -> voice/words_en.json (British voices, same Thai keys, words from lang.js). play.py puts them in the pages.
Cards and events: Niwat. Skills: Niwat for the men (each person at an own pitch), Premwadee for the women, one word at a time because she often gives no answer.
Many words go in one request (the service blocks many small ones) and are cut apart at the sentence marks it returns."""
import asyncio,base64,hashlib,json,os,re,subprocess,sys
import edge_tts
from web import D
F,M='th-TH-PremwadeeNeural','th-TH-NiwatNeural'; WOMEN={'curie','lovelace','noether','leavitt'}
CN=dict(re.findall(r"(\w+):'([^']+)'",re.search(r"const CN=\{(.*?)\};",open('play_engine.js',encoding='utf-8').read())[1]))
EV=['ออกจากเกม','ขโมยไพ่','ขโมย','ทำลายไพ่','ทำลาย','ทำงาน','ติดตั้ง','ได้','ดันต่อ','คัดค้านกลับ','กันได้','ไม่มีไพ่หักล้าง','ไม่มีไพ่พิสูจน์','ไม่มีไพ่','ช่วยชีวิต','ฟื้น 1 ชีวิต','คว่ำกลยุทธ์','แล็บระเบิดส่งต่อ']+[f'จั่ว {i} ใบ' for i in range(1,9)]+[f'ทิ้ง {i} ใบ' for i in range(1,9)]+[f'เสีย {i} ชีวิต' for i in range(1,5)]
N='ศูนย์ หนึ่ง สอง สาม สี่ ห้า หก เจ็ด แปด เก้า'.split(); SAY={'E = mc²':'อีเท่ากับเอ็มซีสแควร์','รถเอกซเรย์ Petites Curies':'รถเอกซเรย์ เปอตีต กูรี','Wright Flyer':'ไรต์ ฟลายเออร์'}; say=lambda t:SAY.get(t) or re.sub(r'\d',lambda m:N[int(m[0])],t)

EN='en' in sys.argv[1:]
if EN:
    F,M='en-GB-SoniaNeural','en-GB-RyanNeural'
    W=json.loads(subprocess.run(['node','-e',"const s=require('fs').readFileSync('lang.js','utf8').split('const PT=')[0];console.log(JSON.stringify(eval(s+';({PEOPLE,CARD,EN})')))"],capture_output=True,check=True,encoding='utf-8').stdout)
    T={CN[k]:v[0] for k,v in W['CARD'].items()}|{s['t']:W['PEOPLE'][x['k']][i+1][0] for x in D for i,s in enumerate(x['s'])}
    T|={'ขโมย':'Stole','ทำลาย':'Destroyed','ทำงาน':'at work','ติดตั้ง':'Equipped','ได้':'Got','ดันต่อ':'Push on','คัดค้านกลับ':'Objection returned','กันได้':'Blocked','แล็บระเบิดส่งต่อ':'The bomb moves on'}
    for i in range(1,9): T|={f'จั่ว {i} ใบ':f'Drew {i}',f'ทิ้ง {i} ใบ':f'Discarded {i}',f'เสีย {i} ชีวิต':f'Lost {i} life'}
    T|={'E = mc²':'E equals M C squared'}; say=lambda t:(T.get(t) or W['EN'][t]).replace('’',"'")
OUT='voice/words_en.json' if EN else 'voice/words.json'
G=[]   # (voice, words) per request
J=[(t,M,1.) for t in [*EV,*CN.values()]]+[(s['t'],F if x['k'] in WOMEN else M,1.06 if x['k'] in WOMEN else .93+(i*7)%27/200) for i,x in enumerate(D) for s in x['s']]
J=list({t:(t,v,p) for t,v,p in J}.values()); NB=12
for v in(M,F): L=[j for j in J if j[1]==v]; G+=[(v,L[i:i+NB]) for i in range(0,len(L),NB)] if v==M else [(v,[j]) for j in L]
os.makedirs('voice/raw',exist_ok=True); SR=24000
TEXT=lambda L:'\n\n'.join(say(t)+'.' for t,_,_ in L); name=lambda v,L:'voice/raw/b_'+hashlib.md5((v+TEXT(L)).encode()).hexdigest()[:12]
async def fetch(v,L):
    text=TEXT(L); f=name(v,L)
    if os.path.exists(f+'.json'): return f,json.load(open(f+'.json'))
    for k in range(4 if v==F else 8):
        a=b'';m=[]
        async def pull():
            nonlocal a
            async for q in edge_tts.Communicate(text,v,rate='+15%').stream():
                if q['type']=='audio': a+=q['data']
                else: m.append((q['offset']/1e7,q['duration']/1e7,q['text']))
        try:
            await asyncio.wait_for(pull(),9)
            open(f+'.mp3','wb').write(a); json.dump(m,open(f+'.json','w')); return f,m
        except (edge_tts.exceptions.NoAudioReceived,TimeoutError): await asyncio.sleep(1)
    return None
def cut(f,m,L):
    import numpy as np
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f+'.mp3','-ar',str(SR),'-ac','1','-f','s16le','-'],capture_output=True,check=True).stdout,np.int16)/32768
    if len(m)!=len(L): print('marks',len(m),'words',len(L),[x[2] for x in m]); return {}
    o={}
    for (s,d,_),(t,_,p),e in zip(m,L,[x[0] for x in m[1:]]+[len(a)/SR]):
        x=a[int(max(0,s-.05)*SR):int(e*SR)-int(.05*SR)]; r=np.sqrt(np.convolve(x**2,np.ones(240)/240,'same')); q=np.where(r>.012)[0]
        if len(q)<1200: print('empty',t); continue
        x=x[max(0,q[0]-360):q[-1]+900].copy(); x[-600:]*=np.linspace(1,0,600); x*=min(.16/np.sqrt((x**2).mean()),.93/np.abs(x).max())
        o[t]=subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={int(SR*p)},aresample={SR},atempo={max(.5,1/p):.4f}','-b:a','32k','-map_metadata','-1','-write_xing','0','-f','mp3','-'],input=(x*32767).astype(np.int16).tobytes(),capture_output=True,check=True).stdout
    return o
async def main():
    o={}
    for v,L in G:
        r=None if v==F and os.path.exists(name(M,L)+'.json') else await fetch(v,L)
        if not r and v==F: L=[(t,M,1.2) for t,_,_ in L]; r=await fetch(M,L); print('Niwat, higher, for',L[0][0])
        r and o.update(cut(*r,L)); print(len(o),flush=True); await asyncio.sleep(1)
    return o
if __name__=='__main__':
    o=asyncio.run(main()); json.dump({k:base64.b64encode(b).decode() for k,b in o.items()},open(OUT,'w',encoding='utf-8'),ensure_ascii=False)
    L=sorted((round(len(b)/4000,2),k) for k,b in o.items()); miss=[j[0] for j in J if j[0] not in o]; print('missing',miss); print(len(o),'words',sum(map(len,o.values()))//1024,'KB','shortest',L[:3],'longest',L[-6:])
