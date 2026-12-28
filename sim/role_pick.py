"""python sim/role_pick.py <files of role_pick.js> : how much more (or less) often each character wins in a role than that role does on average, in points"""
import json,sys,glob
T={}
for f in [y for x in sys.argv[1:] for y in glob.glob(x)]:
    for r,d in json.load(open(f)).items():
        w=d['*'][0]/d['*'][1]
        for k,(v,n) in d.items():
            q=T.setdefault(k,{}).setdefault(r,[0,0,0]); q[0]+=v-n*w; q[1]+=n; q[2]+=n*w*(1-w)
O={k:{r:round(100*q[0]/q[1],1) for r,q in d.items()} for k,d in T.items() if k!='*'}
if __name__=='__main__':
    print('error +-',{r:round(100*q[2]**.5/q[1],1) for r,q in T['newton'].items()})
    for k,d in sorted(O.items()): print(k,*(f'{r} {d[r]:+}' for r in('lord','loyal','rebel','spy')))
