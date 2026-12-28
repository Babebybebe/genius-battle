"""Reads game logs (room/logs and genius-log-*.jsonl in Downloads): bugs first, then odd turns, then balance. python sim/readlog.py [files]"""
import json,sys,glob,os
import re,os
from collections import Counter,defaultdict
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F=sys.argv[1:] or glob.glob(R+'/room/logs/*.jsonl')+glob.glob(os.path.expanduser('~/Downloads/genius-log-*.jsonl'))
G=[]; seen=set(); broken=0
for f in F:
    cur=None
    for l in open(f,encoding='utf-8'):
        if not l.strip(): continue
        try: x=json.loads(l)
        except ValueError: broken+=1; continue
        if x['e']=='start':
            k=(x.get('day'),x['at'],json.dumps(x['seats'],sort_keys=True)); cur=None if k in seen else []; seen.add(k)      # a game saved twice counts once
            if cur is not None: G.append(cur)
        if cur is not None: cur.append(x)
done=[g for g in G if any(x['e']=='end' for x in g)]
print(f'{len(F)} files, {len(G)} games, finished {len(done)}'+(f', unreadable lines {broken}' if broken else ''))
new=(re.search(r'// (.*)',open(os.path.join(os.path.dirname(__file__),'..','latest.js'),encoding='utf-8').read()) or [0,'?'])[1].strip()
print('page now:',new,'| games by page version:',dict(Counter(' '.join(g[0].get('ver','before 2026-12-28 16:00').split(' ')[-2:]) if g[0].get('ver') else 'unknown (before 16:00 on 2026-12-28)' for g in G)))
W=Counter(); N=Counter(); E=Counter(); D=Counter(); T=Counter(); H=Counter(); side=Counter(); odd=[]; bugs=0
for n,g in enumerate(G):
    s=g[0]; S=s['seats']; name=lambda i:f"{S[i]['n']}({'+'.join(S[i]['ch'])})"; tag=f"game {n+1} {s.get('day','')} {s['at']}"; turn=0; now=None; dr=defaultdict(Counter); acts=Counter(); end=next((x for x in g if x['e']=='end'),None)
    for x in g+[dict(e='say',table=1)]:
        e=x['e']
        if e in('bug','error','page'): bugs+=1; print('BUG',tag,'turn',turn,e,x.get('t','')[:400])
        if e=='say' and x.get('table'):
            for (p,),c in dr.items():
                if sum(c.values())>=9: odd.append((sum(c.values()),f"{tag} turn {turn}: {name(p)} drew {sum(c.values())}: "+', '.join(f'{k} {v}' for k,v in c.most_common(4))))
            for p,c in acts.items():
                if c>=4: odd.append((c*2,f'{tag} turn {turn}: {name(p)} attacked {c} times'))
            dr=defaultdict(Counter); acts=Counter(); turn+=1
            if x['table']!=1:
                for i,p in enumerate(x['table']):
                    if p['alive']:
                        for c in S[i]['ch']: T[c]+=1
                    if len(p['hand'])>=12: odd.append((len(p['hand']),f"{tag} turn {turn}: {name(i)} holds {len(p['hand'])} cards"))
        if e=='draw' and x['n']: dr[(x['p'],)][x.get('why') or 'cards']+=x['n']; D[x.get('why') or 'cards']+=x['n']
        if e=='act' and x['k'] in('A','two','lever'): acts[x['p']]+=1
        if e=='hurt': H[x['why']]+=x['n']
    if end:
        if end.get('win') is None: continue
        r=Counter(p.get('role') for p in S); side[S[end['win'][0]].get('role') or 'free for all']+=1
        for i,p in enumerate(S):
            v=i in end['win']; W['person' if not p.get('bot') else 'bot']+=v; N['person' if not p.get('bot') else 'bot']+=1
            for c in p['ch']: N[c]+=1; W[c]+=v
print('no bugs written down' if not bugs else f'{bugs} bug lines')
print('\nodd turns (biggest first)'); [print('  ',t) for _,t in sorted(odd,reverse=True)[:12]] or print('   none')
print('\nwins:',dict(side),'| person',f"{W['person']}/{N['person']}",'bot',f"{W['bot']}/{N['bot']}")
print('cards drawn by reason:',', '.join(f'{k} {v}' for k,v in D.most_common(15)))
print('lives lost by reason:',dict(H.most_common()))
ch=[c for c in N if c not in('person','bot')]; print('characters won/played:',', '.join(f'{c} {W[c]}/{N[c]}' for c in sorted(ch,key=lambda c:-W[c]/N[c])))
