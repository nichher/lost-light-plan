"""test_realfile.py : the search on REAL FILES. Everything else was tried on arrays in memory or on saved results; that is how a fault in a test for trailed stars (since dropped) stayed unseen until 25 December (it worked on arrays, not on an opened scan).
1. trail2.py (number for tails) and tails.py (picture for the survivor question) on a small tile-compressed FITS file (as Harvard's scans): same answer as on the array, and tails are seen.
2. search.one() from the file to the sealed result on two invented plates, written as tile-compressed FITS with an archive record beside them. Only the network is replaced: the fetch, the star list (invented) and its count check. All 550 planted flashes and 30 invented 'real' flashes go through every step. Then: result there, spots in shuffled order, numbers for tails there, the flash found on both.
It does not replace the run on one used pair (rule part 9): invented plates are kinder than real ones. No request to anybody. About 3 to 6 minutes, 1.5 GB"""
import os,sys,json,gzip,base64,tempfile,shutil,types,time,numpy as np
D=tempfile.mkdtemp(prefix='rf',dir=os.environ.get('TMPDIR','/tmp'))+'/'; C=os.path.dirname(os.path.abspath(__file__))+'/'; [os.makedirs(D+x) for x in('h/src','h/res','h/plates','h/refit','t','g')]; os.makedirs(D+'k',mode=0o700); shutil.copy(C+'ngc_s.csv',D+'h/'); os.environ.update(HP_HOME=D+'h/',HP_TMP=D+'t/',HP_GAIA=D+'g',HP_KEYS=D+'k',HP_KEEP='1',HP_LOCK=D+'lock'); sys.path.insert(0,C); sys.dont_write_bytecode=True
from astropy.io import fits; from astropy.wcs import WCS
def write(f,a): fits.HDUList([fits.PrimaryHDU(),fits.CompImageHDU(a,compression_type='RICE_1')]).writeto(f,overwrite=True)
try:
    import trail2,tails
    g=np.random.default_rng(2); N=2600; yy,xx=np.mgrid[-24:25,-24:25].astype(float)
    def small(tail):
        a=g.normal(3000,30,(N,N)); xy=[]
        for n,(x,y) in enumerate(g.permutation([(x,y) for y in range(150,N-150,200) for x in range(150,N-150,200)])[:80]):
            f=10**(-.02*n); a[y-24:y+25,x-24:x+25]+=3000*f*np.exp(-.5*(xx**2+yy**2)/3.**2); a[y-1:y+3,x:x+75]+=tail*f; xy.append((x+.2,y-.3))
        return np.clip(a,1,32000).astype(np.int16),xy
    for tail in(0,90):
        a,xy=small(tail); write(D+'s.fits.fz',a); h=fits.open(D+'s.fits.fz')[1]; assert type(h).__name__=='CompImageHDU'; p,q=trail2.plate(h,xy,7.),trail2.plate(a,xy,7.); assert p==q and p['stars']>=40,(p,q); assert (p['line']>.25 and p['dir'] in(0.,5.,355.))==bool(tail),p; print(f"trail2.py, plate {'with' if tail else 'without'} tails: file and array agree, LINE {p['line']:.2f}, STACK {p['stack']:.1f}, stars {p['stars']}")
        P,Q=np.asarray(tails.picture(h,*xy[0],15.)),np.asarray(tails.picture(a,*xy[0],15.)); assert (P==Q).all() and P.shape[1]==2*P.shape[0]+12
    # ---- two whole plates
    import search as S,seal; from pair import uv,inv
    NX=5200; RA,DE=150.,-20.; rad=5.; n=75000; cap=1-np.cos(np.radians(7.5)); z=1-cap*g.random(n); ph=2*np.pi*g.random(n); q=np.sqrt(1-z*z); c0=uv(RA,DE); e=np.cross([0,0,1.],c0); e/=np.linalg.norm(e); no=np.cross(c0,e); U=z[:,None]*c0+q[:,None]*(np.cos(ph)[:,None]*e+np.sin(ph)[:,None]*no); ra,de=inv(U)
    G=np.zeros(n,dtype=[('ra','f8'),('de','f8'),('g','f4'),('c','f4'),('pr','f4'),('pd','f4')]); G['ra'],G['de'],G['c']=ra,de,1.; G['g']=13.2+np.log10(g.random(n)*(1-10**(-.42*7.2))+10**(-.42*7.2))/.42; G=np.sort(G,order='g')
    FL=[uv(RA+a,DE+b) for a,b in np.random.default_rng(8).uniform(-3.2,3.2,(30,2))]          # 30 flashes on both plates, in no list
    def plate(pid,px,turn,seed):
        r=np.random.default_rng(seed); t=np.radians(turn); s=px/3600; H=fits.Header(); H.update({'CTYPE1':'RA---TPV','CTYPE2':'DEC--TPV','CUNIT1':'deg','CUNIT2':'deg','CRVAL1':RA,'CRVAL2':DE,'CRPIX1':NX/2,'CRPIX2':NX/2,'CD1_1':-s*np.cos(t),'CD1_2':s*np.sin(t),'CD2_1':s*np.sin(t),'CD2_2':s*np.cos(t),'PV1_1':1.,'PV2_1':1.}); W=WCS(H); f=inv(np.array(FL)); one=r.uniform(-4,4,(200,2)); X,Y=W.all_world2pix(np.r_[G['ra'],f[0],RA+one[:,0]],np.r_[G['de'],f[1],DE+one[:,1]],0); assert ((X>0)&(X<NX)&(Y>0)&(Y<NX)).sum()>5000; m=np.r_[G['g'],np.linspace(9.6,10.6,len(FL)),r.uniform(9.6,10.6,200)]          # the last 200: spots on this plate only
        L=np.zeros((NX,NX),np.float32); y0,x0=np.mgrid[-20:21,-20:21].astype(float)
        for x,y,mm in zip(X,Y,m):
            if not(22<x<NX-23 and 22<y<NX-23): continue
            i,j=int(round(x)),int(round(y)); s1,s2=2.5,2.2; L[j-20:j+21,i-20:i+21]+=10**(-.4*(mm+r.normal(0,.05)-11.6))*260*np.exp(-.5*(((x0-(x-i))/s1)**2+((y0-(y-j))/s2)**2))
        a=20000*(1-np.exp(-L/20000)); del L; a+=2500; a+=r.normal(0,55,a.shape).astype(np.float32); write(D+f't/{pid}.fits.fz',np.clip(a,1,32000).astype(np.int16)); json.dump(dict(metadata=dict(astrometry=dict(b01HeaderGz=base64.b64encode(gzip.compress(H.tostring(sep='\n').encode())).decode(),rotationDelta=0))),open(D+f't/{pid}.json','w'))
    plate('am99998',6.4,0.,1); plate('ax99999',7.1,3.,2); print('two invented plates written:',[round(os.path.getsize(D+f't/{p}.fits.fz')/1e6) for p in('am99998','ax99999')],'MB',flush=True)
    if os.environ.get('RF_KEEP'): [shutil.move(D+'t/'+f,os.environ['RF_KEEP']) for f in os.listdir(D+'t')]; np.save(os.environ['RF_KEEP']+'/stars.npy',G); sys.exit()          # test_gate.py wants only the plates and their star list
    S.fetch=lambda p: None; S.gaiaall.need=lambda *a: None; S.listcheck.lists=lambda *a,**k: None; S.gaiadeep.fill=lambda *a: None; S.gaia=lambda ra,de,rad,yr,deep=False: G[uv(G['ra'],G['de'])@uv(ra,de)>np.cos(np.radians(rad))].copy()
    import urllib.request
    def no(*a,**k): raise SystemExit('the test asked the network')
    urllib.request.urlopen=no; r=types.SimpleNamespace(name='T999',A='am99998',B='ax99999',ra=RA,de=DE,rad=rad,jd=2433000.4,ov=60.,obs='074',site1='Bloemfontein',site2='Bloemfontein',jd_A=2433000.4,jd_B=2433000.402,dur_A=60.,dur_B=70.); t0=time.time(); S.one(r); K=seal.key(D+'k','result.key'); R=seal.get(D+'h/res/T999.bin',K); P=[seal.get(D+f'h/plates/{R[x]}.bin',K) for x in 'AB']
    print(f"search.one() from the files: {time.time()-t0:.0f} s; depth {R['depth'][0]:.2f} {R['depth'][1]:.2f}; area {R['area']:.0f} sq. deg.; spots without a star {len(P[0]['u'])} {len(P[1]['u'])}; numbers for tails {[(round(x.get('stack',-1),1),round(x.get('line',-1),2),x.get('stars')) for x in R['tail']]}")
    assert len(R['tail'])==2 and all(x.get('stars',0)>=20 and x['line']<.3 for x in R['tail']),R['tail']
    hit=[any(np.linalg.norm(P[0]['u'][m[0]]-f)*S.AS<40 and np.linalg.norm(P[1]['u'][m[1]]-f)*S.AS<40 for m in R['real']) for f in FL]; assert np.mean(hit)>=.5,hit
    ok={s:np.mean([e['stage']==6 for e in R['open'] if e['shape']==s and e['mag']<R['lim']-.3]) for s in 'SMUF'}; print(f'{len(FL)} flashes in no list: {sum(hit)} matched on both plates (the others lie beside a star); open planted flashes that get through:',{k:round(float(v),2) for k,v in ok.items()}); assert min(ok.values())>.2
    for p in P: assert len(p['img'])==len(p['u'])==len(p['xy']) and p['cal'] and p['test_stars']
    big=max(P,key=lambda p:len(p['u'])); y=big['xy'][:,1]; assert len(y)>=12 and not (np.diff(y//1200)>=0).all(),'spots stand in the order in which the plate was read: the shuffle does not work'
    print('spots are shuffled before they are stored: ok'); print('ALL OK')
finally: shutil.rmtree(D)
