"""two_station.py : projected distance between the two New Mexico stations for every two-station pair (plate records only)"""
import os; os.environ.setdefault('HP_KEYS','/tmp'); from core import *
L=pd.read_csv('../new_pairs_600.csv'); r=[]
for x in L.itertuples():
    if x.site1!=x.site2: b=base(x.jd,x.site1,x.site2); u=uv(x.ra,x.de); p=np.linalg.norm(b-(b@u)*u); r.append((p,p/HMIN*AS))
r=np.array(r); print(len(r),'pairs; station distance %.2f km; projected at the field centre: min %.1f middle %.1f max %.1f km; allowed line for 5,000 km: %.0f, %.0f, %.0f arcsec'%(np.linalg.norm(b),*np.percentile(r[:,0],[0,50,100]),*np.percentile(r[:,1],[0,50,100])))
