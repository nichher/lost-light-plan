"""limit.py : X, the expected finds, and X5, its low end. The only place where they are worked out before KIND (summary.py calls it, divides X and X5 by KIND, and states no limit if KIND is above 1.5; appendix A). Recipe in words: appendix A of the rules.
Only the TESTED BAND counts: flashes from 2.2 magnitudes brighter than the limit L of the pair down to L, and never brighter than magnitude 8. Hidden flashes lie evenly in this band; nothing outside it enters X.
  r(b,m)  = R b ln(10) 10^(-b (P - (m - s)))  per magnitude, square degree, hour.  R = 107,875 / 502.4 / 36 / 3 (a third of the marks), P = 20.0 - 2.5 log10(47.5 x 60), s = 0.2 + 2.5 log10(t x 60), t = the longer exposure of the pair in minutes
  e(i,k)  = A(i) T(i) (L(i) + 0.5 - 8) x mean over the open flashes j of kind k in pair i of [ g(i,j) r(b,m(j)) if m(j) is in the band, else 0 ]
  F(k)    = H / O, at most 1. H = sum over the hidden flashes of kind k that are Never or undecided after both viewers and the first nights, of A T r(b,m) / (pi q); O = sum over ALL hidden flashes of kind k, of e(i,k) / pi, i its pair.
            pi = chance with which its pair was drawn, q = density with which its brightness was drawn (hide.py). So 1 / (pi q) puts every slope and every pair back to its weight in X. A pair drawn twice is one cluster
  c       = min(1, sum e(i,S) / max(sum e(i,M), 1e-30)) for every kind but S and M, worked out anew in every draw from that draw's weighted sums c(d) (model images are found more easily than copies of real stars); c = 0 if sum e(i,S) is 0, also if both sums are 0; c = 1 if kind M is absent
  X(k,b)  = F(k) c sum over i of e(i,k).      Kinds without own F: the smallest of the three.
X5 = 5% point of 10,000 draws (numpy PCG64, seed 62): all N pairs drawn again, the pairs with hidden flashes drawn again WITH all their hidden flashes, c worked out anew, and the brightness step between a Palomar mark and our plates wrong by a normal error of 0.3 magnitudes common to all plates (x 10^(b e)). 0.3 since version 6.5 (0.1 before): it holds the colour step (assumed 0.2), the colour errors of the plates and the zero point together.
ORDER OF THE DRAWS, for each slope anew from the start: first 10,000 times integers(N, size N), pairs in search order; then, if there are hidden flashes, 10,000 times integers(C, size C), C = pairs that hold hidden flashes of S, U, F, in order of their names; then normal(0, 0.3, 10,000). Draw d uses the d-th of each. 5% point = numpy percentile, linear: value at place 499.95 of the sorted draws, counted from 0."""
import numpy as np
RATE=107875/502.4/36/3; PAL=20.0-2.5*np.log10(47.5*60); BS=(.16,.30,.43,.60); BAND=2.2; BRIGHT=8.; NDRAW=10000; SEED=62; SCALE=.3; KH=('S','U','F')
def shift(t): return .2+2.5*np.log10(t*60)
def rate(b,m,t): return RATE*b*np.log(10)*10**(-b*(PAL-(m-shift(t))))
def inband(m,lim): return (m>=np.maximum(BRIGHT,lim-BAND))&(m<=lim)
def exposure(pairs,opened,kinds,b,band=True):
    """pairs: {name: dict(at = A x T, lim, t)}; opened: {(name, kind): (magnitudes, g)} -> e, one row a pair, one column a kind"""
    o=np.zeros((len(pairs),len(kinds)))
    for i,(n,x) in enumerate(pairs.items()):
        for j,k in enumerate(kinds):
            if (n,k) in opened: m,g=opened[n,k]; o[i,j]=x['at']*(x['lim']+.5-BRIGHT)*float((rate(b,m,x['t'])*g*(inband(m,x['lim']) if band else 1.)).mean())
    return o
def limit(pairs,opened,hidden,kinds,b,draws=NDRAW,seed=SEED,scale=SCALE,full=False):
    """hidden: list of dict(pair, shape, mag, ok, pi, q); None before the hidden test (F = 1). -> {kind: (X, X5)}, {kind: F}, {kind: effective number of hidden flashes = (sum w)^2 / sum w^2, w = weight of a hidden flash in H}, number of clusters"""
    N=list(pairs); e=exposure(pairs,opened,kinds,b); col={k:j for j,k in enumerate(kinds)}; rng=np.random.default_rng(np.random.PCG64(seed)); C=np.zeros((draws+1,len(N)),np.float32); C[0]=1
    for d in range(1,draws+1): C[d]=np.bincount(rng.integers(len(N),size=len(N)),minlength=len(N))
    tot=C@e; low=np.ones((draws+1,3)); eff={}; cl=[]
    if hidden:
        H=[h for h in hidden if h['shape'] in KH]; assert all(h['pair'] in pairs for h in H); cl=sorted({h['pair'] for h in H}); p={n:i for i,n in enumerate(cl)}; ix={n:i for i,n in enumerate(N)}; Hh=np.zeros((len(cl),3)); Oo=np.zeros((len(cl),3)); ww={k:[] for k in KH}
        for h in H: x=pairs[h['pair']]; i,j=p[h['pair']],KH.index(h['shape']); w=x['at']*float(rate(b,h['mag'],x['t']))/(h['pi']*h['q']) if h['mag']>=BRIGHT else 0.; Hh[i,j]+=w*bool(h['ok']); Oo[i,j]+=e[ix[h['pair']],col[h['shape']]]/h['pi']; ww[h['shape']].append(w)
        D=np.zeros((draws+1,len(cl))); D[0]=1
        for d in range(1,draws+1): D[d]=np.bincount(rng.integers(len(cl),size=len(cl)),minlength=len(cl))
        h1,o1=D@Hh,D@Oo; low=np.where(o1>0,np.minimum(1.,h1/np.maximum(o1,1e-30)),0.); eff={k:float(sum(v)**2/max(sum(x*x for x in v),1e-300)) for k,v in ww.items()}
    c=np.minimum(1.,tot[:,col['S']]/np.maximum(tot[:,col['M']],1e-30)) if 'M' in col else np.ones(draws+1); f=10**(b*np.r_[0.,rng.normal(0,scale,draws)]); o={}
    for k in kinds: x=tot[:,col[k]]*(1. if k in 'SM' else c)*(low[:,KH.index(k)] if k in KH else low.min(1))*f; o[k]=(float(x[0]),float(np.percentile(x[1:],5)))+((x,) if full else ())
    return o,dict(zip(KH,low[0].tolist())),eff,len(cl)
def untested(pairs,opened,kinds,b):
    """share of what the open flashes would bring that lies outside the tested band, per kind: (brighter, fainter than L)"""
    a=exposure(pairs,opened,kinds,b,False).sum(0); q=exposure(pairs,opened,kinds,b).sum(0); f=exposure(pairs,{k:(m,g*(m>pairs[k[0]]['lim'])) for k,(m,g) in opened.items()},kinds,b,False).sum(0); return {k:(float((a[j]-q[j]-f[j])/a[j]) if a[j] else 0.,float(f[j]/a[j]) if a[j] else 0.) for j,k in enumerate(kinds)}
