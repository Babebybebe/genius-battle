"""Adds up result files of sim/endgame_test.js. python endgame_sum.py <files>"""
import json,sys
T={}
for f in sys.argv[1:]:
    d=json.load(open(f)); t=T.setdefault((d['n'],d['bot']),dict(i=0,A=0,S={})); t['i']+=d['i']; t['A']+=d['A']
    for k,v in d['S'].items():
        q=t['S'].setdefault(k,{})
        for a,b in v.items(): q[a]=q.get(a,0)+b
for m,t in sorted(T.items()):
    print(*m,f"happens in {100*t['A']/t['i']:.0f}% of games, n={t['A']}, error about {50/t['A']**.5:.1f}")
    for k,s in t['S'].items(): print(f"   {k:24} lord side {100*s['lord']/s['N']:.1f} spy {100*s['spy']/s['N']:.1f} | leader kills own helper {100*s['own']/s['N']:.1f}")
