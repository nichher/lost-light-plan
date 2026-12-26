"""lap_sims.py : (the laptop version that made null_fixed settings 7 to 54, null_nights settings 10 to 24 and coverage.txt; pieces and seeds as printed here) three simulations of the statistic, cut into pieces. sims.py run WORKER WORKERS   |  sims.py merge  |  sims.py count
Pure random numbers: no plates, no names, no results. Every piece has its own fixed seed and writes one small file out/NAME.json when it is done; a piece whose file exists is skipped, so it can be stopped and started at any time."""
import os,sys,json,re,time,numpy as np,stats
H=os.path.dirname(os.path.abspath(__file__))+'/'; Z=np.load(H+'lap_sims_inputs.npz'); O=H+'out/'; os.makedirs(O,exist_ok=True); NN=(600,1500,2100); R=np.where(Z['two'],3.6837e-3,1.6366e-3); K=100
def fac(rng,k,size):          # gamma of mean 1 and shape k
    return rng.gamma(k,1/k,size)
def table(rng,N,kn,kc,r,a,c,n):
    """n skies -> for each a sorted list of the pairs with a match"""
    cell,ci=np.unique(np.c_[a,c],axis=0,return_inverse=True); ci=ci.ravel(); rc=np.bincount(ci,r); f=np.tile(rc,(n,1))
    if kn: f*=fac(rng,kn,(n,a.max()+1))[:,cell[:,0]]
    if kc: f*=fac(rng,kc,(n,c.max()+1))[:,cell[:,1]]
    q=np.cumsum(f.ravel()); m=rng.poisson(q[-1]); x=np.searchsorted(q,rng.random(m)*q[-1]); k,e=x//len(cell),x%len(cell); o=np.argsort(ci,kind='stable'); st=np.r_[0,np.cumsum(np.bincount(ci))]; cr=np.r_[0,np.cumsum(r[o])]
    p=o[np.clip(np.searchsorted(cr,cr[st[e]]+rng.random(m)*(cr[st[e+1]]-cr[st[e]]),side='right')-1,0,N-1)]; return np.unique(k*N+p)

