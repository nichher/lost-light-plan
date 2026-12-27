"""many65.py = many62.py with limit.py of version 6.5 (X5 holds a common brightness error of 0.3 magnitudes). The invented surveys have no such error themselves: the forecast is what the program will print, not how far that is from the truth (sky.py tests that) : more pairs than 2,100? Same rules, new list and its reserve, viewers of the rehearsal (PROVISIONAL) -> many62.jsonl, resumable. many62.py SURVEYS LISTS
Limit: as forecast62.py (X in the tested band, X5 / X from invented surveys). Found: plan_sim.one with the numbers of expect_n.json for that size"""
import sys,re,csv,json,os,time,numpy as np,settings
ALL=[r for f in('run_order.csv','reserve_order.csv') for r in csv.DictReader(open(f))]; settings.pairs=lambda: ALL
import sky,stats,second_view,plan_sim as ps
E=json.load(open('expect_n.json')); PASS=dict(F=16/19,U=9/21,S=5/20); sky.W['f']=dict(keep={k:v*.948 for k,v in PASS.items()},slope=0.,site={},limerr=.1,scale=0.,model=1.7,mag=(.4,.35),pair=.45,night=.1,film=(.7,1.)); BF={}
for l in open('band62.txt'):
    m=re.match(r'  slope ([\d.]+): S ([\d.]+),.*\| U ([\d.]+),.*\| F ([\d.]+),',l)
    if m: BF[float(m[1])]=dict(zip('SUF',map(float,m.groups()[1:])))
F=os.environ.get('MANY','many62.jsonl'); done={tuple(json.loads(l)['key']) for l in open(F)} if os.path.exists(F) else set(); SZ=[600,900,1200,1500,2100,3000,4000,len(ALL)]; EYE,PA=ps.VIEW['measured']; NS=int(sys.argv[1]); NL=int(sys.argv[2]); UL=np.array([stats.ul(n) for n in range(60)])
def kinds(g,n=800,flip=.1,M=2000):
    """KIND of second_view.py for viewers who are not kinder the second time: 800 repeats a viewer, one answer in ten changes without a reason (assumed)"""
    o=[]
    for _ in range(M):
        x=1.
        for p in(.27,.20): a=g.random(n)<p; b=np.where(a,g.random(n)>=flip/2/p,g.random(n)<flip/2/(1-p)); x*=max(1.,second_view.one(a,b)[0])
        o.append(x)
    return np.array(o)
assert ps.MALL==180          # until 25 December 07:45Z plan_sim read the 3,000 of the command line as its number of nights: all 'found' numbers of that run were wrong
KD=kinds(np.random.default_rng(808)); KD=np.where(KD>second_view.STOP,np.inf,KD)
def flarers(N,v,L=300):
    """survivors in the limit if the rare flarers of the fixed assumption exist, each shown on a share v of the nights"""
    Z=ps.world(N); g=np.random.default_rng(777+N); K=10*E[str(N)]['area_time']/E['600']['area_time']; return float(np.mean([ps.one(g,Z,.43,0,'F',EYE,PA,.0035,K,v)[2] for _ in range(L)]))
def put(**k):
    with open(F,'a') as h: h.write(json.dumps(k,default=float)+'\n')
for N in SZ:
    if ('limit',N) in done: continue
    g=np.random.default_rng(626200+N); t=time.time(); R=[sky.survey(g,N,sky.W['f']) for _ in range(NS)]; nl=.0602*E[str(N)]['MU']; nr=[flarers(N,.02),flarers(N,.05)]; o={}
    for b in(.30,.43):
        for lab,sh in(('',1.),('-17%',.83),('+17%',1.17)):          # +-17%: error of the scale of the model of plate records (226 seen pairs)
            X={k:sh*E[str(N)][f'X{k}_{b}']*BF[b][k]*PASS[k]*.948 for k in 'SUF'}; low0=np.min([[r[b][k][1]*X[k] for r in R] for k in 'SUF'],0); low=low0/g.choice(KD,NS); rare=[float((low[None]>=UL[np.minimum(g.poisson(m,(400,NS)),59)]).mean()) for m in nr]; n=g.poisson(nl,(400,NS)); q=(low[None]>=UL[n]).mean(0); o[f'{b}{lab}']=dict(low=low.mean(),low10=np.percentile(low,10),low90=np.percentile(low,90),ruled=q.mean(),ruled_nokind=(low0[None]>=UL[n]).mean(),rare=rare,err=q.std()/NS**.5,over=[(low>=u).mean() for u in(3.,4.74,6.3)],**{'X'+k:X[k] for k in 'SUF'},**{'X5'+k:np.mean([r[b][k][1] for r in R])*X[k] for k in 'SUF'})
    put(key=('limit',N),surveys=NS,survivors=nl,survivors_rare=nr,**o); print(N,{k:round(v['ruled'],3) for k,v in o.items()},round(o['0.3']['low'],2),round(time.time()-t),'s',flush=True)
for N in SZ:
    Z=ps.world(N)
    for b,rate,kind in((.43,1/3,'S'),(.43,1/3,'U'),(.43,1/3,'F'),(.43,0,'F')):
        k=('found',N,b,round(rate,3),kind)
        if k in done: continue
        g=np.random.default_rng(int(1e6)+N*10+'SUF'.index(kind)+(5 if not rate else 0)); r=np.array([ps.one(g,Z,b,rate,kind,EYE,PA,.0035,0,0.) for _ in range(NL)],float); put(key=k,lists=NL,found=r[:,6].mean(),shifts3=r[:,14].mean(),pictures=r[:,13].mean(),used599=r[:,8].mean(),V=r[:,0].mean()); print(k,'found',round(r[:,6].mean(),3),'pictures',round(r[:,13].mean()),'shifts with 3 or more',round(r[:,14].mean(),1),flush=True)
