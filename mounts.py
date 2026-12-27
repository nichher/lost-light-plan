import os
import pandas as pd,numpy as np
S=os.environ['LL_USED']; P=pd.read_csv(S+'pairs.csv.gz').drop_duplicates(['p1','p2']).set_index(['p1','p2'])
def run(f,m=None):
    L=pd.read_csv(f).head(m) if m else pd.read_csv(f); r=[]
    for x in L.itertuples():
        k=P.loc[(x.A,x.B)]; a0,a1=k.jd1-k.dur1/2880,k.jd1+k.dur1/2880; b0,b1=k.jd2-k.dur2/2880,k.jd2+k.dur2/2880; s=(min(a1,b1)-max(a0,b0))*1440; dr=((k.ra2-k.ra1+180)%360-180)*np.cos(np.radians(k.de1)); r.append((''.join(c for c in x.A if c.isalpha())+'+'+''.join(c for c in x.B if c.isalpha()),x.site1==x.site2 if isinstance(x.site2,str) else True,(b0-a0)*1440,(b1-a1)*1440,s/k.dur1,s/k.dur2,dr,k.de2-k.de1,k.dur1,k.dur2,x.name if hasattr(x,'name') else ''))
    return pd.DataFrame(r,columns='s one start end fa fb dra dde da db n'.split())
D=run('../new_pairs_600.csv')
print('one site',D.one.sum(),'two',(~D.one).sum())
for o,g in D.groupby('one'): print('one site' if o else 'two sites','start differs min |median|',g.start.abs().median().round(1),'90%',g.start.abs().quantile(.9).round(1),'end',g.end.abs().median().round(1),g.end.abs().quantile(.9).round(1),'start and end both within 1 min',((g.start.abs()<1.01)&(g.end.abs()<1.01)).mean().round(2),'shared part of the longer exposure',np.minimum(g.fa,g.fb).describe()[['min','25%','50%','mean']].round(2).to_dict())
g=D.groupby(['s','one']).agg(n=('dra','size'),dra=('dra','median'),sra=('dra',lambda v:1.48*(v-v.median()).abs().median()),dde=('dde','median'),sde=('dde',lambda v:1.48*(v-v.median()).abs().median()),st=('start',lambda v:v.abs().median()),same=('start',lambda v:(v.abs()<1.01).mean())); print(g[g.n>=8].round(2).to_string())
T=run(S+'test_order.csv',61); print(T[T.n.isin(['T006','T018','T020','T032','T033','T035','T037','T039'])].round(2).to_string())
