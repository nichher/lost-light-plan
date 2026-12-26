"""Planted sub-second flashes: round, untrailed, narrower than guided stars, with the same light as a star of magnitude G on the same plate.
Profiles: M model star (check of the method), U untrailed (local minor-axis width), F best focus (10th percentile width on the plate), L grain and scanner limit.
Emulsion: signal = Smax (1 - exp(-light/Smax)); light of a G star is set so that the star-shaped model gives the measured star flux."""
import numpy as np,sep,json,os,hashlib
from astropy.io import fits
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from ext import K,D,H
from pair import uv,inv,AS
from plant import tomap
SL=1.0; HW=22; BOX=170          # narrowest image: sigma 1.0 scan pixel (11 micron) = 26 micron full width at half maximum
yy,xx=np.mgrid[-HW:HW+1,-HW:HW+1].astype(float)
def model(L,sa,sb,th,smax,dx=0.,dy=0.):
    x=xx-dx;y=yy-dy; p=x*np.cos(th)+y*np.sin(th); q=-x*np.sin(th)+y*np.cos(th)
    return smax*(1-np.exp(-L/(2*np.pi*sa*sb)*np.exp(-.5*((p/sa)**2+(q/sb)**2))/smax))
def seek(a,err): return sep.extract(a,2.5,err=err,minarea=5,filter_kernel=K,deblend_nthresh=16,deblend_cont=.01)
def binned(z): n=z.shape[0]//2; return np.ascontiguousarray(z[:2*n,:2*n].reshape(n,2,n,2).mean((1,3)).astype(np.float32))
def prepare(pid,P,rng,nstar=90):
    """widths of real stars and the light scale of this plate"""
    h=fits.open(D+pid+'.fits.fz')[1]; ny,nx=h.shape; g=P['g']['g']; T=cKDTree(P['gu']); f=tomap(P); smax=float(np.percentile(P['s'][P['mt'],3],99.9))
    near=T.query(P['gu'],2)[0][:,1]*AS; k=np.flatnonzero((near>12*P['px'])&(g>P['depth']-2.2)&(g<P['depth']-.9)); k=rng.permutation(k)[:8*nstar]; W=[]
    S=cKDTree(P['u']); d,_=S.query(P['gu'][k]) if len(k) else (np.array([]),0); k=k[d*AS<15*P['q']]
    for i in k:
        if len(W)>=nstar: break
        c=f(P['gu'][i])
        if c is None or not(40<c[0]<nx-40 and 40<c[1]<ny-40): continue
        x,y=np.round(c).astype(int); a=np.asarray(h.section[y-HW:y+HW+1,x-HW:x+HW+1]).astype(float); bg=np.median(np.r_[a[:4].ravel(),a[-4:].ravel()]); a-=bg
        a0=a[HW-8:HW+9,HW-8:HW+9]; j=np.unravel_index(a0.argmax(),a0.shape); x0,y0=j[1]-8.,j[0]-8.; w=np.hypot(xx-x0,yy-y0)<10
        def r(q): return (model(np.exp(q[0]),*np.exp(np.abs(q[1:3])*np.sign(q[1:3])),q[3],smax,q[4],q[5])-a)[w]
        try: s=least_squares(r,[np.log(max(a0.max(),50)*30),np.log(2.4),np.log(1.8),0.,x0,y0],max_nfev=60)
        except Exception: continue
        sa,sb=np.exp(s.x[1:3]); th=s.x[3]
        if sa<sb: sa,sb,th=sb,sa,th+np.pi/2
        if .5<sb<8 and sa<14 and np.hypot(s.x[4]-x0,s.x[5]-y0)<4: W.append((*c,sa,sb,th%np.pi))
    W=np.array(W).reshape(-1,5)
    if len(W)<15: return None
    b=sep.Background(np.ascontiguousarray(binned(np.asarray(h.section[ny//2-400:ny//2+400,nx//2-400:nx//2+400]).astype(np.float32))),bw=64,bh=64); rms=float(b.globalrms)
    sa,sb=np.median(W[:,2]),np.median(W[:,3]); Ls=np.geomspace(rms*8,smax*5000,40); F=[]
    for L in Ls:
        z=np.zeros((2*HW+20,)*2); z[10:10+2*HW+1,10:10+2*HW+1]=model(L,sa,sb,0,smax); z=binned(z); o=seek(z,np.full_like(z,rms)); F.append(o['flux'].max() if len(o) else 0.)
    F=np.array(F); ok=F>0; F=np.maximum.accumulate(F[ok]); return dict(h=h,f=f,smax=smax,W=W,T=cKDTree(W[:,:2]),F=F,Ls=Ls[ok],rms=rms,sbest=float(np.percentile(W[:,3],10)),sa=float(sa),sb=float(sb))
def light(P,q,c,m):
    m0=min(m,P['depth']-.5); fl=np.geomspace(q['F'][0],q['F'][-1],120); G=P['gf'](fl,np.repeat([c],120,0)); F=np.exp(np.interp(-m0,np.maximum.accumulate(-G),np.log(fl)))
    return float(np.exp(np.interp(np.log(F),np.log(q['F']),np.log(q['Ls'])))*10**(-.4*(m-m0)))
def run(pid,P,U,mags,rng):
    q=prepare(pid,P,rng); 
    if q is None: return None
    h=q['h']; ny,nx=h.shape; R={k:np.full((len(U),12),np.nan) for k in 'MUFL'}; LL=np.full(len(U),np.nan)
    for j,(u,m) in enumerate(zip(U,mags)):
        c=q['f'](u)
        if c is None or not(BOX<c[0]<nx-BOX and BOX<c[1]<ny-BOX): continue
        w=q['W'][q['T'].query(c,5)[1]]; sa,sb=np.median(w[:,2]),np.median(w[:,3]); th=w[0,4]; L=light(P,q,c,m); LL[j]=L
        x,y=np.round(c).astype(int); x0,y0=(x-BOX)//2*2,(y-BOX)//2*2; bk=np.asarray(h.section[y0:y0+2*BOX,x0:x0+2*BOX]).astype(np.float32); half=np.sqrt(12*max(sa**2-sb**2,0))/2
        for k,(s1,s2) in dict(M=(sa,sb),U=(sb,sb),F=(min(sb,q['sbest']),)*2,L=(SL,SL)).items():
            t=rng.uniform(-half,half) if k!='M' else 0.; a=bk.copy(); a[y-y0-HW:y-y0+HW+1,x-x0-HW:x-x0+HW+1]+=model(L,s1,s2,th,q['smax']).astype(np.float32)
            a=binned(a); b=sep.Background(a,bw=64,bh=64); r=np.maximum(b.rms(dtype=np.float32),.3*b.globalrms); a-=b.back(dtype=np.float32); R[k][j,0]=-1; R[k][j,11]=t*P['px']
            try: o=seek(a,r)
            except Exception: continue
            X,Y=o['x']*2+.5+x0,o['y']*2+.5+y0; e=np.hypot(X-x,Y-y)
            if len(o) and e.min()<4:
                i=e.argmin(); r50,_=sep.flux_radius(a,o['x'][i:i+1],o['y'][i:i+1],np.minimum(6*np.maximum(o['a'][i:i+1],1.),30),.5,normflux=np.maximum(o['flux'][i:i+1],1),subpix=3)
                R[k][j,:11]=[X[i],Y[i],o['flux'][i],o['peak'][i],o['a'][i],o['b'][i],o['npix'][i],o['flag'][i],o['cpeak'][i],r50[0],0]
    ok=np.isfinite(LL)&(mags<P['depth']-.5); sl=np.polyfit(mags[ok],np.log10(LL[ok]),1)[0] if ok.sum()>20 else np.nan
    return R,dict(sa=q['sa'],sb=q['sb'],sbest=q['sbest'],smax=q['smax'],rms=q['rms'],nfit=len(q['W']),slope=float(sl),r0=float(P['r0']))
def residual(A,B,U,RM):
    """how far apart the two plates put the same catalogue star, taken from the nearest usable star of each planted place"""
    out=np.full((len(U),2),np.nan); g=A['g']['g']; T=cKDTree(A['gu']); near=T.query(A['gu'],2)[0][:,1]*AS; lim=min(A['depth'],B['depth'])-.3; k=np.flatnonzero((near>2*RM)&(g<lim)&(g>7.5)); 
    if len(k)<5: return out
    TT=cKDTree(A['gu'][k]); S=[cKDTree(P['u']) for P in(A,B)]
    for j,u in enumerate(U):
        for i in np.atleast_1d(TT.query(u,min(12,len(k)))[1]):
            v=A['gu'][k[i]]; r=[]
            for P,t in zip((A,B),S):
                c=np.array(t.query_ball_point(v,4*RM/AS),int); c=c[abs(P['Geq'][c]-g[k[i]])<1.] if len(c) else c
                if not len(c): break
                r.append(P['u'][c[np.linalg.norm(P['u'][c]-v,axis=1).argmin()]])
            if len(r)==2:
                e=np.cross([0,0,1.],v); e/=np.linalg.norm(e); n=np.cross(v,e); d=(r[1]-r[0])*AS; out[j]=d@e,d@n; break
    return out
def judge(do,name,rA,rB,U,mg,PA,PB):
    """same acceptance rules as do.one, plus the 15 arcsec (scaled) agreement of the two positions. PA, PB: detections of the star copies made by do.py"""
    A,B=PA['P'],PB['P']; rng=np.random.default_rng(int(hashlib.sha256(('narrow'+name).encode()).hexdigest()[:8],16)); QS=max(A['q'],B['q']); RM,CLEAR=15*QS,45*QS; CUT=do.CUT
    x,y=run(A['pid'],A,U,mg,rng),run(B['pid'],B,U,mg,rng); dn=cKDTree(A['gu'][A['g']['g']<min(A['GM'],max(A['depth'],B['depth'])+1.5)]).query(U)[0]*AS; d=residual(A,B,U,RM); out={}
    sets={'S':(np.c_[PA['out'],np.zeros(len(U))],np.c_[PB['out'],np.zeros(len(U))])}
    if x and y: sets.update({k:(x[0][k],y[0][k]) for k in 'MUFL'})
    for k,(pa,pb) in sets.items():
        ok=np.isfinite(pa[:,1])&np.isfinite(pb[:,1])&(pa[:,0]>0)&(pb[:,0]>0); ga=np.full(len(U),99.);gb=ga.copy(); both=ok.copy()
        if ok.any(): ga[ok]=A['gf'](pa[ok,2],pa[ok,:2]); gb[ok]=B['gf'](pb[ok,2],pb[ok,:2])
        br=ok&(ga<A['depth']-CUT)&(gb<B['depth']-CUT); sh=br&do.shape_ok(A,np.nan_to_num(pa),ga)&do.shape_ok(B,np.nan_to_num(pb),gb); cl=sh&(dn>CLEAR); cl&=~do.displaced(A,U,np.where(cl,ga,99.),RM)&~do.displaced(B,U,np.where(cl,gb,99.),RM)
        a1,a2=rng.uniform(0,2*np.pi,(2,len(U))); s=np.hypot(d[:,0]+pa[:,11]*np.cos(a1)-pb[:,11]*np.cos(a2),d[:,1]+pa[:,11]*np.sin(a1)-pb[:,11]*np.sin(a2)); fin=cl&(s<=RM); fix=cl&(np.hypot(*d.T)<=RM)
        out[k]=[[int(v) for v in t] for t in zip(both,br,sh,cl,fin,fix)]
    return dict(name=name,lim=min(A['depth'],B['depth'])-CUT,mags=mg.round(2).tolist(),steps='seen on both, bright enough, shape, clear of stars, positions agree (flash anywhere along the star trail), positions agree (no trail offset)',sep=np.nan_to_num(np.hypot(*d.T),nan=-1).round(1).tolist(),RM=RM,plates=[x[1] if x else None,y[1] if y else None],ok=out)
