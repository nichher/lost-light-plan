"""null_w.py (second version, 24 December: in the first one two matches of one pair in one sky were joined before the thinning by the common factor; that gave the true skies more matches than the shifts and broke the symmetry) : null_w, the false rate of the statistic with everything uneven at once. sims.py run WORKER WORKERS | merge | count. Random numbers only; no plates, no names.
W (sky open at the true place / at the shifts) differs from pair to pair between 1.04 and 1.24, higher for coarse scans, for two stations and in crowded fields; crowded and two-station pairs also have more chance matches. The program sees W with an error of 2% and adds two errors, as in the plan
('cushion'), or, as a stress, sees it 3% too low ('W too low'). Matches of one night, of one pair of cameras, or of all pairs go up and down together in every shift; 'all' = the three at once. More than 20,000 pictures: the first 599 shifts. Every table of shifts is tested with 100 true skies."""
import os,sys,json,time,numpy as np,stats
H=os.path.dirname(os.path.abspath(__file__))+'/'; Z=np.load(H+'null_w_inputs.npz'); O=H+'null_w_out/'; os.makedirs(O,exist_ok=True); NN=(600,1500,2100); K=100; CUT=(.0075,.0070,.0069)
def fac(rng,k,size):          # gamma of mean 1 and shape k
    return rng.gamma(k,1/k,size)
def table(rng,N,kn,kc,r,a,c,n):
    """n skies -> for each a sorted list of the pairs with a match"""
    cell,ci=np.unique(np.c_[a,c],axis=0,return_inverse=True); ci=ci.ravel(); rc=np.bincount(ci,r); f=np.tile(rc,(n,1))
    if kn: f*=fac(rng,kn,(n,a.max()+1))[:,cell[:,0]]
    if kc: f*=fac(rng,kc,(n,c.max()+1))[:,cell[:,1]]
    q=np.cumsum(f.ravel()); m=rng.poisson(q[-1]); x=np.searchsorted(q,rng.random(m)*q[-1]); k,e=x//len(cell),x%len(cell); o=np.argsort(ci,kind='stable'); st=np.r_[0,np.cumsum(np.bincount(ci))]; cr=np.r_[0,np.cumsum(r[o])]
    p=o[np.clip(np.searchsorted(cr,cr[st[e]]+rng.random(m)*(cr[st[e+1]]-cr[st[e]]),side='right')-1,0,N-1)]; return k*N+p          # every match, also two of one pair in one sky; they are counted once only at the end (see null: once)


LINK=dict(none=(None,None,0),shifts=(None,None,1),cameras=(None,.25,0),nights=(.25,None,0),all=(.5,.5,1))
def null(N,mul,link,world,seed,tables=400):
    rng=np.random.default_rng(seed); kn,kc,com=LINK[link]; two,co=Z['two'][:N],Z['coarse'][:N]; a=np.unique(Z['night'][:N],return_inverse=True)[1]; c=np.unique(Z['cam'][:N],return_inverse=True)[1]; n3=0; hit=np.zeros((tables,len(CUT))); fb=0
    for t in range(tables):
        cr=rng.gamma(2,.5,N); r=np.where(two,3.6837e-3,1.6366e-3)*mul*cr; W=np.clip(1.05+.03*co+.04*two+.03*np.minimum(cr,3)+rng.normal(0,.02,N),1.04,1.24); see=W*(1+rng.normal(0,.02,N)); U=np.maximum(see*1.04 if world=='cushion' else W*.97,1.)
        if world=='one': W=U=np.ones(N)          # no lost sky at all: here symmetry gives a bound of 7 in 1,000
        n=999; b=np.arange(N)
        if com: f=rng.gamma(1,1.,n+K); sh=[]; 
        def sky(rr,m,ff):
            if ff is None: return np.unique(table(rng,N,kn,kc,rr,a,c,m))
            z=table(rng,N,kn,kc,rr*ff.max(),a,c,m); return np.unique(z[rng.random(len(z))<ff[z//N]/ff.max()])          # the same factor for all pairs of a shift
        z=sky(r/W,n,f[:n] if com else None); y=sky(r,K,f[n:] if com else None)
        if 2*(len(z)+len(y)/K)>stats.MAXIMG: n=599; z=z[z<n*N]; fb+=1
        h=np.bincount(z%N,minlength=N); T=np.bincount(z//N,minlength=n); q=y//N
        for k in np.flatnonzero(np.bincount(q,minlength=K)>=3):
            x0=np.zeros(N,int); x0[y[q==k]%N]=1; n3+=1; p=stats.p_rank(x0,T,U)
            if p<=CUT[0]: p=max(p,stats.p_weight(x0,h,U,n,stats.tail_fast)); hit[t]+=[p<=x+1e-12 for x in CUT]
    return dict(n3=n3,fb=fb,hits=hit.tolist())
def tasks():
    o=[]; s=0
    for N in NN:
        for mul in(.1,1.,3.):
            for link in LINK:
                for w in('cushion','low'):
                    s+=1; o+=[(f'null_{s:02d}_{p:02d}',null,(N,mul,link,w,11_000_000+100*s+p)) for p in range(24 if link in('shifts','all') else 8)]
    for N in NN:
        for mul in(1.,3.,4.5):
            for link in('shifts','all'): s+=1; o+=[(f'null_{s:02d}_{p:02d}',null,(N,mul,link,'one',11_000_000+100*s+p)) for p in range(24)]
    return o
def merge():
    J={f[:-5]:json.load(open(O+f)) for f in os.listdir(O) if f.endswith('.json')}; G={}; A=tasks(); print('missing',sum(t[0] not in J for t in A)); o=[]
    for n,_,a in A:
        if n in J: G.setdefault(a[:4],[]).append(J[n])
    for a,v in G.items(): h=np.concatenate([x['hits'] for x in v])/K; e=h.std(0,ddof=1)/len(h)**.5; o.append(f"N {a[0]:5d}  chance x {a[1]:3.1f}  linked: {a[2]:8s} W {a[3]:8s} | N>=3 {sum(x['n3'] for x in v)/len(h)/K:.3f} | 599 used {sum(x['fb'] for x in v)/len(h):.2f} | false at p limit "+', '.join(f"{c}: {100*m:.3f}% (95% end {100*(m+1.645*s):.3f})" for c,m,s in zip(CUT,h.mean(0),e))+f' | {len(h)*K} lists')
    open(H+'null_w.txt','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
if __name__=='__main__':
    if sys.argv[1]=='count': print(sum(f.endswith('.json') for f in os.listdir(O)),'of',len(tasks()),'pieces'); sys.exit()
    if sys.argv[1]=='merge': merge(); sys.exit()
    w,n=int(sys.argv[2]),int(sys.argv[3]); A=tasks(); np.random.default_rng(1).shuffle(I:=list(range(len(A))))
    for i in I[w::n]:
        m,f,a=A[i]
        if os.path.exists(O+m+'.json'): continue
        t=time.time(); r=f(*a); r['secs']=round(time.time()-t,1); open(O+m+f'.tmp{w}','w').write(json.dumps(r)); os.replace(O+m+f'.tmp{w}',O+m+'.json')
