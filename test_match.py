"""Duet's test cases for core.match. Flat positions in arcsec are put on the sphere around (0,0); shift is ADDED to plate B. Answer per pair at shifts (0,0), (1000,0), (-1000,0)."""
import numpy as np,core
core.RULE=("fixed",1.)      # the cases were written for the 15 arcsec rule
from core import uv
def rec(p,flat=True): p=np.array(p,float).reshape(-1,2); u=uv(p[:,0]/3600,p[:,1]/3600) if flat else uv(p[:,0],p[:,1]); return dict(q=1.,near=np.full(len(u),1e9),core=np.ones(len(u),bool),u=u,turn=np.zeros(3),h=.5)
def flat(A,B,end=None):
    c=uv(0.,0.); bv=None if end is None else -np.array([0,end/core.AS*core.HMIN,0])          # strip from (0,0) east to `end` arcsec
    return [int(any(m[0]==k for m in core.match(rec(A),rec(B),bv,c,np.array([[1000.,0],[-1000.,0]])))) for k in range(3)]
T=[('inside',[(0,0)],[(9,11)],None,[1,0,0]),('outside',[(0,0)],[(11,11)],None,[0,0,0]),('on_the_radius',[(0,0)],[(9,12)],None,[1,0,0]),('two_matches',[(0,0),(5000,0)],[(3,0),(5003,0)],None,[1,0,0]),('one_a_two_b',[(0,0)],[(3,0),(-3,0)],None,[1,0,0]),('empty_b',[(0,0)],[],None,[0,0,0]),
   ('only_plus',[(0,0)],[(-1000,5)],None,[0,1,0]),('only_minus',[(0,0)],[(1000,5)],None,[0,0,1]),('strip_forward',[(0,0)],[(400,10)],600,[1,0,0]),('strip_back',[(0,0)],[(-400,10)],600,[0,1,0]),('strip_end',[(0,0)],[(612,0)],600,[1,0,0])]
S=[('ra_wrap',(359.999,10),(.001,10),1),('cos_dec',(100,-80),(100.02,-80),1),('cos_dec_no',(100,0),(100.02,0),0),('near_pole',(10,89.999),(190,89.9995),1),('dec_only',(250,-30),(250,-29.995),0)]
bad=0
for n,A,B,e,w in T: g=flat(A,B,e); bad+=g!=w; print(f'{n:14s}',g,'expected',w,'ok' if g==w else 'DIFFERS')
for n,a,b,w in S: g=int(len(core.match(rec([a],False),rec([b],False)))>0); bad+=g!=w; print(f'{n:14s}',g,'expected',w,'ok' if g==w else 'DIFFERS')
# area is kept by the turn, also near the pole; a shift in each source's own east/north frame does not keep it
c=uv(0.,85.); M=core.turns(c,[[0.,3000.]])[0]; print('rigid turn: determinant',round(float(np.linalg.det(M)),12),' own-frame shift of 3000 arcsec north at declination 85: area changes by %.0f%%'%(100*abs(3000/core.AS*np.tan(np.radians(85)))))
# sign and size of the two-station displacement, from plain geometry (own formulas for the ellipsoid and the turning Earth, not astropy): an object at `d` km above New Mexico, seen from both stations
from oldrules import base
def site(lat,lon,h,jd):
    f=1/298.257223563; e2=f*(2-f); a,b=np.radians(lat),np.radians(lon+(280.46061837+360.98564736629*(jd-2451545.))%360); N=6378.137/np.sqrt(1-e2*np.sin(a)**2); return np.array([(N+h)*np.cos(a)*np.cos(b),(N+h)*np.cos(a)*np.sin(b),(N*(1-e2)+h)*np.sin(a)])
core.RULE=('fixed',2.); jd=2433000.8; A,B=site(32.291441,-106.755664,1.2,jd),site(32.304418,-106.594162,1.2,jd); bv=base(jd,'Dona Ana, NM','Soledad, NM'); up=A/np.linalg.norm(A)
for name,tilt in (('overhead',0.),('40 deg north',40.),('40 deg south',-40.)):
    w=np.array([0,0,1.])-up[2]*up; w/=np.linalg.norm(w); u=np.cos(np.radians(tilt))*up+np.sin(np.radians(tilt))*w
    for d,want in ((4850.,1),(5100.,1),(8000.,1),(20000.,1),(400000.,1),(3000.,0),(4500.,0),(4650.,0)):
        v=A+d*u-B; v/=np.linalg.norm(v); r=lambda z:dict(q=1.,near=np.array([1e9]),core=np.ones(1,bool),u=z[None],turn=np.zeros(3),h=.5); g=int(len(core.match(r(u),r(v),bv))>0); w2=u+(u-v); w2/=np.linalg.norm(w2); back=int(len(core.match(r(u),r(w2),bv))>0); sep_=np.linalg.norm(v-u)*core.AS
        ok=g==want and back==(sep_<=30); bad+=not ok; print(f'two stations, {name:13s} {d:8.0f} km: displaced {sep_:6.1f} arcsec, found {g} expected {want}; same distance on the wrong side: found {back}','ok' if ok else 'DIFFERS')
raise SystemExit(bad)
