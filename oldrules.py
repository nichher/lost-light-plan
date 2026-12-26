"""functions taken over unchanged from harvard_pairs/do.py. Old header: do.py LISTFILE N0 N1 : full test of pairs in listed order. Streams scans, deletes them, writes res/NAME.json + stamps.
LISTFILE csv columns: name,A,B,ra,de,rad,jd,ov,obs"""
import sys,os,json,time,hashlib,warnings,numpy as np,pandas as pd
warnings.filterwarnings('ignore')
from dl import fetch
import ext
from pair import *
from astropy.io import fits
CUT,RM,CLEAR,EXC,NPL=0.3,15,45,0.8,200
N=pd.read_csv(H+'ngc_s.csv'); NU=uv(N.ra.values,N.de.values)
def shape_ok(P,s,G):
    rg=P['rb'][P['TB'].query(np.nan_to_num(s[:,:2]).astype(float),40)[1]].mean(1)>=.6
    ny,nx=P['shape']; e=np.minimum.reduce([s[:,0],s[:,1],nx-s[:,0],ny-s[:,1]]); el=s[:,4]/np.maximum(s[:,5],.1)
    return (s[:,9]>.4*P['r0'])&(s[:,9]<1.7*np.interp(G,*P['rG']))&(el<max(2.0,P['e0']))&(e>250)&rg
def base(jd,s1,s2):
    """vector site B minus site A in km, sky frame, at the middle of the shared exposure"""
    from astropy.coordinates import EarthLocation; from astropy.time import Time; import astropy.units as un
    from astropy.utils import iers; iers.conf.auto_download=False; iers.conf.iers_degraded_accuracy='ignore'
    LOC={'Dona Ana, NM':(32.291441,-106.755664,1200),'Soledad, NM':(32.304418,-106.594162,1200)}
    t=Time(jd,format='jd'); q=[EarthLocation.from_geodetic(LOC[s][1]*un.deg,LOC[s][0]*un.deg,LOC[s][2]*un.m).get_gcrs(t).cartesian.xyz.to_value(un.km) for s in(s1,s2)]; return q[1]-q[0]
HMIN=5000.   # nearest distance searched with two sites, km
def match2(A,B,bv,shift=(0,0),RM=15,CLEAR=45):
    a=np.flatnonzero(A['good']&(A['near']>CLEAR)); b=np.flatnonzero(B['good']&(B['near']>CLEAR)); ub=B['u'][b]
    if shift!=(0,0): r,d=inv(ub); ub=uv(r+shift[0]/3600/np.cos(np.radians(d)),d+shift[1]/3600)
    mx=np.linalg.norm(bv)/HMIN*AS; L=cKDTree(ub).query_ball_point(A['u'][a],(mx+RM)/AS); out=[]
    for i,l in enumerate(L):
        if not l: continue
        u=A['u'][a[i]]; p=-(bv-(bv@u)*u); n=np.linalg.norm(p); e=p/n; v=(ub[l]-u)*AS; al=v@e; pe=np.linalg.norm(v-al[:,None]*e,axis=1); far=n/HMIN*AS
        out+=[(a[i],b[l[k]],float(al[k])) for k in range(len(l)) if pe[k]<=RM and -RM<=al[k]<=far+RM and np.hypot(pe[k],max(0,-al[k],al[k]-far))<=RM]
    return out,len(a),len(b)
def displaced(P,u,G,RM):
    """a catalogue star of like brightness close by that has no image of its own on this plate: the 'new' source is that star, misplaced by the plate solution"""
    T=P.get('_gt') or P.setdefault('_gt',cKDTree(P['gu'])); S=P.get('_st') or P.setdefault('_st',cKDTree(P['u'])); u=np.atleast_2d(u); out=[]
    for x,m in zip(u,np.atleast_1d(G)):
        k=np.array(T.query_ball_point(x,6*RM/AS),int); hit=False
        if len(k): s=m-np.maximum(P['g']['g'][k],7.3); red=1.5*np.clip(np.nan_to_num(P['g']['c'][k])-1.,0,2); k=k[(s>-1.3)&(s<1.3+red)]        # the brightness scale starts at 7; red stars look fainter on these blue plates
        for i in k:
            s=np.array(S.query_ball_point(P['gu'][i],RM/AS),int)
            if not len(s) or not ((P['Geq'][s]-max(P['g']['g'][i],7.3)>-1.3)&(P['Geq'][s]-max(P['g']['g'][i],7.3)<1.3+1.5*np.clip(np.nan_to_num(P['g']['c'][i])-1.,0,2))).any(): hit=True
        out.append(hit)
    return np.array(out,bool)
def stamp(pid,x,y,h=30):
    a=fits.open(D+pid+'.fits.fz')[1]; ny,nx=a.shape; x,y=int(x),int(y); return np.asarray(a.section[max(0,y-h):min(ny,y+h+1),max(0,x-h):min(nx,x+h+1)]).astype(np.int16)
