"""sky.py WORLD SKIES SEED [N ...] : invented surveys of the plan with a known truth, worked out by limit.py and hide.plan as in the real run (no plates, no names of finds). For version 6.2; the specification of the fourth sky is sky4.txt.
Pairs: the first N of run_order.csv with their exposure and depth from plate records, shifted about by the world. For every survey: open flashes (100 S, 60 M, 60 U, 60 F a pair) and hidden ones drawn by hide.plan from a random seed; then X and X5 for slopes 0.30 and 0.43.
What the program does not know in a world: share of a pair that is on both scans, found share by brightness, pair and night, LOSS after the automatic steps by brightness and by site, error of the limit of a pair, error of the brightness scale common to all plates, how much too easily model stars are found.
Truth = sum over pairs of A T x integral over the band (true limits) of rate x found x kept. Printed: mean X / truth; how often X5 <= truth; and, for true shares f of real marks, how often the stated limit U(survivors) / (3 X5) >= f, survivors = Poisson(3 f truth) in the band, with X5 of the kind itself and with the lowest of the three."""
import sys,os,json,hashlib,time,numpy as np,pandas as pd,limit,settings,hide,stats
W=dict(dev=dict(keep=dict(S=.6,U=.75,F=.9),slope=0.,site={},limerr=0.,scale=0.,model=1.,mag=(.6,.25),pair=.3,night=0.,film=(.6,1.)),
 dev2=dict(keep=dict(S=.3,U=.5,F=.85),slope=.4,site={'NM':.7},limerr=.1,scale=.1,model=1.5,mag=(.4,.5),pair=.45,night=.2,film=(.5,1.)))
