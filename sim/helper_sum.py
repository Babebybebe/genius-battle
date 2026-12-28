"""Adds up the lines of sim/helper_test.js. python helper_sum.py <file>"""
import json,sys
T={}
for l in open(sys.argv[1]):
    d=json.loads(l)
    for k,v in d['S'].items():
        t=T.setdefault((d['n'],d['bot']),{}).setdefault(k,{})
        for a,b in v.items(): t[a]=t.get(a,0)+b
for m,S in sorted(T.items()):
    print(*m,'games',S['now']['N'],'error about',round(50/S['now']['N']**.5,1))
    for k,s in S.items(): print(f"   {k:16} wins: lord {100*s['lord']/s['N']:.1f} rebel {100*s['rebel']/s['N']:.1f} spy {100*s['spy']/s['N']:.1f} | leader hits: rebel {100*s['hitR']/s['hit']:.1f} helper {100*s['hitL']/s['hit']:.1f}, per game {s['hit']/s['N']:.1f}")
