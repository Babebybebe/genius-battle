"""Rebuilds the card page (web.py), the game against bots, and the office room page (room/). python play.py"""
import json,base64
from web import D,F,R,Q,font,Counter,game,A
e=open('play_engine.js',encoding='utf-8').read(); h=open('play_template.html',encoding='utf-8').read()
face=lambda k:base64.b64encode(open(f'art/f_{k}.jpg','rb').read()).decode()   # python faces.py makes them
d=json.dumps(dict(D=[{k:x[k] for k in('k','f','n','e','yr','hp','s','far','img')}|dict(face=face(x['k'])) for x in D],F=F,R=R,Q=Q,A=A),ensure_ascii=False)
# table zones: one scene per character (python zones.py); a character without one gets its field's colour. BACK = the card back
import io,os
from PIL import Image
def zone(k):
    b=io.BytesIO(); Image.open(f'art/z_{k}.png').convert('RGB').resize((572,440),Image.LANCZOS).save(b,'JPEG',quality=68); return base64.b64encode(b.getvalue()).decode()
Z=json.dumps({x['k']:zone(x['k']) for x in D if os.path.exists(f"art/z_{x['k']}.png")}|{'back':base64.b64encode(open('art/back.jpg','rb').read()).decode()})
for a,b in(('/*ZONES*/',Z),('/*FONT400*/',font('Regular')),('/*FONT600*/',font('SemiBold')),('/*DATA*/',d),('/*VOICE*/',open('voice/words.json',encoding='utf-8').read()),('/*VOICE_EN*/',open('voice/words_en.json',encoding='utf-8').read()),('/*ENGINE*/',e),('/*LANG*/',open('lang.js',encoding='utf-8').read()),('/*WIN*/',open('win.js',encoding='utf-8').read()),('/*SOUND*/',open('sound.js',encoding='utf-8').read())): assert h.count(a)==1,a; h=h.replace(a,b)
# the page asks latest.js whether a newer build is on disk; the time changes only when the page did
import hashlib,re,time,os
H=hashlib.sha1(h.encode()).hexdigest()[:8]; old=open('latest.js',encoding='utf-8').read() if os.path.exists('latest.js') else ''
B=re.search(r'// (.*)',old)[1].strip() if f"'{H}'" in old else time.strftime('%Y-%m-%d %H:%M'); h=h.replace('/*BUILD*/',H).replace('/*BUILT*/',B); open('latest.js','w',encoding='utf-8').write(f"window.LATEST='{H}' // {B}\n")
O='เล่นกับบอท.html'
for i in range(20):
    try:
        with open(O,'w',encoding='utf-8') as f: f.write(h)
        break
    except OSError:
        if i==19: raise
        __import__('time').sleep(.5)
print('play',len(h)//1024,'KB')
# the room page is the same page plus room/client.js, served by room/server.js
i=h.rindex('</body>'); open('room/page.html','w',encoding='utf-8').write(h[:i]+'<script>'+open('room/client.js',encoding='utf-8').read()+'</script>'+h[i:])
json.dump(dict(R=R,skills=[s['t'] for x in D for s in x['s']]),open('room/data.json','w',encoding='utf-8'),ensure_ascii=False)
