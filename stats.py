"""The main test and its check on simulated data. stats.py null | nights | power (writes tables)
Counting unit: the PAIR. After all checks a pair is NEVER (a surviving match that no other night shows), ONCE (only a match that exactly one other night shows; own plates and archive together, by distinct night) or
nothing. N = Never pairs, O = Once pairs in the true match. T_k = Never pairs for shift k, over all pairs together, k = 1..n (n = 999, or 599 in the fallback).
W of a pair = open shared area at the true place / mean open shared area over the shifts.
  p_rank   = (1 + number of k with T_k >= n) / (number of shifts + 1) x the product of the n largest W of the surviving pairs; the smallest of these over n = 3..N, at most 1
  p_weight : h_i = number of the n shifts with a hit in pair i; x_i = 1 if the true match is a hit; m_i = x_i + h_i of n+1 labels in all.
             chance that the true label is a hit by luck: q_i = W_i m_i / (W_i m_i + n + 1 - m_i), but never below the floor W_i (1 + sum of h) / (n x number of pairs), so no pair counts as impossible.
             p_weight = exact P(sum of independent yes/no draws with chances q_i >= N)
  p = the larger of the two. FOUND: N - O >= 3 and p <= 0.0075."""
import numpy as np
from settings import ALPHA,MAXIMG,GOAL,BASE
from scipy.stats import chi2
NMIN=3
def ul(n): return float(chi2.ppf(.95,2*n+2)/2)          # one-sided 95% Poisson limit, no background taken off: 3.00 4.74 6.30 7.75
def tail(p,n):
    if n==0: return 1.
    d=np.zeros(n+1); d[0]=1.
    for q in p[p>0]: top=d[n]+d[n-1]*q; d[1:]=d[1:]*(1-q)+d[:-1]*q; d[0]*=1-q; d[n]=top
    return float(d[n])
def tail_fast(p,n):
    """same as tail for many small chances: groups of equal chance would be slow, so use the characteristic function"""
    if n==0: return 1.
    z=np.exp(-2j*np.pi*np.arange(n+40)/(n+40)); u,c=np.unique(np.round(p,12),return_counts=True); f=np.exp((c[:,None]*np.log(1-u[:,None]+u[:,None]*z[None])).sum(0)); return float(max(0.,1-np.fft.ifft(f).real[:n].sum()))
def p_rank(x0,T,W,how='safe'):
    """how: 'none', 'mean', 'largest', 'product' of W over the survivors; 'top3' product of the three largest W;
    'safe' = the smallest, over n = 3..N, of (rank for n) x (product of the n largest W). The events 'N is at least n' lie inside each other, but the W's are picked from the data,
    so no proof is claimed: that the false rate stays below the share rests on the simulation alone (`stats.py null`). W is never taken below 1. For N below 3, p = 1"""
    N=int(x0.sum()); T=np.asarray(T); r=lambda n:(1+int((T>=n).sum()))/(len(T)+1); w=np.sort(np.maximum(W[x0>0],1.))[::-1]
    if N<NMIN: return 1.          # fewer than 3 pairs can never be 'found': p is set to 1
    if how=='safe': return min([1.]+[r(n)*float(np.prod(w[:n])) for n in range(NMIN,N+1)])
    return min(1.,r(N)*{'none':1.,'mean':w.mean(),'largest':w[0],'product':float(np.prod(w)),'top3':float(np.prod(w[:3]))}[how])
def p_weight(x0,h,W,n,tail=tail):
    if x0.sum()<NMIN: return 1.
    W=np.maximum(W,1.); m=np.minimum(x0+h,n+1).astype(float); q=np.maximum(W*m/(W*m+n+1-m),W*(1+h.sum())/(n*len(W))); return tail(np.minimum(q,1.),int(x0.sum()))
def p_chance(x0,h,W,T): return max(p_rank(x0,T,W),p_weight(x0,h,W,len(T)))
def after_extra(x0,x1,h,W,T):
    """x0, x1: Never pairs before and after the step 'all nights for true survivors' (x1 <= x0). p_weight can only grow when a pair leaves; p_rank could shrink, because the product of W loses a factor.
    So the larger of the values before and after is used, and Once is kept as it was: N - O can only get smaller"""
    assert (x1<=x0).all(); return max(p_chance(x0,h,W,T),p_chance(x1,h,W,T) if x1.sum() else 1.)
def outcome(N,O,p1,N0=None):
    """N after the extra step, N0 before it. 'Limit' only if nothing survived even before"""
    return 'FOUND' if N-O>=NMIN and p1<=ALPHA else 'LIMIT' if (N if N0 is None else N0)==0 else 'INCONCLUSIVE'
