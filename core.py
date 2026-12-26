"""Shared parts: fixed numbers, planted shapes, per-plate records, matching, automatic checks. The same functions serve the real match, the 24 shifted matches,
the other-night matches and the planted flashes."""
import os,sys,json,time,hashlib,warnings,re,urllib.request,urllib.parse,numpy as np,pandas as pd,sep
warnings.filterwarnings('ignore')
from astropy.io import fits
from scipy.spatial import cKDTree
import ext,narrow
from ext import K
from pair import uv,inv,AS,gaia,refine,shapes,calib
from oldrules import shape_ok,base,displaced,HMIN,NU,N as GAL,H
from vet import skybot,deep
sep.set_sub_object_limit(8192); D=ext.D
CUT,RM0,CLEAR0,EXC=0.3,15.,45.,0.8            # as in harvard_pairs/rules.md
GRID=np.array([1.,1.25,1.5,1.75,2.,2.25,2.5,3.])  # pixel-size factor is rounded up to one of these
NSH=999; NNIGHT=5; DTN=3.0                    # shifts; other-night plates looked at per place; days apart. 3, not 2: New Mexico dates can be one day wrong, on both plates in opposite ways, and then one night looks like two that are 2.5 days apart
SHAPES={'S':100,'M':60,'U':60,'F':60,'L':60,'D':40,**{f'{t}{n}':8 for t in('T','A','B') for n in range(1,6)},'s1':20,'s10':20,'s60':10}
# S copy of a real star; M model star; U round, untrailed; F round, best focus of the plate; L round, 26 microns; D double glint
# s1 s10 s60: light spread evenly over 1, 10, 60 seconds by an object that stands still above the turning Earth (15 arcsec per second along right ascension)
# T1..T5 even trail of 1 to 5 star widths; A1..A5 tapering at one end; B1..B5 tapering at both ends
BR=pd.read_csv(os.path.dirname(os.path.abspath(__file__))+'/bright.csv'); BU=uv(BR.ra.values,BR.de.values)
def qgrid(q): return float(GRID[np.searchsorted(GRID,q-1e-9)])
# ---------- planted shapes
def tomap(P):
    """true sky -> pixel and local scale matrix (pixels per arcsec east, north), from the 12 nearest matched stars"""
    m=np.flatnonzero(P['mt']&~P['ex']&(P['s'][:,7]==0)&(P['s'][:,2]>np.median(P['s'][:,2]))); g=P['gu'][P['ng'][m]]; T=cKDTree(g); xy=P['s'][m,:2].astype(float)
    def f(u):
        d,i=T.query(u,12)
        if d[-1]>np.radians(3): return None
        r0,_=inv(u); e=np.array([-np.sin(np.radians(r0)),np.cos(np.radians(r0)),0]); n=np.cross(u,e); q=g[i]; X=np.stack([q@e,q@n,np.ones(12)],1); keep=np.ones(12,bool)
        for _ in range(3):
            c,*_=np.linalg.lstsq(X[keep],xy[i][keep],rcond=None); r=np.hypot(*(xy[i]-X@c).T); keep=r<max(6,2.5*np.median(r))
            if keep.sum()<5: return None
        return c[2],c[:2]/AS
    return f
def prep(pid,P,rng,c,part):
    """c: field centre; part: start and end of the shared time on this plate, as shares of its exposure counted from the middle"""
    q=narrow.prepare(pid,P,rng,250)
    if q is None: raise RuntimeError('too few clean stars to measure widths on '+pid)
    q['f']=tomap(P); q['dn']=cKDTree(P['gu']).query(P['gu'],2)[0][:,1]*AS; q['GT']=cKDTree(P['gu']); q['width']=2.355*(q['sa']+q['sb'])/2*P['px']
    m=np.flatnonzero(P['mt']&~P['ex']); k=m[cKDTree(P['s'][m,:2]).query(q['W'][:,:2])[1]]; q['drift']=fit_drift(np.c_[q['W'],P['gu'][P['ng'][k]]],q['f'],c); q['part']=part; return q
