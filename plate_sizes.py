"""what the right plate sizes and the border change: shared area, area x time, expected flashes, order of the pairs. From records and saved results of seen pairs"""
import os
import sys,io,contextlib,json,numpy as np,pandas as pd
src=open('tables.py').read(); src=src[:src.index("F=M.loc[[n for n")]; G0={}; exec(compile(src,'t','exec'),G0); g=G0; B=(.30,.43); se=lambda p:''.join(c for c in p if c.isalpha())
GT=pd.read_csv(os.environ['LL_SERIES']).set_index('series'); own=pd.read_csv('series_size.csv').set_index('s'); big=dict(j=None)
def area(p,geo):
    hl,hs=(np.array([[geo(se(a))[k] for a in p[c]] for c in('p1','p2')]) for k in(0,1)); r=np.radians; C=[];E=[];N=[]
    for c in('1','2'): q0,q=r(p['ra'+c].values),r(p['de'+c].values); c_=np.stack([np.cos(q)*np.cos(q0),np.cos(q)*np.sin(q0),np.sin(q)],-1); e=np.stack([-np.sin(q0),np.cos(q0),0*q0],-1); C.append(c_);E.append(e);N.append(np.cross(c_,e))
    W,T=np.tan(r(hl)),np.tan(r(hs)); om=4*np.arctan(W*T/np.sqrt(1+W**2+T**2))*3282.8; o=np.zeros(len(p)); gx,gy=[v.ravel() for v in np.meshgrid((np.arange(16)+.5)/8-1,(np.arange(16)+.5)/8-1)]
    for c in range(0,len(p),5000):
        s=slice(c,c+5000); U=C[0][s][:,None]+(W[0][s][:,None]*gx)[...,None]*E[0][s][:,None]+(T[0][s][:,None]*gy)[...,None]*N[0][s][:,None]; w=(U**2).sum(-1)**-1.5; z=(U*C[1][s][:,None]).sum(-1); x=(U*E[1][s][:,None]).sum(-1); y=(U*N[1][s][:,None]).sum(-1); i=(z>0)&(abs(x)<W[1][s][:,None]*z)&(abs(y)<T[1][s][:,None]*z); o[s]=(i*w).sum(-1)/w.sum(-1)*om[0][s]
    return o
tab=lambda s:(GT.half_long_deg[s],GT.half_short_deg[s]); new=lambda s:(own.w[s],own.h[s]) if s in own.index else tab(s)
p=pd.read_csv(os.environ['LL_USED']+'pairs.csv.gz'); K=p.drop_duplicates(['p1','p2']).set_index(['p1','p2'],drop=False)
L=pd.read_csv('plan_pairs.csv',dtype={'obs':str}).set_index('name'); T=g['T'].loc[g['M'].index]; M=g['M']
def two(X): q=K.loc[list(zip(X.A,X.B))]; return area(q,tab),area(q,new)
for nm,X in(('226 seen',T),('5,466',L)):
    a,b=two(X); X['at'],X['an']=a,b; print(nm,'check of the old table: listed area / mine %.3f'%np.median(X.area0/a),'| new/old area: sum over list %.3f, middle %.3f, 5-95%% %s'%(b.sum()/a.sum(),np.median(b/a),np.percentile(b/a,[5,95]).round(2)))
