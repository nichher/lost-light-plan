"""expect_n.py : what 600 to 2,100 pairs of plan_pairs.csv can find (plate records only), and how many nights each place has. Uses the model of tables.py (set by 226 seen pairs). Writes expect_n.csv, expect_n.json and nights_n.csv.gz"""
import json,re,sys,io,contextlib,numpy as np,pandas as pd,settings
src=open('tables.py').read(); src=src[:src.index("F=M.loc[[n for n")].replace("model(N)","model(N0)").replace("N=pd.read_csv('../new_pairs_600.csv')","N0=pd.read_csv('../new_pairs_600.csv')"); g={}; exec(compile(src,'tables','exec'),g); model,ratio,B,M,mt=g['model'],g['ratio'],g['B'],g['M'],g['mt']
L=pd.read_csv('plan_pairs.csv',dtype={'obs':str}).set_index('name'); bad=set(); m=model(L)
# star copies / round / sharp under the final rules per star copy of the old measure: from 9 seen pairs after the brightness repair (shares_after.py)
base600={float(b):v for b,v in json.load(open('x600_after.json')).items()}; six=L.index[:600]; FAIL=13/179; K={b:{s:v/m.loc[six,b].sum() for s,v in d.items()} for b,d in base600.items()}
# shared areas from the real size of the scans of each series and only the part that is on film (plate_sizes.py): the usable share and the scale of the model are set again by the 226 seen pairs
Y=pd.read_csv('area_own.csv',index_col=0); T=g['T'].loc[M.index]; old={b:m.loc[six,b].sum()*ratio[b] for b in B}; T['area0']=Y.area_own[M.index]; L['area0']=Y.area_own[L.index]; fm=(M.ah/(T.ov/60)*Y.film[M.index].fillna(1)/T.area0).clip(upper=1); g['fr'].update({z:fm[M.nm==z].mean() for z in(True,False)}); mt=g['model'](T); ratio={b:M[b].sum()/mt[b].sum() for b in B}; m=model(L)
K={b:{s:v*(m.loc[six,b].sum()*ratio[b]/old[b])/m.loc[six,b].sum() for s,v in d.items()} for b,d in base600.items()}
print('usable share of the shared area',g['fr'],'first 600: new / old scale',{b:round(m.loc[six,b].sum()*ratio[b]/old[b],3) for b in B})
# version 6.2: the scale above is still set with the old first 600; from here on the pairs stand in the new search order, struck pairs are out, the reserve follows (records_rule.py)
NEW=[r['name'] for f in('run_order.csv','reserve_order.csv') for r in __import__('csv').DictReader(open(f))]; L=L.loc[NEW]; m=m.loc[NEW]; ALLN=len(L); SIZES=(600,900,1200,1500,2100,3000,4000,ALLN)
rng=np.random.default_rng(5); two=(L.site1!=L.site2); out=[]; js={}
# chance matches per 999 shifts that reach the viewers (after the lookups). Two stations: (28 x 0.67 + 7) in 7 pairs; one site: (5 x 0.67 + 13) in 10 pairs. The first numbers are from before the brightness repair (4 + 4 pairs), the second from after it (3 + 6 pairs; 12 of the 13 in the two fields with the Large Magellanic Cloud)
R2,R1=(28*.67+7)/7/999,(5*.67+13)/10/999
for N in SIZES:
    I=[n for n in L.index[:N] if n not in bad]; z=m.loc[I]; q=dict(N=N,searched=len(I),two=int(two[I].sum()),R2=R2,R1=R1,MU=round(float((two[I].sum()*R2+(~two[I]).sum()*R1)),2),area_time=round(z.ah.sum()))
    for b in(.30,.43):
        # 5% end: pairs drawn again, the scale of the model drawn again with the seen pairs, hidden flashes (60 of each kind, share about 0.45) drawn again
        x=z[b].values; e=[]
        for _ in range(3000):
            i=rng.integers(len(x),size=len(x)); j=rng.integers(len(M),size=len(M)); sc=(M[b].values[j].sum()/mt[b].values[j].sum())/ratio[b]; h=rng.binomial(60,.45)/60/.45; o=rng.binomial(27*8,.45)/216/.45; keep=rng.binomial(len(x),1-FAIL)/len(x); e.append((x[i].sum()/x.sum()*keep/(1-FAIL),min(h,o)*x[i].sum()/x.sum()*keep/(1-FAIL),sc))
        e=np.array(e); r_e=np.percentile(e[:,1],5); r_s=np.percentile(e[:,1]*e[:,2],5)
        for s in 'SUF': q[f'X{s}_{b}']=round(K[b][s]*x.sum()*(1-FAIL),2)
        q[f'x5_{b}']=round(float(r_e),3); q[f'x5all_{b}']=round(float(r_s),3)
    out.append(q); js[N]=q
print(pd.DataFrame(out).set_index('N').T.to_string()); json.dump(js,open('expect_n.json','w')); pd.DataFrame(out).to_csv('expect_n.csv',index=False)
# nights: plates of the table (closed ones left out) and of our own list that cover the field centre and are deep enough
from oldrules import uv
C={l.split()[1] for l in open('closed_plates.txt')}; T=pd.read_csv('nights_table.csv.gz'); n0=len(T); T=T[~T.pid.isin(C)]; print('plates that may serve as other nights',n0,'->',len(T)); U=uv(T.ra.values,T.dec.values); cr=np.cos(np.radians(np.maximum(T.rad.values-1.5,.5))); PU=uv(L.ra.values,L.de.values); pc=np.cos(np.radians(L.rad.values-1.5)); jd=L.jd.values; keep=~L.index.isin(bad); rows=[]
for a,n in enumerate(L.index):
    G=m.lim[n]-.8; u=PU[a]; k=(U@u>cr)&(T.lim.values-2.9>G+.3)&(abs(T.jd.values-jd[a])>3); arch=len(np.unique(np.round(T.jd.values[k]))); r=dict(name=n,two=int(two[n]),out=int(n in bad),w30=round(float(m.loc[n,.30]*1e3),4),w43=round(float(m.loc[n,.43]*1e3),6),archive=arch)
    for N in SIZES: w=(PU@u>pc)&keep&(np.arange(len(L))<N)&(m.lim.values>G)&(abs(jd-jd[a])>3); r[f'own{N}']=len(np.unique(np.round(jd[w])))
    rows.append(r)
R=pd.DataFrame(rows); R.to_csv('nights_n.csv.gz',index=False,compression=dict(method='gzip',mtime=0)); print(R.describe(percentiles=[.05,.25,.5]).round(0).to_string())
for N in SIZES: a=(R.archive[:N]*.6+R[f'own{N}'][:N]); print(N,{x:round(float((a>=x).mean()),3) for x in(80,95,100,110,180)})
