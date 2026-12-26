"""chance_show.py OUT.csv : how often does one other night show 'something of like brightness' at a place where the sky is empty? Archive cut-outs of fields seen before; many empty places in every cut-out.
Empty: no listed star (to 14.5) within 45 arcsec (scaled) that is less than 1.5 magnitudes fainter than the asked brightness, and no galaxy or bright star near."""
import sys,csv,hashlib,gaiaall,gaiadeep,cutouts as c; from core import *
F=[('T018',11.337,38.864,2433239.6,1.,(10.5,11.5)),('T039',150.691,-.214,2432241.4,1.25,(10.5,11.5)),('T081',326.6,-59.5,2432053.5,1.25,(10.,11.)),('T033',134.489,54.5,2433684.8,2.5,(8.5,9.5)),('T074',194.,48.,2433625.9,2.5,(8.5,9.5)),('T001',29.477,-6.919,2433625.7,2.,(8.5,9.5))]; rng=np.random.default_rng(9); out=csv.writer(open(sys.argv[1],'a'),lineterminator='\n')
for turn in range(18):
    for n,ra,de,jd,Q,Gs in F:
        a,b=ra+rng.uniform(-3,3)/np.cos(np.radians(de)),de+rng.uniform(-3,3); a%=360; u=uv(a,b)
        try: gaiaall.need(a,b,1.); gaiadeep.fill(gaiaall.slices(a,b,1.)); st=gaia(a,b,1.,1950.,True)
        except Exception: continue
        k=c.candidates(u,max(Gs),jd,{}); k=sorted(k,key=lambda i:hashlib.sha256(c.T.pid.iloc[i].encode()).hexdigest())[turn]; r=c.T.iloc[k]; im=c.ask(r.pid,r.sol,a,b); time.sleep(1)
        if im is None: continue
        su=uv(st['ra'],st['de']); T=cKDTree(su); e=np.array([-np.sin(np.radians(a)),np.cos(np.radians(a)),0]); nn=np.cross(u,e)
        for G in Gs:
            used=shown=0
            for _ in range(40):
                at=rng.uniform(-480,480,2); p=u+(at[0]*e+at[1]*nn)/AS; p/=np.linalg.norm(p); j=T.query_ball_point(p,CLEAR0*Q/AS)
                if len(j) and (st['g'][j]<G+1.5).any() or glow(p,G,Q)[0] or np.linalg.norm(NU-p,axis=1).min()*AS<60*Q: continue
                v=c.look(im,a,b,G,Q,r.px,st,tuple(at))
                if v is None: break
                used+=1; shown+=v
            out.writerow([n,r.pid,G,used,shown])
