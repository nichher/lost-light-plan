"""plan_pairs.py N : the pairs of the plan from plate records only, by the same rule as pick.py (which made new_pairs_600.csv and new_pairs_2100.csv), with one addition: a plate in touched_plates.txt (asked for as another night, or of the 48 New Mexico pairs) counts as used before. No image is opened. Writes plan_pairs.csv"""
import os
import pandas as pd,numpy as np,json,urllib.request,time,sys,polite
sys.path.insert(0,os.environ['LL_USED']); import mklist as mk
H=os.environ['LL_USED']; N=int(sys.argv[1]) if len(sys.argv)>1 else 99999
p=pd.read_csv(H+'pairs.csv.gz')
p=p[p.scan&(p.nr1==1)&(p.nr2==1)&(p.ov_min>=30)&(p.ov_min>=.5*p[['dur1','dur2']].max(axis=1))&(p.yr>=1945)&(p[['jd1','jd2']].max(axis=1)<2436115.5)].copy()
p['w']=p.x*10**(.5*p.f); p=p.sort_values(['w','p1','p2'],ascending=[False,True,True],kind='stable'); print('qualifying rows',len(p),'plates',len(set(p.p1)|set(p.p2)))
loc={k:tuple(v) for k,v in json.load(open(H+'loc.json')).items()}
try: loc.update({k:tuple(v) for k,v in json.load(open('../countall/loc_new.json')).items()})
except FileNotFoundError: pass
used=set(open('../used_plates.txt').read().split())|set(open('touched_plates.txt').read().split()); print('plates used before',len(used)); NEW={}
def fill(ids):
    ids=[i for i in ids if i not in loc]
    for c in range(0,len(ids),40):
        q=urllib.request.Request('https://api.starglass.cfa.harvard.edu/public/plates?ids='+','.join(ids[c:c+40]),headers={'User-Agent':'plate-pair-study/0.1','Accept':'application/json'})
        for t in range(3):
            try: d=json.loads(polite.get(q,90)); break
            except Exception as e: print(c,repr(e)[:80],flush=True); d=None; time.sleep(20)
        if d is None: raise SystemExit('plate records not reachable')
        for v in d['results'].values():
            x=v.get('data')
            if x: loc[x['plate_id']]=((x.get('location') or {}).get('name'),x.get('class'),x.get('telescope'),len(x.get('exposures') or []),len(x.get('catalog_exposures') or []))
        time.sleep(1.5)
    json.dump(loc,open('/dev/shm/llvp/loc_plan.json','w'))
nm={'Dona Ana, NM','Soledad, NM'}; ok={'Bloemfontein','Oak Ridge'}|nm
S=[]; rows=list(p.itertuples()); i=0; ex=dict(used=0,norecord=0,multi=0,site=0)
while i<len(rows) and len(S)<N:
    blk=rows[i:i+400]; fill(sorted({x for r in blk for x in(r.p1,r.p2) if x not in used})); i+=400
    for r in blk:
        if len(S)>=N: break
        if r.p1 in used or r.p2 in used: ex['used']+=1; continue
        if r.p1 not in loc or r.p2 not in loc: ex['norecord']+=1; continue
        a,b=loc[r.p1],loc[r.p2]
        if max(a[3],a[4],b[3],b[4])!=1: ex['multi']+=1; continue
        if not(a[0] in ok and b[0] in ok and (a[0]==b[0] or (a[0] in nm and b[0] in nm))): ex['site']+=1; continue
        S.append(r.Index); used|={r.p1,r.p2}
print('chosen',len(S),'rows walked',i,ex)
o=p.loc[S].reset_index(drop=True); o['site1']=[loc[a][0] for a in o.p1]; o['site2']=[loc[a][0] for a in o.p2]; t=mk.make(o,'N'); t['cam1']=[loc[a][2] for a in o.p1]; t['cam2']=[loc[a][2] for a in o.p2]; t['date']=pd.to_datetime(t.jd-2440587.5,unit='D').dt.strftime('%Y-%m-%d'); t['shared_min']=t.ov; t['jd_A']=o.jd1.round(5); t['jd_B']=o.jd2.round(5); t['dur_A']=o.dur1; t['dur_B']=o.dur2
out='plan_pairs.csv'; t.to_csv(out,index=False); print(out,t.site1.value_counts().to_dict(),'two-site',(t.site1!=t.site2).sum(),t.date.min(),t.date.max(),'area x h',round((o.area*o.ov_min/60).sum()),'dup plates',len(t)*2-len(set(t.A)|set(t.B)), 'min ov',t.ov.min())
