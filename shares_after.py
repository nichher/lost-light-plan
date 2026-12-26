"""shares_after.py : expected finds per pair AFTER the brightness repair against the old measure, on the same seen pairs (saved results of 24 December, open planted flashes, up to 'passes automatic checks'), and what that does to X. Resampling of pairs gives the error"""
import json,numpy as np,pandas as pd,seal,core,os
from core import H,agree
src=open('tables.py').read(); src=src[:src.index("F=M.loc[[n for n")]; g={}; exec(compile(src,'tables','exec'),g); M,rec,exp,B=g['M'],g['rec'],g['exp'],g['B']; k=seal.key(os.environ['HP_KEYS'],'result.key'); core.RULE=('fixed',2.); X={}; share={}
P=[f[:-4] for f in sorted(os.listdir(H+'res')) if f.startswith('T')]
for n in P:
    R=seal.get(H+f'res/{n}.bin',k); t,_=rec(R['A'],R['B'])
    for s in 'SMUF':
        E=[e for e in R['open'] if e['shape']==s and e['tried']]; m=np.array([e['mag'] for e in E]); v=core.film(R)*np.array([e['stage']==6 for e in E],float)*(m<R['lim']) if len(E) else np.zeros(0); share[n,s]=(float(v[m<R['lim']].mean()) if (m<R['lim']).any() else np.nan)
        for b in B: X[n,s,b]=exp(m,v,R['lim'],R['area'],R['ov'],t,b,R['lim']+.5) if len(E) else 0.
f=lambda s,b,L:sum(X[n,s,b] for n in L); old=lambda b,L:sum(M.loc[n,b] for n in L); rng=np.random.default_rng(4)
print(pd.DataFrame({n:{**{s:round(share[n,s],2) for s in 'SMUF'},'old measure S':round(M.loc[n,'rec'],2),'X new/old .43 (S)':round(X[n,'S',.43]/M.loc[n,.43],2) if M.loc[n,.43]>0 else np.nan,'weight at .43':round(M.loc[n,.43],4)} for n in P}).T.to_string())
base={.30:dict(S=58.633,U=64.46,F=58.137),.43:dict(S=2.955,U=3.512,F=2.932)}; pre={.30:58.633/64.7869,.43:2.955/3.2697}; out={}
for b in(.30,.43):
    def one(L): c=f('S',b,L)/old(b,L); sm=min(1.,f('S',b,L)/f('M',b,L)); return np.array([c]+[c*f(s,b,L)/f('S',b,L)*sm for s in 'UF'])
    a=one(P); r=np.array([one([P[i] for i in rng.integers(len(P),size=len(P))]) for _ in range(2000)]); q=np.nanpercentile(r,[5,95],axis=0); tot=base[b]['S']/pre[b]
    out[b]=dict(zip('SUF',(a*tot).tolist())); print(f"slope {b}: star copies per star copy of the old measure: before {pre[b]:.2f}, after {a[0]:.2f}; X for 600 pairs, no failures (S/U/F): before",{s:round(v,2) for s,v in base[b].items()},'after',np.round(a*tot,2),' 5 to 95% from drawing the pairs again',np.round(q*tot,2).tolist())
json.dump({str(b):v for b,v in out.items()},open('x600_after.json','w'))
