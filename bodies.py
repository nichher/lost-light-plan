"""bodies.py : known bodies of the solar system at the place of a TRUE survivor, on three intervals (rules, part 2, point 3): the overlap of the two recorded exposures, and the same 24 hours earlier and later;
each at its start, middle and end; at SkyBoT (asteroids, comets) and at JPL, planets and the Moon by our own computation. 27 answers. A hit, or an answer that is missing or incomplete after 24 hours: the survivor cannot count
for 'found' and stays in the limit. ask(...) -> (may count, reasons, rows for the log). A service that does not answer raises Wait until 24 hours after its first failure; answers already given are kept in memo. Used by later.py, step extra"""
import functools,json,math,numbers,re,time,urllib.parse,urllib.request
import numpy as np
import horizons
FIELD='exposure list of the archive, field expdate (middle of the exposure, UTC) and exptime (minutes)'
DAY=86400.
class Wait(Exception): pass
def _finite(x):
    return isinstance(x, numbers.Real) and not isinstance(x, bool) and math.isfinite(x)
def may_count_for_found(recorded_ok, depth, answers):
    reasons = []
    if not recorded_ok:
        reasons.append("no recorded interval/time zone")
    depth_ok = _finite(depth)
    if not depth_ok:
        reasons.append(f"invalid depth {depth!r}")
    required = {(s, i, e) for s in ("skybot", "jpl", "planet_moon")
                for i in (-1, 0, 1) for e in ("start", "middle", "end")}
    seen = {(a["service"], a["interval"], a["epoch"]) for a in answers}
    if seen != required:
        reasons.append(f"missing/extra queries: {sorted(required ^ seen)}")
    for a in answers:
        if not a.get("ok"):
            reasons.append(f"failed/incomplete {a['service']} {a['interval']} {a['epoch']}")
            continue
        for b in a["bodies"]:
            d, m = b.get("dist_arcsec"), b.get("mag")
            if a["service"] == "skybot":
                if not (_finite(d) and d >= 0 and _finite(m)):
                    reasons.append(f"skybot invalid body interval {a['interval']}")
                elif depth_ok and d <= 120 and m <= depth + 1.2:
                    reasons.append(f"skybot hit interval {a['interval']}")
            elif a["service"] == "jpl":
                s = b.get("sigma3_arcsec")          # Horizons gives 3 sigma, not one
                if not (_finite(d) and d >= 0 and _finite(m) and _finite(s) and s >= 0):
                    reasons.append(f"jpl missing/invalid field interval {a['interval']}")
                elif depth_ok and d <= 120 + s and m <= depth + 1.2:
                    reasons.append(f"jpl hit interval {a['interval']}")
            else:
                c = b.get("circle_arcsec")
                if not (_finite(d) and d >= 0 and _finite(c) and c > 0):
                    reasons.append(f"planet/moon invalid body interval {a['interval']}")
                elif d <= c:
                    reasons.append(f"planet/moon hit interval {a['interval']}")
    return (not reasons, reasons)

def interval(jd_A,jd_B,dur_A,dur_B):
    """(start, middle, end) of the overlap of the two recorded exposures, or None: a value is missing, or they do not overlap"""
    v=(jd_A,jd_B,dur_A,dur_B)
    if not all(_finite(x) for x in v) or dur_A<=0 or dur_B<=0 or not all(2400000<x<2470000 for x in v[:2]): return None
    s,e=max(jd_A-dur_A/2880,jd_B-dur_B/2880),min(jd_A+dur_A/2880,jd_B+dur_B/2880); return (s,(s+e)/2,e) if e>s else None
def radec(u): return math.degrees(math.atan2(u[1],u[0]))%360,math.degrees(math.asin(max(-1.,min(1.,u[2]))))
def num(x):
    try: return float(x)
    except (TypeError,ValueError): return float('nan')
def web(url,timeout):
    a=urllib.request.urlopen(url,timeout=timeout); return a.status,a.read().decode()
def skybot(u,jd,obs):
    """every asteroid and comet within 300 arcsec, none left out (`-filter` 0: SkyBoT by itself leaves out bodies whose place is uncertain by 120 arcsec or more). A body without magnitude or distance stays in the answer with nan, so that it refuses. None: no usable answer"""
    r,d=radec(u); q=urllib.parse.urlencode({'-ep':f'{jd:.6f}','-ra':f'{r:.6f}','-dec':f'{d:.6f}','-rs':300,'-mime':'text','-output':'basic','-observer':obs,'-refsys':'EQJ2000','-objFilter':'101','-filter':0,'-from':'plate-pair-study'})
    try: st,t=web('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?'+q,120)
    except Exception: return None
    if st==204 and not t.strip(): return []
    f=re.search(r'# Flag: *(-?\d+)',t); L=[l for l in t.splitlines() if l.strip() and not l.startswith('#')]
    if st!=200 or not f or int(f[1])!=1 or not L or [y.strip() for y in t.split('# Num',1)[-1].splitlines()[0].split('|')][5:8]!=['Mv','Err(arcsec)','d(arcsec)']: return None          # flag 1 = answered; the columns are checked by their names. "Nothing there" is the empty page alone
    o=[]
    for l in L:
        x=[y.strip() for y in l.split('|')]
        if len(x)<8: return None
        o.append(dict(name=x[1],dist_arcsec=num(x[7]),mag=num(x[5])))
    return o
