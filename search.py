"""search.py LIST.csv N0 N1 : searches pairs. Writes sealed files only: res/NAME.bin (matches, shifts, open planted flashes) and plates/PLATE.bin (records for the other-night work).
Folders: HP_HOME results, HP_TMP scans in transit, HP_GAIA star list, HP_KEYS closed folder with result.key and the secret plan. Prints a pair name and 'done' or 'failed', nothing else."""
import sys,os,json,time,hashlib,io,contextlib,traceback,numpy as np,pandas as pd
from core import *
import trail2,polite,refit,seal,guard,likestar,shape_rule,gaiaall,gaiadeep,listcheck
from dl import fetch
import fcntl
@contextlib.contextmanager
def locked():
    with open(os.environ.get('HP_LOCK',D+'dl.lock'),'w') as lk: fcntl.flock(lk,fcntl.LOCK_EX); yield
KEYS=os.environ['HP_KEYS']; KR=seal.key(KEYS,'result.key')
def disk(ra,de,rad,z,p):
    """unit numbers -> place inside the common circle, uniform on the sky"""
    c=1-np.cos(np.radians(rad)); z=1-c*np.asarray(z); ph=2*np.pi*np.asarray(p); q=np.sqrt(1-z*z); k=uv(ra,de); e=np.cross([0,0,1.],k); e/=np.linalg.norm(e); n=np.cross(k,e); return z[:,None]*k+q[:,None]*(np.cos(ph)[:,None]*e+np.sin(ph)[:,None]*n)
def shared(r):
    """the time both shutters were open, as shares of each exposure counted from its middle (exposure times from the archive list; whole exposure if they are missing)"""
    d=[float(getattr(r,k,np.nan)) for k in('jd_A','jd_B','dur_A','dur_B')]
    if not np.isfinite(d).all(): return [(-.5,.5)]*2
    a=max(d[0]-d[2]/2880,d[1]-d[3]/2880); b=min(d[0]+d[2]/2880,d[1]+d[3]/2880); return [(float(np.clip((a-m)*1440/t,-.5,.5)),float(np.clip((b-m)*1440/t,-.5,.5))) for m,t in((d[0],d[2]),(d[1],d[3]))]
def hidden(name):
    """only copies (random names beginning with X) have an entry in the secret plan"""
    f=KEYS+'/hidden/plan.enc'
    return seal.get(f,seal.key(KEYS+'/hidden','hide.key'))[name] if name[0]=='X' else dict(flashes=[],avoid=[])
def tail_number(P,x):
    """trail2.py for one plate: are there straight faint tails beside its brightest stars? Saved only; nothing in the search or in the rules depends on it. The stars: brightest listed ones, none of similar brightness (to 1 magnitude fainter) within 6 widths; with the angle of local east there, in pixels"""
    try:
        m=np.flatnonzero(P['mt']&~P['ex']); k=P['ng'][m]; g=P['g']['g']; o=np.argsort(g[k],kind='stable'); m,k=m[o],k[o]; _,u=np.unique(k,return_index=True); u.sort(); m,k=m[u][:1500],k[u][:1500]; w=2.355*x['sb']; t=cKDTree(P['gu']); xy=[]; E=[]
        for i,j in zip(m,k):
            z=np.array(t.query_ball_point(P['gu'][j],6*w*P['px']/AS)); z=z[z!=j]
            if (g[z]<g[j]+1).any(): continue
            f=x['f'](P['gu'][j])
            if f is None: continue
            xy.append(P['s'][i,:2]); E.append(float(np.arctan2(f[1][0,1],f[1][0,0])))
            if len(xy)>=4*trail2.NB: break
        return trail2.plate(x['h'],xy,w,E)
    except Exception as e: return dict(error=type(e).__name__)          # a number for information never stops a search
def light_local(P,u,G,Q):
    """for open planted flashes: summed light of listed stars (to the end of the star list) within the radius, as a magnitude"""
    T=P.setdefault('_gt',None) or cKDTree(P['gu']); P['_gt']=T; return np.array([-2.5*np.log10((10**(-.4*P['g']['g'][T.query_ball_point(x,40*Q/AS)])).sum()+1e-9) for x in u])-G
