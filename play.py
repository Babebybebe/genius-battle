"""Rebuilds the card page (web.py), the game against bots, and the office room page (room/). python play.py"""
import json,base64
from web import D,F,R,Q,font,Counter,game,A
e=open('play_engine.js',encoding='utf-8').read(); h=open('play_template.html',encoding='utf-8').read()
face=lambda k:base64.b64encode(open(f'art/f_{k}.jpg','rb').read()).decode()   # python faces.py makes them
d=json.dumps(dict(D=[{k:x[k] for k in('k','f','n','e','yr','hp','s','far','img')}|dict(face=face(x['k'])) for x in D],F=F,R=R,Q=Q,A=A),ensure_ascii=False)
for a,b in(('/*FONT400*/',font('Regular')),('/*FONT600*/',font('SemiBold')),('/*DATA*/',d),('/*VOICE*/',open('voice/words.json',encoding='utf-8').read()),('/*ENGINE*/',e)): assert h.count(a)==1,a; h=h.replace(a,b)
open('เล่นกับบอท.html','w',encoding='utf-8').write(h); print('play',len(h)//1024,'KB')
# the room page is the same page plus room/client.js, served by room/server.js
i=h.rindex('</body>'); open('room/page.html','w',encoding='utf-8').write(h[:i]+'<script>'+open('room/client.js',encoding='utf-8').read()+'</script>'+h[i:])
json.dump(dict(R=R,skills=[s['t'] for x in D for s in x['s']]),open('room/data.json','w',encoding='utf-8'),ensure_ascii=False)