def fit_drift(W,f,c):
    """star motion on the plate during the exposure, told apart from lens faults. W: x, y, long and short width, angle of real stars; f: sky -> pixel map; c: field centre.
    Motion of the whole sky against the plate is a small turn w of the sphere (clock rate, polar axis, refraction to first order): a star at u moves by w x u, arcsec.
    A turn about the field centre itself is left out: it cannot be told from a lens fault. Lens faults stretch images along or
    across the direction to the centre and grow outwards: a1 r^2 + a2 r^4. Both are fitted to the direction and size of the stretch. The sign of w (which end came first) cannot be known.
    -> dict(w: length-3 turn in arcsec, stretch explained by the turn, by the lens, residual, n)"""
    U=[];Q=[];X=[]
    for x,y,sa,sb,th,ux,uy,uz in W:
        u=np.array([ux,uy,uz]); o=f(u)
        if o is None: continue
        I=np.linalg.inv(o[1]); a=np.array([np.cos(th),np.sin(th)])@I; b=np.array([-np.sin(th),np.cos(th)])@I; C=sa**2*np.outer(a,a)+sb**2*np.outer(b,b); U.append(u); Q.append((C[0,0]-C[1,1],2*C[0,1]))      # arcsec^2 east, north
    if len(U)<25: return dict(w=np.zeros(3),n=len(U),motion=0.,lens=0.,rest=0.,total=0.)
    U,Q=np.array(U),np.array(Q); r,_=inv(U); e=np.stack([-np.sin(np.radians(r)),np.cos(np.radians(r)),0*r],1); n=np.cross(U,e); v=c-(U@c)[:,None]*U; s=np.linalg.norm(np.cross(U,c),axis=1); pe,pn=-(v*e).sum(1),-(v*n).sum(1); L=np.maximum(np.hypot(pe,pn),1e-9); R=np.arcsin(np.clip(s,0,1)); R=R/max(R.max(),.01); c2,s2=(pe**2-pn**2)/L**2,2*pe*pn/L**2
    def drift(w): d=np.cross(np.asarray(w)[None],U); return np.stack([(d*e).sum(1),(d*n).sum(1)],1)
    qd=lambda w:(lambda d:np.stack([(d[:,0]**2-d[:,1]**2)/12,d[:,0]*d[:,1]/6],1))(drift(w)); ql=lambda a:(a[0]*R**2+a[1]*R**4)[:,None]*np.stack([c2,s2],1); sc=max(1.48*np.median(abs(Q-np.median(Q,0))),1e-3)
    from scipy.optimize import least_squares
    r0,_=inv(c); ce=np.array([-np.sin(np.radians(r0)),np.cos(np.radians(r0)),0]); cn=np.cross(c,ce); W3=lambda p: np.cross(c,p[0]*ce+p[1]*cn); best=None; amp=np.sqrt(12*np.median(np.hypot(*Q.T)))
    def solve(Q,starts=8):
        best=None
        for a in np.arange(starts)*np.pi/starts:
            try: o=least_squares(lambda p:((qd(W3(p))+ql(p[2:]*sc)-Q)/sc).ravel(),[amp*np.cos(a),amp*np.sin(a),0,0],loss='soft_l1',max_nfev=100)
            except Exception: continue
            if best is None or o.cost<best.cost: best=o
        return best
    best=solve(Q); lens=least_squares(lambda p:((ql(p*sc)-Q)/sc).ravel(),[0,0],loss='soft_l1').cost; g=np.random.default_rng(len(U)); null=[]
    for _ in range(19): a=g.uniform(0,2*np.pi,len(Q)); z=ql(best.x[2:]*sc); y=Q-z; y=z+np.stack([y[:,0]*np.cos(a)-y[:,1]*np.sin(a),y[:,0]*np.sin(a)+y[:,1]*np.cos(a)],1); null.append(np.hypot(*solve(y,2).x[:2]))
    w=W3(best.x[:2]); L0=float(np.hypot(*best.x[:2])); real=L0>max(null); m=lambda z: float(np.median(np.hypot(*z.T)))          # motion counts only if it is larger than in 19 sets with the directions of the stretch mixed up
    return dict(w=w if real else w*0,n=len(U),length=L0 if real else 0.,found=L0,null=float(np.median(null)),nullmax=float(max(null)),motion=m(qd(w)),lens=m(ql(best.x[2:]*sc)),rest=m(qd(w)+ql(best.x[2:]*sc)-Q),total=m(Q))
def moved(w,u):
    """motion of a star at u, arcsec east and north, for the turn w"""
    r,_=inv(u); e=np.array([-np.sin(np.radians(r)),np.cos(np.radians(r)),0]); n=np.cross(u,e); d=np.cross(w,u); return np.array([d@e,d@n])
