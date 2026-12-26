"""radius62.py : what 30 arcsec keeps and costs against 15, on the 9 used pairs searched after the brightness repair (not the pairs that chose the rule). Whole numbers -> radius62.txt"""
import os,numpy as np,seal,core
from core import *
KR=seal.key(os.environ['HP_KEYS'],'result.key'); o=[]; tot={}
for f in sorted(os.listdir(H+'res')):
    R=seal.get(H+'res/'+f,KR); X,Y=(seal.get(H+f"plates/{R[p]}.bin",KR) for p in 'AB'); E=[e for e in R['open'] if e['shape'] in 'UF' and e['tried'] and e['stage']>=4 and e['mag']<R['lim']]; k=[]
    for r in(1.,2.): core.RULE=('fixed',r); k.append(sum(bool(agree(X,Y,e['u'],e['v'],R['bv'],R['q'])) for e in E))
    L={tuple(m[:3]) for m in R['shift'] if not m[3]}; core.RULE=('fixed',1.); M={tuple(m) for m in match(X,Y,R['bv'],uv(R['ra'],R['de']),offsets(R['two'],R['q'])) if m[0]>0}; g=('two stations, ' if R['two'] else 'one site, ')+('coarse' if R['q']>=2 else 'fine'); v=tot.setdefault(g,np.zeros(6,int)); v+=[1,len(E),k[0],k[1],len(L&M),len(L)]; o.append(f"{R['name']} {g} factor {R['q']}: flashes with both spots seen {len(E)}, agree within 15 {k[0]}, within 30 {k[1]}; shifted matches left after the checks near by, 999 shifts: {len(L&M)}, {len(L)}")
o+=[f'ALL {g}: pairs {v[0]}; flashes {v[2]} and {v[3]} of {v[1]}; shifted matches {v[4]} and {v[5]}' for g,v in tot.items()]; open('radius62.txt','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
