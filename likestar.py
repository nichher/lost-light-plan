"""likestar.py : five numbers that say how a spot differs from ordinary stars of its own plate, and the same numbers for the stars (way C; the decision is in shape_rule.py).
Cut-outs of 61 x 61 scan pixels. Background = middle value of the border. w0 = middle half-brightness radius of the neighbour stars: every window is set by it, so coarse and fine scans are treated alike and noise far out does not count.
  width     light-weighted mean square radius in a round window of 1.6 w0 (gaussian), in units of w0 squared
  length    how far the same light is from round
  lopsided  difference between the picture and itself turned by 180 degrees, within 3 w0, as a share of the light
  halo      mean brightness from 1.8 to 3.5 w0 / inside 1.3 w0
  second    strongest other peak from 1.2 to 3.5 w0: height above the saddle on the way to it / main peak"""
import numpy as np
from scipy.ndimage import gaussian_filter,maximum_filter,map_coordinates
NAMES=('width','length','lopsided','halo','second'); yy,xx=np.mgrid[-30:31,-30:31].astype(float); RR=np.hypot(xx,yy)
def base(a): a=np.asarray(a,float); return a-np.median(np.r_[a[:4].ravel(),a[-4:].ravel(),a[4:-4,:4].ravel(),a[4:-4,-4:].ravel()])
def radius(a):
    """half-brightness radius of one star"""
    g=gaussian_filter(base(a),1.); c=np.unravel_index(np.where(RR<9,g,-np.inf).argmax(),g.shape); r=np.hypot(yy-yy[c],xx-xx[c]); p=np.array([g[(r>=k-.5)&(r<k+.5)].mean() for k in range(20)]); h=np.flatnonzero(p<.5*p[0]); return float(h[0]-(.5*p[0]-p[h[0]])/(p[h[0]-1]-p[h[0]]+1e-9)) if len(h) and h[0]>0 else 10.
def numbers(a,w0):
    g=base(a); s=gaussian_filter(g,max(.35*w0,.7)); c=np.unravel_index(np.where(RR<max(9,1.5*w0),s,-np.inf).argmax(),s.shape); y0,x0=yy[c],xx[c]; pk=s[c]; sw=1.6*w0; bad=np.full(5,np.nan)
    if pk<=0: return bad
    for _ in range(8):
        W=np.exp(-.5*((xx-x0)**2+(yy-y0)**2)/sw**2); f=(W*g).sum()
        if f<=0: return bad
        dx,dy=(W*g*(xx-x0)).sum()/f,(W*g*(yy-y0)).sum()/f; x0,y0=np.clip(x0+1.5*dx,-15,15),np.clip(y0+1.5*dy,-15,15)
    dx,dy=xx-x0,yy-y0; W=np.exp(-.5*(dx**2+dy**2)/sw**2); f=(W*g).sum()
    if f<=0: return bad
    mxx,myy,mxy=(W*g*dx*dx).sum()/f,(W*g*dy*dy).sum()/f,(W*g*dx*dy).sum()/f; r=np.hypot(dx,dy); q=map_coordinates(s,[30+2*y0-yy,30+2*x0-xx],order=1,mode='nearest'); m=r<3*w0; core=max(g[r<1.3*w0].mean(),1e-9); sec=0.
    for p in np.argwhere((maximum_filter(s,5)==s)&(r>1.2*w0)&(r<3.5*w0)&(s>.2*pk)): t=np.linspace(0,1,24); l=map_coordinates(s,[30+y0+(yy[tuple(p)]-y0)*t,30+x0+(xx[tuple(p)]-x0)*t],order=1); sec=max(sec,(s[tuple(p)]-l.min())/pk)
    return np.array([(mxx+myy)/2/w0**2,np.hypot(mxx-myy,2*mxy)/2/w0**2,(abs(s-q)*m).sum()/2/max((s*m).sum(),1e-9),g[(r>=1.8*w0)&(r<3.5*w0)].mean()/core,sec])
def against(spot,stars):
    """-> (difference of the spot from the middle of its neighbour stars in the five numbers, width / middle width), or None if fewer than 4 stars can be measured. A spot that cannot be measured gives nan"""
    if len(stars)<4: return None
    w0=max(float(np.median([radius(x) for x in stars])),1.2); S=np.array([numbers(x,w0) for x in stars]); S=S[np.isfinite(S).all(1)]
    if len(S)<4: return None
    n=numbers(spot,w0); m=np.median(S,0); return n-m,float(n[0]/m[0])
