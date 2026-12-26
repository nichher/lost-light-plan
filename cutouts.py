"""Other nights from the archive's cut-out service (20 x 20 arcmin, 1.44 arcsec per pixel), one request at a time. Which plates may be asked for is fixed: nights_table.csv.gz (plate records only)."""
import os,sys,fcntl,json,time,hashlib,gzip,base64,io,urllib.request,urllib.error,numpy as np,pandas as pd,sep
from astropy.io import fits
from scipy.spatial import cKDTree
from core import D,uv,inv,AS,K,RM0,DTN,qgrid,gaia
from guard import allowed
import gaiaall,gaiadeep,polite
T=pd.read_csv(os.path.dirname(os.path.abspath(__file__))+'/nights_table.csv.gz'); TU=uv(T.ra.values,T.dec.values); PX=1.44; MAXTRY=40; SLOPE=2.9      # archive limits are about 2.9 magnitudes too deep (226 seen pairs)
class Stall(Exception): pass          # the archive was silent twice in one run: the step saves its state and stops, to be started again at least 6 hours later
STALLS=[0]; FAILED=os.path.join(os.environ.get('HP_HOME',D),'cutout_failed.json'); EARLIER=set(json.load(open(FAILED))) if os.path.exists(FAILED) else set()          # pictures that failed in an earlier run: if they fail again the plate counts as not usable there
def once(q):
    """four tries. -> picture, None (the archive says it has none), or 'silent'"""
    for k in range(4):
        try:
            b=json.loads(polite.get(q,120))          # one at a time, 429 obeyed
            return np.squeeze(fits.open(io.BytesIO(gzip.decompress(base64.b64decode(b))))[0].data).astype(np.float32)
        except urllib.error.HTTPError as e:
            if 400<=e.code<500: return None          # 429 never comes here: polite.py waits
        except Exception: pass
        time.sleep(20*(k+1))
    return 'silent'
def ask(pid,sol,ra,de):
    allowed(pid); q=urllib.request.Request('https://api.starglass.cfa.harvard.edu/public/dasch/dr7/cutout',data=json.dumps(dict(plate_id=pid,solution_number=int(sol),center_ra_deg=float(ra),center_dec_deg=float(de))).encode(),headers={"Content-Type":"application/json","Accept":"application/json","User-Agent":"plate-pair-study/0.1"}); key=f'{pid} {ra:.3f} {de:.3f}'
    while True:
        a=once(q)
        if not isinstance(a,str): return a
        if key in EARLIER: return None
        STALLS[0]+=1; f=set(json.load(open(FAILED))) if os.path.exists(FAILED) else set(); json.dump(sorted(f|{key}),open(FAILED,'w'))
        if STALLS[0]>=2: raise Stall
        time.sleep(300)