def drawn(p,X,Y,bv,c0,CH,planted=(),rp=0.):
    """practice: chance matches of two unrelated spots. p: dict(seed, n). The sky of plate 2 is turned by 0.2 to 3 degrees, 1,000 random turns at a time, at most 25 times; matched by the same rule as the search. Only positions are turned: every spot keeps its own picture, and it is checked at its own true place on its own plate.
    Left out: spots that belong to a true match, spots within 3 match radii of a planted hidden flash (it may have been found on one plate only), matches with a local reason or a second image. Every spot is used once. Order drawn before anything is looked at -> [(source on A, source on B)], at most n"""
    import knock; g=np.random.default_rng(p['seed']); o=[]; uA,uB=set(),set(); t=match(X,Y,bv,c0); uA|={m[1] for m in t}; uB|={m[2] for m in t}
    for s,Z in((uA,X),(uB,Y)): [s.update(np.flatnonzero(np.linalg.norm(Z['u']-u,axis=1)*AS<rp).tolist()) for u in planted]
    GA,GB=knock.Plate(X),knock.Plate(Y); second=lambda P,Z,i: P.ask(Z['u'][i],float(Z['G'][i]))=='second image'
    for _ in range(25):
        if len(o)>=p['n']: break
        a=g.uniform(0,2*np.pi,1000); d=10800*np.sqrt(g.uniform(.0044,1.,1000)); ms=[m for m in match(X,Y,bv,c0,np.c_[d*np.cos(a),d*np.sin(a)]) if m[0]>0]
        for k in g.permutation(len(ms)):
            _,i,j=ms[k]
            if len(o)>=p['n']: break
            if i in uA or j in uB or CH.judge([ms[k]],X,Y,'local')[0] or second(GA,X,i) or second(GB,Y,j): continue
            uA.add(i); uB.add(j); o.append((int(i),int(j)))
    return o
