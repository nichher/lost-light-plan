"""band62.py : what the two changes of version 6.2 do to the expected limit. (1) the share of X inside the tested band, from the open planted flashes of the 9 seen pairs; (2) invented surveys with the 2,100 pairs of the plan (exposure and depth from plate records), the viewers of the rehearsal, 60 hidden flashes a kind: X and X5 worked out by the rule of version 6.1 and by limit.py. -> band62.txt"""
import os,json,numpy as np,pandas as pd,seal,core,limit,settings
KR=seal.key('practice6_keys','result.key'); g=np.random.default_rng(62); P={};O={}
for f in sorted(os.listdir('saved_llw3/res')):
    x=seal.get('saved_llw3/res/'+f,KR); n=x['name']; m=x['ov'] if not np.isfinite(x['dur']).any() else np.nanmax(x['dur']); P[n]=dict(at=x['area']*x['ov']/60,lim=x['lim'],t=float(m)); fl=core.film(x)
    for k in 'SMUF': E=[e for e in x['open'] if e['shape']==k and (e['tried'] or k!='S')]; O[n,k]=(np.array([e['mag'] for e in E]),np.array([(e['stage']==6)*(fl if k=='S' else 1.) for e in E],float))
out=[]; say=lambda t:(print(t,flush=True),out.append(t)); K=('S','M','U','F'); say('share of the expected finds of the 9 seen pairs (before the viewers) that lies in the band L-2.2 to L; brighter; fainter than L'); BF={}
for b in(.16,.30,.43,.60):
    a=limit.exposure(P,O,K,b,False).sum(0); q=limit.exposure(P,O,K,b).sum(0); u=limit.untested(P,O,K,b); BF[b]={k:q[j]/a[j] for j,k in enumerate(K)}; say(f'  slope {b:.2f}: '+' | '.join(f'{k} {BF[b][k]:.3f}, {u[k][0]:.3f}, {u[k][1]:.3f}' for k in 'SUF'))
# found share by distance from the limit, seen pairs together
d=np.linspace(-.5,4,19); C={k:np.array([(lambda z:z.mean() if len(z) else np.nan)(np.concatenate([O[n,k][1][(P[n]['lim']-O[n,k][0]>=a)&(P[n]['lim']-O[n,k][0]<a+.25)] for n in P])) for a in d]) for k in K}; say('found share of open flashes, 0.25 magnitudes a step from 0.5 below the limit to 4 above: '+'; '.join(k+' '+' '.join(f'{v:.2f}' for v in C[k]) for k in 'SUF')); C={k:np.nan_to_num(v,nan=np.nanmean(v[8:])) for k,v in C.items()}
D=pd.read_csv('nights_n.csv.gz').set_index('name'); L=pd.DataFrame(settings.pairs()); W=D.loc[L.name]; s=np.log10(W.w43.values/W.w30.values)/.13; s=np.nan_to_num(s-np.nanmedian(s[np.isfinite(s)]),nan=0.,posinf=0.,neginf=0.); z_=L[['dur_A','dur_B']].apply(pd.to_numeric,errors='coerce').max(axis=1); t=z_.fillna(1.3*L.ov.astype(float)).values; lim=np.clip(10.5+s+2.5*np.log10(t/60),8.6,14); at=W.w43.values*10**(-.43*(lim-limit.shift(t))); at=at/at.mean()*400; site=[settings.site(r) for r in settings.pairs()]; six=set(pd.read_csv('sample60.csv').name); nm=L.name.values; PASS=dict(F=16/19,U=9/21,S=5/20)
def old(P,S,O,H,b,draws=400):
    """version 6.1: whole range, F with equal weight per magnitude, sites by number of pairs"""
    N=list(P); r=np.random.default_rng(2); e=limit.exposure(P,O,K,b,False); mix={x:np.mean([S[n]==x for n in N]) for x in set(S.values())}; z={n:{k:(lambda q:(O[n,k][1][q].sum(),q.sum(),1/max(P[n]['lim']-7.5,.1)))((P[n]['lim']-O[n,k][0]>=.3)&(P[n]['lim']-O[n,k][0]<=2.2)) for k in 'SUF'} for n in N}; hh={}
    for h in H:
        if h['mag']>=8: hh.setdefault((S[h['pair']],h['shape']),[]).append((h['pair'],h['ok']))
    Q={(x,k):np.array([[z[n][k][0]/z[n][k][2],z[n][k][1]/z[n][k][2]] if S[n]==x else [0,0] for n in N]) for x in mix for k in 'SUF'}; h6=sorted({h['pair'] for h in H}); HQ={(x,k):np.array([[sum(o for p,o in hh.get((x,k),[]) if p==n),sum(p==n for p,o in hh.get((x,k),[]))] for n in h6],float) for x in mix for k in 'SUF'}; res=[]
    for i in range(draws+1):
        c=np.ones(len(N)) if i==0 else np.bincount(r.integers(len(N),size=len(N)),minlength=len(N)); q=np.ones(len(h6)) if i==0 else np.bincount(r.integers(len(h6),size=len(h6)),minlength=len(h6)); T=c@e; v=[]
        for j,k in enumerate('SUF'): a=sum(w*(c@Q[x,k])[0]/max((c@Q[x,k])[1],1e-9) for x,w in mix.items()); g_=sum(w*(q@HQ[x,k])[0]/max((q@HQ[x,k])[1],1e-9) for x,w in mix.items()); v.append(T[K.index(k)]*(1 if k=='S' else min(1,T[0]/T[1]))*min(1.,g_/a if a else 0))
        res.append(v)
    res=np.array(res); return {k:(res[0,j],np.percentile(res[1:,j],5)) for j,k in enumerate('SUF')}