def profile(shape,W,pa,gap,dec=0.):
    """light along the flash in the sky: offsets east, north in arcsec and share of light. W star width (arcsec, the wider plate), pa direction"""
    if shape=='D': t=np.array([-.5,.5])*gap*W; w=np.array([.5,.5])
    elif shape[0]=='s': n=15.041*float(shape[1:])*np.cos(np.radians(dec)); t=np.linspace(-.5,.5,201)*n; w=np.ones(201)/201; pa=np.pi/2
    elif shape[0] in 'TAB' and len(shape)>1:
        n=int(shape[1]); k=np.linspace(-.5,.5,40*n+1); t=k*n*W; w={'T':np.ones(len(k)),'A':k+.5,'B':1-2*abs(k)}[shape[0]]; w=w/w.sum()
    else: t=np.zeros(1); w=np.ones(1)
    return np.stack([t*np.sin(pa),t*np.cos(pa)],1),w
def inject(P,q,u,mag,shape,W,pa,gap,rng):
    """put one flash on one plate, then look for it with the search code. Returns (tried, detection row or None, patch)"""
    h=q['h']; ny,nx=h.shape; B=170; o=q['f'](u)
    q['why']='off scan'
    if o is None: return False,None,None
    c,J=o
    if not(B<c[0]<nx-B and B<c[1]<ny-B): return False,None,None
    q['why']='no star to copy'
    if shape=='S':                                      # copy of a real star of the same brightness close by
        hf=22; near=np.array(q['GT'].query_ball_point(u,np.radians(4)),int); near=near[(abs(P['g']['g'][near]-mag)<.15)&(q['dn'][near]>70)]; src=None
        for k in near[np.argsort(((P['gu'][near]-u)**2).sum(1))[:6]]:
            s=q['f'](P['gu'][k])
            if s is not None and hf+5<s[0][0]<nx-hf-5 and hf+5<s[0][1]<ny-hf-5: src=s[0]; break
        if src is None: return False,None,None
        q['why']=''
        sx,sy=np.round(src).astype(int); st=np.asarray(h.section[sy-hf:sy+hf+1,sx-hf:sx+hf+1]).astype(np.float32); rr=np.hypot(*np.mgrid[-hf:hf+1,-hf:hf+1]); st=st-np.median(st[rr>hf*.75]); st*=np.clip((hf-rr)/4,0,1); far=0.
    else:
        w=q['W'][q['T'].query(c,5)[1]]; sa,sb=np.median(w[:,2]),np.median(w[:,3]); th=w[0,4]; L=narrow.light(P,q,c,mag); off,wt=profile(shape,W,pa,gap,inv(u)[1]); px=off@J      # sky -> pixels of this plate
        if shape!='M':      # a short flash sits where the plate was at that moment: on the line of the star motion, somewhere in the shared time, separately on each plate. Its image is the star image without that motion
            mv=moved(q['drift']['w'],u); a=np.array([np.cos(th),np.sin(th)]); b=np.array([-a[1],a[0]]); d=mv@J; C=sa**2*np.outer(a,a)+sb**2*np.outer(b,b)-np.outer(d,d)/12; ev,vec=np.linalg.eigh(C); s0=min(sb,q['sbest']); fa,fb=np.sqrt(np.maximum(ev[::-1],s0**2)); fth=np.arctan2(vec[1,1],vec[0,1]); c=c+(mv*rng.uniform(*q['part']))@J
        s1,s2=(sa,sb) if shape=='M' else (min(sb,q['sbest']),)*2 if shape=='F' else (narrow.SL,)*2 if shape=='L' else (fa,fb)
        if shape not in 'MFL': th=fth
        far=float(np.hypot(*px.T).max())
        if far>120: return True,None,None            # longer than 240 pixels: far beyond the 2 to 1 length rule, counted as not found
        hf=int(22+np.ceil(far)); yy,xx=np.mgrid[-hf:hf+1,-hf:hf+1].astype(float); fr=c-np.round(c); lt=np.zeros_like(xx)
        for (dx,dy),a in zip(px,wt):
            x=xx-dx-fr[0]; y=yy-dy-fr[1]; p=x*np.cos(th)+y*np.sin(th); r=-x*np.sin(th)+y*np.cos(th); lt+=a/(2*np.pi*s1*s2)*np.exp(-.5*((p/s1)**2+(r/s2)**2))
        st=(q['smax']*(1-np.exp(-L*lt/q['smax']))).astype(np.float32)       # darkening saturates as measured on this plate
    x,y=np.round(c).astype(int); x0,y0=(x-B)//2*2,(y-B)//2*2; a=np.asarray(h.section[y0:y0+2*B,x0:x0+2*B]).astype(np.float32)
    if a.shape!=(2*B,2*B): return False,None,None
    a[y-y0-hf:y-y0+hf+1,x-x0-hf:x-x0+hf+1]+=st; a=np.ascontiguousarray(a.reshape(B,2,B,2).mean((1,3))); b=sep.Background(a,bw=64,bh=64); r=np.maximum(b.rms(dtype=np.float32),.3*b.globalrms); a-=b.back(dtype=np.float32)
    try: o=sep.extract(a,2.5,err=r,minarea=5,filter_kernel=K,deblend_nthresh=16,deblend_cont=.01)
    except Exception: return True,None,None
    if not len(o): return True,None,None
    X,Y=o['x']*2+.5+x0,o['y']*2+.5+y0; e=np.hypot(X-x,Y-y); near=np.flatnonzero(e<4+.5*far)
    if shape=='D':                                      # two spots: follow the first one on both plates; if the two have run together, the common spot
        e1=np.hypot(X-x-fr[0]-px[0,0],Y-y-fr[1]-px[0,1]); near=np.flatnonzero(e1<4) if e1.min()<4 else np.flatnonzero(e<4)
    if not len(near): return True,None,None
    i=near[o['flux'][near].argmax()]; r50,_=sep.flux_radius(a,o['x'][i:i+1],o['y'][i:i+1],np.minimum(6*np.maximum(o['a'][i:i+1],1.),30),.5,normflux=np.maximum(o['flux'][i:i+1],1),subpix=3)
    return True,np.array([X[i],Y[i],o['flux'][i],o['peak'][i],o['a'][i],o['b'][i],o['npix'][i],o['flag'][i],o['cpeak'][i],r50[0],b.globalback],np.float32),(x,y,hf,st)
