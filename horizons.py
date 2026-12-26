"""horizons.py : second look for asteroids and comets at the place of a TRUE survivor, with JPL (after the usual list). near(u, jd, obs, depth) -> list of (name, distance in arcsec, V, 3-sigma of the position in arcsec, explains).
JPL's Small-Body Identification service (two-pass, own orbit of each body) names what is within 20 arcmin; JPL Horizons then gives the place of each at the middle of the exposure and its 3-sigma. A body explains the survivor if it is within
120 arcsec + 3 sigma and V < depth + 1.2. One request at a time. No answer after 6 tries: '?', the step is repeated; without an answer the survivor cannot carry a 'found'. python3 horizons.py test"""
import json,re,sys,time,urllib.request,urllib.parse,numpy as np
from astropy.time import Time
def web(u):
    for k in range(6):
        try: return urllib.request.urlopen(u,timeout=180).read().decode()
        except Exception: time.sleep(20*(k+1))
    raise RuntimeError('JPL does not answer')
def place(cmd,jd,obs):
    t=web('https://ssd.jpl.nasa.gov/api/horizons.api?format=text&'+urllib.parse.urlencode({'COMMAND':f"'{cmd}'",'OBJ_DATA':'NO','EPHEM_TYPE':'OBSERVER','CENTER':f"'{obs}@399'",'TLIST':f"'{jd:.6f}'",'QUANTITIES':"'1,9,36'",'ANG_FORMAT':'DEG','CSV_FORMAT':'YES'})); m=re.search(r'\$\$SOE\n(.*?)\n',t)
    if not m: raise RuntimeError('no ephemeris for '+cmd)
    x=[y.strip() for y in m[1].split(',')]; f=lambda a: float(a) if re.fullmatch(r'-?[\d.]+(E[+-]?\d+)?',a) else np.nan; return f(x[3]),f(x[4]),f(x[5]),f(x[-3]),f(x[-2])          # RA, Dec, V (total magnitude for comets), 3-sigma RA, Dec
def near(u,jd,obs,depth,name=False):
    r,d=np.degrees(np.arctan2(u[1],u[0]))%360,np.degrees(np.arcsin(u[2])); h=r/15; s=lambda x:f'{int(x):02d}-{int(x*60%60):02d}-{x*3600%60:05.2f}'; o=[]
    q=dict([('mpc-code',obs),('obs-time',Time(jd,format='jd').strftime('%Y-%m-%d_%H:%M:%S')),('mag-required','true'),('two-pass','true'),('suppress-first-pass','true'),('fov-ra-center',s(h)),('fov-ra-hwidth',f'{min(.34/max(np.cos(np.radians(d)),.02),20):.3f}'),('fov-dec-center',('M' if d<0 else '')+s(abs(d))),('fov-dec-hwidth','0.34'),('vmag-lim',f'{depth+2.5:.1f}')])
    J=json.loads(web('https://ssd-api.jpl.nasa.gov/sb_ident.api?'+urllib.parse.urlencode(q)))
    if 'summary' not in J: raise RuntimeError(str(J)[:200])
    for x in J.get('data_second_pass') or []:
        nm=x[0].strip(); m=re.match(r'(\d+) ',nm); g=re.search(r'\(([^)]+)\)',nm); c=re.match(r'([CP]/\S+ \S+|\d+P)',nm); cmd=f"DES={c[1]};CAP;" if c else m[1]+';' if m else f"DES={g[1]};" if g else nm+';'
        a,b,v,sa,sb=place(cmd,jd,obs); v=v if v==v else float(re.sub('[^0-9.]','',str(x[6])) or 99); e=np.hypot(((a-r+180)%360-180)*np.cos(np.radians(d)),b-d)*3600; sg=np.nanmax([sa,sb,0.]); o.append((nm,round(e,1),round(v,1),round(float(sg),2),bool(e<120+sg and v<depth+1.2)))
    return sorted(o,key=lambda z:z[1])
if __name__=='__main__' and sys.argv[1:]==['test']:
    from oldrules import uv; from core import skybot
    T0=[('17;',2420210.5,'801'),('17;',2432590.87,'801'),('4;',2433129.94,'074'),('1;',2433661.02,'801'),('433;',2431683.48,'074')]
    print('place of a known body (Horizons) -> what the two services find there. offset of the usual list (SkyBoT) from Horizons in arcsec')
    for c,jd,ob in T0:
        a,b,v,sa,sb=place(c,jd,ob); u=uv(a,b)
        try: z=near(u,jd,ob,max(12.,v)); w=[x[:3] for x in z][:2]
        except Exception as e: w=repr(e)[:100]
        s=skybot(float(a),float(b),jd,ob,300); print(c,f'JD {jd} V {v:.1f} 3-sigma {sa:.2f} {sb:.2f} |',w,'| usual list:',s if s=='ERR' else sorted(s)[:1],flush=True)