z=L[:2100]; r=z.an/z['at']; print('2,100: area x listed time %.3f'%((z.an*z.ov).sum()/(z['at']*z.ov).sum()),'pairs changed by more than 20%%: %d, more than 50%%: %d'%((abs(r-1)>.2).sum(),(abs(r-1)>.5).sum())); c=z.A.map(se)+'+'+z.B.map(se); print(pd.DataFrame(dict(c=c,r=r)).groupby('c').r.agg(['size','median']).sort_values('size',ascending=False).head(24).round(2).T.to_string())
# border
bd={n:np.mean([t for _,t,_ in g['Q'][n]['plant']]) for n in M.index if g['Q'][n]['plant']}; bd=pd.Series(bd); two_=pd.Series([T.site1[n]!=T.site2[n] for n in bd.index],bd.index); LG={'a','b','bi_no','i','ir','br','mf','ma','mc','j','adh'}; nb=pd.Series([(se(T.A[n]) in LG)+(se(T.B[n]) in LG) for n in bd.index],bd.index); print('share of planted flashes that fell on film, 226 seen pairs, by number of large lenses:\n',bd.groupby(nb).agg(['size','mean','median']).round(3)); w=M.ah.loc[bd.index]; print('weighted by area x time: %.3f; two stations %.3f, one site %.3f'%((bd*w).sum()/w.sum(),(bd*w)[two_].sum()/w[two_].sum(),(bd*w)[~two_].sum()/w[~two_].sum()))
print('measured area / shared area of the outlines (new sizes), by number of large lenses: as measured',(pd.Series(M.ah/(T.ov/60)).loc[bd.index]/T.an.loc[bd.index]).groupby(nb).median().round(2).to_dict(),' x on film',(M.ah.loc[bd.index]/(T.ov/60).loc[bd.index]*bd/T.an.loc[bd.index]).groupby(nb).median().round(2).to_dict())
pd.concat([T,L]).assign(film=bd)[['A','B','area0','an','film']].rename(columns=dict(an='area_own')).round(4).to_csv('area_own.csv')
# expected finds with both corrected
F=13/179
def total(col,film):
    T2=T.copy(); T2['area0']=T2[col]; L2=L.copy(); L2['area0']=L2[col]; h=bd.reindex(M.index).fillna(1) if film else 1.; ar=M.ah/(T.ov/60)*h; f=(ar/T2.area0).clip(upper=1); g['fr'].update({z:f[M.nm==z].mean() for z in(True,False)}); mt=g['model'](T2); m=g['model'](L2); return m,{b:M[b].sum()/mt[b].sum() for b in B}
g0=dict(g['fr'])
for lab,col,film in(('as in version 5','at',False),('new sizes','an',False),('new sizes, only film','an',True)):
    m,ra=total(col,film); print(f'{lab:22s} usable share {({k:round(v,2) for k,v in g["fr"].items()})} | area x time',{n:round(m.ah[:n].sum()) for n in(600,1500,2100,5466)},'| star copies before the position rule',{b:[round(m[b][:n].sum()*ra[b],3) for n in(600,1500,2100)] for b in B})
    if col=='an' and film: L.assign(ah=m.ah).to_csv('sizes/new_area.csv')
# order: same walk as plan_pairs.py on the rows whose plates have a record already
q=p[p.scan&(p.nr1==1)&(p.nr2==1)&(p.ov_min>=30)&(p.ov_min>=.5*p[['dur1','dur2']].max(axis=1))&(p.yr>=1945)&(p[['jd1','jd2']].max(axis=1)<2436115.5)].copy(); print('rows that qualify',len(q)); q['k']=area(q,new)/np.maximum(area(q,tab),1e-9); q['w0']=q.x*10**(.5*q.f); q['w1']=q.w0*q.k; LL=set(L.A)|set(L.B); q=q[q.p1.isin(LL)&q.p2.isin(LL)]
import json as js; loc=set(LL); nmx={'Dona Ana, NM','Soledad, NM'}; site=dict(zip(L.A,L.site1)); site.update(zip(L.B,L.site2))
def walk(w,N=2100):
    used=set(); o=[]
    for r in q.sort_values([w,'p1','p2'],ascending=[False,True,True],kind='stable').itertuples():
        a,b=site[r.p1],site[r.p2]
        if r.p1 in used or r.p2 in used or not(a==b or (a in nmx and b in nmx)): continue
        used|={r.p1,r.p2}; o.append((r.p1,r.p2))
        if len(o)==N: break
    return o
a,b=walk('w0'),walk('w1'); print('walk again with the old sizes: same first 2,100 pairs',len(set(a)&set(zip(L.A[:2100],L.B[:2100])))); print('with the new sizes:',len(set(a)&set(b)),'of 2,100 pairs the same;',len({x for y in a for x in y}&{x for y in b for x in y}),'of 4,200 plates; first 600:',len(set(a[:600])&set(b[:600])))
