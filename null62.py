"""null62.py : false rate of the statistic with the W of the 2,100 pairs of the plan (w2100.csv, plate records), low rates, sizes between 600 and 2,100, and an excess of chance matches at the TRUE places that no shift can see. null62.py run WORKER WORKERS | merge | count. Random numbers only.
world 'plan': W of each pair = its line in w2100.csv + scatter of the 9 measured pairs (never below 1, never above 1.177, the largest one measured); the program sees it with an error of 1.5% and adds two errors. 'one': W = 1 everywhere, seen exactly (worst case).
excess r: the true sky has r times the chance matches that the shifts and W say. Linked: 'shifts' = all pairs of a shift richer or poorer together; 'all' = shifts, nights and cameras at once. The true skies get their factors from the same law as the shifts.
More than 20,000 pictures: the first 599 shifts. Every table of shifts is tested with 100 true skies."""
import os,sys,json,time,numpy as np,stats
H=os.path.dirname(os.path.abspath(__file__))+'/'; Z=np.load(H+'null_w_inputs.npz'); K=100
def fac(rng,k,size):          # gamma of mean 1 and shape k
    return rng.gamma(k,1/k,size)
def table(rng,N,kn,kc,r,a,c,n):
    """n skies -> for each a sorted list of the pairs with a match"""
    cell,ci=np.unique(np.c_[a,c],axis=0,return_inverse=True); ci=ci.ravel(); rc=np.bincount(ci,r); f=np.tile(rc,(n,1))
    if kn: f*=fac(rng,kn,(n,a.max()+1))[:,cell[:,0]]
    if kc: f*=fac(rng,kc,(n,c.max()+1))[:,cell[:,1]]
    q=np.cumsum(f.ravel()); m=rng.poisson(q[-1]); x=np.searchsorted(q,rng.random(m)*q[-1]); k,e=x//len(cell),x%len(cell); o=np.argsort(ci,kind='stable'); st=np.r_[0,np.cumsum(np.bincount(ci))]; cr=np.r_[0,np.cumsum(r[o])]
    p=o[np.clip(np.searchsorted(cr,cr[st[e]]+rng.random(m)*(cr[st[e+1]]-cr[st[e]]),side='right')-1,0,N-1)]; return k*N+p          # every match, also two of one pair in one sky; they are counted once only at the end (see null: once)


LINK=dict(shifts=(None,None,1),all=(.5,.5,1)); WW=np.genfromtxt(H+'w2100.csv',delimiter=',',names=True,dtype=None,encoding=None); WMAX=1.177          # largest W that was ever measured (9 pairs). A pair whose records say more gets this: a smaller W gives a larger false rate, so it is the careful side
def null(N,mul,link,world,ex,seed,tables=200):
    rng=np.random.default_rng(seed); kn,kc,com=LINK[link]; two=Z['two'][:N]; a=np.unique(Z['night'][:N],return_inverse=True)[1]; c=np.unique(Z['cam'][:N],return_inverse=True)[1]; n3=0; hit=np.zeros((tables,len(ex))); fb=0
    for t in range(tables):
        cr=rng.gamma(2,.5,N); r=np.where(two,3.6837e-3,1.6366e-3)*mul*cr
        if world=='one': W=U=np.ones(N)
        else: W=np.clip(WW['W'][:N]+rng.normal(0,1,N)*WW['scatter'][:N],1.,WMAX); U=np.maximum(W*(1+rng.normal(0,.015,N))*1.03,1.)
        n=999; f=rng.gamma(1,1.,n+K)
        def sky(rr,m,ff): z=table(rng,N,kn,kc,rr*ff.max(),a,c,m); return np.unique(z[rng.random(len(z))<ff[z//N]/ff.max()])
        z=sky(r/W,n,f[:n]); y0=sky(r*max(ex),K,f[n:]); u=rng.random(len(y0))          # the smaller excesses are thinned out of the largest one
        if 2*(len(z)+len(y0)/K)>stats.MAXIMG: n=599; z=z[z<n*N]; fb+=1
        h=np.bincount(z%N,minlength=N); T=np.bincount(z//N,minlength=n)
        for e,x in enumerate(ex):
            y=y0[u<x/max(ex)]; q=y//N; cnt=np.bincount(q,minlength=K); n3+=e==0 and int((cnt>=3).sum())
            for k in np.flatnonzero(cnt>=3):
                x0=np.zeros(N,int); x0[y[q==k]%N]=1; p=stats.p_rank(x0,T,U)
                if p<=.0075: hit[t,e]+=max(p,stats.p_weight(x0,h,U,n,stats.tail_fast))<=.0075+1e-12
    return dict(n3=n3,fb=fb,hits=hit.tolist())
O=H+'null62_out/'; os.makedirs(O,exist_ok=True); EX=(1.,1.025,1.05,1.10); NN=(600,900,1200,1500,1800,2100); MU=(.03,.05,.1,.3,1.,3.)
def tasks():
    o=[]; s=0
    for w in('plan','one'):
        for N in NN:
            for mul in MU:
                for link in LINK: s+=1; o+=[(f'n62_{s:03d}_{p:02d}',null,(N,mul,link,w,EX,62_000_000+100*s+p)) for p in range(24)]
    return o
def merge():
    J={f[:-5]:json.load(open(O+f)) for f in os.listdir(O) if f.endswith('.json')}; G={}; A=tasks(); print('missing',sum(t[0] not in J for t in A)); o=[]
    for n,_,a in A:
        if n in J: G.setdefault(a[:4],[]).append(J[n])
    for a,v in G.items(): h=np.concatenate([x['hits'] for x in v])/K; e=h.std(0,ddof=1)/len(h)**.5; o.append(f"{a[3]:4s} N {a[0]:5d} chance x {a[1]:4.2f} linked {a[2]:6s} | N>=3 {sum(x['n3'] for x in v)/len(h)/K:.3f} | 599 {sum(x['fb'] for x in v)/len(h):.2f} | false in % (95% end) at excess "+', '.join(f'{x}: {100*m:.3f} ({100*(m+1.645*q):.3f})' for x,m,q in zip(EX,h.mean(0),e))+f' | {len(h)*K} lists')
    open(H+'null62.txt','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
if __name__=='__main__':
    if sys.argv[1]=='count': print(sum(f.endswith('.json') for f in os.listdir(O)),'of',len(tasks()),'pieces'); sys.exit()
    if sys.argv[1]=='merge': merge(); sys.exit()
    w,n=int(sys.argv[2]),int(sys.argv[3]); A=tasks(); np.random.default_rng(1).shuffle(I:=list(range(len(A))))
    for i in I[w::n]:
        m,f,a=A[i]
        if os.path.exists(O+m+'.json'): continue
        t=time.time(); r=f(*a); r['secs']=round(time.time()-t,1); open(O+m+f'.tmp{w}','w').write(json.dumps(r)); os.replace(O+m+f'.tmp{w}',O+m+'.json')