def one(r):
    t0=time.time(); gaiaall.need(r.ra,r.de,r.rad); PL=(r.A,r.B); site=(r.site1,r.site2)
    for p in PL:
        with locked(): fetch(p)                      # one request to the archive at a time
        ext.run(p)
    yr=2000+(r.jd-2451545)/365.25; ks=gaiaall.slices(r.ra,r.de,r.rad); listcheck.lists(gaiaall.P,ks); g=gaia(r.ra,r.de,r.rad,yr); listcheck.field(g,r.ra,r.de,r.rad); A,B=[loadplate(p,g) for p in PL]; dp=max(A['depth'],B['depth'])>=11.7       # the star list must reach 1.5 magnitudes below the plate's depth; the short list ends at 13.2
    if dp: gaiadeep.fill(ks); listcheck.lists(gaiaall.P,ks,True); g=gaia(r.ra,r.de,r.rad,yr,True); A,B=[loadplate(p,g) for p in PL]
    for P in(A,B):          # our sky position of each plate, sealed; for sharing after the contest
        try: seal.put(refit.make(P,json.load(open(D+P['pid']+'.json')).get('metadata')),H+f"refit/{P['pid']}.bin",KR)
        except Exception as e: seal.put(refit.failed(P['pid'],'map not made: '+repr(e)[:200]),H+f"refit/{P['pid']}.bin",KR)          # never stops the search
    for P in(A,B): finish(P); listcheck.faint_end(g,P['depth'],P['GM'])
    if not min(A['depth'],B['depth'])>8: raise RuntimeError('no usable depth')
    lim=min(A['depth'],B['depth'])-CUT; Q=qgrid(max(A['q'],B['q'])); two=isinstance(r.site2,str) and r.site1!=r.site2; bv=base(r.jd,r.site1,r.site2) if two else None
    rng=np.random.default_rng(int(hashlib.sha256(('contest'+r.name).encode()).hexdigest()[:8],16)); trees=[cKDTree(P['u'][P['mt']&P['reg']]) for P in(A,B)]
    inA,inB=[(lambda U,t=t: t.query(U,6)[0][:,5]<np.radians(1.)) for t in trees]; sm=smax(two,Q); inside=lambda U: core_places(U,inA,inB,sm); U=disk(r.ra,r.de,r.rad,*rng.random((2,6000))); ins=inside(U); area=float(ins.mean()*2*np.pi*(1-np.cos(np.radians(r.rad)))*np.degrees(1)**2); U=U[ins]
    # planted flashes: open ones for the found share; hidden ones only in copies, from the secret plan
    F=[dict(shape=s,mag=float(rng.uniform(8,lim+.5)),pa=float(rng.uniform(0,np.pi)),gap=float(rng.uniform(1,4)),seed=int(rng.integers(2**62)),hid=False) for s,n in SHAPES.items() for _ in range(n)]
    if len(U)==0: raise RuntimeError('no usable common area')
    for f,u in zip(F,U[rng.integers(len(U),size=len(F))]): f['u']=u
    truth=[]
    H1=hidden(r.name); used=list(H1['avoid'])
    for f in H1['flashes']:
        w=disk(r.ra,r.de,r.rad,*np.array(f['place']).T); ok=inside(w)
        for x in used: ok&=np.linalg.norm(w-x,axis=1)*AS>30*RM0*Q          # never near a surviving candidate or another hidden flash
        ok=np.flatnonzero(ok)
        if len(ok): used.append(w[ok[0]]); F.append(dict(shape=f['shape'],mag=lim-2.2+1.9*f['v'],pa=f['pa'],gap=f['gap'],seed=f['seed'],hid=True,u=w[ok[0]])); truth.append({k:F[-1][k] for k in('shape','mag','u','gap')})
        else: truth.append(dict(shape=f['shape'],mag=lim-2.2+1.9*f['v'],u=None))
    part=shared(r); q=[prep(P['pid'],P,rng,uv(r.ra,r.de),part[i]) for i,P in enumerate((A,B))]; W=max(x['width'] for x in q); R2=[]; opt=({},{}); tn=[tail_number(P,x) for P,x in zip((A,B),q)]
    for n,(P,x) in enumerate(zip((A,B),q)):
        rows=[];who=[]
        for j,f in enumerate(F):
            tried,row,patch=inject(P,x,f['u'],f['mag'],f['shape'],W,f['pa'],f['gap'],np.random.default_rng([f['seed'],n])); f.setdefault('try',[]).append(bool(tried)); f.setdefault('why',[]).append('' if tried else x['why'])          # why it could not be put on this plate
            if row is not None: rows.append(row); who.append((j,patch))
        z=np.load(H+f"src/{P['pid']}.npz"); s=z['s']; ne=len(rows)
        if ne: ra,de=sky(P['pid'],np.array(rows)[:,:2],z['shape']); np.savez(H+f"src/{P['pid']}_p.npz",s=np.concatenate([s,rows]).astype(np.float32),ra=np.r_[z['ra'],ra],de=np.r_[z['de'],de],shape=z['shape'],rot=z['rot']); P2=loadplate(P['pid'],g,ne=ne,tag='_p')
        else: P2=loadplate(P['pid'],g)
        finish(P2); n0=len(s); P2['row']={j:n0+i for i,(j,_) in enumerate(who)}; keep=np.ones(len(P2['s']),bool); pt={}
        for i,(j,p) in enumerate(who):
            if F[j]['hid']: pt[n0+i]=p
            else: keep[n0+i]=False; opt[n][j]=p
        # for real sources close to a hidden flash the cut-out must show the flash too
        P2['sh']=shape_ok(P2,P2['s'],P2['Geq']); rec=record(P2,x['h'],site[n],r.obs,r.jd,pt,keep); rec['turn']=x['drift']['w']; rec['h']=max(map(abs,x['part'])); rec['core']=core_places(rec['u'],*((inA,inB) if n==0 else (inB,inA)),sm) if len(rec['u']) else np.zeros(0,bool); R2.append((P2,rec))
    (A2,X),(B2,Y)=R2; lim2=min(A2['depth'],B2['depth'])-CUT
    # how far each open planted flash gets
    got=[]
    o=[(j,f) for j,f in enumerate(F) if not f['hid']]
    for j,f in o:
        a,b=A2['row'].get(j),B2['row'].get(j); st=0; e=dict(shape=f['shape'],mag=f['mag'],tried=all(f['try']),why=tuple(f['why']),seen=(a is not None,b is not None))
        if a is not None and b is not None:
            P=((A2,a),(B2,b)); e['true']=f['u']; e['u']=A2['u'][a]; e['G']=(float(A2['Geq'][a]),float(B2['Geq'][b])); st=1; v=(B2['u'][b]-A2['u'][a])*AS; e['sep']=float(np.linalg.norm(v)); e['v']=v
            if all(p['Geq'][k]<p['depth']-CUT for p,k in P): st=2
            if st==2 and all(p['sh'][k] for p,k in P): st=3
            if st==3 and all(p['near'][k]>CLEAR0*Q for p,k in P): st=4
            if st==4 and bool(agree(X,Y,A2['u'][a],v,bv,Q)): st=5
            if st>=4: e['auto']=not any(glow(p['u'][k],p['Geq'][k],Q)[0] or displaced(p,p['u'][k],p['Geq'][k],RM0*Q)[0] or light_local(p,p['u'][[k]],p['Geq'][k],Q)[0]<EXC or np.linalg.norm(NU-p['u'][k],axis=1).min()*AS<40*Q for p,k in P)
            if st==5 and e['auto']: st=6
        e['stage']=st; got.append(e)
    CH=Checks(); c0=uv(r.ra,r.de); ms=match(X,Y,bv,c0,offsets(two,Q)); ms=[(*m,l) for m,l in zip(ms,CH.judge(ms,X,Y,'local'))]; real=[m[1:] for m in ms if m[0]==0]; sh=[m for m in ms if m[0]>0]      # shift number, source on A, source on B, reason
    # ordinary stars of the same plate beside every matched spot (true and shifted), for the viewers. HP_REFS=N, practice only: also for N other unlisted spots a plate and N found planted flashes of the open kind
    more=int(os.environ.get('HP_REFS','0')); CL=guard.closed(); more=0 if any(CL.get(p) in('new','never') for p in(r.A,r.B)) else more; rr=np.random.default_rng(int(hashlib.sha256(('neighbours'+r.name).encode()).hexdigest()[:8],16)); extra=[]
    chance=drawn(H1['chance'],X,Y,bv,c0,CH,[t['u'] for t in truth if t['u'] is not None],3*RM0*Q) if H1.get('chance') else []          # practice only: chance matches by the frozen rule of the practice
    for n,(P,rec,x) in enumerate(((A2,X,q[0]),(B2,Y,q[1]))): i={m[1+n] for m in ms}|{m[n] for m in chance}; rec['ref']={int(k):like(P,x,rec['u'][k],float(rec['G'][k])) for k in sorted(i)}
    for P,rec,x in((A2,X,q[0]),(B2,Y,q[1])):          # ordinary stars of this plate against their neighbours: the measure of way C, and NTEST more that no limit ever sees
        z=stars(P,x,c0,r.rad,lim2,shape_rule.NSTAR+shape_rule.NTEST,np.random.default_rng(int(hashlib.sha256(('stars'+P['pid']).encode()).hexdigest()[:8],16))); z=[likestar.against(im,like(P,x,u,G)) for u,G,im in z]; k=len(z)*shape_rule.NTEST//(shape_rule.NSTAR+shape_rule.NTEST); rec['cal'],rec['test_stars']=z[k:],z[:k]
    if more:          # numbers only, no pictures: a larger set of found open flashes
        z=[(e,A2['row'][j],B2['row'][j],j) for e,(j,f) in zip(got,o) if e['stage']==6]
        for k in rr.permutation(len(z))[:more]: e,a,b,j=z[k]; extra.append(dict(shape=e['shape'],mag=e['mag'],num=[likestar.against(cut(x['h'],*P['s'][s,:2],opt[n].get(j)),like(P,x,P['u'][s],float(P['Geq'][s]))) for n,(P,x,s) in enumerate(((A2,q[0],a),(B2,q[1],b)))]))
    # how much rarer chance matches are at a shift than at the true place: gaps around stars, edges, regions and place checks of both plates together
    ow,places=open_share(A2,B2,X['G'],Y['G'],U[rng.integers(len(U),size=5000)],c0,offsets(two,Q),Q,rng); places=places[:80]; pG=rng.choice(np.r_[X['G'],Y['G'],lim2-.8],len(places))
    R=dict(tail=tn,rule=RULE,drift=[x['drift'] for x in q],part=part,stars=[x['W'] for x in q],name=r.name,A=r.A,B=r.B,jd=r.jd,ov=r.ov,dur=(float(getattr(r,'dur_A',np.nan)),float(getattr(r,'dur_B',np.nan))),ra=r.ra,de=r.de,rad=r.rad,obs=r.obs,two=two,bv=bv,q=Q,px=(A['px'],B['px']),lim=lim2,depth=(A2['depth'],B2['depth']),scatter=(A2['Gsc'],B2['Gsc']),area=area,width=W,
        real=real,shift=sh,open_share=ow,places=places,placeG=pG,open=got,extra=extra,chance=chance,inside=U[:2000],secs=round(time.time()-t0))
    for z in(X,Y): seal.put(z,H+f"plates/{z['pid']}.bin",KR)
    seal.put(R,H+f'res/{r.name}.bin',KR)
    if r.name[0]=='X': seal.put(dict(lim=lim,truth=truth),KEYS+f'/hidden/{r.name}.bin',seal.key(KEYS+'/hidden','hide.key'))
