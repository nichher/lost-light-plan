"""false_seen.py OUT.csv N : false-seen rate per archive plate, at the places of planted flashes (that passed all checks) and at both halves of shifted matches: places where nothing real is known.
Every plate is asked by the same function as in the search (cutouts.one). From the same picture 40 more empty places around are asked too. One request at a time; stops after two stalls."""
import sys,csv,glob,hashlib,time,seal,gaiaall,gaiadeep,cutouts as c; from core import *
k=seal.key(os.environ['HP_KEYS'],'result.key'); rng=np.random.default_rng(int(sys.argv[3]) if len(sys.argv)>3 else 12); stall=0; used=set()
for turn in range(int(sys.argv[2])):
    F=sorted(glob.glob(H+'res/T*.bin')); R=seal.get(F[turn%len(F)],k); X,Y=[seal.get(H+f"plates/{R[p]}.bin",k) for p in'AB']
    if turn%2: E=[('planted',e['u'],max(e['G'])) for e in R['open'] if e['stage']==6]
    else: E=[('shifted',z['u'][i],float(z['G'][i])) for m in R['shift'] if m[3]=='' for z,i in((X,m[1]),(Y,m[2]))]
    if not E: E=[('planted',e['u'],max(e['G'])) for e in R['open'] if e['stage']==6]
    if not E: continue
    kind,u,G=E[rng.integers(len(E))]; u=np.asarray(u,float); ra,de=map(float,inv(u)); Q=R['q']; jd=R['jd']; dp=G+3>13.2
    try: gaiaall.need(ra,de,2.); dp and gaiadeep.fill(gaiaall.slices(ra,de,2.1)); st=gaia(ra,de,2.1,1950.,dp)
    except Exception: continue
    ks=[i for i in c.candidates(u,G,jd,{}) if (c.T.pid.iloc[i],round(ra,2)) not in used]
    if not ks: continue
    r=c.T.iloc[ks[rng.integers(len(ks))]]; used.add((r.pid,round(ra,2))); seen=[]; t=time.time()
    try: v=c.one(r,u,ra,de,G,Q,st,{},seen)
    except c.Stall: print("two stalls: stop",flush=True); break
    dt=time.time()-t
    if seen and seen[0][2] is None:
        stall+=1; print('stall',stall,flush=True)
        if stall>=2: break
        time.sleep(300); continue
    n=s=0
    if v is not None and seen:
        im=seen[0][2]; su=uv(st['ra'],st['de']); T=cKDTree(su); e=np.array([-np.sin(np.radians(ra)),np.cos(np.radians(ra)),0]); nn=np.cross(u,e)
        for _ in range(40):
            at=rng.uniform(-480,480,2); p=u+(at[0]*e+at[1]*nn)/AS; p/=np.linalg.norm(p); j=T.query_ball_point(p,CLEAR0*Q/AS)
            if len(j) and (st['g'][j]<G+1.5).any() or glow(p,G,Q)[0] or np.linalg.norm(NU-p,axis=1).min()*AS<60*Q: continue
            w=c.look(im,ra,de,G,Q,r.px,st,tuple(at))
            if w is None: break
            n+=1; s+=w
    with open(sys.argv[1],'a') as f: csv.writer(f,lineterminator='\n').writerow([R['name'],kind,int(R['two']),round(G,2),r.pid,'' if v is None else int(v),n,s,round(dt,1)])
