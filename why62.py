"""why62.py N SURVEYS : why does the limit miss at slope 0.30? The same invented surveys as many62.py (same seeds; base must give its numbers), each worked out again with other hidden sets. A study, no rule. -> why62.jsonl
Fast copy of limit.limit: the 10,000 draws of pairs are the same for every survey (seed 62), so they are made once. check() compares it with limit.limit."""
import sys,json,re,os,hashlib,csv,numpy as np,settings
ALL=[r for f in('run_order.csv','reserve_order.csv') for r in csv.DictReader(open(f))]; settings.pairs=lambda: ALL
import sky,stats,hide,limit,plan_sim as ps
from sky import *
E=json.load(open('expect_n.json')); PASS=dict(F=16/19,U=9/21,S=5/20); B=.30; BF={}
for l in open('band62.txt'):
    m=re.match(r'  slope 0.30: S ([\d.]+),.*\| U ([\d.]+),.*\| F ([\d.]+),',l)
    if m: BF=dict(zip('SUF',map(float,m.groups())))
KP=lambda q:{k:v*.948 for k,v in q.items()}; WB=dict(keep=KP(PASS),slope=0.,site={},limerr=.1,scale=.1,model=1.7,mag=(.4,.35),pair=.45,night=.1,film=(.7,1.))
R=dict(L=10,D=10,s1=15,s10=10,s60=5,T2=5,A2=5); mk=lambda s,u,f,t=1: dict(S=s,U=u,F=f,**{k:v*t for k,v in R.items()}); H94=dict.fromkeys('SUF',.94); H50=dict(F=16/19,U=.6,S=.5)
CF={'base':(mk(80,80,80),60,5,PASS),'300, more S (150/60/30)':(mk(150,60,30),60,5,PASS),'300, S 130 U 80 F 30':(mk(130,80,30),60,5,PASS),'600 in 60 copies of 10 (300/160/80)':(mk(300,160,80),60,10,PASS),'600 in 120 copies of 5 (300/160/80)':(mk(300,160,80),120,5,PASS),'600 in 120 copies, equal kinds':(mk(160,160,160,2),120,5,PASS),
 '420 in 60 copies of 7 (210/110/50)':(mk(210,110,50),60,7,PASS),'1200 in 120 copies of 10 (700/300/140)':(mk(700,300,140),120,10,PASS),'viewers pass 94% of all kinds':(mk(80,80,80),60,5,H94),'viewers pass half of S, 60% of U':(mk(80,80,80),60,5,H50)}
def fast(PP,OO,H,C,z):
    N=list(PP); e=limit.exposure(PP,OO,K,B); tot=C@e; cl=sorted({h['pair'] for h in H}); p={n:i for i,n in enumerate(cl)}; ix={n:i for i,n in enumerate(N)}; Hh=np.zeros((len(cl),3)); Oo=np.zeros((len(cl),3))
    for h in H: x=PP[h['pair']]; i,j=p[h['pair']],'SUF'.index(h['shape']); w=x['at']*float(limit.rate(B,h['mag'],x['t']))/(h['pi']*h['q']) if h['mag']>=8 else 0.; Hh[i,j]+=w*h['ok']; Oo[i,j]+=e[ix[h['pair']],K.index(h['shape'])]/h['pi']
    r=np.random.default_rng(np.random.PCG64()); r.bit_generator.state=z; D=np.zeros((len(C),len(cl))); D[0]=1
    for d in range(1,len(C)): D[d]=np.bincount(r.integers(len(cl),size=len(cl)),minlength=len(cl))
    F=np.where(D@Oo>0,np.minimum(1,(D@Hh)/np.maximum(D@Oo,1e-30)),0); c=np.minimum(1,tot[:,0]/np.maximum(tot[:,1],1e-30)); f=10**(B*np.r_[0.,r.normal(0,.1,len(C)-1)]); o={}; nf={}
    for k in 'SUF': y=tot[:,K.index(k)]*(1. if k=='S' else c)*f; o[k]=float(np.percentile((y*F[:,'SUF'.index(k)])[1:],5)); nf[k]=float(np.percentile(y[1:],5)/y[0])
    return o,nf
