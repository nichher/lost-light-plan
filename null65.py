"""null65.py : false rate of the statistic (stats.py) for the FINAL list of 2,100 pairs: nights, cameras, stations (null65_inputs.csv) and W (w2100.csv) are those of run_order.csv. null62.py did the same with the list of version 6.1. Random numbers only.
null65.py run WORKER WORKERS | merge | count | same
worlds: 'line' = W of each pair from its line in w2100.csv plus the scatter of the 9 measured pairs, never below 1, NO upper cut; 'cut' = the same, but never above 1.177, the largest W that was measured (that is what null62.py did); 'one' = W = 1 everywhere, seen exactly (worst case).
In 'line' and 'cut' the statistic sees W with an error of 1.5% and adds two errors, as in the real run. excess: the true sky has that many times the chance matches that the shifts and W say.
Linked: 'shifts' = all pairs of a shift richer or poorer together; 'all' = shifts, nights and cameras at once. The true skies get their factors from the same law as the shifts.
How many shifts: the rule of the plan itself in every list: more than 20,000 pictures (2 for each true or shifted match) -> the first 599, else 999. The count of pictures holds the shifts and one true sky; the mean of the 100 true skies of a table stands for it.
Every table of shifts is tested with 100 true skies; the error comes from the scatter between tables."""
import os,sys,json,time,csv,numpy as np,stats
H=os.path.dirname(os.path.abspath(__file__))+'/'; K=100; A_=stats.ALPHA
I=list(csv.DictReader(open(H+'null65_inputs.csv'))); Z={k:np.array([int(r[k]) for r in I]) for k in('night','cam','two')}; WW=list(csv.DictReader(open(H+'w2100.csv'))); assert [r['name'] for r in I]==[r['name'] for r in WW]
WL=np.array([float(r['W']) for r in WW]); SC=np.array([float(r['scatter']) for r in WW]); WMAX=1.177
def table(rng,N,kn,kc,r,a,c,n):
    """n skies -> every match as sky x N + pair (also two of one pair in one sky)"""
    cell,ci=np.unique(np.c_[a,c],axis=0,return_inverse=True); ci=ci.ravel(); rc=np.bincount(ci,r); f=np.tile(rc,(n,1))
    if kn: f*=rng.gamma(kn,1/kn,(n,a.max()+1))[:,cell[:,0]]
    if kc: f*=rng.gamma(kc,1/kc,(n,c.max()+1))[:,cell[:,1]]
    q=np.cumsum(f.ravel()); m=rng.poisson(q[-1]); x=np.searchsorted(q,rng.random(m)*q[-1]); k,e=x//len(cell),x%len(cell); o=np.argsort(ci,kind='stable'); st=np.r_[0,np.cumsum(np.bincount(ci))]; cr=np.r_[0,np.cumsum(r[o])]
    p=o[np.clip(np.searchsorted(cr,cr[st[e]]+rng.random(m)*(cr[st[e+1]]-cr[st[e]]),side='right')-1,0,N-1)]; return k*N+p
