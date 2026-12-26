"""plan_sim.py [LISTS] : the plan of RULES version 6 from the first shift to the last word, for all sizes with the SAME rules. Same statistic as the real program (stats.py).
One simulated list:
 1. every pair has its own type (one or two stations), expected share of the flashes, and number of other nights (plate records: nights_n.csv.gz). 7% of pairs fail.
 2. chance matches: per pair and shift a Poisson number (rates of expect_n.py, from 17 seen pairs), uneven from pair to pair (gamma, spread 0.7), W per pair from the seen pairs (1.04 to 1.24).
 3. BEFORE viewing: more than MAXIMG pictures (20,000) (2 per true or shifted match) -> the first 599 shifts, else 999.
 4. viewers: a chance match passes both with chance EYE, a real flash with chance PASS (one number, or one for each kind: S star copy, U round, F sharp); a real object that flares looks like a star copy.
    VIEW: 'measured' = the rehearsal of 24 December (viewer_practice.txt); 'best' and 'worst' = its 95% limits, all at once; 'wish' = the measured rate for chance matches with viewers who let 94% of the flashes pass (that is what version 5 assumed).
 5. first nights: 10 to 20 usable (own plates first, 60% of the records usable). UND of all true matches end undecided. A night shows something by chance with rate EPS. 0 shows: Never, 1: Once, 2 or more: out.
 6. ARCH 'rule' (version 6): all or none. If the shifts with 3 or more pairs hold at most 500 matches, all of these go to the archive, else none; every shifted match that passed the viewers and was not found to be lasting counts as a hit. 'none': never. 'all': all of them would go there; LAST of them turn out to be lasting objects and drop out, like the same share of the true chance matches.
    '500': only shifts with 3 or more pairs, in order, until 500 matches are reached (the rule of versions 4 and 5). LAST applies to true chance matches in every case.
 7. all nights: up to 180 usable in all (or the number given on the command line), fewer than 95: undecided. 2 or more shows: out.
 8. FOUND: N - O >= 3 and p <= ALPHA before and after. For the limit N counts undecided matches too and stays as before step 7.
 9. a third is RULED OUT if X5 >= U(N) for star copies, round and sharp flashes alike. X5 = expected finds x (lower of open and hidden share, hidden: 60 flashes of each kind drawn new in each list) x viewers x 0.95 (first nights) x 0.81 (5% end when pairs are drawn again, expect_n.py)."""
import sys,json,csv,numpy as np,pandas as pd,stats
from settings import ALPHA,MAXIMG
stats.p_weight.__defaults__=(stats.tail_fast,)          # same sum as stats.tail, quicker (largest difference 6e-12)
MALL,MINALL=(int(sys.argv[2]) if __name__=='__main__' and len(sys.argv)>2 else 180),95; US=.6; UND=.06; KEEP1=.9965**15; VIEW=dict(measured=(.077,dict(F=16/19,U=9/21,S=5/20)),best=(.043,dict(F=.966,U=.660,S=.491)),worst=(.126,dict(F=.604,U=.218,S=.087)),wish=(.077,.94)); WV=np.array([1.04,1.05,1.07,1.08,1.09,1.10,1.11,1.12,1.15,1.16,1.18,1.23]); D=pd.read_csv('nights_n.csv.gz'); E=json.load(open('expect_n.json'))
def world(N):
    d=D[:N]; M=N; return dict(two=d.two.values,arch=d.archive.values,own=d[f'own{M}'].values,w={.30:d.w30.values/d.w30.sum(),.43:d.w43.values/d.w43.sum()},mu=np.where(d.two==1,E[str(N)]['R2'],E[str(N)]['R1']),E=E[str(N)])
