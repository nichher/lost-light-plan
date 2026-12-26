"""knock2.py : a trial, NOT used by the contest (it catches fewer invented knocks, knock2.txt). knock.py with one condition more: the count at the true offset must be larger than at EVERY one of the 24 control offsets.
So the check rests on a rank among 25 (chance at most 1 in 25 for one bright star), not on a probability smaller than its controls can show. The binomial number of knock.py stays as a second, stricter threshold; it is a score, not a chance.
A match that knock.py would let pass also passes here. python3 knock2.py test : the same 18 used plates and invented knocks as knock.txt -> knock2.txt"""
import sys,numpy as np,knock
from scipy.stats import binom
from core import AS,BU
class Plate(knock.Plate):
    def ask(s,u,G):
        p=s.flat(u)[0]; near=[j for j in s.t.query_ball_point(p,knock.RMAX) if s.G[j]<G-1. and np.hypot(*(s.xy[j]-p))>s.r]; tested=False; bright=np.flatnonzero(BU@u>np.cos(knock.RMAX/AS))
        if not near and not len(bright): return 'no star near'
        for j in near:
            d=p-s.xy[j]; m=G-s.G[j]; o=s.order[s.G[s.order]+m<s.lim-.5]; o=o[(o!=j)&(np.hypot(*(s.xy[o]).T)<s.rad-720)][:knock.NTRY]
            if len(o)<knock.NMIN: continue
            tested=True; x=s.xy[o]; k=int(s.repeats(x,m,d[None],s.G[o])[0])
            if k<3 or k<.15*len(o): continue
            a=2*np.pi*np.arange(1,knock.NDIR+1)/(knock.NDIR+1); D=np.c_[d[0]*np.cos(a)-d[1]*np.sin(a),d[0]*np.sin(a)+d[1]*np.cos(a)]; q=s.repeats(x,m,D,s.G[o]); c=max(q.sum()/(knock.NDIR*len(o)),1/(knock.NDIR*len(o)))
            if k>q.max() and binom.sf(k-1,len(o),min(c,.99))*len(near)<.001: return 'second image'
        return 'no repeat' if tested else 'untested'
if __name__=='__main__':
    src=open('knock.py').read(); src=src[src.index("if __name__=='__main__':"):].replace("'knock.txt'","'knock2.txt'"); exec(compile(src,'knock_test','exec'),{**{k:getattr(knock,k) for k in dir(knock) if not k.startswith('__')},'Plate':Plate,'__name__':'__main__'})