def jpl(u,jd,obs,depth):
    """every body that JPL names within 20 arcmin and up to depth + 2.5, with its place and 3-sigma from Horizons at that moment. None: no usable or no complete answer"""
    from astropy.time import Time
    r,d=radec(u); s=horizons.sexa; cd=math.cos(math.radians(d))
    if cd<.02: return None          # within 1.1 degrees of a pole the field of 20 arcmin cannot be asked for in one piece: no answer, so no 'found'
    q=dict([('mpc-code',obs),('obs-time',Time(jd,format='jd').strftime('%Y-%m-%d_%H:%M:%S')),('mag-required','true'),('two-pass','true'),('suppress-first-pass','true'),('fov-ra-center',s(r/15,24)),('fov-ra-hwidth',f'{.34/cd:.3f}'),('fov-dec-center',('M' if d<0 else '')+s(abs(d))),('fov-dec-hwidth','0.34'),('vmag-lim',f'{depth+2.5:.1f}')])
    try:
        st,t=web('https://ssd-api.jpl.nasa.gov/sb_ident.api?'+urllib.parse.urlencode(q),900); J=json.loads(t); L=J.get('data_second_pass') or []
        if st!=200 or 'summary' not in J: return None
        if J.get('warning')=='no matching records' and not L: return []
        if int(J.get('n_second_pass',-1))!=len(L) or not L: return None
        o=[]
        for x in L:
            nm=x[0].strip(); a,b,v,sa,sb=horizons.place(horizons.command(nm),jd,obs); e=math.hypot(((a-r+180)%360-180)*cd,b-d)*3600; s3=max(sa,sb)
            if not e<=1900+(s3 if s3==s3 else 0): return None          # named in a box of 1,224 arcsec half width, but Horizons puts it elsewhere: not the same body
            o.append(dict(name=nm,dist_arcsec=float(e),mag=float(v) if v==v else num(re.sub('[^0-9.]','',str(x[6]))),sigma3_arcsec=float(s3) if sa==sa and sb==sb else float('nan')))
        return o
    except Exception: return None
CIRCLES=(('mercury',120.),('venus',300.),('mars',120.),('jupiter',900.),('saturn',400.),('uranus',120.),('neptune',120.),('moon',7200.))
SITE={'074':(26.4058,-29.038087,1406.57),'801':(288.4423,42.5054007,182.742),'H06':(254.4713,32.9032388,2232.38)}          # east longitude, latitude, metres: the places of these codes at JPL. H06 stands for both New Mexico stations, about 130 km away: at most 75 arcsec for the Moon, whose circle is 7,200
@functools.lru_cache(64)
def seen_from(jd,obs):
    """{body: unit vector} as seen from the observatory (not from the middle of the Earth: for the Moon that is up to 3,500 arcsec), with the time the light needs, in the frame of the star places"""
    from astropy.coordinates import EarthLocation,get_body_barycentric
    from astropy.time import Time,TimeDelta
    from astropy.utils import iers
    import astropy.units as un
    iers.conf.auto_download=False; iers.conf.iers_degraded_accuracy='ignore'; t=Time(jd,format='jd'); lo,la,h=SITE[obs]; km=lambda b,t: get_body_barycentric(b,t).xyz.to_value(un.km)
    me=km('earth',t)+EarthLocation.from_geodetic(lo*un.deg,la*un.deg,h*un.m).get_gcrs(t).cartesian.xyz.to_value(un.km); o={}
    for b,_ in CIRCLES:
        v=km(b,t)-me
        for _ in range(3): v=km(b,t-TimeDelta(np.linalg.norm(v)/299792.458,format='sec'))-me
        o[b]=v/np.linalg.norm(v)
    return o
def planets(u,jd,obs):
    """None: no usable answer (an unknown observatory, or our own computation failed)"""
    try: P=seen_from(float(jd),obs)
    except Exception: return None
    o=[dict(name=b,dist_arcsec=float(2*math.degrees(math.asin(min(1.,np.linalg.norm(P[b]-np.asarray(u))/2)))*3600),circle_arcsec=c) for b,c in CIRCLES]; return o if all(_finite(x['dist_arcsec']) for x in o) else None
def ask(u,times,obs,depth,memo,now=time.time):
    """u: place (unit vector). times: jd_A, jd_B, dur_A, dur_B of the pair. depth: the fainter depth of the two plates. memo: a dict that the caller saves"""
    I=interval(*times)
    if I is None: return False,['no recorded interval/time zone'],[]
    if len(u)!=3 or not all(_finite(x) for x in u) or abs(math.sqrt(sum(x*x for x in u))-1)>1e-6: return False,['the place is not a unit vector'],[]
    A=[]; rows=[]; late=[]
    for k in(-1,0,1):
        for ep,jd in zip(('start','middle','end'),I):
            jd+=k
            for sv,f in(('skybot',lambda: skybot(u,jd,obs)),('jpl',lambda: jpl(u,jd,obs,depth)),('planet_moon',lambda: planets(u,jd,obs))):
                key=(sv,k,ep,round(jd,7),tuple(round(float(x),9) for x in u),obs,round(float(depth),3))
                if key not in memo:
                    z=f()
                    if z is None: memo.setdefault(('failed first',)+key,now()); late.append(key)
                    else: memo[key]=(z,now())
                if key in memo: z,t=memo[key]
                else: z,t=[],now()
                ok=key in memo; A.append(dict(service=sv,interval=k,epoch=ep,ok=ok,bodies=z)); rows.append(dict(service=sv,interval=k,epoch=ep,jd=jd,asked=t,field=FIELD,radius=300. if sv=='skybot' else 1200. if sv=='jpl' else None,limit=depth+1.2 if sv=='skybot' else depth+2.5 if sv=='jpl' else None,ok=ok,bodies=z))
    if any(now()-memo[('failed first',)+k]<DAY for k in late): raise Wait(f'{len(late)} of 27 answers are missing: '+', '.join(sorted({k[0] for k in late})))
    may,why=may_count_for_found(True,depth,A); return may,why,rows
