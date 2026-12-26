"""null_nights.py : false rate of the statistic when whole nights and whole cameras hang together. The pairs keep their real night and their real pair of cameras from run_order.csv. Chance matches only.
For every list: each night and each pair of camera series gets its own factor for the true sky and for every shift (gamma, mean 1), so all pairs of one night, or of one camera pair, go up and down together. python3 null_nights.py LISTS -> null_nights.txt, resumable
'true sky only' = the case the shifts cannot see: a bad night makes more matches at the true place only, not at the shifted ones. No rule by shifts can guard against that; the line shows what it would do."""
import sys,re,os,numpy as np,pandas as pd,stats
M=int(sys.argv[1]); F='null_nights.txt'; old=open(F).read().splitlines() if os.path.exists(F) else []; L=pd.read_csv('run_order.csv',dtype=str); se=lambda p:''.join(c for c in p if c.isalpha())
nt=(pd.to_numeric(L.jd)+.2).round().astype(int).astype(str); cam=L.A.map(se)+L.B.map(se); two=(L.site1!=L.site2).values; R=np.where(two,3.6837e-3,1.6366e-3)
def fac(rng,k,size):          # gamma of mean 1 and shape k
    return rng.gamma(k,1/k,size)
K=100          # for every table of 999 shifts, 100 true skies are drawn; the error comes from the scatter between tables
def table(rng,N,kn,kc,r,a,c,n):
    """n skies -> for each a sorted list of the pairs with a match"""
    cell,ci=np.unique(np.c_[a,c],axis=0,return_inverse=True); ci=ci.ravel(); rc=np.bincount(ci,r); f=np.tile(rc,(n,1))
    if kn: f*=fac(rng,kn,(n,a.max()+1))[:,cell[:,0]]
    if kc: f*=fac(rng,kc,(n,c.max()+1))[:,cell[:,1]]
    q=np.cumsum(f.ravel()); m=rng.poisson(q[-1]); x=np.searchsorted(q,rng.random(m)*q[-1]); k,e=x//len(cell),x%len(cell); o=np.argsort(ci,kind='stable'); st=np.r_[0,np.cumsum(np.bincount(ci))]; cr=np.r_[0,np.cumsum(r[o])]
    p=o[np.clip(np.searchsorted(cr,cr[st[e]]+rng.random(m)*(cr[st[e+1]]-cr[st[e]]),side='right')-1,0,N-1)]; return np.unique(k*N+p)
def row(N,kn,kc,w,boost,seed):
    lab=f"N {N:5d}  W {w:.2f}  nights {kn or '-':>4}  cameras {kc or '-':>4}"+(f"  true sky only {boost}" if boost else '')
    if any(l.startswith(lab+' |') for l in old): return
    rng=np.random.default_rng(seed); a=pd.factorize(nt[:N])[0]; c=pd.factorize(cam[:N])[0]; n=0; b=[]
    for _ in range(max(M//K,2)):
        r=R[:N]*rng.gamma(2,.5,N); W=np.full(N,w); z=table(rng,N,kn,kc,r/w,a,c,999); h=np.bincount(z%N,minlength=N); T=np.bincount(z//N,minlength=999); rt=r*(fac(rng,boost,a.max()+1)[a] if boost else 1); y=table(rng,N,kn,kc,rt,a,c,K); hit=0
        if boost: y=np.unique(np.concatenate([k*N+table(rng,N,kn,kc,r*fac(rng,boost,a.max()+1)[a],a,c,1) for k in range(K)]))
        t=y//N
        for k in np.flatnonzero(np.bincount(t,minlength=K)>=3):
            x0=np.zeros(N,int); x0[y[t==k]%N]=1; n+=1; pr=stats.p_rank(x0,T,W)
            hit+=pr<=stats.ALPHA and stats.p_weight(x0,h,W,999,stats.tail_fast)<=stats.ALPHA
        b.append(hit/K)
    m=len(b)*K; p=np.mean(b); l=f'{lab} | N>=3 {n/m:.3f} | p <= 0.0075 in {100*p:.2f}% +- {100*np.std(b,ddof=1)/len(b)**.5:.2f} of {m}'; print(l,flush=True); open(F,'a').write(l+'\n')
if __name__=='__main__':
    if not old: open(F,'w').write(f"nights / pairs of camera series in the first 600, 1,500, 2,100 pairs: {[(int(nt[:n].nunique()),int(cam[:n].nunique())) for n in (600,1500,2100)]}. Numbers under 'nights' and 'cameras' = shape of the gamma factor: 1 = scatter 100%, 0.25 = scatter 200%\n")
    s=0
    for N in(600,1500,2100):
        for kn,kc,w,b in((1,None,1,0),(.25,None,1,0),(None,1,1,0),(None,.25,1,0),(.25,.25,1,0),(.25,.25,1.11,0),(.25,None,1,1),(.25,None,1,.25)): s+=1; row(N,kn,kc,w,b,900+s)
