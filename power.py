"""power.py : choice of the match rule. Chance of FOUND (exact final statistic) for Poisson flashes = BASE x (finds relative to star copies, choose_rule.py) in 600 pairs if a third of the marks are real, b = 0.43,
and for fixed numbers of flashes. Chance pairs per list: shifted matches of 8 practice pairs left after local checks (two-station and one-site pairs weighted to 206 and 394), times phi = share left after lookups, nights and eyes."""
import numpy as np,stats,sys
BASE=2.955/1.14      # expected star copies under the 15 arcsec rule in the 600 pairs, b = 0.43 (tables.py, all 226 seen pairs)
RULE={'15':(.76,.68,.66,.94),'1.5x':(1.12,.87,.84,1.42),'2x':(1.24,1.00,.94,1.87),'adaptive':(1.29,1.01,.96,2.45)}      # finds U, finds F, share kept at 'places agree', chance pairs before nights
def rate(rng,mu,n=None,lam=None,M=3000,v=None,rare=0,nights=np.array([12]),pn=.004,W=.12):
    c=0
    for _ in range(M):
        x0,h,T,w=stats.draw(rng,mu,W,'none'); k=rng.poisson(lam) if lam is not None else rng.binomial(*n) if n else 0; one=rng.binomial(k,1-(1-pn)**12); i=rng.choice(600,k,replace=False); x0[i[one:]]=1; a,b=stats.objects(rng,rare,v,nights) if rare else (0,0); x0[rng.choice(600,a,replace=False)]=1
        N=int(x0.sum()); c+=N-one-b>=3 and stats.p_rank(x0,T,w)<=.01 and stats.p_weight(x0,h,w,999,stats.tail_fast)<=.01
    return c/M
if __name__=='__main__':
    rng=np.random.default_rng(5)
    for phi in(.5,.25,.1):
        for r,(u,f,s,mu) in RULE.items():
            m=mu*phi*1.13; print(f"phi {phi:4} rule {r:9s} chance {m:.2f} | a third real, b 0.43: expected U {BASE*u:.2f} F {BASE*f:.2f} FOUND {rate(rng,m,lam=BASE*u):.2f} {rate(rng,m,lam=BASE*f):.2f} | 3 5 8 12 flashes, all else 100%: "+' '.join(f'{rate(rng,m,n=(n,s),M=1500):.2f}' for n in(3,5,8,12))+f" | 0 flashes {rate(rng,m,M=6000):.4f} | 0 flashes, 10 objects shown on 20% {rate(rng,m,rare=10,v=.2,M=4000):.4f}",flush=True)