def spots(a,Q,px):
    """sources of one cut-out, found like in the search: arcsec east and north of the centre, magnitude on the plate's own scale, match radius"""
    n=a.shape[0]; b=max(1,int(round(2*px/PX))); m=n//b; good=np.isfinite(a)&(a!=0); a=np.nan_to_num(a)
    if good[n//2-20:n//2+20,n//2-20:n//2+20].mean()<.9 or m<24: return None
    z=np.ascontiguousarray(a[:m*b,:m*b].reshape(m,b,m,b).mean((1,3)).astype(np.float32)); bg=sep.Background(z,bw=min(64,m),bh=min(64,m)); z-=bg.back(dtype=np.float32); r=np.maximum(bg.rms(dtype=np.float32),.3*bg.globalrms)
    try: o=sep.extract(z,2.5,err=r,minarea=5,filter_kernel=K,deblend_nthresh=16,deblend_cont=.01)
    except Exception: return None
    if not len(o): return None
    x=-((o['x']+.5)*b-n/2)*PX; y=((o['y']+.5)*b-n/2)*PX; f=-2.5*np.log10(np.maximum(o['flux'],1)); R=RM0*max(Q,qgrid(max(1.,px/6.33))); t=cKDTree(np.c_[x,y])          # arcsec east, north
    return n,x,y,f,R,t
def look(a,ra,de,G,Q,px,stars,at=(0.,0.)):
    """a: cut-out centred on ra, de; `at`: the place asked about, arcsec east and north of the centre. -> None (not usable), or whether a source of like brightness lies within the match radius. Usable: at least two listed stars as faint as the source or fainter (from 0.5 brighter to 3 fainter; one if the
    cut-out holds only one) are found at their places with the right brightness, after a common offset is taken out, and at least 70% of the stars of the same brightness (within 0.5), if there are any"""
    s=spots(a,Q,px)
    if s is None: return None
    n,x,y,f,R,t=s
    dra=(stars['ra']-ra+180)%360-180; X=dra*np.cos(np.radians(de))*3600; Y=(stars['de']-de)*3600; h=n/2*PX-R-20; ins=(abs(X)<h)&(abs(Y)<h); g0=np.asarray(stars['g'],float); w=np.flatnonzero(ins&(g0>G-4)&(g0<G+3)); XY=np.c_[X,Y]
    ref=np.array([a for a in w if not ((np.hypot(*(XY-XY[a]).T)<2*R)&(g0<g0[a]+1.5)&(np.arange(len(g0))!=a)).any()],int)          # listed stars without a neighbour that could be confused with them
    if not len(ref) or not (g0[ref]>G-.5).any(): return None
    # the archive's sky position can be off by some arcsec: common offset of the listed stars, at most 4 match radii, needs two stars; with one star only no offset is allowed
    P=np.c_[X[ref],Y[ref]]; best=(0,0.,(0.,0.))
    for q,l in zip(P,t.query_ball_point(P,4*R)):
        for k in l: s=t.data[k]-q; best=max(best,(int((t.query(P+s)[0]<=R*.7).sum()),-float(np.hypot(*s)),tuple(s)))
    if best[0]==0: return None
    s=np.array(best[2]) if best[0]>=2 else np.zeros(2); d,i=t.query(P+s); k=d<=R
    if not k.any(): return None
    zp=np.median(g0[ref[k]]-f[i[k]]); k&=abs(f[np.minimum(i,len(f)-1)]+zp-g0[ref])<1.5; like=abs(g0[ref]-G)<=.5; faint=g0[ref]>G-.5
    if k[faint].sum()<min(2,faint.sum()) or not k[faint].any() or (like.any() and k[like].mean()<.7): return None
    z=np.array(t.query_ball_point(s+np.array(at),R),int); return bool(len(z) and (abs(f[z]+zp-G)<1.5).any())
def second(pid,sol,px,a,u,c0,G,Q,st,log,seen):
    """for places without a suitable star in the cut-out: one more cut-out, centred on the nearest listed star (at most 2 degrees away) that is as faint as the source or up to 0.6 fainter and has no neighbour.
    If it is found at its place, the plate reaches the source, and that star gives the brightness scale"""
    su=uv(st['ra'],st['de']); d=np.linalg.norm(su-u,axis=1); g=np.asarray(st['g'],float); R=RM0*max(Q,qgrid(max(1.,px/6.33))); w=np.flatnonzero((g>=G)&(g<G+.6)&(d<np.radians(2.))); w=w[np.argsort(d[w])][:40]; k=None; T=cKDTree(su)
    for i in w:
        near=[j for j in T.query_ball_point(su[i],2.5*R/AS) if j!=i and g[j]<g[i]+1.5]
        if not near: k=i; break
    if k is None: return None
    z=[x for x in seen if x[0]==pid+'*' and np.linalg.norm(x[1]-su[k])*AS<1]
    if z: b=z[0][2]
    else: b=ask(pid,sol,st['ra'][k],st['de'][k]); seen.append((pid+'*',su[k],b)); log['n']=log.get('n',0)+1; time.sleep(2)
    s=None if b is None else spots(b,Q,px); s0=spots(a,Q,px) if a is not None else None
    if s is None: return None
    i=s[5].query_ball_point((0.,0.),s[4])
    if not i: return None
    zp=g[k]-min(s[3][j] for j in i)
    if s0 is None: c=a[a.shape[0]//2-20:a.shape[0]//2+20,a.shape[1]//2-20:a.shape[1]//2+20]; return False if (np.isfinite(c)&(c!=0)).mean()>=.9 else None      # nothing at all in the picture: empty if the plate covers it
    r,d1=inv(u); r0,d0=inv(c0); at=(((r-r0+180)%360-180)*np.cos(np.radians(d1))*3600,(d1-d0)*3600); q=np.array(s0[5].query_ball_point(at,s0[4]),int); return bool(len(q) and (abs(s0[3][q]+zp-G)<1.5).any())
def candidates(u,G,jd,have):
    """plates of the table that cover the place, by rule: first those within 30 days, then the others, each nearest in time first"""
    d=abs(T.jd.values-jd); k=np.flatnonzero((d>DTN)&(T.lim.values-SLOPE>G+.3)&(TU@u>np.cos(np.radians(np.maximum(T.rad.values-1.5,.5))))); return k[np.lexsort((d[k],d[k]>30))]
MALL,PALL,MINALL=180,340,95      # step 'all nights': usable nights in all (first ones included), most plates asked for, fewest usable nights for the word 'found' (extra_sim.py, false_seen.csv)
def everything(u,G,jd,Q,have,log,seen,memo,stop):
    """adds nights {day: shown?} to `have` until MALL usable nights or PALL plates, in an order fixed by the SHA-256 of the plate names (so all years are mixed). `memo`: answers of an interrupted run. Ends early when stop() says so"""
    ks=sorted(candidates(u,G,jd,have),key=lambda k:hashlib.sha256(T.pid.iloc[k].encode()).hexdigest()); n=0; ra,de=map(float,inv(u)); dp=G+3>13.2; gaiaall.need(ra,de,2.); dp and gaiadeep.fill(gaiaall.slices(ra,de,2.1)); st=gaia(ra,de,2.1,2000+(jd-2451545)/365.25,dp)
    for k in ks:
        r=T.iloc[k]; key=f'{r.pid} {r.sol} {ra:.4f} {de:.4f}'
        if n>=PALL or len(have)>=MALL or stop(): break
        if any(abs(r.jd-d)<.6 for d in have): continue
        n+=1
        if key not in memo: memo[key]=one(r,u,ra,de,G,Q,st,log,seen)
        if memo[key] is not None: have[float(r.jd)]=memo[key]
def one(r,u,ra,de,G,Q,st,log,seen):
    """one plate asked about one place; `seen`: pictures already fetched for the other half of the same match"""
    z=[x for x in seen if x[0]==r.pid and np.linalg.norm(x[1]-u)*AS<60]
    if z: a,c0=z[0][2],z[0][1]
    else: a,c0=ask(r.pid,r.sol,ra,de),u; seen.append((r.pid,u,a)); log['n']=log.get('n',0)+1; time.sleep(2)
    r0,d0=map(float,inv(c0)); v=None if a is None else look(a,r0,d0,G,Q,r.px,st,(((ra-r0+180)%360-180)*np.cos(np.radians(de))*3600,(de-d0)*3600))
    if v is None and a is not None: v=second(r.pid,r.sol,r.px,a,u,c0,G,Q,st,log,seen)
    if v is None: log['bad']=log.get('bad',0)+1
    return v
def complete(u,G,jd,Q,have,need,month,log,seen):
    """adds nights {day: shown?} to `have` until `need` usable nights, `month` of them within 30 days if the table has them. Stops when two nights show it"""
    ks=None; tries=0; ra,de=map(float,inv(u)); ks=candidates(u,G,jd,have); st=None
    for k in ks:
        r=T.iloc[k]; m=sum(abs(d-jd)<=30 for d in have); near=abs(r.jd-jd)<=30
        if sum(have.values())>1 or tries>=MAXTRY or (len(have)>=need and (m>=month or not near)): break
        if near and m>=month or any(abs(r.jd-d)<.6 for d in have): continue
        if st is None:
            dp=G+3>13.2; gaiaall.need(ra,de,2.); dp and gaiadeep.fill(gaiaall.slices(ra,de,2.1)); st=gaia(ra,de,2.1,2000+(jd-2451545)/365.25,dp)      # the long list only for faint sources
        tries+=1; v=one(r,u,ra,de,G,Q,st,log,seen)
        if v is not None: have[float(r.jd)]=v
