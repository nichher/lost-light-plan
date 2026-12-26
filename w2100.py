"""w2100.py : W (open sky at the true place / at the shifts) for all pairs of the plan, from plate records and Gaia star counts only -> w2100.csv, w2100.txt
Stars close a circle of 45 arcsec x pixel factor around every listed star down to 1.5 magnitudes below the depth of a plate. At the true place the circles of both plates lie on each other; after a shift they don't. So W grows with g, the share of sky closed on the shallower plate:
g = 1 - exp(-pi r^2 n), n = stars per square degree in the sky cell (1 of 96) of the field centre to that depth. W = c + a g (c: plate edges, glow, misplaced stars); c, a and the scatter around the line from the 9 pairs whose W was measured. Depths: model of tables.py (plate records, set by 226 seen pairs); pixel factor: middle of the series in the seen pairs."""
import sys,io,contextlib,json,numpy as np,pandas as pd,os,seal
from astropy_healpix import HEALPix; import astropy.units as un
g={}; src=open('tables.py').read(); src=src[:src.index("mt=model(")]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,'tables','exec'),g)
L=pd.read_csv('run_order.csv',dtype={'obs':str}).set_index('name'); m=g['model'](L); G=pd.read_csv('gaia_counts_mag.csv'); G['b']=G.b.astype(float)*.5;          # b = half magnitudes: 28 is 14.0 to 14.5
hp=HEALPix(nside=8,order='nested'); cell=lambda r,d: np.asarray(hp.lonlat_to_healpix(np.asarray(r)*un.deg,np.asarray(d)*un.deg))//8; cum={k:(v.b.values,v.n.values) for k,v in G.sort_values('b').groupby('k')}; AREA=41253/96
def dens(k,mag): b,n=cum[k]; return float((n*np.clip((mag-b)/.5,0,1)).sum())/AREA
def gap(k,lim,q): return 1-np.exp(-np.pi*(45*q/3600)**2*dens(k,min(lim+.3+1.5,14.5)))
se=lambda p:''.join(c for c in p if c.isalpha()); PX={}
for r in g['Q'].values():
    if 'px' in r:
        for p,x in zip('AB',r['px']): PX.setdefault(se(r[p]),[]).append(x)
PX={k:float(np.median(v)) for k,v in PX.items()}; GR=np.array([1,1.25,1.5,1.75,2,2.25,2.5,3.]); allp=np.median(list(PX.values())); fac=lambda a,b: float(GR[np.searchsorted(GR,min(max(1.,PX.get(se(a),allp)/6.33,PX.get(se(b),allp)/6.33),3.)-1e-9)])
KR=seal.key('practice6_keys','result.key'); S=[]
for f in sorted(os.listdir('saved_llw3/res')): R=seal.get('saved_llw3/res/'+f,KR); S.append((R['name'],gap(int(cell(R['ra'],R['de'])),R['lim'],R['q']),R['open_share']['W'],R['open_share']['err'],min(R['open_share']['gap1'],R['open_share']['gap2'])))
S=pd.DataFrame(S,columns=['name','g','W','err','gap measured']); a,c0=np.polyfit(S.g,S.W,1); S['predicted']=c0+a*S.g; sc=float(((S.W-S.predicted)**2).sum()/(len(S)-2))**.5
q=[fac(x.A,x.B) for x in L.itertuples()]; gg=np.array([gap(int(k),l,z) for k,l,z in zip(cell(L.ra,L.de),m.lim,q)]); W=c0+a*gg; pd.DataFrame(dict(name=L.index,limit=m.lim.round(2),factor=q,closed=gg.round(4),W=W.round(4),scatter=round(sc,4))).to_csv('w2100.csv',index=False); t=[__doc__.split('\n')[0],S.round(3).to_string(index=False),f'W = {c0:.3f} + {a:.3f} g; scatter of the 9 around the line {sc:.3f}; series without a seen pixel size: {sorted({se(p) for x in L.itertuples() for p in(x.A,x.B)}-set(PX))}','W of the 2,100 pairs: 1, 5, 25, 50, 75, 95, 99% points '+' '.join(f'{x:.3f}' for x in np.percentile(W,[1,5,25,50,75,95,99]))+f'; smallest {W.min():.3f}, largest {W.max():.3f}; above 1.24: {(W>1.24).sum()}, below 1.04: {(W<1.04).sum()}','the same for the first 600: '+' '.join(f'{x:.3f}' for x in np.percentile(W[:600],[1,5,25,50,75,95,99]))]; open('w2100.txt','w').write('\n'.join(t)+'\n'); print('\n'.join(t))
