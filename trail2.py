"""trail2.py : does a plate show tails beside its bright stars? Second attempt (26 December), written after trail.py missed ka02572.
What went wrong: on ka02572 the images are round; a thin, faint, straight tail leaves only the BRIGHTEST stars, on one side, and runs far out. trail.py took up to 200 stars that stand alone, most of them too faint to show it, gave every star one vote, and let any neighbour star win the vote.
Now: 1. The NB brightest listed stars on the scan, without a star of similar brightness near.
     2. For each star and each of 72 directions: the light in a strip from the edge of the star's image outwards, less the middle value of the ring at the same distance, in units of the scatter of that ring. The strip's value is the MIDDLE value along its length: a line counts, a neighbour star does not.
     3. LINE = share of the stars that have a line (value above LEVEL) in the best common direction (+-7.5 degrees). NEXT = the same for the best direction that is more than 30 degrees away: what chance and the field give. STACK = the values of the NS brightest of these stars, each cut at +-3, averaged for every direction; highest direction less the middle one, in units of the scatter over all directions.
        Counted twice, with directions from the pixel axis and from local east; the larger LINE is taken.
Numbers only; no decision in here. python3 trail2.py : invented plates"""
import numpy as np
NB,NS,NDIR,LEVEL=60,25,72,.8
def star(a,cx,cy,w):
    """a: piece of the scan, star at (cx, cy), w full width of a normal star -> 72 values or None"""
    yy,xx=np.indices(a.shape); dx,dy=xx-cx,yy-cy; r=np.hypot(dx,dy); R=int(min(cx,cy,a.shape[1]-1-cx,a.shape[0]-1-cy)); ri=r.astype(int); n=R; med=np.zeros(n); sc=np.zeros(n)
    for k in range(n): v=a[ri==k]; med[k]=np.median(v); sc[k]=1.48*np.median(abs(v-med[k]))
    far=np.median(med[int(.7*n):]); s0=np.median(sc[int(.7*n):])
    if not s0>0: return None
    b=np.flatnonzero(med-far>.7*s0); e=int(b[b<.6*n].max())+2 if (b<.6*n).any() else 2          # edge of the star's image
    e=max(e,int(1.2*w)); L=max(int(4*w),24)
    if e+L>n: L=n-e
    if L<max(2*w,14): return None
    z=(a-med[np.minimum(ri,n-1)])/np.maximum(sc[np.minimum(ri,n-1)],s0); h=max(w/2,1.5); o=[]; t=np.arange(e,e+L); step=np.arange(-h,h+.1); 
    for d in range(NDIR):
        c,s=np.cos(2*np.pi*d/NDIR),np.sin(2*np.pi*d/NDIR); X=np.rint(cx+t[:,None]*c-step*s).astype(int); Y=np.rint(cy+t[:,None]*s+step*c).astype(int); m=z[Y.clip(0,a.shape[0]-1),X.clip(0,a.shape[1]-1)].mean(1); q=len(m)//6; o.append(np.median([x.mean() for x in np.array_split(m,max(q,3))]))          # six pixels together, then the middle value along the line
    return np.array(o)*np.sqrt(len(step))/2.          # near 1 = one scatter of such a strip piece, roughly
def common(V,shift=None):
    """V: rows of 72 values; shift: direction of local east of each star, in steps -> (LINE, NEXT, direction in degrees)"""
    V=np.asarray(V); V=V if shift is None else np.array([np.roll(v,-int(round(s))) for v,s in zip(V,shift)]); H=V>LEVEL; H=H|np.roll(H,1,1)|np.roll(H,-1,1); f=H.mean(0); b=int(f.argmax()); d=abs((np.arange(NDIR)-b+NDIR//2)%NDIR-NDIR//2); m=np.clip(V[:NS],-3,3).mean(0); m=(m+np.roll(m,1)+np.roll(m,-1))/3; return float(f[b]),float(f[d>6].max()),b*360/NDIR,float((m.max()-np.median(m))/(1.48*np.median(abs(m-np.median(m)))+1e-9)),int(m.argmax())*360/NDIR
def plate(h,xy,w,east=None):
    """h: opened scan or array; xy: stars, brightest first; east: angle (radians, in pixels) of local east at each -> dict"""
    ny,nx=h.shape; R=int(max(14*w,70)); V=[]; E=[]
    for i,(x,y) in enumerate(xy):
        c,d=int(round(x)),int(round(y))
        if not(R<c<nx-R-1 and R<d<ny-R-1): continue
        a=np.asarray(getattr(h,'section',h)[d-R:d+R+1,c-R:c+R+1]).astype(float); v=star(a,x-c+R,y-d+R,w)
        if v is not None: V.append(v); E.append(0. if east is None else east[i]/(2*np.pi)*NDIR)
        if len(V)>=NB: break
    if len(V)<20: return dict(line=np.nan,next=np.nan,dir=np.nan,stack=np.nan,stackdir=np.nan,frame='-',stars=len(V))
    p=common(V); q=common(V,E) if east is not None else p; k=q[0]>p[0]; z=q if k else p; j=q[3]>p[3]; y=q if j else p; return dict(line=z[0],next=z[1],dir=z[2],stack=y[3],stackdir=y[4],frame='east' if k else 'pixel',stars=len(V))
if __name__=='__main__':
    g=np.random.default_rng(6); w=8.; R=int(14*w); yy,xx=np.mgrid[-R:R+1,-R:R+1].astype(float)
    def one(rank,tail,wid=4.,ang=.4,elong=0.):
        """rank 0 = brightest. The image of a bright star is wide and flat (radius up to 16 pixels), its tail tail x noise for the brightest and fainter like the star"""
        f=10**(-.4*3.5*(rank/60)); rad=5+9*f**.5; a=60*f**.3/(1+np.exp((np.hypot(xx,yy)-rad)/1.5))
        from scipy.ndimage import gaussian_filter
        n=gaussian_filter(g.normal(0,1,a.shape),1.); a+=n/n.std()
        for _ in range(g.poisson(9)): x,y=g.uniform(-R,R,2); a+=g.exponential(6)*np.exp(-.5*((xx-x)**2+(yy-y)**2)/3.4**2)          # the field
        c,s=np.cos(ang),np.sin(ang); p,q=xx*c+yy*s,-xx*s+yy*c; return a+tail*f*((p>0)&(p<90))*np.exp(-.5*(q/(wid/2.355))**2)
    def run(tail): return common([star(one(k,tail),R,R,w) for k in range(NB)])
    z=[run(0) for _ in range(12)]; print('12 plates without tails: LINE at most %.2f, STACK at most %.1f'%(max(x[0] for x in z),max(x[3] for x in z)),flush=True)
    for t in(.5,1.,1.5,2.5,4.): q=[run(t) for _ in range(3)]; print(f'tail {t} x noise a pixel beside the brightest star: LINE',[round(x[0],2) for x in q],'NEXT',[round(x[1],2) for x in q],'STACK',[round(x[3],1) for x in q],'directions (23)',[(x[2],x[4]) for x in q],flush=True)
