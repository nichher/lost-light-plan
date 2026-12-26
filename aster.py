"""aster.py LIST.csv : known asteroids as a check of clock and position. Orbits from JPL (Small-Body Database, Horizons; one table per asteroid every 5 days). Writes aster.bin. Its table (all asteroids that can reach V 14.2) is also the reserve when SkyBoT stays down: later.py ... --jpl.
For each pair: asteroids inside the usable common area and bright enough; the number we should find (from the found share of star copies of the same brightness in the same pair) and the number found."""
import sys,os,json,re,time,urllib.request,urllib.parse,numpy as np,pandas as pd
from core import *
from scipy.interpolate import CubicSpline
import seal
KR=seal.key(os.environ['HP_KEYS'],'result.key'); L=pd.read_csv(sys.argv[1],dtype={'obs':str}); done=[r for r in L.itertuples(index=False) if os.path.exists(H+f'res/{r.name}.bin')]; VM=float(os.environ.get('AST_VM',14.2)); G_V=-0.15
def web(u):
    for k in range(5):
        try: return urllib.request.urlopen(u,timeout=120).read().decode()
        except Exception: time.sleep(5*(k+1))
    raise SystemExit('service not reached')
def table():
    y0=int(2000+(min(r.jd for r in done)-2451545)/365.25); y1=int(2000+(max(r.jd for r in done)-2451545)/365.25)+1; f=H+f'aster_{y0}_{y1}.npz'
    if os.path.exists(f): z=np.load(f); return z['jd'],z['u'],z['V'],z['name']
    d=json.loads(web('https://ssd-api.jpl.nasa.gov/sbdb_query.api?'+urllib.parse.urlencode({'fields':'spkid,full_name,H,q,a','sb-kind':'a','sb-cdata':'{"AND":["H|LT|12.5"]}'})))['data']; J=[]
    for s,n,h,q,a in d:
        q=float(q)
        if q>1.02 and float(h)+5*np.log10(q*(q-1))<VM: J.append((n.split()[0],' '.join(n.split()[:2])))
    U=[];V=[];N=[]
    for num,n in J:
        t=web('https://ssd.jpl.nasa.gov/api/horizons.api?format=text&'+urllib.parse.urlencode({'COMMAND':f"'{num};'",'OBJ_DATA':'NO','EPHEM_TYPE':'OBSERVER','CENTER':"'500'",'START_TIME':f"'{y0}-01-01'",'STOP_TIME':f"'{y1}-01-10'",'STEP_SIZE':"'5d'",'QUANTITIES':"'1,9'",'ANG_FORMAT':'DEG','CSV_FORMAT':'YES','CAL_FORMAT':'JD','EXTRA_PREC':'YES'}))
        if '$$SOE' not in t: continue
        a=np.array([[float(x) if x.strip() not in('','n.a.') else np.nan for x in(l.split(',')[0],*l.split(',')[3:6])] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]); jd=a[:,0]; U.append(uv(a[:,1],a[:,2])); V.append(a[:,3]); N.append(n); time.sleep(.3)
    np.savez(f,jd=jd,u=np.array(U),V=np.array(V),name=np.array(N)); return jd,np.array(U),np.array(V),np.array(N)
jd,U,V,NM=table(); S=CubicSpline(jd,U,axis=1); out={}
for r in done:
    R=seal.get(H+f'res/{r.name}.bin',KR); X=seal.get(H+f'plates/{r.A}.bin',KR); u=S(r.jd); u/=np.linalg.norm(u,axis=1,keepdims=True); du=(S(r.jd+1/48)-S(r.jd-1/48))*AS; v=np.array([np.interp(r.jd,jd,a) for a in V])+G_V
    near=cKDTree(R['inside']).query(u)[0]<1.5*np.radians(np.sqrt(R['area']/len(R['inside']))); o=[]; s=[(e['mag'],e['stage']>=6) for e in R['open'] if e['shape']=='S']; m=np.array([a for a,_ in s]); g=np.array([b for _,b in s])
    for i in np.flatnonzero(near&(v<R['lim']+.5)):
        k=abs(m-max(v[i],8.4))<.6; p=float(g[k].mean()) if k.any() else 0.; hit=None
        for a,b,l in R['real']:
            d=(X['u'][a]-u[i])*AS
            if np.linalg.norm(d)<120 and (hit is None or np.linalg.norm(d)<hit[0]): w=du[i]; hit=(float(np.linalg.norm(d)),float(d@w/(w@w)*60),float(X['G'][a]-v[i]),l)      # distance, clock error in minutes, brightness difference
        o.append(dict(name=str(NM[i]),G=float(v[i]),expect=p,trail=float(np.linalg.norm(du[i])*r.ov/60/R['width']),hit=hit))
    out[r.name]=o
seal.put(out,H+'aster.bin',KR); print('asteroid check written')
