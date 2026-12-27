"""skydiff.py : how much does the sky background change between a true place and a shifted one? On the scans of the used practice plates only, while they are in memory. For every plate: background (middle value of blocks of about 2 arcmin)
in the inner 80% of the plate, and the difference between a block and blocks 4 to 12.5 arcmin away (one site) or 20 to 57 arcmin (two stations), in units of the local grain (scatter of single pixels). Appends to skydiff.csv"""
import os,sys,csv,time,numpy as np
from astropy.io import fits
D=os.environ.get('HP_TMP','/dev/shm/hp/'); F='skydiff.csv'; P=[(r['A'],r['B'],r['site1']!=r['site2']) for r in csv.DictReader(open('viewer_pairs.csv'))]
sys.path.insert(0,'.'); import core
def one(p,two):
    with fits.open(D+p+'.fits.fz') as z:
        h=next(x for x in z if x.data is not None or getattr(x,'shape',())) if False else [x for x in z if len(getattr(x,'shape',()) or ())==2][0]; ny,nx=h.shape; px=PX[p]; b=max(16,int(round(120/px))); o=[];g=[]
        for y in range(int(.1*ny),int(.9*ny)-b,b):
            a=np.asarray(h.section[y:y+b,int(.1*nx):int(.9*nx)]).astype(np.float32); m=a.shape[1]//b; a=a[:,:m*b].reshape(b,m,b); s=a[::3].transpose(1,0,2)[:,:,::3].reshape(m,-1); med=np.median(s,1); o.append(med); g.append(1.48*np.median(abs(s-med[:,None]),1))
    o=np.array(o); g=np.maximum(np.array(g),1.); n=60/px*1./b; r=[]
    rng=np.random.default_rng(1); lo,hi=(20,57) if two else (4,12.5); i=rng.integers(o.shape[0],size=200000); j=rng.integers(o.shape[1],size=200000); d=np.sqrt(rng.uniform(lo**2,hi**2,200000))*n; t=rng.uniform(0,2*np.pi,200000); i2=np.round(i+d*np.sin(t)).astype(int); j2=np.round(j+d*np.cos(t)).astype(int)
    k=(i2>=0)&(j2>=0)&(i2<o.shape[0])&(j2<o.shape[1]); q=(o[i2[k],j2[k]]-o[i[k],j[k]])/g[i[k],j[k]]; return [p,int(two),round(px,2),k.sum(),*np.round([q.mean(),np.median(abs(q)),*np.percentile(q,[16,84,2.5,97.5]),(g[i2[k],j2[k]]/g[i[k],j[k]]).mean()],3)]
import seal; K=seal.key('practice6_keys','result.key'); PX={p:float(seal.get(f'practice6/home/plates/{p}.bin',K)['px']) for a in P for p in a[:2]}
if not os.path.exists(F): csv.writer(open(F,'w')).writerow('plate two_stations arcsec_per_pixel pairs_of_blocks mean middle_abs p16 p84 p2.5 p97.5 grain_ratio'.split())
t0=time.time()
while time.time()-t0<6*3600:
    got={l.split(',')[0] for l in open(F)}; left=[(p,t) for a,b,t in P for p in(a,b) if p not in got]
    if not left: break
    for p,t in left:
        f=D+p+'.fits.fz'
        if os.path.exists(f) and time.time()-os.path.getmtime(f)>60:
            try: csv.writer(open(F,'a')).writerow(one(p,t))
            except Exception as e: print(p,repr(e)[:200],flush=True); time.sleep(60)
    time.sleep(20)