def clean(r):
    for p in(r.A,r.B):          # run.py (HP_KEEP) deletes the plates itself, when no other pair needs them
        for f in(*(() if os.environ.get('HP_KEEP') else (D+p+'.fits.fz',D+p+'.json',D+p+'.fits.fz.part')),H+f'src/{p}.npz',H+f'src/{p}_p.npz'):
            if os.path.exists(f): os.remove(f)
def alone(name):
    """one search per pair: a lock with our process number, held until we end (the system frees it if we are killed). None: somebody else is at it"""
    f=open(H+f'pair_{name}.lock','a+')
    try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except OSError: return None
    f.truncate(0); f.write(str(os.getpid())); f.flush(); return f
def end_with_parent():
    """started by run.py (HP_PARENT): the system kills this search when run.py ends, however it ends, also while the search is frozen"""
    p=os.environ.get('HP_PARENT')
    if not p: return
    import ctypes,signal; ctypes.CDLL(None,use_errno=True).prctl(1,signal.SIGKILL)
    if os.getppid()!=int(p): os._exit(1)
def fresh(r):
    """a run that was killed may have left a half-written star table: a pair always starts from the scans"""
    for p in(r.A,r.B):
        for f in(H+f'src/{p}.npz',H+f'src/{p}_p.npz'):
            if os.path.exists(f): os.remove(f)
