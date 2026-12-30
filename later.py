"""Steps after the search. later.py LIST.csv STEP , in this order (nothing but progress is printed before `tally`):
  nights    is there an image at this place on other nights? First from our own plates (no request); same rule for real and shifted matches, open planted flashes and random places
  lookups   Gaia, SkyBoT (asteroids, comets), planets, VSX for what is left, same for all; repeat until 0 lookups fail
  view      blind viewing set: view/*.png, view/answers.csv, with ALL true and shifted matches still left; the key goes to the closed folder, its SHA-256 is printed
  basis     reads the answers, before the archive and before the main round: basis.csv (pairs that count, with their measured area, hours, limit, exposure time; nothing about finds) and zones.enc (places of all true matches that both viewers passed). Prints both hashes, to be posted with the hash of the answers
  archive   reads the answers (prints their SHA-256 first). Completes the nights with cut-outs from the archive (at least 10 usable nights, 3 of them within 30 days if they exist) for all real matches that
            passed both viewers. Shifted matches of shifts with 3 or more pairs go there too, all of them or (more than 500) none. What does not go there counts as a hit (safe side).
            One request at a time; after two stalls it saves and stops; start it again at least 6 hours later
  tally     -> tally.bin
  extra     before the word 'found': all nights for every surviving true match; the ones that show there leave Never -> extra.bin
  copies    nights and lookups for the planted copies (folder HP_COPIES/NAME/), makes view2/ ; run after `hide.py copies` and the copy runs
  copies2   reads the second answers, then the archive nights for the copies
  tally2    opens the secret plan -> tally2.bin
Before all this, for the real list:
  fixn      later.py run_order.csv fixn RUNSTART : fixes N (settings.py) from file names only. Every other step refuses to run before
Then summary.py."""
import sys,os,json,csv,hashlib,secrets,functools,numpy as np,pandas as pd
from core import *
import seal,cutouts,settings,guard,datetime,knock,horizons,eight
KEYS=os.environ['HP_KEYS']; KR=seal.key(KEYS,'result.key'); L=pd.read_csv(sys.argv[1],dtype={'obs':str}); step=sys.argv[2]
if '--jpl' in sys.argv:                 # fixed rule: only if SkyBoT has not answered for 24 hours; run aster.py first, which makes the table
    import core,glob; from scipy.interpolate import CubicSpline; z=np.load(sorted(glob.glob(H+'aster_*.npz'))[0]); core.JPL=(CubicSpline(z['jd'],z['u'],axis=1),z['jd'],z['V'],z['name'])
HC=os.environ.get('HP_COPIES',H+'copies').rstrip('/')+'/'
MAXIMG=settings.MAXIMG; NREP=10; FEW=599; MAXARC=500; KEEP=3; NFILL=60;               # largest viewing set; pictures shown twice to each viewer; pictures of ordinary unlisted spots mixed in
done=[r for r in L.itertuples(index=False) if os.path.exists(H+f'res/{r.name}.bin')]
CL=guard.closed(); PLAN=any(CL.get(p) in('new','never') for r in L.itertuples() for p in(r.A,r.B)); NF=H+'N_fixed.txt'          # the real list: nothing may be looked at before N is fixed
if PLAN:
    if os.path.exists(NF): NFIX=int(open(NF).read().split()[0]); keep=set(L.name[:NFIX]); done=[r for r in done if r.name in keep]
    elif step not in('fixn','none'): sys.exit('N is not fixed yet: run `later.py LIST fixn` first. Nobody looks at any result before that')
if step=='fixn':
    # later.py run_order.csv fixn RUNSTART : N = pairs tried in unbroken order (a pair given up after three tries counts as tried). Reads only file names, never a result
    if list(L.name)!=[r['name'] for r in settings.pairs()]: sys.exit('this is not the list of the plan')
    if os.path.exists(NF): sys.exit('N is fixed already: '+open(NF).read())
    if PLAN and guard.posted() and sys.argv[3]!=guard.start(): sys.exit('the freeze entry says that the run started on '+guard.start())
    f=H+'failed.txt'; t=[l.split()[1] for l in open(f)] if os.path.exists(f) else []; n=settings.count({r.name for r in done},{x for x in t if t.count(x)>=3}); now=datetime.datetime.now(datetime.timezone.utc); last=datetime.datetime.strptime(sys.argv[3],'%Y-%m-%d').replace(tzinfo=datetime.timezone.utc)+datetime.timedelta(days=settings.LASTDAY+1)
    if n<settings.GOAL and now<last: sys.exit(f'{n} pairs tried in order; the goal is {settings.GOAL} and the last search day is not over. N stays open')
    if n<settings.BASE: sys.exit(f'only {n} pairs tried in order, fewer than {settings.BASE}: under this plan there is no result, neither found nor ruled out')
    open(NF,'w').write(f'{n} pairs count, fixed {now:%Y-%m-%dT%H:%M:%SZ}\n'); print(open(NF).read().strip(),'(post this line before viewing)')