def sky(pid,xy,shape):
    """archive solution at given pixels (as in ext.run)"""
    w,rot,_=ext.wcs(pid); ny,nx=shape; x,y=np.asarray(xy,float).reshape(-1,2).T
    X,Y=(ny-1-y,x) if rot==90 else (nx-1-x,ny-1-y) if rot in(180,-180) else (y,nx-1-x) if rot==-90 else (x,y)
    return w.all_pix2world(X,Y,0)
def cut(h,x,y,patch=None,hf=30):
    """61 x 61 pixel cut-out; `patch` adds a planted flash"""
    ny,nx=h.shape; x,y=int(x),int(y); a=np.asarray(h.section[y-hf:y+hf+1,x-hf:x+hf+1]).astype(np.float32)
    if patch is not None:
        px,py,f,st=patch; X=np.arange(x-hf,x+hf+1)-(px-f); Y=np.arange(y-hf,y+hf+1)-(py-f); i=(X>=0)&(X<=2*f); j=(Y>=0)&(Y<=2*f)
        if i.any() and j.any(): a[np.ix_(j,i)]+=st[np.ix_(Y[j],X[i])]
    return np.clip(np.round(a),-32000,32000).astype(np.int16)
def stars(P,q,c,rad,lim,n,rng):
    """ordinary stars to test the comparison itself: found by the search, alone on the sky, anywhere in the field. Brightness like the planted flashes: a value is drawn evenly from 0.3 to 2.2 magnitudes above the limit and the star nearest to it (within 0.1) is taken, each once. -> [(direction, magnitude, cut-out)]"""
    h=q['h']; ny,nx=h.shape; g=P['g']['g']; k=np.flatnonzero((q['dn']>70)&(g<lim-.3)&(g>lim-2.2)&(P['gu']@c>np.cos(np.radians(rad)))); m=cKDTree(P['u'][P['mt']&~P['ex']]); o=[]
    k=rng.permutation(k); free=np.ones(len(k),bool)
    for v in rng.uniform(.3,2.2,4*n):
        if len(o)>=n or not free.any(): break
        d=np.where(free,abs(lim-g[k]-v),9.); j=int(d.argmin())
        if d[j]>.1: continue
        free[j]=False; i=k[j]
        if m.query(P['gu'][i])[0]*AS>RM0*P['q']: continue
        s=q['f'](P['gu'][i])
        if s is not None and 31<s[0][0]<nx-32 and 31<s[0][1]<ny-32: o.append((P['gu'][i],float(g[i]),cut(h,*np.round(s[0]).astype(int))))
    return o
