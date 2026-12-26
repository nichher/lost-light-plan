"""mkshifts.py : the 999 fixed shift vectors (shifts.csv). An even spiral pattern turned by an angle taken from a hashed seed text; the order is shuffled by the same seed.
One site: 16 to 50 match radii (4 to 12.5 arcmin on fine scans). Neighbouring shifts lie at least about 2 match radii apart, so they are nearly independent; larger than the 3 match radii kept free around stars
and than the 6 match radii of the 'displaced star' rule; small against the field (13 to 93 degrees across), so the number of flaws per area is the same.
The shift is a rigid turn of the sky that moves the field centre by this vector; near the field edge it is shorter (down to 0.7 of it), which is still far outside a star gap.
Two stations: 1200 to 3400 arcsec, because the place may lie anywhere on a line of up to 619 arcsec. (1300 to 4500 was tried on T033: it cost 16% of the area.)"""
import numpy as np,hashlib
SEED='Lost Light 2026 shifts v1'; h=hashlib.sha256(SEED.encode()).digest(); rng=np.random.default_rng(int.from_bytes(h,'big')); n=999
def ring(r0,r1,turn): k=np.arange(n)+.5; r=np.sqrt(r0**2+(r1**2-r0**2)*k/n); a=turn+k*np.pi*(3-5**.5); return np.stack([r*np.cos(a),r*np.sin(a)],1)
a=ring(16,50,rng.random()*2*np.pi); b=ring(1200,3400,rng.random()*2*np.pi); o=rng.permutation(n)
np.savetxt('shifts.csv',np.c_[np.arange(1,n+1),a[o],b[o]],fmt=['%d','%.4f','%.4f','%.2f','%.2f'],delimiter=',',header='shift,east_radii,north_radii,east_two_site_arcsec,north_two_site_arcsec',comments='')
from scipy.spatial import cKDTree
for v,t in((a,'one site, match radii'),(b,'two stations, arcsec')): print(t,'closest pair of shifts',round(cKDTree(v).query(v,2)[0][:,1].min(),2))
