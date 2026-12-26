"""design62.py : where should the hidden flashes go? Same invented surveys as band62.py; three ways to place 60 (or 80) hidden flashes a kind, all worked out with weights like X in the tested band. -> design62.txt
 A: the 60 fixed pairs of the first 600, 5 each, brightness even in the band (rules 6.1)   B: 60 pairs drawn from ALL searched pairs with chance proportional to their exposure at slope 0.36, brightness denser towards the limit like the rate at slope 0.36   C: B with 80 flashes a kind"""
import numpy as np; src=open('band62.py').read(); src=src[:src.index("def old(")]; exec(src)
B0=.36; BD=limit.BAND
def pick(r,n,b=B0): u=r.random(n); return np.log10(10**(-b*BD)+u*(1-10**(-b*BD)))/(-b)           # distance from the limit, density ~ 10^(-b d) on 0 to 2.2 -> bright end rarer
dens=lambda x: B0*np.log(10)*10**(-B0*x)/(1-10**(-B0*BD))
def est(PP,OO,H,b,draws,rng,site=None):
    N=list(PP); ix={n:i for i,n in enumerate(N)}; e=limit.exposure(PP,OO,K,b); cl=sorted({h['c'] for h in H}); p={c:i for i,c in enumerate(cl)}; h_=np.zeros((len(cl),3)); o_=h_.copy(); st=np.array([None]*len(cl),object)
    for h in H:
        x=PP[h['pair']]; j='SUF'.index(h['shape']); i=p[h['c']]; st[i]=site[h['pair']] if site else 0
        if h['mag']>=8: h_[i,j]+=x['at']*limit.rate(b,h['mag'],x['t'])/(h['pi']*h['q'])*h['ok']
        o_[i,j]+=e[ix[h['pair']],K.index(h['shape'])]/h['pi']
    if site:
        sN=np.array([site[n] for n in N])
        for j,k in enumerate('SUF'):
            for s in set(st): a=st==s; f=e[sN==s,K.index(k)].sum()/max(o_[a,j].sum(),1e-30); h_[a,j]*=f; o_[a,j]*=f
    C=np.stack([np.ones(len(N))]+[np.bincount(rng.integers(len(N),size=len(N)),minlength=len(N)) for _ in range(draws)]); D=np.stack([np.ones(len(cl))]+[np.bincount(rng.integers(len(cl),size=len(cl)),minlength=len(cl)) for _ in range(draws)]); t=C@e; F=np.minimum(1,(D@h_)/np.maximum(D@o_,1e-30)); c=np.minimum(1,t[:,0]/t[:,1]); z=10**(b*np.r_[0,rng.normal(0,limit.SCALE,draws)]); return [((v:=t[:,K.index(k)]*(1 if k=='S' else c)*F[:,j]*z)[0],np.percentile(v[1:],5)) for j,k in enumerate('SUF')]
R={}; cc=lambda k,x:np.interp(x,d+.125,C[k],left=0.); CC=C
for it in range(40):
    for N in(600,2100):
        PP={nm[i]:dict(at=float(at[i]),lim=float(lim[i]),t=float(t[i])) for i in range(N)}; S={nm[i]:site[i] for i in range(N)}; q=np.clip(1+g.normal(0,.45,N),.05,2); OO={}
        for i in range(N):
            for k,m in(('S',100),('M',60),('U',60),('F',60)): u=g.uniform(8,lim[i]+.5,m); OO[nm[i],k]=(u,(g.random(m)<cc(k,lim[i]-u)*q[i])*1.)
        sx=[i for i in range(600) if nm[i] in six]; w=np.array([PP[nm[i]]['at']*limit.rate(B0,lim[i],t[i]) for i in range(N)]); w/=w.sum(); truth={(b,k):sum(PP[nm[i]]['at']*(lambda x:(limit.rate(b,lim[i]-x,t[i])*cc(k,x)*(lim[i]-x>=8)).mean()*BD)(np.linspace(0,BD,45))*q[i] for i in range(N))*PASS[k]*.948*(1 if k=='S' else 1) for b in(.30,.43) for k in 'SUF'}
        for way,nk in(('A',60),('B',60),('C',80)):
            c=sx if way=='A' else g.choice(N,60,p=w); H=[]
            for k in 'SUF':
                a=np.r_[np.arange(60),g.choice(60,nk-60,replace=False)] if nk>60 else np.arange(60)
                x=g.uniform(0,BD,nk) if way=='A' else pick(g,nk)
                for j,y in zip(a,x): i=c[j]; H.append(dict(c=int(j),pair=nm[i],shape=k,mag=lim[i]-y,ok=g.random()<cc(k,y)*q[i]*PASS[k]*.948,pi=1. if way=='A' else w[i],q=1/BD if way=='A' else dens(y)))
            for b in(.30,.43): R.setdefault((N,b,way),[]).append([(v[0]/truth[b,k],v[1]/truth[b,k]) for k,v in zip('SUF',est(PP,OO,H,b,2000,g,S if way=='A' else None))])
out=[]; say=lambda t:(print(t,flush=True),out.append(t)); say('X / truth and X5 / truth, mean of 40 invented surveys (S / U / F); truth without factor c, so U and F of X / truth hold c too'); 
for k,v in R.items(): a=np.array(v); m=a.mean(0); say(f'  {k[0]} pairs, slope {k[1]:.2f}, way {k[2]}: X '+' / '.join(f'{x:.2f}' for x in m[:,0])+' (one survey +-'+' / '.join(f'{x:.2f}' for x in a[:,:,0].std(0))+')  X5 '+' / '.join(f'{x:.2f}' for x in m[:,1])+f'  X5 above truth in {100*(a[:,:,1]>1).mean():.0f}%')
open('design62.txt','w').write('\n'.join(out)+'\n')