if __name__=='__main__':
    N,M=int(sys.argv[1]),int(sys.argv[2]); r=np.random.default_rng(np.random.PCG64(62)); C=np.zeros((10001,N),np.float32); C[0]=1
    for d in range(1,10001): C[d]=np.bincount(r.integers(N,size=N),minlength=N)
    z=r.bit_generator.state; g=np.random.default_rng(626200+N); g2=np.random.default_rng(99+N); u=np.array([stats.ul(n) for n in range(60)]); nl=.0602*E[str(N)]['MU']; S0={k:E[str(N)][f'X{k}_{B}']*BF[k]*.948 for k in 'SUF'}; out={c:[] for c in CF}; inf=[]; p=WB
    for s in range(M):
        lt=LIM[:N]+g.normal(0,.3,N); q=np.clip(1+g.normal(0,p['pair'],N)+g.normal(0,p['night'],NIGHT.max()+1)[NIGHT[:N]],.05,2.); fi=g.uniform(*p['film'],N); zp=g.normal(0,p['scale']); L0=lt+g.normal(0,p['limerr'],N); at=AT[:N]*np.exp(g.normal(0,.2,N)); a0,wd=p['mag']; A=dict(S=.38,M=.38*p['model'],U=.40,F=.45)
        found=lambda k,i,d: np.clip(A[k]*q[i]/(1+np.exp(-(d-a0)/wd)),0,1)*fi[i]; PP={NM[i]:dict(at=float(at[i]),lim=float(L0[i]),t=float(T[i])) for i in range(N)}; OO={}
        for k in K:
            i=np.repeat(np.arange(N),NUM[k]); m=8+g.random(len(i))*(L0[i]+.5-8); ok=(g.random(len(i))<found(k,i,lt[i]-m)).reshape(N,-1); m=m.reshape(N,-1)
            for j in range(N): OO[NM[j],k]=(m[j],ok[j]*1.)
        x=np.linspace(0,limit.BAND,45); tr={}; ii=np.repeat(np.arange(N),45); d=np.tile(x,N)
        for k in 'SUF': mm=L0[ii]-d; v=(found(k,ii,lt[ii]-mm)*(mm>=8)*at[ii]*(1. if k=='S' else 1/p['model'])*limit.rate(B,mm,T[ii])*10**(B*zp)).reshape(N,45); tr[k]=float(((v[:,1:]+v[:,:-1])/2).sum()*(x[1]-x[0]))          # before viewers
        wt=[PP[n]['at']*float(limit.rate(hide.B0,PP[n]['lim'],PP[n]['t'])) for n in PP]; ix={n:i for i,n in enumerate(PP)}
        for c,(kind,nc,per,pas) in CF.items():
            G=g if c=='base' else g2; P=hide.plan(hashlib.sha256(G.bytes(16)).hexdigest().encode(),list(PP),wt,kind=kind,ncopy=nc,per=per); H=[]
            for a in P.values():
                for f in a['flashes']:
                    if f['shape'] in 'SUF': i=ix[a['pair']]; m=L0[i]-f['d']; H.append(dict(pair=a['pair'],shape=f['shape'],mag=m,pi=a['pi'],q=f['q'],ok=bool(G.random()<found(f['shape'],i,lt[i]-m)*pas[f['shape']]*.948)))
            o,nf=fast(PP,OO,H,C,z); out[c].append([o[k]/(tr[k]*pas[k]*.948)*S0[k]*pas[k] for k in 'SUF'])
            if c=='base':
                inf.append([nf[k]*S0[k]*PASS[k] for k in 'SUF'])
                if s<2: w=limit.limit(PP,OO,H,K,B)[0]; assert all(abs(w[k][1]-o[k])<1e-6*max(1,o[k]) for k in 'SUF'),(w,o)
    out['hidden share known exactly']=inf; res={}
    for c,v in out.items():
        v=np.array(v); low=v.min(1); n=g2.poisson(nl,(400,M)); ok=(low[None]>=u[n]); q=ok.mean(0); miss=1-q.mean(); o3=low<3
        res[c]=dict(ruled=q.mean(),err=q.std()/M**.5,low=low.mean(),zero=(low<=0).mean(),below3=o3.mean(),a=float((~ok&(n==0)).mean()/miss) if miss else 0,both=float((~ok&(n>0)&o3[None]).mean()/miss) if miss else 0,b=float((~ok&(n>0)&~o3[None]).mean()/miss) if miss else 0,which=[float(((v.argmin(1)==j)&o3).sum()/max(1,o3.sum())) for j in range(3)],lows=[round(float(x),2) for x in low])
        t=res[c]; print(N,f"{c:42s} ruled {t['ruled']:.3f} +- {t['err']:.3f} low {t['low']:.2f} X5=0 {t['zero']:.2f} X5<3 {t['below3']:.2f} | of the misses: no survivor {t['a']:.2f}, X5<3 and survivor {t['both']:.2f}, only the survivor {t['b']:.2f} | weakest S U F {np.round(t['which'],2)}",flush=True)
    open('why62.jsonl','a').write(json.dumps(dict(N=N,surveys=M,res=res))+'\n')
