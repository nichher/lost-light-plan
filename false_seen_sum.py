"""false_seen_sum.py : false-seen rate per usable archive plate (false_seen.csv, chance.csv) and the largest number M of usable nights that still keeps 90% of the flashes"""
import pandas as pd,numpy as np
from scipy.stats import chi2,binom
d=pd.read_csv('false_seen.csv',header=None,names=['pair','kind','two','G','plate','v','n','s','sec']); lim=lambda k,n:(chi2.ppf(.05,2*k)/2/n if k else 0.,chi2.ppf(.95,2*k+2)/2/n); u=d[d.v.notna()]
print('asked',len(d),'usable',len(u),'share %.2f'%(len(u)/len(d)),'median seconds per plate %.0f'%d.sec.median())
for k in('shifted','planted'): q=u[u.kind==k]; print(f'{k:8s} places: shown {int(q.v.sum())} of {len(q)}; rate, one-sided 95% limits',np.round([q.v.mean(),*lim(q.v.sum(),len(q))],4))
c=pd.read_csv('chance.csv',header=None) if 0 else None
print(f'empty places on the same pictures: {int(d.s.sum())} of {int(d.n.sum())}',np.round([d.s.sum()/d.n.sum(),*lim(d.s.sum(),d.n.sum())],5)); print('by pair\n',d.groupby('pair')[['n','s']].sum().T.to_string())
if len(u[u.v==1]): print(u[u.v==1].to_string())
keep=lambda e,M,ks,first=15: binom.pmf(0,first,e)*binom.cdf(ks-1,M-first,e)
for e in(.0006,.0014,.0025,.003,.005,.008): print(f'rate {e}: largest M that keeps 90% (first step 15 nights with none allowed, then two shows)',max([M for M in range(16,2000) if keep(e,M,2)>=.9],default=0),'| with one show enough',max([M for M in range(16,2000) if keep(e,M,1)>=.9],default=0),'| kept at 200 and two shows %.3f'%keep(e,200,2))
# a night counts if the place of EITHER half shows something. Two circles of radius 15 arcsec x factor, `sep` apart: how much larger is their joint area than one circle? From open planted flashes that passed everything
import seal,os,glob
from core import *
k=seal.key(os.environ['HP_KEYS'],'result.key'); q=[]
for f in glob.glob(H+'res/T*.bin'):
    R=seal.get(f,k); q+=[e['sep']/(15*R['q']) for e in R['open'] if e['stage']==6 and e['shape'] in 'SUF']
x=np.minimum(np.array(q),2); lens=2*np.arccos(x/2)-x/2*np.sqrt(4-x*x); fac=2-lens/np.pi; F=float(fac.mean()); print(f'\njoint area / one circle, {len(q)} planted flashes: mean {F:.2f}')
c=[(int(a.split(',')[-2]),int(a.split(',')[-1])) for a in open('chance.csv') if a.strip() and a.split(',')[-1].strip().isdigit()]; o=pd.read_csv('false_seen_oldscale.csv',header=None); n=[sum(a for a,_ in c),int(d.n.sum()),int(o[6].sum())]; z=[sum(b for _,b in c),int(d.s.sum()),int(o[7].sum())]; print('shown / tries, three runs',z,n); N,Z=sum(n),sum(z)
for name,e in (('measured',Z/N),('upper 95% end',lim(Z,N)[1])): r=e*F; print(f'{name}: per place {e:.5f}, per night {r:.5f}; largest M keeping 90%:',max(M for M in range(16,2000) if keep(r,M,2)>=.9),'; one show enough:',max([M for M in range(16,2000) if keep(r,M,1)>=.9],default=0),'; kept at M = 100, 150, 180, 200:',[round(float(keep(r,M,2)),3) for M in(100,150,180,200)])