if os.path.exists('sky4.json'): W['four']=json.load(open('sky4.json'))
if os.path.exists('sky6.json'): W['six']=json.load(open('sky6.json'))          # sky4 with a common brightness error of 0.3 instead of 0.1 (version 6.5)
D=pd.read_csv('nights_n.csv.gz').set_index('name'); LP=settings.pairs(); L=pd.DataFrame(LP); w=D.loc[L.name]; s=np.log10(w.w43.values/w.w30.values)/.13; s=np.nan_to_num(s-np.nanmedian(s[np.isfinite(s)]),nan=0.,posinf=0.,neginf=0.); T=L[['dur_A','dur_B']].apply(pd.to_numeric,errors='coerce').max(axis=1).fillna(1.3*L.ov.astype(float)).values
LIM=np.clip(10.5+s+2.5*np.log10(T/60),8.6,14); AT=w.w43.values*10**(-.43*(LIM-limit.shift(T))); AT=np.where(np.isfinite(AT),AT,0); AT=AT/AT.mean()*400; NM=L.name.values; ST=np.array([settings.site(r) for r in LP]); NIGHT=pd.factorize((pd.to_numeric(L.jd)+.2).round())[0]; K=('S','M','U','F'); NUM=dict(S=100,M=60,U=60,F=60); BS=(.30,.43); FG=(.05,.1,.2,1/3,.5,1.)
def survey(g,N,p):
    lt=LIM[:N]+g.normal(0,.3,N); q=np.clip(1+g.normal(0,p['pair'],N)+g.normal(0,p['night'],NIGHT.max()+1)[NIGHT[:N]],.05,2.); fi=g.uniform(*p['film'],N); st=np.array([p['site'].get(x,1.) for x in ST[:N]]); zp=g.normal(0,p['scale']); L0=lt+g.normal(0,p['limerr'],N); at=AT[:N]*np.exp(g.normal(0,.2,N))*np.array([p.get('mix',{}).get(x,1.) for x in ST[:N]]); a0,wd=p['mag']; A=dict(S=.38,M=.38*p['model'],U=.40,F=.45)          # low enough that no found share is cut at 1
    found=lambda k,i,d: np.clip(A[k]*q[i]/(1+np.exp(-(d-a0)/wd)),0,1)*fi[i]; keep=lambda k,i,d: np.clip(p['keep'][k]*st[i]*(1-p['slope']*np.clip((1.1-d)/1.1,-1,1)),0,1)
    PP={NM[i]:dict(at=float(at[i]),lim=float(L0[i]),t=float(T[i])) for i in range(N)}; OO={}
    for k in K:
        i=np.repeat(np.arange(N),NUM[k]); m=8+g.random(len(i))*(L0[i]+.5-8); ok=(g.random(len(i))<found(k,i,lt[i]-m)).reshape(N,-1); m=m.reshape(N,-1)
        for j in range(N): OO[NM[j],k]=(m[j],ok[j]*1.)
    x=np.linspace(0,limit.BAND,45); tr={}; ii=np.repeat(np.arange(N),45); d=np.tile(x,N)
    for k in 'SUF':
        mm=L0[ii]-d; v=found(k,ii,lt[ii]-mm)*keep(k,ii,lt[ii]-mm)*(mm>=8)*at[ii]*(1. if k=='S' else 1/p['model'])
        for b in BS: r=v*limit.rate(b,mm,T[ii])*10**(b*zp); r=r.reshape(N,45); tr[k,b]=float(((r[:,1:]+r[:,:-1])/2).sum()*(x[1]-x[0]))
    wt=[PP[n]['at']*float(limit.rate(hide.B0,PP[n]['lim'],PP[n]['t'])) for n in PP]; P=hide.plan(hashlib.sha256(g.bytes(16)).hexdigest().encode(),list(PP),wt); H=[]; ix={n:i for i,n in enumerate(PP)}
    for c in P.values():
        for f in c['flashes']:
            if f['shape'] in 'SUF': i=ix[c['pair']]; m=L0[i]-f['d']; dd=lt[i]-m; H.append(dict(pair=c['pair'],shape=f['shape'],mag=m,pi=c['pi'],q=f['q'],ok=bool(g.random()<found(f['shape'],i,dd)*keep(f['shape'],i,dd))))
    o={}
    for b in BS: r,F,ef,nc=limit.limit(PP,OO,H,K,b); o[b]={k:(r[k][0]/tr[k,b],r[k][1]/tr[k,b],tr[k,b],r[k][1],ef[k],nc) for k in 'SUF'}
    return o
def run(world,M,seed,N,out=sys.stdout):
    g=np.random.default_rng(seed); R=[]; t=time.time()
    for i in range(M): R.append(survey(g,N,W[world]))
    u=np.array([stats.ul(n) for n in range(2000)]); ok=True; say=lambda t:print(t,file=out,flush=True)
    say(f'world {world}, {N} pairs, {M} surveys, seed {seed}, {time.time()-t:.0f} s')
    for b in BS:
        a=np.array([[r[b][k] for k in 'SUF'] for r in R])
        for j,k in enumerate('SUF'):
            q=[]
            for f in FG: n=np.minimum(g.poisson(3*f*np.repeat(a[:,j,2],20)),1999); q.append(100*(np.minimum(u[n]/(3*np.maximum(np.repeat(a[:,j,3],20),1e-9)),1)>=f-1e-12).mean())
            say(f'  slope {b:.2f} {k}: X / truth {a[:,j,0].mean():.3f} +- {a[:,j,0].std(ddof=1)/M**.5:.3f} (one survey {a[:,j,0].std(ddof=1):.2f}); X5 / truth {a[:,j,1].mean():.2f}; X5 <= truth in {100*(a[:,j,1]<=1).mean():.1f}%; limit holds for f = 0.05, 0.1, 0.2, 1/3, 0.5, 1: '+' '.join(f'{x:.1f}' for x in q)+f'; hidden count like {a[:,j,4].mean():.0f}, clusters {a[:,j,5].mean():.0f}')
    return R
if __name__=='__main__':
    for n in [int(x) for x in sys.argv[4:]] or [2100]: run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),n)
