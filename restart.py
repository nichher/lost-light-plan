"""restart.py : a second start for plates whose archive sky position is wrong. Used only when the normal refit finds fewer than 12 solved tiles. From the plate's own bright spots and the bright-star list alone it looks for the turn (every degree), mirror image, shift (to 5 degrees; then to 20 degrees on a coarser map) and scale (0.96 to 1.04)
that bring most of them together, then fits turn, shift and scale to the matched stars. The result only replaces the STARTING position: the normal refit follows, with the same rules for what is usable. No match, no candidate and no second plate is looked at."""
import numpy as np
from scipy.spatial import cKDTree
AS=np.degrees(1)*3600
def frame(c): e=np.cross([0,0,1.],c); e/=np.linalg.norm(e); return e,np.cross(c,e)
def plane(u,c): e,n=frame(c); t=u@c; return np.stack([u@e,u@n],1)/np.maximum(t,.05)[:,None]
def sphere(p,c): e,n=frame(c); v=c+p[:,:1]*e+p[:,1:]*n; return v/np.linalg.norm(v,axis=1,keepdims=True)
def coarse(P,S,scales,most=5.,bin_=.1,rad=9.):
    """P: bright spots, S: bright stars, both in degrees on the plane. -> best (score, angle, mirror, scale, shift). Score: height of the peak of the shift map above its noise"""
    n=int(2*(rad+most+3)/bin_); n+=n%2; h=n*bin_/2; H=lambda q:np.histogram2d(q[:,0],q[:,1],bins=n,range=[[-h,h]]*2)[0]; k=np.array([.25,.5,.25]); sm=lambda a:np.apply_along_axis(lambda v:np.convolve(v,k,'same'),1,np.apply_along_axis(lambda v:np.convolve(v,k,'same'),0,a))
    FS=np.fft.rfft2(np.minimum(sm(H(S)),1.)); w=int(most/bin_); best=(0.,); P=P[np.hypot(*P.T)<rad]
    for f in scales:
        for m in(1,-1):
            Q=P*[m,1]*f
            for a in range(0,360):
                t=np.radians(a); c,s=np.cos(t),np.sin(t); q=np.stack([c*Q[:,0]-s*Q[:,1],s*Q[:,0]+c*Q[:,1]],1); X=np.fft.irfft2(FS*np.conj(np.fft.rfft2(H(q))),s=(n,n)); X=np.roll(X,(w,w),(0,1))[:2*w+1,:2*w+1]; i=X.argmax(); z=(X.flat[i]-X.mean())/(X.std()+1e-9)
                if z>best[0]: i,j=np.unravel_index(i,X.shape); best=(float(z),a,m,f,np.array([(i-w)*bin_,(j-w)*bin_]))
    return best
def again(u,flux,gu,g,deg=True):
    """u: spots at their (wrong) places, flux; gu, g: star list. -> (new places of all spots, report) or (None, report)"""
    c0=gu[::max(1,len(gu)//20000)].mean(0); c0/=np.linalg.norm(c0); top=np.argsort(-flux)[:3000]; c1=u[top].mean(0); c1/=np.linalg.norm(c1); near=top[(u[top]@c1)>np.cos(np.radians(9.))][:350]; pp=np.degrees(plane(u[near],c1))
    ang=gu@c0; s=np.flatnonzero(ang>np.cos(np.radians(16.))); area=(16/9)**2; s=s[np.argsort(g[s])[:int(350*area)]]; ps=np.degrees(plane(gu[s],c0)); b=coarse(pp,ps,(1.,))
    if b[0]<9:          # very wide plates: the middle of the spots and of the star list can lie 20 degrees apart. Coarser map, wider search
        far=top[(u[top]@c1)>np.cos(np.radians(14.))][:600]; w=np.flatnonzero(ang>np.cos(np.radians(36.))); w=w[np.argsort(g[w])[:int(600*(36/14)**2)]]; b=max(b,coarse(np.degrees(plane(u[far],c1)),np.degrees(plane(gu[w],c0)),(1.,),20.,.2,14.),key=lambda x:x[0])
    if b[0]<9: b=max(b,coarse(pp,ps,(.96,.97,.98,.99,1.01,1.02,1.03,1.04)),key=lambda x:x[0])
    if b[0]<9: return None,dict(second_start='no agreement',score=round(b[0],1))
    if np.hypot(*b[4])>1.5:          # centre the map on the place that was found: far from its centre a flat map bends. Then look once more, finely
        c0=sphere(np.radians(b[4][None]),c0)[0]; w=np.flatnonzero(gu@c0>np.cos(np.radians(16.))); w=w[np.argsort(g[w])[:int(350*area)]]; n0=b[0]; b=coarse(pp,np.degrees(plane(gu[w],c0)),(1.,.97,.98,.99,1.01,1.02,1.03))
        if b[0]<9: return None,dict(second_start='lost after centring',score=round(b[0],1),first_score=round(n0,1))
    z,a,m,f,sh=b; t=np.radians(a); A=f*np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])@np.diag([m,1.]); big=top[(u[top]@c1)>np.cos(np.radians(35.))]; q=np.degrees(plane(u[big],c1)); S=np.flatnonzero((g<np.sort(g)[min(len(g)-1,6000)])&(gu@c0>np.cos(np.radians(40.)))); star=np.degrees(plane(gu[S],c0)); T=cKDTree(star); o=np.array([[*r,v] for r,v in zip(A,sh)]); X=np.c_[q,np.ones(len(q))]; n=0
    for r,lim in((.25,6),(.2,9),(.15,14),(.12,20),(.1,35),(.08,35)):          # from the middle outwards, smaller and smaller match radius (degrees)
        y=X@o.T; d,i=T.query(y); k=(d<r)&(np.hypot(*q.T)<lim); n=int(k.sum())
        if n<20: return None,dict(second_start='lost while fitting',score=round(z,1),stars=n)
        o=np.linalg.lstsq(X[k],star[i[k]],rcond=None)[0].T
    J=o[:,:2]; sc=np.sqrt(abs(np.linalg.det(J))); skew=np.linalg.norm(J.T@J/sc**2-np.eye(2)); rep=dict(second_start='worked',score=round(z,1),stars=n,shift_deg=round(float(np.degrees(np.arccos(np.clip(c1@sphere(np.radians(o[:,2:].T),c0)[0],-1,1)))),2),turn=round(float(np.degrees(np.arctan2(J[1,1]*0+J[1,0]*np.sign(np.linalg.det(J)),J[0,0]*np.sign(np.linalg.det(J))))),1),mirror=bool(np.linalg.det(J)<0),scale=round(float(sc),4))
    if not .93<sc<1.07 or skew>.1: return None,dict(rep,second_start='impossible scale')
    p=plane(u,c1); ok=u@c1>.2; v=u.copy(); v[ok]=sphere(np.radians(np.c_[np.degrees(p[ok]),np.ones(ok.sum())]@o.T),c0); v[~ok]=-c0; return v,rep
def follow(u,pld,w):
    """planted spots take no part in the search; they are moved like the 12 spots around them"""
    T=cKDTree(u[~pld]); W=w[~pld]; out=[]
    for x in u[pld]:
        _,i=T.query(x,12); c=T.data[i].mean(0); c/=np.linalg.norm(c); A=np.c_[plane(T.data[i],c),np.ones(12)]; d=W[i].mean(0); d/=np.linalg.norm(d); o=np.linalg.lstsq(A,plane(W[i],d),rcond=None)[0]; out.append(sphere(np.c_[plane(x[None],c),1.]@o,d)[0])
    return np.array(out)
