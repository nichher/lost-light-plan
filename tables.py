"""tables.py PRACTICE.csv : what the 59 first pairs, all 226 seen pairs and the 600 new pairs can find. 600: from plate records with a model set by the 226 seen pairs."""
import sys,json,glob,csv,io,contextlib,numpy as np,pandas as pd,os
S=os.environ['LL_USED']; B=(.16,.30,.43,.60); RATE=107875/502.4/36/3; PAL=20.0-2.5*np.log10(47.5*60)
o=pd.read_csv(S+'pairs.csv.gz',usecols=['p1','p2','dur1','dur2','f1','f2']).drop_duplicates(['p1','p2']).set_index(['p1','p2'])
Q={}
for f in glob.glob(S+'res/T0??.json'): r=json.load(open(f)); Q[r['name']]=r
A=json.load(open('../lap_open/all.json')); 
for n,r in A.items(): Q.setdefault(n,r)
T=pd.read_csv(S+'test_order.csv').set_index('name'); N=pd.read_csv('../new_pairs_600.csv').set_index('name')
def exp(m,g,lim,area,ov,t,b,hi): sh=.2+2.5*np.log10(t*60); return RATE*area*ov/60*(hi-8)*float((b*np.log(10)*10**(-b*(PAL-(m-sh)))*g).mean())
def rec(a,b): k=o.loc[(a,b)]; return max(k.dur1,k.dur2),min(k.f1+2.5*np.log10(k.dur1*60),k.f2+2.5*np.log10(k.dur2*60))
M=[]; 
for n,r in Q.items():
    t,al=rec(r['A'],r['B']); p=np.array([(a,c) for a,_,c in r['plant']],float).reshape(-1,2); g=p[:,1]*(p[:,0]<r['lim']) if len(p) else p[:,1]; M.append((n,r['area']*r['ov']/60,r['lim'],al,r['area']/T.area0[n],np.nan if not len(p) else p[p[:,0]<r['lim'],1].mean() if (p[:,0]<r['lim']).any() else 0,*[exp(p[:,0],g,r['lim'],r['area'],r['ov'],t,b,r['lim']+.8) if len(p) else 0. for b in B]))
M=pd.DataFrame(M,columns=['n','ah','lim','al','fr','rec',*B]).set_index('n'); M['nm']=[T.site1[n]!=T.site2[n] for n in M.index]
P=np.concatenate([np.array([(a-Q[n]['lim'],c) for a,_,c in Q[n]['plant']],float).reshape(-1,2) for n in M.index]); eb=np.arange(-6,.01,.5); ec=np.array([P[(P[:,0]>=a)&(P[:,0]<a+.5),1].mean() if ((P[:,0]>=a)&(P[:,0]<a+.5)).any() else 0 for a in eb])
off={z:(M.al-.3-M.lim)[M.nm==z].median() for z in(True,False)}; fr={z:M.fr[M.nm==z].clip(upper=1).mean() for z in(True,False)}
def model(L):
    r=[]
    for x in L.itertuples():
        z=x.site1!=x.site2; t,al=rec(x.A,x.B); lim=al-.3-off[z]; a=x.area0*fr[z]; sh=.2+2.5*np.log10(t*60); r.append((a*x.ov/60,lim,*[RATE*a*x.ov/60*sum(e*(10**(-b*(PAL-(min(lim+d+.5,lim)-sh)))-10**(-b*(PAL-(lim+d-sh)))) for d,e in zip(eb,ec) if lim+d>=8) for b in B]))
    return pd.DataFrame(r,index=L.index,columns=['ah','lim',*B])
mt=model(T.loc[M.index]); ratio={b:M[b].sum()/mt[b].sum() for b in B}; mn=model(N); print('model set by',len(M),'seen pairs: archive limit too deep by %.2f (two stations) %.2f (one site); usable share of area %.2f %.2f; measured/model'%(off[True],off[False],fr[True],fr[False]),{b:round(v,2) for b,v in ratio.items()})
F=M.loc[[n for n in M.index if n<'T061']]; 
for lab,D in(('first 59',F),('all seen',M)): print(f"{lab}: pairs {len(D)}, area x time {D.ah.sum():.0f} deg2 h, limit quartiles {np.percentile(D.lim,[25,50,75]).round(2)}, area-weighted {np.average(D.lim,weights=D.ah):.2f}, star copies found (brighter than limit) {np.nanmean(D.rec):.3f}, expected star copies before 'places agree':",{b:round(D[b].sum(),4) for b in B})
print(f"600 new: area x time {mn.ah.sum():.0f}, limit quartiles {np.percentile(mn.lim,[25,50,75]).round(2)}, area-weighted {np.average(mn.lim,weights=mn.ah):.2f}, expected star copies before 'places agree':",{b:round(mn[b].sum()*ratio[b],4) for b in B}); mn['site']=N.site1.where(N.site1==N.site2,'two stations'); print(mn.groupby('site').agg(pairs=('ah','size'),ah=('ah','sum'),lim=('lim','median'),b43=(.43,'sum')).round(2).to_string())
rng=np.random.default_rng(1); i=rng.integers(len(M),size=(2000,len(M))); print('error of measured/model at 0.43 from resampling the seen pairs:',np.percentile(M[.43].values[i].sum(1)/mt[.43].values[i].sum(1),[5,95]).round(2))
# from the old measure (star copies, before position) to version 3: practice pairs that had whole star lists or nearly
if len(sys.argv)>1:
    import seal,core; from core import H,agree; k=seal.key(os.environ['HP_KEYS'],'result.key'); core.RULE=('fixed',2.); X={}
    for n in pd.read_csv(sys.argv[1]).name:
        R=seal.get(H+f'res/{n}.bin',k); q=[seal.get(H+f"plates/{R[p]}.bin",k) for p in 'AB']; t,_=rec(R['A'],R['B'])
        for s in 'SMUFLD':
            E=[e for e in R['open'] if e['shape']==s and e['tried']]; m=np.array([e['mag'] for e in E]); g=core.film(R)*np.array([e['stage']>=4 and e['auto'] and bool(agree(*q,e['u'],e['v'],R['bv'],R['q'])) for e in E],float)*(m<R['lim'])
            for b in B: X[n,s,b]=exp(m,g,R['lim'],R['area'],R['ov'],t,b,R['lim']+.5)
    U=[n for n in pd.read_csv(sys.argv[1]).name if n not in('T006','T018','T020')]; f=lambda s,b,L:sum(X[n,s,b] for n in L); al=sorted({n for n,_,_ in X})
    print('version 3 / old measure for star copies, pairs with (nearly) whole lists',U,{b:round(f('S',b,U)/M.loc[U,b].sum(),3) for b in B})
    for b in B:
        c=f('S',b,U)/M.loc[U,b].sum(); sm=min(1,f('S',b,al)/f('M',b,al)); print(f'b {b}: 600 pairs, a third real:',{s:round(mn[b].sum()*ratio[b]*c*f(s,b,al)/f('S',b,al)*(1 if s=='S' else sm),3) for s in 'SUFDL'},' first 59:',{s:round(F[b].sum()*1.083*c*f(s,b,al)/f('S',b,al)*(1 if s=='S' else sm),3) for s in 'SUFDL'})
