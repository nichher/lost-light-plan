"""losses.py LIST.csv : at which step star copies (S), model stars (M), round (U) and sharp (F) flashes are lost, and what a wider 'both places agree' rule would do."""
import sys,os,numpy as np,pandas as pd,seal
from core import *
k=seal.key(os.environ['HP_KEYS'],'result.key'); L=pd.read_csv(sys.argv[1]); R={n:seal.get(H+f'res/{n}.bin',k) for n in L.name}; r=[]
for n,x in R.items():
    for e in x['open']:
        if e['tried'] and e['mag']<x['lim']: r.append((n,x['two'],e['shape'],e['stage'],e.get('sep',np.nan)/(RM0*x['q'])))
D=pd.DataFrame(r,columns=['n','two','shape','s','sep']); st=['seen on both','bright enough','right shape','no star near','places agree','automatic checks']
T=pd.DataFrame({st[i-1]:D[D['shape'].isin(list('SMUF'))].groupby('shape').s.apply(lambda v:(v>=i).mean()) for i in range(1,7)}).loc[list('SMUF')]; print('share that reaches each step, planted brighter than the limit,',len(R),'pairs'); print(T.round(2).to_string()); q=T.copy(); q.iloc[:,1:]=T.values[:,1:]/T.values[:,:-1]; print('share of the step before that is kept'); print(q.round(2).to_string())
print('kept by "places agree", per pair'); g=D[(D.s>=4)&D['shape'].isin(list('SMUF'))]; print(pd.DataFrame({s:g[g['shape']==s].groupby('n').s.apply(lambda v:(v>=5).mean()) for s in 'SMUF'}).round(2).to_string())
print('share that agrees for a match distance of f x 15 arcsec (all else unchanged); chance matches grow as f x f for one site, about f for the two-station strip'); f=(1,1.33,1.67,2,2.5,3); print(pd.DataFrame({x:g.groupby('shape').sep.apply(lambda v:(v<=x).mean()) for x in f}).loc[list('SMUF')].round(2).to_string())
