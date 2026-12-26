"""veto.py : chance that a real flash is thrown away because a known asteroid happens to lie within 120 arcsec (JPL table, V below plate depth + 1.2, taken as 13), per site"""
import glob,csv,numpy as np; from core import *; from scipy.interpolate import CubicSpline
z=np.load(sorted(glob.glob(H+'aster_*.npz'))[0]); S=CubicSpline(z['jd'],z['u'],axis=1); o={}
for r in csv.DictReader(open('../new_pairs_600.csv')):
    jd=float(r['jd']); 
    if not z['jd'][0]<jd<z['jd'][-1]: continue
    u=S(jd); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.array([np.interp(jd,z['jd'],a) for a in z['V']]); rad=np.radians(float(r['rad'])); n=((u@uv(float(r['ra']),float(r['de'])))>np.cos(rad))&(v<12.5); o.setdefault(r['site1'] if r['site1']==r['site2'] else 'two stations',[]).append((n.sum(),n.sum()*(np.pi*(120/AS)**2)/(2*np.pi*(1-np.cos(rad)))))
for s,x in o.items(): x=np.array(x); print(s,len(x),'pairs; asteroids brighter than 12.5 per field %.1f; chance of a false veto %.5f (largest pair %.5f)'%(x[:,0].mean(),x[:,1].mean(),x[:,1].max()))