def reason(e):
    """why a pair was refused, for failed.txt: only for our own RuntimeErrors (depth, area, widths, star lists: texts about a plate or a list, never about a spot), one word, at most 120 characters. Every other error: its kind only; its full text is in the sealed file"""
    return ':'+'_'.join(str(e).split())[:120] if type(e) is RuntimeError and str(e) else ''
if __name__=='__main__':
    end_with_parent()
    for d in('res','plates','src','refit'): os.makedirs(H+d,exist_ok=True)
    L=pd.read_csv(sys.argv[1],dtype={'obs':str}).iloc[int(sys.argv[2]):int(sys.argv[3])]; ft=H+'failed.txt'
    for r in L.itertuples(index=False):
        if os.path.exists(H+f'res/{r.name}.bin'): continue
        mine=alone(r.name)
        if mine is None: print(r.name,'is being searched by another process',flush=True); sys.exit(76)
        if os.path.exists(H+f'res/{r.name}.bin'): continue
        if os.path.exists(ft) and sum(l.split()[1]==r.name for l in open(ft))>=3: continue      # dropped after three failures
        fresh(r)
        t0=time.time(); err=''
        try:
            with contextlib.redirect_stdout(io.StringIO()): one(r)
            print(r.name,'done',flush=True)
        except polite.Busy: print('stopped: the archive asks for quiet (archive_429.log)',flush=True); clean(r); sys.exit(75)          # not a failure of this pair
        except (Exception,SystemExit) as e:
            err=type(e).__name__; print(r.name,'failed',flush=True); open(ft,'a').write(f'{time.time():.0f} {r.name} {type(e).__name__}{reason(e)}\n'); seal.put(traceback.format_exc(),H+f'failed_{r.name}.bin',KR)
        finally:          # the only open log: time, pair, seconds, bytes, kind of error. Nothing about spots, matches or pictures
            size=sum(os.path.getsize(D+p+'.fits.fz') for p in(r.A,r.B) if os.path.exists(D+p+'.fits.fz')); open(H+'runlog.csv','a').write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())},{r.name},{time.time()-t0:.0f},{size},{err}\n")
            for p in(r.A,r.B):
                if err and not os.path.exists(H+f'refit/{p}.bin'): seal.put(refit.failed(p,err),H+f'refit/{p}.bin',KR)
            clean(r)