def like(P,q,u,G,n=8,within=4.):
    """ordinary stars of the SAME plate to compare a spot with: nearest in place, of like brightness (0.25, then 0.5, then 1 magnitude), alone on the sky (next listed star 70 arcsec away, or 5 star widths), found by the search. -> cut-outs (n, 61, 61), fewer if there are none.
    Chosen by the star list only, never by their looks"""
    h=q['h']; ny,nx=h.shape; k=np.array(q['GT'].query_ball_point(u,np.radians(within)),int)
    if not len(k): return np.zeros((0,61,61),np.int16)
    k=k[q['dn'][k]>70]; m=P.setdefault('_det',cKDTree(P['u'][P['mt']&~P['ex']])); d=np.linalg.norm(P['gu'][k]-u,axis=1); k=k[(d*AS>120)&(m.query(P['gu'][k])[0]*AS<RM0*P['q'])] if len(k) else k; o=[]; used=set()
    for w in(.25,.5,1.):
        j=k[abs(P['g']['g'][k]-G)<w]
        for i in j[np.argsort(((P['gu'][j]-u)**2).sum(1))]:
            if len(o)>=n: return np.array(o)
            if int(i) in used: continue
            s=q['f'](P['gu'][i]); used.add(int(i))
            if s is None or not(31<s[0][0]<nx-32 and 31<s[0][1]<ny-32): continue
            o.append(cut(h,*np.round(s[0]).astype(int)))
    return np.array(o) if o else np.zeros((0,61,61),np.int16)
# ---------- one plate, reduced to what all later steps need
def loadplate(pid,g,rad=None,ne=0,tag=''):
    P=refine(pid,g,tag,ne); P['pid']=pid; P['g']=g; return P
def finish(P):
    P['depth']=min(P['depth'],P['GM']-1.2);          # candidates stay at least 1.5 magnitudes brighter than the end of the star list
    shapes(P); calib(P); mt=P['mt']&~P['ex']; gx=np.arange(7,14.6,.5); qq=[P['s'][mt&(abs(P['Geq']-x)<.25),9] for x in gx]; v=[(x,np.median(z)) for x,z in zip(gx,qq) if len(z)>=15]
    P['rG']=([x for x,_ in v],np.maximum([z for _,z in v],P['r0']))
def film(R):
    """share of the 'usable area' of a pair that lies on both scans. The area counts places up to 1 degree from the outermost star, so a border beyond the edge of the plate is in it (12% of it on small cameras, 40% and more on large ones).
    Measured by the planted flashes: those that fell off a scan could not be put on. (Star copies are left out: they also fail when no star of the right brightness is near.)"""
    t=[e['tried'] for e in R['open'] if e['shape']!='S']; return float(np.mean(t)) if t else 1.
def record(P,h,site,obs,jd,patches,keep):
    """keep: rows that may be candidates (planted open ones excluded)"""
    good=shape_ok(P,P['s'],P['Geq'])&(P['Geq']<P['depth']-CUT)&keep; P['good']=good; q0=qgrid(P['q']); i=np.flatnonzero(good&(P['near']>CLEAR0*q0)); rng=np.random.default_rng(int.from_bytes(os.environ['HP_ORDER'].encode() if 'HP_ORDER' in os.environ else os.urandom(16),'big')); i=rng.permutation(i)          # HP_ORDER: a fixed order, only for same_result.py and ten_alone.py
    dis=np.zeros((len(i),len(GRID)),bool)
    for k,qg in enumerate(GRID):
        if qg>=q0-1e-9 and len(i): dis[:,k]=displaced(P,P['u'][i],P['Geq'][i],RM0*qg)
    al=np.flatnonzero(P['reg']&keep&(P['Geq']<P['depth']+.5)); al=rng.permutation(al)
    assert keep[i].all() and keep[al].all()             # open planted flashes never get into the lists that are matched
    return dict(pid=P['pid'],jd=jd,site=site,obs=obs,q=q0,px=P['px'],depth=P['depth'],u=P['u'][i],G=P['Geq'][i],near=P['near'][i],dis=dis,xy=P['s'][i,:2],r50=P['s'][i,9]/P['r0'],el=P['s'][i,4]/np.maximum(P['s'][i,5],.1),
        img=np.array([cut(h,*P['s'][k,:2],patches.get(int(k))) for k in i]).reshape(-1,61,61),allu=P['u'][al].astype(np.float32),allG=P['Geq'][al].astype(np.float32))
# ---------- matching (same rule for every kind of match)
SV=np.loadtxt(os.path.dirname(os.path.abspath(__file__))+'/shifts.csv',delimiter=',',skiprows=1)      # 999 fixed vectors: number, one-site east north (in match radii), two-site east north (arcsec)
def offsets(two,Q): return SV[:,3:5] if two else SV[:,1:3]*RM0*Q
def smax(two,Q): return float(np.hypot(*offsets(two,Q).T).max())
def turns(c,S):
    """the whole sky of the second plate is turned rigidly so that the field centre c moves by S (arcsec east, north). A rigid turn keeps every area, also near the poles, and needs no local frame"""
    r,_=inv(c); e=np.array([-np.sin(np.radians(r)),np.cos(np.radians(r)),0]); n=np.cross(c,e); o=[]
    for x,y in np.atleast_2d(S):
        m=x*e+y*n; a=np.linalg.norm(m)/AS
        if a==0: o.append(np.eye(3)); continue
        k=np.cross(c,m); k/=np.linalg.norm(k); X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); o.append(np.eye(3)+np.sin(a)*X+(1-np.cos(a))*X@X)
    return np.array(o)