@functools.lru_cache(80)
def plate(p):
    """'PLATE' of the main search, or 'COPY/PLATE' of a planted copy"""
    c,_,q=p.rpartition('/'); return seal.get((HC+c+'/' if c else H)+f'plates/{q}.bin',KR)
def result(n): return seal.get(H+f'res/{n}.bin',KR)
NNEED,NMAXN,NMONTH=10,20,3      # usable nights needed; most own nights used (nearest in time); nights within 30 days asked for
class Night:
    """other nights from our own plates: more than 3 days away (core.DTN), one plate per night, nearest in time first, up to 20. A plate is usable at a place if it covers it, reaches the brightness and has a working
    sky solution there. A night shows the object if it has a source within the match radius and within 1.5 magnitudes"""
    def __init__(s):
        s.p=[(p,r.jd,r.rad,uv(r.ra,r.de)) for r in done for p in(r.A,r.B)]; s.t=functools.lru_cache(80)(lambda p:cKDTree(plate(p)['allu'].astype(float))); s.c={}
    def ask(s,u,G,jd,Q,cap=20):
        """-> {day: shown?}"""
        o={}
        for p,t,rad,c in sorted((x for x in s.p if abs(x[1]-jd)>DTN),key=lambda x:(abs(x[1]-jd),x[0])):
            if len(o)>=cap: break
            if u@c<np.cos(np.radians(rad)) or any(abs(t-d)<.6 for d in o): continue
            z=plate(p)
            if z['depth']-CUT<G or len(z['allu'])<6 or s.t(p).query(u,6)[0][-1]>np.radians(1.): continue
            i=np.array(s.t(p).query_ball_point(u,RM0*max(Q,z['q'])/AS),int); o[t]=bool(len(i) and (abs(z['allG'][i]-G)<1.5).any())
        return o
    def half(s,p,i,Q):
        if (p,i,Q) not in s.c: r=plate(p); s.c[p,i,Q]=s.ask(r['u'][i],float(r['G'][i]),r['jd'],Q)
        return s.c[p,i,Q]
def verdict(a,b,more=True):
    """a, b: nights of the two halves. NEVER, ONCE, 'permanent' (two or more nights show it), 'open' (fewer than 10 usable nights so far)"""
    s=[d for d,x in a.items() if x]; s+=[d for d,x in b.items() if x and not any(abs(d-e)<.6 for e in s)]; n=min(len(a),len(b))
    return 'permanent' if len(s)>1 else 'open' if n<NNEED else 'ONCE' if s else 'NEVER'
@functools.lru_cache(80)
def ghost(p): return knock.Plate(plate(p))
SECOND={}
def second(p,i):
    """second image of a bright star? Asked on one plate alone, see knock.py: 'second image', 'no repeat', 'no star near', 'untested'"""
    if (p,i) not in SECOND: r=plate(p); SECOND[p,i]=ghost(p).ask(r['u'][i],float(r['G'][i]))
    return SECOND[p,i]
def first(N,M,p,q):
    """M: [(shift, i, j, reason)] -> [shift, i, j, verdict, lookup result, nights of i, nights of j] for those without a local reason. A match with a second image on either plate is out here, true, shifted or planted alike"""
    Q=max(plate(p)['q'],plate(q)['q']); o=[]
    for k,a,b,l in M:
        if not l and 'second image' not in(second(p,a),second(q,b)): x,y=dict(N.half(p,a,Q)),dict(N.half(q,b,Q)); o.append([k,a,b,verdict(x,y),None,x,y])
    return o