def fixed(N,gap,mu,dep,seed,M=4000): return dict(M=M,c=list(map(float,stats.nul(N,999,gap,mu,dep,M,seed,True))))
def nights(N,kn,kc,w,boost,seed,tables=100):
    rng=np.random.default_rng(seed); a=np.unique(Z['night'][:N],return_inverse=True)[1]; c=np.unique(Z['cam'][:N],return_inverse=True)[1]; n=0; b=[]
    for _ in range(tables):
        r=R[:N]*rng.gamma(2,.5,N); W=np.full(N,w); z=table(rng,N,kn,kc,r/w,a,c,999); h=np.bincount(z%N,minlength=N); T=np.bincount(z//N,minlength=999); hit=0
        y=np.unique(np.concatenate([k*N+table(rng,N,kn,kc,r*fac(rng,boost,a.max()+1)[a],a,c,1) for k in range(K)])) if boost else table(rng,N,kn,kc,r,a,c,K)
        t=y//N
        for k in np.flatnonzero(np.bincount(t,minlength=K)>=3):
            x0=np.zeros(N,int); x0[y[t==k]%N]=1; n+=1; hit+=bool(stats.p_rank(x0,T,W)<=stats.ALPHA and stats.p_weight(x0,h,W,999,stats.tail_fast)<=stats.ALPHA)
        b.append(int(hit))
    return dict(n3=n,hits=b)
UL=np.array([stats.ul(n) for n in range(400)]); FG=np.array([.02,.05,.1,.2,1/3,.5,.75,1.]); T9,B=.89,300
def cover(N,burst,X,wrong,seed,M=2000):
    rng=np.random.default_rng(seed); a=Z['w'][:N].copy(); a=a/a.sum()*X/.45/T9; g=np.unique(Z['night'][:N],return_inverse=True)[1]; s60=np.flatnonzero(Z['six']); ok=np.zeros(len(FG)); third=0; wide=0.
    for _ in range(M):
        q=np.clip(.45+rng.normal(0,.2,N)+rng.normal(0,.1,g.max()+1)[g],.02,.98); c=rng.gamma(burst,1/burst,g.max()+1)[g] if burst else 1.; lam=3*(a*q*T9*c).sum(); lam0=3*(a*q*T9).sum(); o=rng.binomial(27,q)/27; h=rng.binomial(1,q[s60]*T9); ao=a*o*wrong
        i=rng.integers(N,size=(B,N)); j=rng.integers(len(s60),size=(B,len(s60))); x=ao[i].sum(1)*np.minimum(1.,h[j].mean(1)/np.maximum(o[s60][j].mean(1),1e-9)); x5=max(np.percentile(x,5),1e-9)
        n=np.minimum(rng.poisson(FG*lam),399); ok+=np.minimum(UL[n]/(3*x5),1.)>=FG-1e-12; third+=x5>=UL[n[4]]; wide+=x5/(lam0/3)
    return dict(M=M,ok=ok.tolist(),third=int(third),wide=float(wide))
WORLD=(('flashes one by one',0,0,1.),('nights differ by 200% (gamma 0.25)',.25,0,1.),('nights differ by 450% (gamma 0.05)',.05,0,1.),('flashes one by one, slope 0.30',0,1,1.),('our exposure 17% too high (error of the model, not in X5)',0,0,1.17))
def tasks():
    o=[]; s=0
    for N in NN:
        for gap in(0.,.1):
            for mu in(1.4,3,6):
                for dep in('none','common','cameras'):
                    s+=1
                    if s>6: o+=[(f'fixed_{s:02d}_{p}',fixed,(N,gap,mu*N/600,dep,7_000_000+100*s+p)) for p in range(10)]          # settings 1 to 6 are finished on the server
    s=0
    for N in NN:
        for v in((1,None,1,0),(.25,None,1,0),(None,1,1,0),(None,.25,1,0),(.25,.25,1,0),(.25,.25,1.11,0),(.25,None,1,1),(.25,None,1,.25)):
            s+=1
            if s>9: o+=[(f'nights_{s:02d}_{p}',nights,(N,*v,8_000_000+100*s+p)) for p in range(8)]          # settings 1 to 9 are finished on the server
    s=0
    for a,N in enumerate(NN):
        for l,b,flat,w in WORLD: s+=1; o+=[(f'cover_{s:02d}_{p}',cover,(N,b,float((Z['XF30'] if flat else Z['XF43'])[a]),w,9_000_000+100*s+p)) for p in range(10)]
    return o
def merge():
    J={f[:-5]:json.load(open(O+f)) for f in os.listdir(O) if f.endswith('.json')}; A=tasks(); miss=[t[0] for t in A if t[0] not in J]; print('pieces missing:',len(miss)); G={}
    for n,f,a in A:
        if n in J: G.setdefault(n.rsplit('_',1)[0],[]).append((a,J[n]))
    o={'fixed':[],'nights':[],'cover':[]}
    for g,v in G.items():
        k=g.split('_')[0]; a=v[0][0]; z=[x for _,x in v]
        if k=='fixed': M=sum(x['M'] for x in z); c=sum(np.array(x['c'])*x['M'] for x in z)/M; o[k].append(f'N {a[0]:5d}  W {1/(1-a[1]):.2f}  chance pairs {a[2]:5.1f}  {a[3]:8s}  N>=3 {c[0]:.3f}  rank {c[1]:.5f}  weights {c[2]:.5f}  BOTH {c[3]:.5f}  599 shifts used {c[4]:.2f}  ({M} lists)')
        if k=='nights': h=np.concatenate([x['hits'] for x in z])/K; m=len(h)*K; N,kn,kc,w,b,_=a; o[k].append(f"N {N:5d}  W {w:.2f}  nights {kn or '-':>4}  cameras {kc or '-':>4}"+(f'  true sky only {b}' if b else '')+f' | N>=3 {sum(x["n3"] for x in z)/m:.3f} | p <= 0.0075 in {100*h.mean():.2f}% +- {100*h.std(ddof=1)/len(h)**.5:.2f} of {m}')
        if k=='cover': M=sum(x['M'] for x in z); s=int(g.split('_')[1])-1; ok=sum(np.array(x['ok']) for x in z)/M; o[k].append(f"N {a[0]:5d}  {WORLD[s%5][0]:58s} | "+' '.join(f'{100*x:5.1f}' for x in ok)+f" | {100*sum(x['third'] for x in z)/M:4.1f} | {sum(x['wide'] for x in z)/M:.2f} | {M} surveys")
    for k,l in o.items(): open(H+f'merged_{k}.txt','w').write('\n'.join(l)+'\n')
if __name__=='__main__':
    if sys.argv[1]=='count': print(sum(f.endswith('.json') for f in os.listdir(O)),'of',len(tasks()),'pieces'); sys.exit()
    if sys.argv[1]=='merge': merge(); sys.exit()
    w,n=int(sys.argv[2]),int(sys.argv[3]); A=tasks(); np.random.default_rng(1).shuffle(I:=list(range(len(A))))
    for i in I[w::n]:
        m,f,a=A[i]
        if os.path.exists(O+m+'.json'): continue
        t=time.time(); r=f(*a); r['secs']=round(time.time()-t,1); open(O+m+f'.tmp{w}','w').write(json.dumps(r)); os.replace(O+m+f'.tmp{w}',O+m+'.json')
