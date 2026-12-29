"""Spoken words of the game with Gemini TTS, in as few requests as possible (free tier: 10 a day).
python voices_gemini.py plan | take | cut      (add en for English)
All words of one voice go in one long take with long pauses; the take is kept in voice/raw and cut at the pauses, so cutting again costs nothing.
The key is read from ~/.gemini_api_key and never printed."""
import base64,hashlib,json,os,subprocess,sys,time,urllib.request,urllib.error
import numpy as np
EN='en' in sys.argv; sys.argv=[sys.argv[0]]+(['en'] if EN else [])+[a for a in sys.argv[1:] if a!='en']
import voices as V
MODEL,SR='gemini-3.8-flash-tts',24000
NEW={'ไม่ทำงาน':'has no effect','ตาของคุณ':'Your turn','คุณชนะ':'You win!','คุณแพ้':'You lose','เริ่มเกม':'Genius Battle!'}
SAY={'เริ่มเกม':'อัจฉริยะเดือด!'}
say=lambda t:(NEW[t] if EN else SAY.get(t,t)) if t in NEW else V.say(t) if EN else V.say(t).replace(' ','')
women=[s['t'] for x in V.D if x['k'] in V.WOMEN for s in x['s']]
LEAD=[s['t'] for x in V.D for s in x['s'] if s.get('lead')]   # added later: a take of their own, so the old takes stay valid
men=[t for t in dict.fromkeys([*NEW,*V.EV,*V.CN.values(),*(s['t'] for x in V.D for s in x['s'])]) if t not in women and t not in LEAD]
h=(len(men)+1)//2; PARTS=[('Fenrir',men),('Kore',women)] if EN else [('Fenrir',men[:h]),('Fenrir',men[h:]),('Kore',women)]
PARTS+=[('Fenrir',LEAD)]
STYLE='Energetic fighting-game announcer calling out short move names. Punchy, clear, confident, same loudness and same distance for every word. A full silent pause between items, never run two together.'
OUT='voice/words_en.json' if EN else 'voice/words.json'
def body(v,L):
    c=[{'type':'text','text':('<long pause> ' if i else '')+say(t).rstrip('!.')+('!' if len(t)>4 else '.'),'annotations':[{'type':'speech_metadata','style':STYLE}]} for i,t in enumerate(L)]
    return json.dumps({'model':MODEL,'input':[{'type':'user_input','content':c}],'response_format':{'type':'audio'},'generation_config':{'speech_config':[{'voice':v}]}}).encode()
path=lambda v,L:'voice/raw/g_'+hashlib.md5(body(v,L)).hexdigest()[:12]+'.wav'
def take(v,L):
    f=path(v,L)
    if os.path.exists(f): return print('have',f)
    key=open(os.path.expanduser('~/.gemini_api_key'),encoding='utf-8').read().strip()
    r=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/interactions',data=body(v,L),headers={'x-goog-api-key':key,'Content-Type':'application/json'})
    t=time.time()
    try: js=json.load(urllib.request.urlopen(r,timeout=500))
    except urllib.error.HTTPError as e: return print('HTTP',e.code,e.read().decode(errors='ignore')[:500])
    a=[c for s in js.get('steps',[]) if s.get('type')=='model_output' for c in s.get('content',[]) if c.get('type')=='audio']
    if not a: return print('no audio',str({k:x for k,x in js.items() if k!='steps'})[:300])
    open(f,'wb').write(base64.b64decode(a[-1]['data'])); print('took',f,len(L),'words',round(time.time()-t),'s')
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar',str(SR),'-ac','1','-f','s16le','-'],capture_output=True,check=True).stdout,np.int16)/32768
def pieces(a,gap):   # [start,end] seconds of sound separated by at least gap seconds of quiet
    n=240; r=np.sqrt(np.add.reduceat(a**2,np.arange(0,len(a),n))/n); on=np.where(r>max(.006,r.max()*.02))[0]; o=[]
    for i in on:
        if o and (i-o[-1][1])*n/SR<gap: o[-1][1]=i
        else: o.append([i,i])
    return [(s*n/SR,(e+1)*n/SR) for s,e in o if e-s>4]
def clips():   # every word: (sound, its length, voice)
    o={}
    for v,L in PARTS:
        if not os.path.exists(path(v,L)): print('no take yet, old voice kept for',len(L),'words'); continue
        a=load(path(v,L)); P=pieces(a,.3); assert len(P)==len(L),(v,len(P),len(L))
        for t,(s,e) in zip(L,P): o[t]=(a[int(max(0,s-.06)*SR):int((e+.1)*SR)].copy(),e-s,v)
    return o
if __name__=='__main__':
    if 'plan' in sys.argv:
        for v,L in PARTS: print(v,len(L),'words',sum(len(say(t)) for t in L),'letters:',' | '.join(map(say,L)))
    if 'take' in sys.argv:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(3) as p: list(p.map(lambda x:take(*x),PARTS))
    if 'gaps' in sys.argv:
        for v,L in PARTS:
            a=load(path(v,L)); print(len(L),'words',round(len(a)/SR,1),'s',{g:len(pieces(a,g)) for g in(.2,.25,.3,.35,.4,.5,.6,.7)})
    if 'cut' in sys.argv:
        from concurrent.futures import ThreadPoolExecutor
        def mp3(x):   # even loudness, soft ends, small file
            x=x[0]; r=np.sqrt(np.convolve(x**2,np.ones(1200)/1200,'same')); g=min(.2/np.sqrt((x[r>r.max()*.2]**2).mean()),1.4/np.abs(x).max()); x=np.tanh(x*g*1.0); x=x*min(1,.93/np.abs(x).max()); x[:240]*=np.linspace(0,1,240); x[-1200:]*=np.linspace(1,0,1200)
            return subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-b:a','40k','-map_metadata','-1','-write_xing','0','-f','mp3','-'],input=(x*32767).astype(np.int16).tobytes(),capture_output=True,check=True).stdout
        C=clips(); W=json.load(open(OUT,encoding='utf-8'))
        with ThreadPoolExecutor(8) as p: W|={k:base64.b64encode(b).decode() for k,b in zip(C,p.map(mp3,C.values()))}
        json.dump(W,open(OUT,'w',encoding='utf-8'),ensure_ascii=False); print(OUT,len(C),'new of',len(W),'words',sum(map(len,W.values()))//1024,'KB','missing',[t for t in men+women if t not in W])