R={}
for it in range(30):
    for N in(600,2100):
        PP={nm[i]:dict(at=float(at[i]),lim=float(lim[i]),t=float(t[i])) for i in range(N)}; S={nm[i]:site[i] for i in range(N)}; q=np.clip(1+g.normal(0,.45,N),.05,2); OO={}; H=[]; cc=lambda k,x:np.interp(x,d+.125,C[k],left=0.)
        for i in range(N):
            for k,m in(('S',100),('M',60),('U',60),('F',60)): u=g.uniform(8,lim[i]+.5,m); OO[nm[i],k]=(u,(g.random(m)<cc(k,lim[i]-u)*q[i])*1.)
        sx=[i for i in range(600) if nm[i] in six]
        for hi,key in((.3,'old'),(0.,'new')):
            H=[]
            for k in 'SUF':
                for j in range(60): i=sx[j]; x=g.uniform(hi,2.2); H.append(dict(pair=nm[i],shape=k,mag=lim[i]-x,ok=bool(g.random()<cc(k,x)*q[i]*PASS[k]*.948)))
            for b in(.30,.43): o=old(PP,S,OO,H,b) if key=='old' else limit.limit(PP,S,OO,H,K,b,draws=2000)[0]; R.setdefault((N,b,key),[]).append([[o[k][0],o[k][1]] for k in 'SUF'])
E=json.load(open('expect_n.json')); say('30 invented surveys. X and X5 of the new rule / the old one, by kind (S star copies, U round, F sharp); then the forecast of version 6.1 (after viewers and first nights) times this')
for (N,b,key),v in R.items():
    if key=='new':
        a=np.array(v); o=np.array(R[N,b,'old']); m,mo=a.mean(0),o.mean(0); x=m[:,0]/mo[:,0]; y=m[:,1]/mo[:,1]; pre=np.array([E[str(N)][f'X{k}_{b}']*PASS[k]*.948 for k in 'SUF']); f5=pre*mo[:,1]/mo[:,0]; say(f'  {N} pairs, slope {b:.2f}: X x '+' / '.join(f'{z:.2f}' for z in x)+' ; X5 x '+' / '.join(f'{z:.2f}' for z in y)+' ; X '+' / '.join(f'{z:.1f}' for z in pre)+' -> '+' / '.join(f'{z:.1f}' for z in pre*x)+' ; X5 '+' / '.join(f'{z:.1f}' for z in f5)+' -> '+' / '.join(f'{z:.1f}' for z in f5*y)+f' ; X5/X now {np.round(m[:,1]/m[:,0],2)}')
open('band62.txt','w').write('\n'.join(out)+'\n')
