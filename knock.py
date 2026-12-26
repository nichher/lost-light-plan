"""knock.py : second images of bright stars. A knock on a shared mount (or a plate exposed twice) puts a faint copy of every bright star at the SAME offset on the plate; two cameras on one mount can then both show a 'new spot' at one place.
The check, for one spot on ONE plate (so it is the same for true, shifted and planted matches, and needs no knowledge of the mount):
  1. Work in the flat plane of the plate. For every brighter source c within 10 arcmin (at least 1 magnitude brighter): offset d = spot - c, step in brightness m = spot - c.
  2. Take up to 60 other sources, the brightest ones first, whose copy m fainter would still be 0.5 magnitudes above the limit of the plate and that lie 12 arcmin or more inside the measured area. Count how many have a source at + d (within the match radius)
     whose step in brightness is m within 1 magnitude.
  3. Control: the same count for 24 offsets of the same length in other directions; their mean is the chance rate.
  4. REPEATS if at least 3 others show it, at least 15% of those tried, and the binomial chance (chance rate, at least 1 in the number tried x 24) times the number of sources c is below 0.001: the match is out ('second image').
     NO STAR NEAR if nothing brighter lies within 10 arcmin: no second image is possible.
     UNTESTED if no offset of a source c 1 to 8 magnitudes brighter could be tried on at least 8 others: the match stays, but the result says 'second image not excluded' next to it. Such a match alone never carries a 'found': see the rules.
python3 knock.py test : practice plates only -> knock.txt"""
import sys,numpy as np
from scipy.spatial import cKDTree
from scipy.stats import binom
from core import RM0,AS,BU,BR
RMAX,NTRY,NMIN,NDIR=600.,60,8,24
class Plate:
    def __init__(s,P,u=None,G=None):
        u=np.asarray(P['allu'] if u is None else u,float); s.G=np.asarray(P['allG'] if G is None else G,float); s.lim=float(P['depth']); s.r=RM0*float(P['q']); c=np.asarray(P['allu'],float).mean(0); s.c=c/np.linalg.norm(c)
        e=np.cross([0,0,1.],s.c); s.e=e/np.linalg.norm(e); s.n=np.cross(s.c,s.e); s.xy=s.flat(u); s.t=cKDTree(s.xy); rr=np.hypot(*s.xy.T); s.rad=np.percentile(rr,99); s.order=np.argsort(s.G)
    def flat(s,u): u=np.atleast_2d(u); w=u@s.c; return np.c_[u@s.e/w,u@s.n/w]*AS
    def repeats(s,x,m,d,n0):
        """x: places of the others; d: (k,2) offsets -> count for each offset"""
        out=[]
        for v in d:
            q=s.t.query_ball_point(x+v,s.r); out.append(sum(any(abs(s.G[j]-g-m)<=1. for j in z) for z,g in zip(q,n0)))
        return np.array(out)
    def ask(s,u,G):
        p=s.flat(u)[0]; near=[j for j in s.t.query_ball_point(p,RMAX) if s.G[j]<G-1. and np.hypot(*(s.xy[j]-p))>s.r]; tested=False
        bright=np.flatnonzero(BU@u>np.cos(RMAX/AS))          # very bright stars are often missing from the list of sources
        if not near and not len(bright): return 'no star near'
        for j in near:
            d=p-s.xy[j]; m=G-s.G[j]; o=s.order[s.G[s.order]+m<s.lim-.5]; o=o[(o!=j)&(np.hypot(*(s.xy[o]).T)<s.rad-720)][:NTRY]
            if len(o)<NMIN: continue
            tested=True; x=s.xy[o]; k=int(s.repeats(x,m,d[None],s.G[o])[0])
            if k<3 or k<.15*len(o): continue
            a=2*np.pi*np.arange(1,NDIR+1)/(NDIR+1); D=np.c_[d[0]*np.cos(a)-d[1]*np.sin(a),d[0]*np.sin(a)+d[1]*np.cos(a)]; c=max(s.repeats(x,m,D,s.G[o]).sum()/(NDIR*len(o)),1/(NDIR*len(o)))
            if binom.sf(k-1,len(o),min(c,.99))*len(near)<.001: return 'second image'
        return 'no repeat' if tested else 'untested'
if __name__=='__main__':
    import csv,seal,os; K=seal.key(os.environ['HP_KEYS'],'result.key'); H=os.environ['HP_HOME']; rng=np.random.default_rng(7); pl=[(r['name'],p) for r in csv.DictReader(open('viewer_pairs.csv')) for p in(r['A'],r['B'])]; tot=np.zeros(4,int); inj={}
    print('A. Spots of the seen practice plates (up to 150 a plate) as they are: how many are called a second image, how many cannot be tested')
    for n,p in pl:
        P=seal.get(H+f'plates/{p}.bin',K); S=Plate(P); i=np.arange(len(P['u'])); i=rng.permutation(i)[:150]; a=[S.ask(P['u'][k],float(P['G'][k])) for k in i]; c=np.array([len(a),a.count('second image'),a.count('untested'),a.count('no star near')]); tot+=c; line=f'{n} {p}: {c[0]} spots, second image {c[1]}, untested {c[2]}, no star near {c[3]}'
        # B. invented knock: every source gets a copy m fainter at one offset; easy: 80% of the copies above the limit are found, places 3 arcsec off, brightness 0.3 magnitudes off; hard: 45%, 6 arcsec, 0.5
        r=[]
        for m,sh,sp,sg in((2.,.8,3,.3),(3.5,.8,3,.3),(5.,.8,3,.3),(2.,.45,6,.5),(3.5,.45,6,.5)):
            d=rng.uniform(60,500); t=rng.uniform(0,2*np.pi); d=np.array([d*np.cos(t),d*np.sin(t)]); k=np.flatnonzero((S.G+m<S.lim)&(rng.random(len(S.G))<sh)); x=S.xy[k]+d+rng.normal(0,sp,(len(k),2)); g=S.G[k]+m+rng.normal(0,sg,len(k)); u=S.c+(x[:,:1]*S.e+x[:,1:]*S.n)/AS; u/=np.linalg.norm(u,axis=1,keepdims=True)
            T=Plate(P,np.r_[P['allu'],u],np.r_[P['allG'],g]); ok=np.flatnonzero((np.hypot(*x.T)<S.rad)&(g<S.lim-.8)); z=rng.permutation(ok)[:25]; b=[T.ask(u[q],g[q]) for q in z]; r.append((len(b),b.count('second image'),b.count('untested'),len(ok))); v=inj.setdefault((m,sh),np.zeros(3,int)); v+=r[-1][:3]
        print(line+' | invented knock, copies 2 / 3.5 / 5 mag fainter, then 2 / 3.5 hard: caught '+' / '.join(f'{b} of {a} (untested {c}; {e} copies)' for a,b,c,e in r),flush=True)
    print(f'ALL real spots: {tot[0]}, second image {tot[1]}, untested {tot[2]}, no star near {tot[3]}, tested without a repeat {tot[0]-tot[1:].sum()}'); [print(f'ALL invented, {m[0]} mag fainter, {m[1]:.0%} of the copies found: {v[0]} spots, caught {v[1]}, untested {v[2]}') for m,v in inj.items()]