KSEEN=2      # step 'extra': a survivor leaves Never when this many of all its nights show something there (see extra_sim.py)
ALIVE=('NEVER','ONCE','open')
def archive(p,q,m,log):
    """completes the nights of one match from the archive"""
    Q=max(plate(p)['q'],plate(q)['q']); seen=[]
    for x,i,n in((p,m[1],m[5]),(q,m[2],m[6])):
        r=plate(x); cutouts.complete(r['u'][i],float(r['G'][i]),r['jd'],Q,n,NNEED,NMONTH,log,seen)
        m[3]=verdict(m[5],m[6])
        if m[3]=='permanent': return
    if m[3]=='open': m[3]='undecided'
def lookups(sets,CH):
    """sets: [(p, q, matches)]; fills the last field of matches that are absent on other nights: '' = nothing explains it"""
    want={}
    for p,q,M in sets:
        z=[m[1:3] for m in M if m[3] in ALIVE and m[4] in(None,'?')]
        want.update(wanted(z,proxy(p),proxy(q)))
    CH.bulk(want); bad=0
    for p,q,M in sets:
        z=[m for m in M if m[3] in ALIVE and m[4] in(None,'?')]
        for m,l in zip(z,CH.judge([m[1:3] for m in z],proxy(p),proxy(q),'remote')): m[4]=l; bad+=l=='?'
    return bad
@functools.lru_cache(80)
def proxy(p): return dict(plate(p),pid=p)
live=lambda M:[m for m in M if m[3] in ALIVE and m[4]=='']
def halves(o,M): return {h for m in live(M) for h in((o['A'],m[1]),(o['B'],m[2]))}
RSEE=11                      # only this many scan pixels around the middle are shown, the same for every kind; the rest is grey, so that the two halves of a pair cannot be told by their surroundings
yy,xx=np.mgrid[-30:31,-30:31]; SEE=np.hypot(xx,yy)<=RSEE
def view_of(a):
    """what the viewer gets to see of one 61 x 61 cut-out: brightness scale from the shown part only"""
    a=a.astype(float); v=a[SEE]; sky=np.percentile(v,20); hi=np.percentile(v,99.5); g=np.clip((a-sky+.15*(hi-sky))/(1.15*(hi-sky)+1e-9)*255,0,255); g[~SEE]=60; return g[30-RSEE-2:30+RSEE+3,30-RSEE-2:30+RSEE+3]
def pictures(S,fill,folder,keyfile):
    """one plate per picture, random turn and mirror, random name. S: set of (plate, source). Pictures of the first plates of all pairs go to one viewer, those of the second plates to another one
    (two people, or two fresh AI sessions): nobody sees both halves of any match, true or shifted"""
    from PIL import Image
    if os.path.exists(KEYS+'/'+keyfile): sys.exit('a viewing set exists already')
    V=H+folder+'/'; [os.makedirs(V+x,mode=0o700,exist_ok=True) for x in('first','second')]; one={x.A for x in done}; S=sorted(S|fill); secrets.SystemRandom().shuffle(S); K={}
    S+=[x for w in(True,False) for x in [x for x in S if (x[0].rpartition('/')[2] in one)==w][:NREP]]; secrets.SystemRandom().shuffle(S)          # some pictures come twice, turned differently
    for p,i in S:
        a=view_of(plate(p)['img'][i]); a=np.rot90(a,secrets.randbelow(4)); a=a[::-1] if secrets.randbelow(2) else a; n=('first/' if p.rpartition('/')[2] in one else 'second/')+secrets.token_hex(16); K[n]=(p,int(i))
        Image.fromarray(a.astype(np.uint8)).resize((300,300),0).save(V+n+'.png'); os.utime(V+n+'.png',(0,0))
    csv.writer(open(V+'answers.csv','w'),lineterminator='\n').writerows([('image','answer')]+[(n,'') for n in sorted(K)]); salt=secrets.token_hex(32); seal.put(dict(salt=salt,key=K,fill=sorted(fill)),KEYS+'/'+keyfile,seal.key(KEYS,'view.key'))
    print('images to view:',len(K),'(first viewer',sum(n[0]=='f' for n in K),', second viewer',sum(n[0]=='s' for n in K),') SHA-256 of the closed key:',hashlib.sha256(json.dumps([salt,sorted((n,p,i) for n,(p,i) in K.items())]).encode()).hexdigest())
