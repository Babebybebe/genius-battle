"""Show each character's duel win rate against the 45-60 goal. python goal.py <file>"""
import json,sys
from game import CH
d=json.load(open(sys.argv[1])); M=[m for m in('rand2','smart2','rand5','smart5') if m in d]; av=lambda m,c:sum(d[m][c].values())/len(d[m][c])
for c in sorted(d[M[0]],key=lambda c:-(av('rand2',c)+av('smart2',c))):
    a=[av(m,c) for m in M]; print(CH[c][0],f'{c:13}',' '.join(f'{m}:{x:5.1f}' for m,x in zip(M,a)),'' if all(45<=x<=60 for x in a[:2]) else '  <-- out')
