"""Adds up the lines of sim/lord_test.js. python lord_sum.py <file>"""
import json,sys
T={}
for l in open(sys.argv[1]):
    d=json.loads(l); t=T.setdefault((d['n'],d['bot']),dict(N=0,A=0,S={})); t['N']+=d['N']; t['A']+=d['A']
    for k,v in d['S'].items():
        for r,x in v.items(): t['S'].setdefault(k,{}).setdefault(r,0); t['S'][k][r]+=x
for (n,b),t in sorted(T.items()):
    print(f'{n} players {b}: leader alone in {100*t["A"]/t["N"]:.0f}% of games, n={t["A"]}, error about {50/t["A"]**.5:.1f}')
    for k,v in t['S'].items(): print(f'   {k:28}'+' '.join(f'{r} {100*x/t["A"]:5.1f}' for r,x in v.items()))