def one(rng,Z,b,rate,kind,EYE,PASS,EPS,rare,v,more=1.,ARCH='rule',LAST=.2):
    PS=PASS if isinstance(PASS,dict) else dict.fromkeys('SUF',PASS); n=len(Z['mu']); ok=rng.random(n)>=13/179; W=rng.choice(WV,n); r=Z['mu']*rng.gamma(2,.5,n)*ok*more; k=rng.poisson(r.sum()*999); a=rng.choice(n,k,p=r/r.sum()); s=rng.integers(999,size=k); q=np.unique(a*999+s); a,s=q//999,q%999
    chance=np.flatnonzero(rng.random(n)<1-np.exp(-r*W)); mean=3*rate*Z['E'][f'X{kind}_{b}']; fl=np.unique(rng.choice(n,rng.poisson(mean),p=Z['w'][b]*ok/(Z['w'][b]*ok).sum())) if mean else np.zeros(0,int); ob=rng.choice(n,min(n,rng.poisson(rare)),replace=False) if rare else np.zeros(0,int)
    used=599 if 2*(len(a)+len(chance)+len(fl)+len(ob))>MAXIMG else 999; g=(s<used)&(rng.random(len(s))<EYE); T=np.bincount(s[g],minlength=999); need=int(T[T>=3].sum()); lasts=rng.random(len(s))<LAST
    if ARCH=='all': g&=~lasts
    if ARCH=='rule' and need<=500: g&=~(lasts&(T[s]>=3))
    if ARCH=='500': c=np.cumsum(np.where(T>=3,T,0)); g&=~(lasts&(T[s]>=3)&(c[s]<=500))
    T=np.bincount(s[g],minlength=999)[:used]; h=np.bincount(a[g],minlength=n)
    chance=chance[rng.random(len(chance))>=LAST]; p=np.r_[chance,ob,fl]; eye=np.r_[np.full(len(chance),EYE),np.full(len(ob),PS['S']),np.full(len(fl),PS[kind])]; sh=np.r_[np.full(len(chance),EPS),np.full(len(ob),max(v,EPS)),np.full(len(fl),EPS)]; z=rng.random(len(p))<eye; p,sh=p[z],sh[z]
    un=rng.random(len(p))<UND; ow=rng.binomial(Z['own'][p],US); n1=np.clip(ow,10,20); s1=rng.binomial(n1,sh); tot=np.minimum(MALL,ow+rng.binomial(Z['arch'][p],US)); s2=rng.binomial(np.maximum(tot-n1,0),sh)
    N0=np.zeros(n,int); N0[p[(s1==0)&~un]]=1; O=np.zeros(n,bool); O[p[(s1==1)&~un]]=True; O&=N0==0; NL=N0.copy(); NL[p[un&(s1<2)]]=1; N1=np.zeros(n,int); N1[p[(s1==0)&~un&(s2<2)&(np.maximum(tot,n1)>=MINALL)]]=1
    pre=N0.sum()-O.sum()>=3 and stats.p_chance(N0,h,W,T)<=ALPHA; found=bool(pre and N1.sum()-O.sum()>=3 and stats.after_extra(N0,N1,h,W,T)<=ALPHA); U=stats.ul(int(NL.sum())); o=rng.binomial(216,.45)/216/.45; x5=min(Z['E'][f'X{t}_{b}']*PS[t]*KEEP1*min(o,rng.binomial(60,.45*PS[t])/60/(.45*PS[t]))*.81 for t in 'SUF'); top3=np.sort(W[N0>0])[::-1][:3].prod() if N0.sum()>=3 else 0.
    return N0.sum(),O.sum(),NL.sum(),N1.sum(),N0.sum()-O.sum()>=3,pre,found,(not found) and x5>=U,used==599,top3>ALPHA*(used+1),x5>=stats.ul(1),NL.sum()<=1,x5>=stats.ul(2),2*(len(a)+len(chance)+len(fl)+len(ob)),int((T>=3).sum()),need>500
COL=['N before','O','N limit','N after','N-O>=3','p ok too','FOUND','RULED OUT','599 used','found impossible','5% end >= 4.74','at most one in N','5% end >= 6.30','pictures','shifts with 3 or more','cap 500 would bind']
def run(L,N,lab,seed,**k):
    if (seed,f'{N}|{lab}|{L}') in DONE: OUT.append(DONE[seed,f'{N}|{lab}|{L}']); show(OUT[-1]); return          # resumable
    c=dict(b=.43,rate=0,kind='F',EYE=.4,PASS=.94,EPS=.0035,rare=0,v=0.); c.update(k); rng=np.random.default_rng(seed); r=np.array([one(rng,W[N],**c) for _ in range(L)],float); m=r.mean(0); f,ro=int(r[:,6].sum()),int(r[:,7].sum()); print(f'{N:5d} {lab:56s} '+' '.join(f'{x:6.2f}' for x in m[:4])+f' | {m[4]:.3f} {m[5]:.3f} | found {f:5d}/{L} = {f/L:.4f} | ruled out {ro:5d} = {ro/L:.3f} | {m[8]:.2f} {m[9]:.4f} | {m[10]:.3f} {m[12]:.3f} {m[11]:.3f} | {m[13]:.0f} {m[14]:.0f} | {m[15]:.2f}',flush=True); OUT.append(dict(N=N,label=lab,**c,**dict(zip(COL,m)),lists=L)); open(KEEP,'a').write(json.dumps([seed,f'{N}|{lab}|{L}',OUT[-1]],default=float)+'\n')