# ---------- simulated lists
def draw(rng,mu,gap,dep,n=999,np_=600,groups=12):
    """one list with chance matches only. mu: expected chance pairs at the TRUE place. gap: share of clean places lost at a shift. dep: how pairs hang together"""
    L=np.full(np_,gap) if not isinstance(gap,str) else rng.choice([.1,.15,.3,.5],np_); W=1/(1-L); d=np.ones(np_)
    if 'bad' in dep: d=rng.gamma(.1,10,np_)
    if 'high' in dep: d=(W>=np.quantile(W,.85))+0. if W.std()>0 else d
    d=d/d.mean()*mu/np_; x0=np.zeros(np_,int); T=np.zeros(n,int); h=np.zeros(np_,int); c=rng.integers(groups if 'cameras' in dep else 1,size=np_)
    for g in range(c.max()+1):
        i=np.flatnonzero(c==g); f=rng.gamma(1,1.,n+1) if ('common' in dep or 'cameras' in dep) else np.ones(n+1)          # factor per match number: some shifts richer in all pairs, or in all pairs of one kind of camera
        x0[i]=rng.random(len(i))<1-np.exp(-d[i]*f[0]); r=d[i]/W[i]; k=rng.poisson(r.sum()*f[1:].sum())
        if k: a=i[rng.choice(len(i),k,p=r/r.sum())]; b=rng.choice(n,k,p=f[1:]/f[1:].sum()); u=np.unique(a*n+b); np.add.at(T,u%n,1); np.add.at(h,u//n,1)
    return x0,h,T,W
NIGHTS=np.array([10]*1)      # replaced by the measured list of usable nights (nights_usable.csv)
def objects(rng,rare,v,nights,np_=600):
    k=rng.poisson(rare); n=rng.choice(nights,k); s=rng.binomial(n,v); return int(((s==0)&(n>=10)).sum()),int(((s==1)&(n>=10)).sum())
def nul(np_,n,gap,mu,dep,M,seed,trig=False):
    """share of lists with N >= 3 and with p <= ALPHA (rank, weights, larger of both). trig: the list starts with 999 shifts and falls back to the first 599 when its own shifted and true matches make more than 8,000 pictures (2 each), as in the plan"""
    rng=np.random.default_rng(seed); c=np.zeros(5); clock=np_=='clock'
    for _ in range(M):
        N=int(rng.integers(BASE,GOAL+1)) if clock else np_; x0,h,T,W=draw(rng,mu*N/600 if clock else mu,gap,dep,n,N); u=n
        if trig and 2*(h.sum()+x0.sum())>MAXIMG: x0,h,T,W=cut(rng,x0,h,T,W); u=599
        c[4]+=u!=n
        if x0.sum()<NMIN: continue
        r,w=p_rank(x0,T,W),p_weight(x0,h,W,u,tail_fast); c[:4]+=1,r<=ALPHA,w<=ALPHA,max(r,w)<=ALPHA
    return c/M
def cut(rng,x0,h,T,W):
    """keeps the first 599 of 999 shifts. draw() does not keep which pair hit which shift, so the hits of each pair are thinned at random to the number that fell into the first 599"""
    T1=T[:599]; k=int(T1.sum()); a=np.repeat(np.arange(len(h)),h); a=rng.permutation(a)[:k]; return x0,np.bincount(a,minlength=len(h)),T1,W
if __name__=='__main__':
    import sys; M=int(sys.argv[2]) if len(sys.argv)>2 else 4000; np_=(sys.argv[3] if sys.argv[3]=='clock' else int(sys.argv[3])) if len(sys.argv)>3 else 600; f=1. if np_=='clock' else np_/600; worst=0
    if sys.argv[1]=='null':
        print('clock: every list stops at its own random N, 600 to 1500, that has nothing to do with the results (any fixed distribution of N keeps the rate, because the rate holds at each N)') if np_=='clock' else None; print(f'chance matches only, {M} lists of {np_} pairs per line, threshold {ALPHA}; error of one line about {(ALPHA*(1-ALPHA)/M)**.5:.4f}. Not simulated here: viewers, nights, undecided matches, two-station geometry (their effect: plan_sim.py)'); print(f"{'shifts lost chance dependence':46s} N>=3 | rank   | weight | FINAL  | 599 used"); q=0
        for n,trig in((999,True),(599,False)):
            for gap in((.0,.1,'mixed') if len(sys.argv)>4 else (.0,.1,.3,'mixed')):
                for mu in((float(sys.argv[4]),2*float(sys.argv[4])) if len(sys.argv)>4 else (.3*f,1.3*f,3*f,6*f) if n==999 else (1.3*f,6*f)):
                    for dep in('none','common','cameras','cameras+bad pairs','high-W pairs'):
                        if dep=='high-W pairs' and gap!='mixed' or n==599 and gap in(.1,.3): continue
                        q+=1; c=nul(np_,n,gap,mu,dep,M,q,trig); worst=max(worst,c[3]); print(f'{n} {str(gap):6s}{mu:5.1f}  {dep:26s} {c[0]:.3f} | {c[1]:.4f} | {c[2]:.4f} | {c[3]:.4f} | {c[4]:.2f}',flush=True)
        print(f'largest FINAL rate in any line {worst:.4f}, allowed {ALPHA}')
