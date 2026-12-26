"""coverage.py : does the 95% limit hold? Invented surveys with a known true share f of real marks; how often is the stated limit at least f? python3 coverage.py SURVEYS -> coverage.txt, resumable
One survey: the first N pairs of run_order.csv with their real nights. Pair i has the exposure a_i (area x time x depth, plate records, slope 0.43) and a true found share q_i (mean 0.45, scatter 0.2 from pair to pair and 0.1 from night to night).
 What happens:  finds = Poisson with mean 3 f x sum(a_i q_i t c_night). t = 0.89: flashes that the viewers or the first nights lose; c_night = 1, or a gamma factor per night (mean 1) when flashes come in bursts.
 What we measure: open flashes, 27 a pair, binomial with q_i; hidden flashes, one a pair in the 60 fixed pairs (part 5), binomial with q_i t.
 The stated limit: U(finds) / (3 X5); X5 = 5% end of sum(a_i x open share) x min(1, hidden / open in the 60 pairs), pairs drawn again 300 times, the 60 drawn again too. One kind of flash only (the plan takes the lowest of three kinds, which is stricter).
 No chance matches are added (they can only make the limit weaker)."""
import sys,os,json,zlib,numpy as np,pandas as pd
from stats import ul
M=int(sys.argv[1]); F='coverage.txt'; old=open(F).read().splitlines() if os.path.exists(F) else []; L=pd.read_csv('run_order.csv',dtype=str); D=pd.read_csv("nights_n.csv.gz").set_index("name").loc[L.name]; E=json.load(open('expect_n.json'))
nt=pd.factorize((pd.to_numeric(L.jd)+.2).round())[0]; six=np.isin(L.name.values[:600],pd.read_csv('sample60.csv').name.values); U=np.array([ul(n) for n in range(400)]); FG=np.array([.02,.05,.1,.2,1/3,.5,.75,1.]); T=.89; B=300
def say(l): print(l,flush=True); open(F,'a').write(l+'\n')
def cell(N,lab,burst,X=None,wrong=1.,seed=0):
    key=f'N {N:5d}  {lab:58s}'
    if any(l.startswith(key) for l in old): return
    rng=np.random.default_rng(seed); a=D.w43.values[:N].copy(); a=a/a.sum()*(X or E[str(N)]['XF_0.43'])/.45/T; g=nt[:N]; s60=np.flatnonzero(six[:N]); ok=np.zeros(len(FG)); wide=[]; third=0; zero=np.zeros(len(FG))
    for _ in range(M):
        q=np.clip(.45+rng.normal(0,.2,N)+rng.normal(0,.1,g.max()+1)[g],.02,.98); c=rng.gamma(burst,1/burst,g.max()+1)[g] if burst else 1.; lam=3*(a*q*T*c).sum(); o=rng.binomial(27,q)/27; h=rng.binomial(1,q[s60]*T); ao=a*o*wrong
        i=rng.integers(N,size=(B,N)); j=rng.integers(len(s60),size=(B,len(s60))); x=ao[i].sum(1)*np.minimum(1.,h[j].mean(1)/np.maximum(o[s60][j].mean(1),1e-9)); x5=max(np.percentile(x,5),1e-9)
        n=np.minimum(rng.poisson(FG*lam),399); lim=np.minimum(U[n]/(3*x5),1.); ok+=lim>=FG-1e-12; third+=x5>=U[n[4]]; zero+=n==0; wide.append(x5/(lam/3))
    p=ok/M; say(key+' | '+' '.join(f'{100*x:5.1f}' for x in p)+f' | {100*third/M:4.1f} | {np.mean(wide):.2f}')
if __name__=='__main__':
    if not old: say(f'{M} surveys per line; error at most {100*(.05*.95/M)**.5:.2f} points at 95%. Nights in the first 600 / 1,500 / 2,100 pairs: {[int(nt[:n].max()+1) for n in (600,1500,2100)]}'); say(f"{'pairs, world':68s} | share of surveys whose limit holds the truth, in %, for a true share f of "+' '.join(f'{x:.2f}' for x in FG)+' | f = 1/3 called ruled out, % | X5 / true X, mean')
    s=0
    for N in(600,1500,2100):
        for lab,b,X,w in(('flashes one by one',0,None,1.),('bursts: nights differ by 200% (gamma 0.25)',.25,None,1.),('bursts: nights differ by 450% (gamma 0.05)',.05,None,1.),('flashes one by one, slope 0.30',0,E[str(N)]['XF_0.3'],1.),('our exposure 17% too high (error of the model, not in X5)',0,None,1.17)): s+=1; cell(N,lab,b,X,w,1700+s)