def core_places(u,inX,inY,sm):
    """places where the first plate works and the second one works too after ANY of the shifts"""
    ok=inX(u)&inY(u); r,d=inv(u); e=np.stack([-np.sin(np.radians(r)),np.cos(np.radians(r)),0*r],-1); n=np.cross(u,e)
    for a in np.arange(12)*np.pi/6: ok&=inY(u+(np.cos(a)*e+np.sin(a)*n)*sm/AS)
    return ok
VAR=2.5      # a listed variable star within the match radius explains a source up to 2.5 magnitudes brighter: its range is often unknown and stars near the plate limit are measured up to 1.5 too bright
EPS=1e-5      # arcsec; a distance of exactly the match radius counts
def readrule():
    """match_rule.txt: 'fixed 1' (the rule until the lead decides), 'fixed 1.5', 'fixed 2' or 'adaptive'"""
    a=open(os.path.dirname(os.path.abspath(__file__))+'/match_rule.txt').read().split(); return ('adaptive',1.) if a[0]=='adaptive' else ('fixed',float(a[1]))
RULE=readrule()
def allow(X,Y,u):
    """allowances for a short flash on two plates that moved against the sky: on each plate the flash lies on the line of the star motion, at most h (share of the exposure) from its middle"""
    return [moved(z['turn'],u)*z['h'] for z in(X,Y) if np.any(z['turn'])] if RULE[0]=='adaptive' else []