def filler(n,S=()):
    """ordinary unlisted spots, matched one by one in brightness above the plate limit, size and length to the spots in S (or to random ones if S is small)"""
    r=secrets.SystemRandom(); pl=[p for x in done for p in(x.A,x.B)]; f=lambda p,i:(lambda z:np.array([(z['depth']-float(z['G'][i]))/.7,(float(z['r50'][i])-1)/.35,(float(z['el'][i])-1)/.4]))(plate(p)); pool=[]
    for p in r.sample(pl,min(len(pl),60)):
        k=len(plate(p)['u']); pool+=[(p,i) for i in r.sample(range(k),min(k,40)) if (p,i) not in S]
    F=np.array([f(*x) for x in pool]); o=set(); S=list(S); r.shuffle(S)
    for j in range(n):
        if len(o)==len(pool): break
        t=f(*S[j%len(S)]) if len(S)>=5 else F[r.randrange(len(pool))]; k=next(k for k in np.argsort(((F-t)**2).sum(1)) if pool[k] not in o); o.add(pool[k])
    return o
RAW={}
def answers(folder,keyfile):
    f=H+folder+'/answers.csv'; an={x['image']:x['answer'].strip().lower() for x in csv.DictReader(open(f))}; bad=[n for n,x in an.items() if x not in('yes','no')]
    if bad: sys.exit(f'{len(bad)} answers missing; nothing was opened')
    h=hashlib.sha256(open(f,'rb').read()).hexdigest(); s=H+folder+'/answers_sha256.txt'          # the hash is written before any key is opened, and never replaced
    if os.path.exists(s) and open(s).read().split()[0]!=h: sys.exit('the answers were changed after they were hashed')
    open(s,'w').write(h+'  answers.csv\n'); print('SHA-256 of the answers',h); Z=seal.get(KEYS+'/'+keyfile,seal.key(KEYS,'view.key')); key,fl,o=Z['key'],set(Z['fill']),{}
    for n,x in an.items(): o.setdefault(key[n],[]).append((n[0],x=='yes'))
    VW={w:dict(ordinary=[x for k,v in o.items() for v0,x in v if v0==w and k in fl],twice=[v[0][1]==v[1][1] for v in o.values() if len(v)>1 and v[0][0]==w]) for w in 'fs'}
    RAW[folder]={k:v for k,v in o.items() if k not in fl}
    for w,v in VW.items():          # a viewer who does not repeat himself, or says the same to everything, is replaced once; nothing about any match has been shown at this point
        bad=(len(v['twice'])>=NREP and sum(v['twice'])<NREP-2) or (len(v['ordinary'])>=20 and len(set(v['ordinary']))==1)
        if bad:
            name='one' if w=='f' else 'two'; g=H+folder+f'/answers_failed_{name}.csv'
            if os.path.exists(g): sys.exit(f'viewer {name} failed a second time: no result can be called found')
            os.rename(f,g); csv.writer(open(f,'w'),lineterminator='\n').writerows([('image','answer')]+[(n,'' if n[0]==w else x) for n,x in sorted(an.items())]); os.rename(s,s+'_'+name); sys.exit(f'viewer {name} did not pass the check (same answer for {sum(v["twice"])} of {len(v["twice"])} repeated pictures): a new viewer has to look at this half')
    seal.put(VW,H+folder+'_viewers.bin',KR); return {k:all(x for _,x in v) for k,v in o.items()}          # a source passes only if every answer about it is yes
if step=='nights':
    N=Night(); out={}
    for r in done:
        R=result(r.name); Q=R['q']; f=lambda u,G: (lambda o:(len(o),sum(o.values())))(N.ask(u,G,r.jd,Q))
        out[r.name]=dict(A=r.A,B=r.B,real=first(N,[(0,*m) for m in R['real']],r.A,r.B),shift=first(N,R['shift'],r.A,r.B),open=[f(e['u'],max(e['G'])) if e['stage']==6 and 'second image' not in [ghost(p).ask(e['u'],float(max(e['G']))) for p in(r.A,r.B)] else None for e in R['open']],second=[sum(not l and 'second image' in(second(r.A,a),second(r.B,b)) for a,b,l in [m[-3:] for m in z]) for z in(R['real'],R['shift'])],places=[f(u,G) for u,G in zip(R['places'],R['placeG'])],live=[]); print(r.name,'done',flush=True)
    seal.put(out,H+'nights.bin',KR)