def show(o): m=[o[c] for c in COL]; L=o['lists']; print(f"{o['N']:5d} {o['label']:56s} "+' '.join(f'{x:6.2f}' for x in m[:4])+f' | {m[4]:.3f} {m[5]:.3f} | found {round(m[6]*L):5d}/{L} = {m[6]:.4f} | ruled out {round(m[7]*L):5d} = {m[7]:.3f} | {m[8]:.2f} {m[9]:.4f} | {m[10]:.3f} {m[12]:.3f} {m[11]:.3f} | {m[13]:.0f} {m[14]:.0f} | {m[15]:.2f}',flush=True)
if __name__=='__main__':
    import os; KEEP=f'plan_sim_{MALL}.jsonl'; DONE={(a,b):c for a,b,c in map(json.loads,open(KEEP))} if os.path.exists(KEEP) else {}
    L=int(sys.argv[1]) if len(sys.argv)>1 else 2000; SIZES=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [600,900,1200,1500,2100]; W={N:world(N) for N in SIZES}; OUT=[]; s=0; print('size, world; means:',', '.join(COL[:4]),'| shares: N-O>=3, and p ok (both before all nights) | results | 599 used, found impossible because of W | 5% end reaches 4.74 / 6.30 (one / two false matches allowed), at most one match in N | pictures, shifts with 3 or more pairs | share of lists in which a cap of 500 archive matches would bind')
    for N in W: print(N,{k:v for k,v in E[str(N)].items()},'pairs with 95 or more usable nights %.3f'%np.mean(np.minimum(110,W[N]['own']*US+W[N]['arch']*US)>=95))
    A=lambda N:E[str(N)]['area_time']; K=lambda N:10*A(N)/A(600)          # THE population of rare flarers, fixed: 10 objects in no list per area x time of the first 600 pairs, each shown on 1 other night in 50; K(N) = 10 x A(N) / A(600)
    big=(600,1500,2100)
    for EYE in(.05,.1,.2,.4,.7):
        print(f'\n=== viewers pass {EYE:.0%} of the chance matches, 94% of the flashes')
        for b,rate,kind,rl in((.43,0,'F','nothing real'),(.43,1/3,'F','a third real (sharp)'),(.43,1/3,'U','a third real (round)'),(.43,1,'F','all real (sharp)'),(.30,0,'F','nothing real'),(.30,1/3,'F','a third real (sharp)')):
            for N in SIZES:
                if N not in big and EYE not in(.1,.4): continue
                s+=1; run(L if b==.43 else L//10,N,f'slope {b:.2f}, {rl}',s,b=b,rate=rate,kind=kind,EYE=EYE)
        for v,l in((.02,'1 in 50'),(.05,'1 in 20')):
            for N in big: s+=1; run(L,N,f'{K(N):.0f} rare flarers, shown on {l}',s,EYE=EYE,rare=K(N),v=v)
    print('\n=== archive nights for shifted matches: never / up to 500 matches (version 5) / all or none (version 6). 20% and 50% of chance matches are lasting objects')
    for LAST in(.2,.5):
        for ARCH in('none','500','rule'):
            for EYE in(.1,.4):
                for rate in(1/3,0):
                    for N in(600,2100): s+=1; run(L,N,f'archive {ARCH}, {LAST:.0%} lasting, viewers {EYE:.0%}'+(', third (sharp)' if rate else ', nothing'),s,rate=rate,EYE=EYE,ARCH=ARCH,LAST=LAST)
    print('\n=== what changes the numbers most, slope 0.43, 40% unless said')
    for lab,k in(('viewers pass 80% of the flashes',dict(PASS=.8)),('viewers pass 80% of the flashes, 10% of chance',dict(PASS=.8,EYE=.1)),('false sightings .0052',dict(EPS=.0052)),('half the chance matches',dict(more=.5)),('twice the chance matches',dict(more=2.)),('four times the chance matches',dict(more=4.))):
        for rate in(1/3,0):
            for N in big: s+=1; run(L,N,lab+(', third (sharp)' if rate else ', nothing'),s,rate=rate,**k)
    print('\n=== the measured viewers')
    for nm,(EYE,PA) in VIEW.items():
        for b,rate,kind,rl in((.43,0,'F','nothing real'),*[(.43,q,k,f'{t} real ({k})') for q,t in((1/3,'a third'),(1,'all')) for k in 'SUF'],(.30,0,'F','nothing real'),*[(.30,1/3,k,f'a third real ({k})') for k in 'SUF']):
            for N in SIZES:
                if N not in big and nm!='measured': continue
                s+=1; run(L if b==.43 else L//10,N,f'{nm}: slope {b:.2f}, {rl}',s,b=b,rate=rate,kind=kind,EYE=EYE,PASS=PA)
        for v,l in((.02,'1 in 50'),(.05,'1 in 20')):
            for N in big: s+=1; run(L,N,f'{nm}: {K(N):.0f} rare flarers, shown on {l}',s,EYE=EYE,PASS=PA,rare=K(N),v=v)
    for lab,x in(('half',.5),('twice',2.),('four times',4.)):
        for N in big: s+=1; run(L,N,f'measured: {lab} the chance matches, a third real (F)',s,rate=1/3,kind='F',EYE=VIEW['measured'][0],PASS=VIEW['measured'][1],more=x)
    pd.DataFrame(OUT).to_csv(f'plan_sim_{MALL}.csv',index=False)