def hull(segs):
    """corner points of the sum of lines; each line runs from -s to +s, or from 0 to s if given as (0, s)"""
    P=np.zeros((1,2))
    for s in segs: a,b=(np.zeros(2),s[1]) if isinstance(s,tuple) else (-s,s); P=np.concatenate([P+a,P+b])
    P=np.array(sorted(set(map(tuple,np.round(P,6))))); 
    if len(P)<3: return P
    def half(p):
        o=[]
        for q in p:
            while len(o)>1 and (o[-1][0]-o[-2][0])*(q[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(q[0]-o[-2][0])<=1e-9: o.pop()
            o.append(q)
        return o
    a,b=half(P),half(P[::-1]); return np.array(a[:-1]+b[:-1])
def far_from(d,H):
    """distance of the points d (...,2) from the convex shape H (0 inside)"""
    if len(H)==1: return np.linalg.norm(d-H[0],axis=-1)
    o=np.full(d.shape[:-1],np.inf); ins=np.ones(d.shape[:-1],bool); n=len(H)
    for i in range(n if n>2 else 1):
        a,b=H[i],H[(i+1)%n]; e=b-a; t=np.clip(((d-a)@e)/(e@e),0,1); o=np.minimum(o,np.linalg.norm(d-a-t[...,None]*e,axis=-1)); ins&=(e[0]*(d[...,1]-a[1])-e[1]*(d[...,0]-a[0]))>=0
    return np.where(ins,0.,o) if n>2 else o
def region(X,Y,u,bv):
    """allowed offsets (arcsec east, north) of the second plate's place, to be widened by the match radius"""
    segs=allow(X,Y,u)
    if bv is not None: p=-(bv-(bv@u)*u)/HMIN*AS; r,_=inv(u); e=np.array([-np.sin(np.radians(r)),np.cos(np.radians(r)),0]); segs=segs+[(0,np.array([p@e,p@np.cross(u,e)]))]
    return hull(segs)
def agree(X,Y,u,v,bv,Q):
    """v: vectors (..., 3) from u to the second place, arcsec"""
    r,_=inv(u); e=np.array([-np.sin(np.radians(r)),np.cos(np.radians(r)),0]); n=np.cross(u,e); return far_from(np.stack([v@e,v@n],-1),region(X,Y,u,bv))<=RM0*RULE[1]*Q+EPS
def match(X,Y,bv=None,c=None,S=None):
    """X, Y plate records. Returns [(shift number, i, j)]; number 0 is the true place, k the k-th row of S (arcsec, added to the second plate; c field centre).
    bv: vector between the two stations, or None for one site"""
    Q=max(X['q'],Y['q']); RM,CL=RM0*Q,CLEAR0*Q; a=np.flatnonzero((X['near']>CL)&X['core']); b=np.flatnonzero(Y['near']>CL)
    if not len(a) or not len(b): return []
    M=np.eye(3)[None]; far0=0. if bv is None else np.linalg.norm(bv)/HMIN*AS; R=far0+RM*RULE[1]+(sum(np.linalg.norm(z['turn'])*z['h'] for z in(X,Y)) if RULE[0]=='adaptive' else 0.)
    if S is not None: M=np.concatenate([M,turns(c,S)]); R+=np.hypot(*np.atleast_2d(S).T).max()
    out=[]
    for i,l in enumerate(cKDTree(Y['u'][b]).query_ball_point(X['u'][a],R*1.001/AS+1e-9)):
        if not l: continue
        u=X['u'][a[i]]; v=(np.einsum('kxy,ly->lkx',M,Y['u'][b[l]])-u)*AS
        ok=agree(X,Y,u,v,bv,Q)
        out+=[(int(s),int(a[i]),int(b[l[k]])) for k,s in zip(*np.nonzero(ok))]
    return sorted(out)
def open_place(P,u,G,Q):
    """could a new spot of magnitude G at place u be a candidate on this plate? Gap around listed stars, plate edge, working region, and the place checks"""
    T=P.setdefault('_t',dict(m=cKDTree(P['gu'][P['g']['g']<min(P['GM'],P['depth']+1.5)]),s=cKDTree(P['u'][~P['ex']]),i=np.flatnonzero(~P['ex']),g=cKDTree(P['gu'])))
    d,j=T['s'].query(u); j=T['i'][j]; ny,nx=P['shape']; x,y=P['s'][j,0],P['s'][j,1]; o=(T['m'].query(u)[0]*AS>CLEAR0*Q)&P['reg'][j]&(np.minimum.reduce([x,y,nx-x,ny-y])>250)&(d<np.radians(1.)); gap=o.copy(); k=np.flatnonzero(o)
    if len(k):
        L=np.array([-2.5*np.log10((10**(-.4*P['g']['g'][z])).sum()+1e-9) for z in T['g'].query_ball_point(u[k],40*Q/AS)]); o[k]=(L-G[k]>=EXC)&(GT.query(u[k])[0]*AS>40*Q)&~glow(u[k],G[k],Q)&~displaced(P,u[k],G[k],RM0*Q)
    return gap,o
GT=cKDTree(NU); BT=cKDTree(BU)
def glow(u,G,k):
    """bright star (Hipparcos, V < 7) within 120 arcsec (scaled) that is not much fainter than the source: its glow, ghosts or shifted image"""
    return np.array([bool((BR.V.values[l]<g+1.5).any()) if len(l) else False for l,g in zip(BT.query_ball_point(np.atleast_2d(u),120*k/AS),np.atleast_1d(G))])
def open_share(P1,P2,G1,G2,w,c,S,Q,rng):
    """W = open shared area at the true place / mean open shared area over the shifts, from random places w (all inside the core area). Every place gets one random shift.
    A place x is open in a shifted match if plate 1 is open at x and plate 2 is open at the place that the turn brings to x. Returns W, its error, the shares, and the open places"""
    n=len(w); g1,g2=(rng.choice(g,n) if len(g) else np.full(n,min(P1['depth'],P2['depth'])-.8) for g in(G1,G2)); k=rng.integers(len(S),size=n); M=turns(c,S); back=np.einsum('nyx,ny->nx',M[k],w)
    (a0,a),(b0,b),(s0,s)=open_place(P1,w,g1,Q),open_place(P2,w,g2,Q),open_place(P2,back,g2,Q); t,h=(a&b),(a&s); q=rng.integers(n,size=(400,n)); r=(t[q].sum(1)+1)/(h[q].sum(1)+1); W=(t.sum()+1)/(h.sum()+1)
    return dict(W=float(W),err=float(r.std()),true=float(t.mean()),shifted=float(h.mean()),gap1=float(1-a0.mean()),gap2=float(1-b0.mean()),gapW=float((a0&b0).sum()+1)/float((a0&s0).sum()+1)),w[t]
# ---------- automatic checks: each half of a match is asked at its own true place on its own plate
def wanted(ms,X,Y):
    k=qgrid(max(X['q'],Y['q'])); return {**{(X['pid'],m[-2],k):X['u'][m[-2]] for m in ms},**{(Y['pid'],m[-1],k):Y['u'][m[-1]] for m in ms}}
class Checks:
    """answers are remembered per source, so that every kind of match gets the same answer for the same source"""
    def __init__(s,store=None): s.c={} if store is None else store
    def bulk(s,want):
        """want: {(plate name, source index, size factor): direction}. Summed Gaia light around many sources at once"""
        w=[(k,u) for k,u in want.items() if k not in s.c]
        for q in sorted({k[2] for k,_ in w}):
            z=[x for x in w if x[0][2]==q]; ra,de=inv(np.array([u for _,u in z]))
            for (k,_),x in zip(z,deep(ra,de,40*q)): s.c[k]=x
    def local(s,R,i,k):
        """checks that need no lookup"""
        u=R['u'][i]; G=float(R['G'][i])
        if glow(u,G,k)[0]: return 'star bright'
        if R['dis'][i,int(np.searchsorted(GRID,k-1e-9))]: return 'star displaced'
        d=np.linalg.norm(NU-u,axis=1); j=d.argmin(); w=GAL.iloc[j]
        return 'galaxy' if d[j]*AS<max(40*k,15*(w.maj if w.maj==w.maj else 0)) else ''
    def remote(s,R,i,k):
        """checks that ask Gaia, SkyBoT and VSX. '?' = lookup failed"""
        u=R['u'][i]; G=float(R['G'][i]); x=s.c[R['pid'],i,k]
        if x[0]-G<EXC: return 'star'
        if any(d<RM0*k and m-G<VAR for d,m in x[2]): return 'variable'
        z=s.c.get((R['pid'],i,'sso'))
        if z is None or z=='?': z=sso(u,R['jd'],R['obs'],G,R['depth']); s.c[R['pid'],i,'sso']=z
        if z: return z
        z=s.c.get((R['pid'],i,k,'vsx'))
        if z is None or z=='?': z=vsx(u,RM0*k,G); s.c[R['pid'],i,k,'vsx']=z
        return z
    def judge(s,ms,X,Y,how):
        """how: 'local' or 'remote'. A match is explained if either half is explained at its own true place on its own plate (at zero shift both halves are the same place)"""
        k=qgrid(max(X['q'],Y['q'])); f=getattr(s,how); out=[]
        if how=='remote': s.bulk(wanted(ms,X,Y))
        for m in ms:
            a,b=m[-2:]; l=f(X,a,k)
            if not l or l=='?': q=f(Y,b,k); l=q if q and q!='?' else (l or q)
            out.append(l)
        return out
DOWN=[0]
JPL=None      # reserve table of asteroids: set by later.py --jpl
def sso(u,jd,obs,G,depth):
    """known asteroid, comet or planet within 120 arcsec and bright enough; planets also by our own computation. A failed lookup gives '?' and is repeated later"""
    from astropy.coordinates import get_body,solar_system_ephemeris; from astropy.time import Time; t=Time(jd,format='jd')
    for b,r in(('mercury',120),('venus',300),('mars',120),('jupiter',900),('saturn',400),('uranus',120),('neptune',120),('moon',7200)):
        p=get_body(b,t); v=uv(p.ra.deg,p.dec.deg)
        if np.linalg.norm(v-u)*AS<r: return 'planet '+b
    if JPL is not None:
        p=JPL[0](jd); p/=np.linalg.norm(p,axis=1,keepdims=True); s=np.linalg.norm(p-u,axis=1)*AS; v=np.array([np.interp(jd,JPL[1],a) for a in JPL[2][s<120]]); n=JPL[3][s<120][v<depth+1.2]
        return 'asteroid '+str(n[0]) if len(n) else ''
    if DOWN[0]>=3: return '?'                 # service is down: do not wait for every source; the step is repeated later
    r,d=inv(u); z=skybot(float(r),float(d),jd,obs,300); DOWN[0]=DOWN[0]+1 if z=='ERR' else 0
    if z=='ERR': return '?'
    z=[v for v in z if v[0]<120 and v[2]<depth+1.2]; return 'asteroid '+str(z[0][1]) if z else ''
def vsx(u,rad,G):
    """catalogued variable star (VSX) within the match radius that can get as bright as the source"""
    r,d=inv(u); p=urllib.parse.urlencode({'-source':'B/vsx/vsx','-c':f'{r:.5f} {d:+.5f}','-c.rs':f'{rad:.0f}','-out':'Name,max'})
    for k in range(3):
        try: t=urllib.request.urlopen('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?'+p,timeout=60).read().decode(); break
        except Exception: time.sleep(5*(k+1))
    else: return '?'
    if 'INFO' not in t and '#' not in t: return '?'
    for l in t.splitlines():
        x=l.split('\t')
        if len(x)==2 and re.fullmatch(r'\s*-?\d+\.?\d*\s*',x[1]) and float(x[1])<G+VAR: return 'variable '+x[0].strip()
    return ''