LINK=dict(shifts=(None,None),all=(.5,.5))
def null(N,mul,link,world,ex,seed,tables=200,check=False):
    rng=np.random.default_rng(seed); kn,kc=LINK[link]; two=Z['two'][:N]>0; a=np.unique(Z['night'][:N],return_inverse=True)[1]; c=np.unique(Z['cam'][:N],return_inverse=True)[1]; n3=0; hit=np.zeros((tables,len(ex)),int); fb=np.zeros(tables,int)
    for t in range(tables):
        r=np.where(two,3.6837e-3,1.6366e-3)*mul*rng.gamma(2,.5,N)
        if world=='one': W=U=np.ones(N)
        else: W=np.clip(WL[:N]+rng.normal(0,1,N)*SC[:N],1.,WMAX if world=='cut' else None); U=np.maximum(W*(1+rng.normal(0,.015,N))*1.03,1.)
        n=999; f=rng.gamma(1,1.,n+K)
        def sky(rr,m,ff): z=table(rng,N,kn,kc,rr*ff.max(),a,c,m); return np.unique(z[rng.random(len(z))<ff[z//N]/ff.max()])
        z=sky(r/W,n,f[:n]); y0=sky(r*max(ex),K,f[n:]); u=rng.random(len(y0))          # the smaller excesses are thinned out of the largest one
        if 2*(len(z)+len(y0)/max(ex)/K)>stats.MAXIMG: n=599; z=z[z<n*N]; fb[t]=1
        h=np.bincount(z%N,minlength=N); T=np.bincount(z//N,minlength=n); s=np.bincount(T,minlength=N+2)[::-1].cumsum()[::-1]; rk=((1+s)/(n+1)).tolist(); q0=y0//N; p0=y0%N
        for e,x in enumerate(ex):
            y=u<x/max(ex); q,p=q0[y],p0[y]; cnt=np.bincount(q,minlength=K); n3+=e==0 and int((cnt>=3).sum()); st=np.r_[0,np.cumsum(cnt)]
            for k in np.flatnonzero(cnt>=3):
                g=p[st[k]:st[k+1]]; v=1.; best=1.
                for i,w in enumerate(sorted(U[g].tolist(),reverse=True),1):
                    v*=w
                    if i>=3: best=min(best,rk[i]*v)
                if check: x0=np.zeros(N,int); x0[g]=1; assert abs(stats.p_rank(x0,T,U)-best)<1e-12
                if best<=A_: x0=np.zeros(N,int); x0[g]=1; hit[t,e]+=stats.p_weight(x0,h,U,n,stats.tail_fast)<=A_+1e-12
    return dict(n3=n3,fb=fb.tolist(),hits=hit.tolist())
O=H+'null65_out/'; EX=(1.,1.025,1.05,1.10); NN=(600,900,1200,1500,1800,2100); MU=(.05,.1,.3,1.,2.3,3.,4.); PIECES=8
def tasks():
    o=[]; s=0
    for w in('line','cut','one'):
        for N in NN:
            for mul in MU:
                for link in LINK:
                    s+=1
                    if w=='cut' and N not in(600,2100): continue
                    o+=[(f'n65_{s:03d}_{p:02d}',(N,mul,link,w,EX,65_000_000+100*s+p)) for p in range(PIECES)]
    return o
def merge():
    J={f[:-5]:json.load(open(O+f)) for f in os.listdir(O) if f.endswith('.json')}; G={}; A=tasks(); miss=sum(t[0] not in J for t in A); o=[f'pieces missing: {miss} of {len(A)}']; big={}
    for n,a in A:
        if n in J: G.setdefault(a[:4],[]).append(J[n])
    for a,v in G.items():
        h=np.concatenate([x['hits'] for x in v])/K; b=np.concatenate([x['fb'] for x in v]).astype(bool); e=h.std(0,ddof=1)/len(h)**.5; m=h.mean(0)
        for i in range(len(EX)): k=(a[3],EX[i]); big[k]=max(big.get(k,(0,0,'')),(m[i]+1.645*e[i],m[i],f'N {a[0]}, chance x {a[1]}, {a[2]}')); d=big.setdefault(('over',a[3],EX[i]),[0,0]); d[0]+=m[i]+1.645*e[i]>A_; d[1]+=1
        fbt=f' ; of the lists with 599 shifts ({b.sum()*K}): {100*h[b,0].mean():.3f}' if b.any() else ''
        if b.sum()>1: k=(a[3],'599'); e5=h[b,0].std(ddof=1)/b.sum()**.5; big[k]=max(big.get(k,(0,0,'')),(h[b,0].mean()+1.645*e5,h[b,0].mean(),f'N {a[0]}, chance x {a[1]}, {a[2]}, {b.sum()*K} lists'))
        o.append(f"{a[3]:4s} N {a[0]:5d} chance x {a[1]:4.2f} linked {a[2]:6s} | N>=3 {sum(x['n3'] for x in v)/len(h)/K:.3f} | 599 {b.mean():.2f} | false in % (95% end) at excess "+', '.join(f'{x}: {100*p:.3f} ({100*(p+1.645*q):.3f})' for x,p,q in zip(EX,m,e))+fbt+f' | {len(h)*K} lists')
    o.append('LARGEST LINES'); o+=[f'{k[0]}, {k[1]}: {100*x[1]:.3f}% (95% end {100*x[0]:.3f}%) at {x[2]}' for k,x in big.items() if k[0]!='over']; o+=[f'{k[1]}, excess {k[2]}: 95% end above {100*A_:.2f}% in {x[0]} of {x[1]} lines' for k,x in big.items() if k[0]=='over']
    open(H+'null65.txt','w').write(__doc__+'\n'+'\n'.join(o)+'\n'); print('\n'.join(o))
if __name__=='__main__':
    if sys.argv[1]=='count': print(sum(f.endswith('.json') for f in os.listdir(O)),'of',len(tasks()),'pieces'); sys.exit()
    if sys.argv[1]=='merge': merge(); sys.exit()
    if sys.argv[1]=='same':
        for q in((600,1.,'all','line'),(2100,3.,'shifts','cut'),(1500,1.,'all','one')): null(*q,EX,1,4,True)
        print('p by rank is that of stats.p_rank'); sys.exit()
    os.makedirs(O,exist_ok=True); w,n=int(sys.argv[2]),int(sys.argv[3]); A=tasks(); J=np.random.default_rng(1).permutation(len(A))
    for i in J[w::n]:
        m,a=A[i]
        if os.path.exists(O+m+'.json'): continue
        t=time.time(); r=null(*a); r['secs']=round(time.time()-t,1); open(O+m+f'.tmp{w}','w').write(json.dumps(r)); os.replace(O+m+f'.tmp{w}',O+m+'.json')
