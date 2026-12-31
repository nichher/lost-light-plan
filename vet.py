import numpy as np,urllib.request,urllib.parse,time,re,io
from gaia import tap
from pair import uv,inv,AS
def mirror(ra,de,rad):
    """the same stars from the VizieR copy of Gaia DR3, place by place, when the Gaia archive does not answer"""
    o={}
    for r,d in zip(ra,de):
        p=urllib.parse.urlencode({'-source':'I/355/gaiadr3','-c':f'{r:.5f} {d:+.5f}','-c.rs':f'{rad:.0f}','-out':'RA_ICRS,DE_ICRS,Gmag,pmRA,pmDE,VarFlag','Gmag':'<18','-out.max':5000})
        for k in range(5):
            try: x=urllib.request.urlopen('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?'+p,timeout=90).read().decode(); break
            except Exception: time.sleep(10*(k+1))
        else: raise RuntimeError('no star service answers')
        if '#INFO' not in x and '#' not in x: raise RuntimeError('unreadable answer')
        for l in x.splitlines():
            y=[z.strip() for z in l.split('\t')]
            try: float(y[0]); float(y[2]); o[y[0],y[1]]=y
            except (ValueError,IndexError): pass
    return list(o.values())
def deep(ra,de,rad=40):
    """for each candidate: summed Gaia light within 40 arcsec, as a G magnitude, and brightest neighbour"""
    out=[]
    for c in range(0,len(ra),40):
        q=' OR '.join(f"1=CONTAINS(POINT(ra,dec),CIRCLE({r:.5f},{d:.5f},{rad/3600:.5f}))" for r,d in zip(ra[c:c+40],de[c:c+40]))
        b=tap(f"SELECT ra,dec,phot_g_mean_mag,pmra,pmdec,phot_variable_flag FROM gaiadr3.gaia_source WHERE phot_g_mean_mag<18 AND ({q})")
        L=[l.split(',') for l in b.decode().splitlines()[1:]] if b else mirror(ra[c:c+40],de[c:c+40],rad); G=np.array([[float(l[0]),float(l[1]),float(l[2])] for l in L]).reshape(-1,3); u=uv(G[:,0],G[:,1]); V=[l[5] for l in L]
        for r,d in zip(ra[c:c+40],de[c:c+40]):
            s=np.linalg.norm(u-uv(r,d),axis=1)*AS; k=s<rad; f=(10**(-.4*G[k,2])).sum(); i=np.flatnonzero(k); var=[(float(s[q]),float(G[q,2])) for q in i if 'VARIABLE' in V[q] and 'NOT' not in V[q]]      # distance, magnitude
            out.append((-2.5*np.log10(f) if f>0 else 99.,round(s[k].min(),1) if k.any() else 99,var))
    return out
def skybot(ra,de,jd,obs,rs=600,tries=2):
    p=urllib.parse.urlencode({'-ep':f'{jd:.5f}','-ra':f'{ra:.5f}','-dec':f'{de:.5f}','-rs':rs,'-mime':'text','-output':'basic','-observer':obs,'-refsys':'EQJ2000','-objFilter':'101','-filter':0,'-from':'plate-pair-study'})
    fl=None
    for k in range(tries):                       # the service drops out now and then (Flag -1)
        try:
            a=urllib.request.urlopen('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?'+p,timeout=90); t=a.read().decode()
            if a.status==204 and not t: return []          # seen on 30 December 2026: 'nothing there' is an empty answer with status 204. Asteroids and comets only (101): with the planets (111) the service fails for 1949, and we compute planets ourselves
        except Exception as e: t=''
        fl=re.search(r'# Flag: *(-?\d+)',t)
        if fl and int(fl[1])==1: break
        time.sleep(10*(k+1))
    if not fl or int(fl[1])!=1: return 'ERR'
    rows=[[y.strip() for y in l.split('|')] for l in t.splitlines() if l and not l.startswith('#')]
    return sorted([(float(x[7]),x[1],float(x[5])) for x in rows if len(x)>7 and x[5] not in('','-')],key=lambda z:z[2])      # (distance arcsec, name, V), all of them (until version 6.5 only the three brightest)
def simbad(ra,de,r=45):
    q=f"SELECT main_id,otype_txt,DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{de}))*3600 d FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{r/3600})) ORDER BY d"
    try: return urllib.request.urlopen('https://simbad.cds.unistra.fr/simbad/sim-tap/sync?'+urllib.parse.urlencode(dict(request='doQuery',lang='adql',format='csv',query=q)),timeout=60).read().decode().splitlines()[1:4]
    except Exception as e: return ['ERR']
