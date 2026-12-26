"""prefetch.py LIST.csv : star list (G < 13.2) for all pairs of a list by Gaia's asynchronous service, faster than the one-by-one way in gaiaall.py; same files. Used before a run."""
import sys,os,io,time,urllib.request,urllib.parse,numpy as np,pandas as pd,gaiaall
U='https://gea.esac.esa.int/tap-server/tap/async'; n=2**59//8; P=gaiaall.P
def job(a,b):
    q=f"SELECT ra,dec,phot_g_mean_mag,bp_rp,pmra,pmdec FROM gaiadr3.gaia_source WHERE phot_g_mean_mag<13.2 AND source_id>={a*n} AND source_id<{b*n}"
    r=urllib.request.urlopen(U,urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',PHASE='RUN',MAXREC=3000000,QUERY=q)).encode(),timeout=120); u=r.geturl()
    for _ in range(200):
        time.sleep(4); ph=urllib.request.urlopen(u+'/phase',timeout=60).read().decode().strip()
        if ph=='COMPLETED': return urllib.request.urlopen(u+'/results/result',timeout=600).read()
        if ph in('ERROR','ABORTED'): break
    raise RuntimeError(ph)
L=pd.read_csv(sys.argv[1]); need=list(dict.fromkeys(k for r in L.itertuples() for k in gaiaall.slices(r.ra,r.de,r.rad)))
for k in [k for k in need if not os.path.exists(f'{P}/{k:03d}.npy')]:
    for tr in range(5):
        try: b=job(k,k+1); break
        except Exception as e: print(k,'again',repr(e)[:80],flush=True); time.sleep(20)
    else: continue
    a=np.genfromtxt(io.BytesIO(b),delimiter=',',skip_header=1,filling_values=np.nan).reshape(-1,6); o=np.zeros(len(a),dtype=[('ra','f8'),('de','f8'),('g','f4'),('c','f4'),('pr','f4'),('pd','f4')])
    if len(a)>=2999999 or len(a)==50000: raise SystemExit('row limit')
    for i,c in enumerate(o.dtype.names): o[c]=a[:,i]
    np.save(f'{P}/{k:03d}.tmp.npy',o); os.replace(f'{P}/{k:03d}.tmp.npy',f'{P}/{k:03d}.npy'); print(k,len(o),flush=True)
