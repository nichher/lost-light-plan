"""test_limit_text.py : X, F and X5 worked out a second time from the words of appendix A alone, without limit.py, on an invented survey of 40 pairs; then compared with limit.py. Prints the example so that anybody can compare. No plates.
Part 2: is the chance error of the outer area (6,000 random places) and of the found shares (60 to 100 planted flashes a pair and kind) in X5? Both are drawn anew for every pair, so drawing the pairs again carries them. Shown by numbers."""
import numpy as np,limit
def survey(N=40,seed=2026):
    """the invented survey: numbers from random() of PCG64(seed) only, in the order written here"""
    g=np.random.Generator(np.random.PCG64(seed)); P=[];O={};H=[]
    for i in range(N): P.append(dict(name=f'Q{i:02d}',AT=100+900*g.random(),L=9+4*g.random(),t=30+90*g.random()))
    for p in P:
        for k,m in(('S',100),('M',60),('U',60),('F',60)): x=8+g.random(m)*(p['L']+.5-8); O[p['name'],k]=(x,(g.random(m)<(.45 if k!='M' else .7))*(x<p['L']-.2)*1.)
    for j in range(12):
        i=int(g.random()*N)
        for k in 'SSSSSUUUFF': d=2.2*g.random(); H.append(dict(pair=P[i]['name'],shape=k,mag=P[i]['L']-d,ok=bool(g.random()<.35),pi=1/N,q=1/2.2))
    return P,O,H
def by_words(P,O,H,b,sd=.3,draws=10000):
    r=lambda m,t: 107875/502.4/36/3*b*np.log(10)*10**(-b*(20-2.5*np.log10(47.5*60)-(m-(.2+2.5*np.log10(60*t))))); K='SMUF'; N=len(P); e=np.zeros((N,4)); at={p['name']:p for p in P}; ix={p['name']:i for i,p in enumerate(P)}
    for i,p in enumerate(P):
        for j,k in enumerate(K): m,g=O[p['name'],k]; band=(m>=max(8,p['L']-2.2))&(m<=p['L']); e[i,j]=p['AT']*(p['L']+.5-8)*np.mean(g*r(m,p['t'])*band)
    C=sorted({h['pair'] for h in H}); h1=np.zeros((len(C),3)); o1=h1.copy()
    for h in H: a,j=C.index(h['pair']),'SUF'.index(h['shape']); p=at[h['pair']]; h1[a,j]+=h['ok']*(h['mag']>=8)*p['AT']*r(h['mag'],p['t'])/(h['pi']*h['q']); o1[a,j]+=e[ix[h['pair']],K.index(h['shape'])]/h['pi']
    def one(wp,wc,z):
        s=wp@e; F=np.minimum(1,np.where(wc@o1>0,(wc@h1)/np.maximum(wc@o1,1e-30),0)); c=min(1,s[0]/s[1]); return np.array([F[0]*s[0],F[1]*c*s[2],F[2]*c*s[3]])*10**(b*z)
    g=np.random.Generator(np.random.PCG64(62)); A=[np.bincount(g.integers(N,size=N),minlength=N) for _ in range(draws)]; B=[np.bincount(g.integers(len(C),size=len(C)),minlength=len(C)) for _ in range(draws)]; z=g.normal(0,sd,draws)
    x=one(np.ones(N),np.ones(len(C)),0.); y=np.sort([one(a,c,q) for a,c,q in zip(A,B,z)],0); return x,y[499]+.95*(y[500]-y[499])          # place .05 x 9,999 = 499.95 of the sorted draws, counted from 0
if __name__=='__main__':
    P,O,H=survey(); pp={p['name']:dict(at=p['AT'],lim=p['L'],t=p['t']) for p in P}; print('example: 40 pairs, 120 hidden flashes in',len({h['pair'] for h in H}),'pairs. First pair:',{k:round(v,4) if k!='name' else v for k,v in P[0].items()})
    for b in(.30,.43):
        x,y=by_words(P,O,H,b); o,F,_,_=limit.limit(pp,O,H,('S','M','U','F'),b); q=np.array([o[k] for k in 'SUF']); print(f'slope {b:.2f}  X S/U/F by the words '+' / '.join(f'{v:.4f}' for v in x)+'  X5 '+' / '.join(f'{v:.4f}' for v in y)+'  | limit.py the same to',f'{max(abs(q[:,0]/x-1).max(),abs(q[:,1]/y-1).max()):.1e}'); assert np.allclose(q[:,0],x,rtol=1e-6) and np.allclose(q[:,1],y,rtol=1e-5)
    g=np.random.default_rng(1); N=2100; M=400; E=np.exp(g.normal(0,1.3,N)); a=.55; f=.45; share=[];X=[];B=[]
    for _ in range(M): n=g.binomial(6000,a,N)/6000; s=g.binomial(60,f,N)/60; e=E*n*s; X.append(e.sum()); B.append(np.std([e[g.integers(N,size=N)].sum() for _ in range(200)])/e.sum())
    t=np.mean(E)*N*a*f; only=np.std(X)/t; print(f'2,100 pairs of very uneven size, true area and found share known: the random places and the planted flashes alone move the sum by {100*only:.2f}%; drawing the pairs again gives an error of {100*np.mean(B):.2f}%, which holds this. One pair: area {100*((1-a)/a/6000)**.5:.1f}%, found share {100*((1-f)/f/60)**.5:.0f}%')
    big=g.binomial(6000,a,(M,N))/6000; assert only<np.mean(B); print('ALL OK')