if step=='lookups':
    O=seal.get(H+'nights.bin',KR); f=H+'lookups.bin'; CH=Checks(seal.get(f,KR) if os.path.exists(f) else None); bad=lookups([(o['A'],o['B'],M) for o in O.values() for M in(o['real'],o['shift'])],CH)
    seal.put(CH.c,f,KR); seal.put(O,H+'nights.bin',KR); print('lookups still failing:',bad,'(repeat until 0)')
def passed(o,M,ok,also=()): return [m for m in M if (m[3] in ALIVE or m[3] in also) and m[4]=='' and ok.get((o['A'],m[1]),False) and ok.get((o['B'],m[2]),False)]          # BOTH viewers must say star-like
def must(O,ok):
    """shifts that have 3 or more pairs after the viewers; fewer can never matter for p by rank"""
    T=np.zeros(NSH+1,int)
    for o in O.values():
        for k in {m[0] for m in passed(o,o['shift'],ok)}: T[k]+=1
    return set(np.flatnonzero(T>=KEEP).tolist())
def ready(O):
    if any(m[3] in ALIVE and m[4] in(None,'?') for o in O.values() for M in(o['real'],o['shift']) for m in M): sys.exit('lookups are not complete')
def stopped(save): save(); sys.exit('the archive was silent twice or asked for quiet (archive_429.log): state saved, start this step again at least 6 hours later')
if step=='view':
    # decided from counts only, before any picture is made: all 999 shifts, or the first 599 of the fixed order if 999 would need more than MAXIMG pictures. Viewers or archive never change it
    O=seal.get(H+'nights.bin',KR); ready(O); S=lambda n: set().union(*(halves(o,o['real']+[m for m in o['shift'] if m[0]<=n]) for o in O.values())); n9=len(S(NSH)); used=NSH if n9<=MAXIMG else FEW; f=H+'used.bin'
    if os.path.exists(f): sys.exit('the number of shifts was fixed already')
    seal.put(dict(used=used,pictures999=n9),f,KR); print(f'pictures needed for {NSH} shifts: {n9}; allowed {MAXIMG}; shifts used: {used}'); S=S(used); pictures(S,filler(max(NFILL,min(len(S)//5,300)),S),'view','view.bin')
if step=='basis':
    O=seal.get(H+'nights.bin',KR); ready(O)
    if os.path.exists(H+'must.bin'): sys.exit('the archive step has begun: too late')
    if os.path.exists(H+'basis.csv'): sys.exit('the basis was written already; it is never replaced')
    ok=answers('view','view.bin'); import limit; t='name,area,hours,limit,minutes\n'
    for r in done:
        x=result(r.name); m=np.nanmax(x['dur']) if np.isfinite(x['dur']).any() else 1.3*x['ov']; t+=f"{r.name},{x['area']!r},{x['ov']/60!r},{float(x['lim'])!r},{float(m)!r}\n"
    open(H+'basis.csv','w').write(t); h=hashlib.sha256(t.encode()).hexdigest(); open(H+'basis.csv.sha256','w').write(h+'  basis.csv\n'); z=seal.put({n:[plate(o['A'])['u'][m[1]] for m in passed(o,o['real'],ok)] for n,o in O.items()},H+'zones.enc',KR); open(H+'zones.enc.sha256','w').write(z+'  zones.enc\n'); print('to be posted with the hash of the answers, before the main round:\nbasis.csv',h,'\nzones.enc',z)
if step=='archive':
    O=seal.get(H+'nights.bin',KR); ready(O); ok=answers('view','view.bin')
    if PLAN and not os.path.exists(H+'basis.csv'): sys.exit('run the step `basis` first')
    f=H+'must.bin'; used=seal.get(H+'used.bin',KR)['used']
    if not os.path.exists(f):          # all or none, fixed before the first cut-out, from shifted matches only: those of shifts with 3 or more pairs after the viewers. At most MAXARC: all of them go to the archive like the true ones; more: none does
        z={k for k in must(O,ok) if k<=used}; n=sum(m[0] in z for o in O.values() for m in passed(o,o['shift'],ok)); seal.put(dict(ks=z if n<=MAXARC else set(),used=used,need=n),f,KR); print(f'shifted matches in shifts with {KEEP} or more pairs: {n}; allowed {MAXARC}; they go to the archive: {n<=MAXARC}')
    ks=seal.get(f,KR)['ks']; J=[(o['A'],o['B'],m) for o in O.values() for m in passed(o,o['real'],ok)+[m for m in passed(o,o['shift'],ok) if m[0] in ks] if len(m)==7]; secrets.SystemRandom().shuffle(J); log={}; save=lambda: seal.put(O,H+'nights.bin',KR)
    try:
        for i,(p,q,m) in enumerate(J):
            archive(p,q,m,log); m.append('done')
            if i%10==9: save(); print('matches completed',i+1,'of',len(J),flush=True)
    except (cutouts.Stall,cutouts.polite.Busy): stopped(save)
    save(); print('archive nights complete; cut-outs asked for',log.get('n',0),'unusable',log.get('bad',0))
if step=='tally':
    ok=answers('view','view.bin'); O=seal.get(H+'nights.bin',KR); T={}; Z=seal.get(H+'must.bin',KR); used=Z['used']
    if any(len(m)==7 for o in O.values() for m in passed(o,o['real'],ok)): sys.exit('archive step is not complete')
    JD2={r.name:(float(r.jd_A),float(r.jd_B)) for r in L.itertuples(index=False)}          # both plate dates (mid-exposure) of every pair, for twins.py; a pair without both is refused there
    for n,o in O.items():
        UN=('undecided',); f=passed(o,o['real'],ok,UN); sh=[m for m in o['shift'] if m[0]<=used and m[4]=='' and (m[3] in ALIVE or m[3]=='undecided' or len(m)>7)]; y=passed(o,sh,ok,UN); hit=[m for m in y if m[3]!='ONCE']      # all that are not seen on another night of our own plates count as hits
        und=[m for m in f if m[3]=='undecided' or m[3]=='open']; nv=[m for m in f if m[3]=='NEVER']; W=result(n)['open_share']; b=sum(x[1]>0 for x in o['places']); P=max(len(o['places']),1)
        T[n]=dict(never=[(m[1],m[2],len(m[5]),len(m[6])) for m in nv],once=[(m[1],m[2]) for m in f if m[3]=='ONCE'],jd=JD2[n],q=float(result(n)['q']),place=[(plate(o['A'])['u'][m[1]],plate(o['B'])['u'][m[2]]) for m in nv],undecided=len(und),shift=sorted({m[0] for m in hit}),alive=sorted({m[0] for m in sh}),viewed=(len(passed(o,sh,ok,('undecided','permanent'))),len(sh)),W=max(1.,(W['W']+2*W['err'])/(1-b/P)),share=W,nightloss=b/P)
    seal.put(dict(T=T,**Z),H+'tally.bin',KR); print('tally written; run summary.py')
def bodies(u,jd,obs,depth,G):
    """second look for asteroids and comets at a true survivor: JPL for the recorded time; and JPL and SkyBoT also for the day before and the day after, at every site (until version 6.4 only on New Mexico pairs), because a date can be one day wrong. No answer: the step stops (JPL) or is repeated (SkyBoT), never 'nothing there'"""
    o=[('recorded day',*x) for x in horizons.near(u,jd,obs,depth)]
    for k,t in((-1,'day before'),(1,'day after')):
        o+=[(t,*x) for x in horizons.near(u,jd+k,obs,depth)]; z='?'; core_=__import__('core')
        for _ in range(6):
            core_.DOWN[0]=0; z=core_.sso(u,jd+k,obs,G,depth)
            if z!='?': break
            time.sleep(60)
        if z=='?': sys.exit('SkyBoT does not answer: run the step again later')
        if z: o.append((t+' (SkyBoT)',z,0.,0.,0.,True))
    return o
if step=='extra':
    # every surviving true match (Never) is asked about on ALL nights: all own plates, then the archive, until 180 usable nights or 340 plates. Shifted matches do not get this step
    T=seal.get(H+'tally.bin',KR)['T']; O=seal.get(H+'nights.bin',KR); N=Night(); out={}; mf=H+'extra_memo.bin'; memo=seal.get(mf,KR) if os.path.exists(mf) else {}
    try:
        for n,t in T.items():
            for a,b,*_ in t['never']:
                o=O[n]; m=next(m for m in o['real'] if m[1]==a and m[2]==b); Q=max(plate(o['A'])['q'],plate(o['B'])['q']); seen=[]; log={}; h=[dict(m[5]),dict(m[6])]
                def shown(): z=[k for k,v in h[0].items() if v]; return sorted(z+[k for k,v in h[1].items() if v and not any(abs(k-x)<.6 for x in z)])
                for p,i,d in((o['A'],a,h[0]),(o['B'],b,h[1])):
                    r=plate(p); u,G=r['u'][i],float(r['G'][i]); own=N.ask(u,G,r['jd'],Q,10**6); d.update({k:v for k,v in own.items() if not any(abs(k-x)<.6 for x in d)}); cutouts.everything(u,G,r['jd'],Q,d,log,seen,memo,lambda:len(shown())>=KSEEN)
                s=shown(); u=min(len(h[0]),len(h[1])); kn=(second(o['A'],a),second(o['B'],b)); R=result(n); pa=plate(o['A']); jpl=bodies(pa['u'][a],R['jd'],R['obs'],max(plate(o['A'])['depth'],plate(o['B'])['depth']),float(max(pa['G'][a],plate(o['B'])['G'][b])))          # second look for asteroids at JPL; a survivor explained there, or one of a one-site pair whose second image could be tested on neither plate, cannot count for 'found' and stays in the limit
                far,near8=eight.counts((pa['u'][a],plate(o['B'])['u'][b]),t['jd'])          # one of the eight stars of DISCLOSURE.md, point 1, within 45 arcsec: cannot count for 'found'
                out.setdefault(n,[]).append(dict(second=kn,jpl=jpl,eight=near8,other=not far or any(x[-1] for x in jpl) or (kn==('untested','untested') and not R['two']),a=a,b=b,nights=(len(h[0]),len(h[1])),shown=s,leaves=len(s)>=KSEEN,few=len(s)<KSEEN and u<cutouts.MINALL,asked=log.get('n',0))); seal.put(out,H+'extra_part.bin',KR); print('one survivor done',flush=True)
    except (cutouts.Stall,cutouts.polite.Busy): stopped(lambda: seal.put(memo,mf,KR))
    seal.put(memo,mf,KR); seal.put(out,H+'extra.bin',KR); print('step extra complete')
def whole(K,HC):
    """copies with a result, names given up after three failures, names still to be searched (until version 6.3 a copy without a result was left out without a word)"""
    has=lambda n: os.path.exists(HC+f'{n}/res/{n}.bin'); f=lambda n: sum(l.split()[1]==n for l in open(HC+f'{n}/failed.txt')) if os.path.exists(HC+f'{n}/failed.txt') else 0
    return [r for r in K if has(r.name)],[r.name for r in K if not has(r.name) and f(r.name)>=3],[r.name for r in K if not has(r.name) and f(r.name)<3]
def lost(pair,flashes,lim):
    """the hidden flashes of a copy that was given up after three failures: every one counts as lost (decision of 25 December, before anything was opened). Same entries as in tally2, nothing found; brightness from the posted basis: d magnitudes above the limit of the pair"""
    return [dict(pair=pair['pair'],shape=f['shape'],mag=lim-f['d'],rel=-f['d'],matched=False,left=False,live=False,eye=False,lim_ok=False,pi=pair['pi'],q=f['q'],d=f['d']) for f in flashes]
if step in('copies','copies2','tally2'):
    K=pd.read_csv(os.path.dirname(os.path.abspath(__file__))+'/copies.csv',dtype={'obs':str}); K,gone,wait=whole(list(K.itertuples(index=False)),HC)
    if wait: sys.exit('copies not searched yet: '+' '.join(wait)+'. Run them first; nothing was counted')
    print('copies searched',len(K),', given up after three failures (their hidden flashes count as lost)',len(gone),*gone)
if step=='copies':
    N=Night(); CH=Checks(); O={}
    for r in K:
        R=seal.get(HC+f'{r.name}/res/{r.name}.bin',KR); A,B=r.name+'/'+r.A,r.name+'/'+r.B; O[r.name]=dict(A=A,B=B,real=first(N,[(0,*m) for m in R['real']],A,B))
    bad=1
    for _ in range(20):
        bad=lookups([(o['A'],o['B'],o['real']) for o in O.values()],CH)
        if not bad: break
        time.sleep(60)
    if bad: sys.exit('lookups fail; run this step again later')
    hk=seal.key(KEYS+'/hidden','hide.key'); print('SHA-256 of the closed file of what was planted where:',seal.put(dict(salt=secrets.token_hex(32),planted={r.name:seal.get(KEYS+f'/hidden/{r.name}.bin',hk) for r in K},given_up=gone),KEYS+'/hidden/planted.enc',hk))          # made by the program, opened only by tally2
    seal.put(O,H+'copies.bin',KR); S=set().union(*(halves(o,o['real']) for o in O.values()))
    # the second list looks like the first one: for every matched spot of a copy two spots of chance matches of the main viewing come again, turned anew. Their second answers are not used. So the hidden ones are the smaller part of the list, and nobody is told that, nor how many pictures of which kind there are
    M=seal.get(H+'nights.bin',KR); u=seal.get(H+'used.bin',KR)['used']; J=[(o['A'],o['B'],m) for o in M.values() for m in live(o['shift']) if m[0]<=u]; secrets.SystemRandom().shuffle(J); again=set()
    import second_view
    for a,b,m in J:
        if len(again)>=max(2*len(S),2*second_view.WANT): break
        again|={(a,m[1]),(b,m[2])}
    pictures(S|again,filler(max(NFILL,len(S)//2),S|again),'view2','view2.bin')
if step=='copies2':
    ok=answers('view2','view2.bin'); O=seal.get(H+'copies.bin',KR); log={}
    try:
        for o in O.values():
            o['own']=o.get('own') or [m[1] for m in live(o['real']) if m[3]!='ONCE']          # still left before viewers and archive
            for m in passed(o,o['real'],ok):
                if len(m)==7: archive(o['A'],o['B'],m,log); m.append('done')
    except (cutouts.Stall,cutouts.polite.Busy): stopped(lambda: seal.put(O,H+'copies.bin',KR))
    seal.put(O,H+'copies.bin',KR); print('archive nights of the copies complete; cut-outs',log.get('n',0))
if step=='tally2':
    ok=answers('view2','view2.bin'); O=seal.get(H+'copies.bin',KR); hk=seal.key(KEYS+'/hidden','hide.key'); P=seal.get(KEYS+'/hidden/plan.enc',hk); Q=seal.get(KEYS+'/hidden/planted.enc',hk); planted=Q['planted']; o2=[]
    if sorted(Q.get('given_up',[]))!=sorted(gone) or set(planted)!={r.name for r in K}: sys.exit('the copies with a result are not those of the step copies: nothing was counted')          # what is lost was fixed and hashed before the second viewing
    for n in gone: o2+=lost(P[n],P[n]['flashes'],seal.get(H+f"res/{P[n]['pair']}.bin",KR)['lim'])
    for r in K:
        o=O[r.name]; f=[m for m in passed(o,o['real'],ok) if m[3]=='NEVER']; f2=[m for m in passed(o,o['real'],ok,('undecided',)) if m[3] in('NEVER','undecided','open')]; R=seal.get(HC+f'{r.name}/res/{r.name}.bin',KR); X=plate(o['A']); rad=3*RM0*R['q']; near=lambda M,u: [m for m in M if np.linalg.norm(X['u'][m[-3] if len(m)==3 else m[1]]-u)*AS<rad+wide[0]]; wide=[0.]
        for t,pf in zip(planted[r.name]['truth'],P[r.name]['flashes'],strict=True):
            u=t['u']; wide[0]=.5*t.get('gap',4.)*R['width'] if t['shape']=='D' else 0.; o2.append(          # either spot of a double glint counts
                dict(pair=P[r.name]['pair'],shape=t['shape'],mag=t['mag'],rel=t['mag']-R['lim'],matched=u is not None and bool(near([m for m in R['real']],u)),left=u is not None and bool(near(o['real'],u)),live=u is not None and bool(near([m for m in o['real'] if m[1] in o['own']],u)),eye=u is not None and bool(near(f,u)),lim_ok=u is not None and bool(near(f2,u)),pi=P[r.name]['pi'],q=pf['q'],d=pf['d']))
    und=[m[3]=='undecided' for o in O.values() for m in o['real'] if len(m)>7 and m[3]!='permanent']; import second_view; answers('view','view.bin'); KD=second_view.kind(RAW['view'],RAW['view2']); print('second viewing against the first, same chance matches: KIND %.2f'%KD[0],{('one' if v=='f' else 'two'):'k %.2f, error of ln k %.2f, spots %d'%x for v,x in KD[1].items()}); seal.put(dict(kind=KD,undecided=(sum(und),len(und)),hidden=o2,copies=len(K)+len(gone),given_up=len(gone),decoys=sum(not P[n]['flashes'] for n in [r.name for r in K]+gone)),H+'tally2.bin',KR); print('tally2 written; run summary.py')
