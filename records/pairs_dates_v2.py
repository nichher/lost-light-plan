"""pairs_dates.py: records only. dates_plates_v2.csv (every plate of plan_pairs.csv) and dates_pairs_v2.csv (all 5,466 pairs); then the frozen practice, read only, in rec/."""
import os
import json,gzip,csv,pandas as pd,re
W=os.environ['LL_RECORDS']; C=os.environ['LL_CONTEST']; R={}
for f in('plan','rest'):
    for l in gzip.open(W+f'rec/{f}.jsonl.gz','rt'): r=json.loads(l); R[r['plate_id']]=r
D=pd.read_csv(W+'rec/dates_all_v2.csv',dtype={'how':str,'side':str}).fillna('').set_index('id')
cl={'P':'polar adjustment plate: trails, 2 exposures','F':'focus plate','M':'multiple exposure','PC':'not in the class list','PCR':'not in the class list'}
def c(x):
    if x is None: return 'no class in record'
    if x in cl: return cl[x]
    if x.startswith('M'): return 'multiple exposure'
    if x.startswith('L2'): return 'red filter'+(', guided' if 'g' in x else '')
    if x in('Lg','L','L*','L *'): return ''
    return 'odd: '+x
def strike(x):
    x=x or ''
    if x=='P' or x.startswith('PC'): return 'polar adjustment (P)' if x=='P' else 'PC/PCR: not in class list'
    if x=='F': return 'focus plate'
    if x.startswith('M') or '(M' in x: return 'multiple exposure'
    if x in('S','S1','S2'): return 'soft focus'
    if x in('D','D1','D2','d'): return 'prism spectra'
    if x.endswith('G') : return 'grating (G)'
    return ''
MID={'Dona Ana, NM':'07:00:00','Soledad, NM':'07:00:00','Oak Ridge':'05:00:00','Bloemfontein':'22:00:00'}
def plate(p):
    r=R[p]; e=(r.get('catalog_exposures')or[{}])[0]; t=e.get('datetime') or ''; v=D.loc[p] if p in D.index else None; l=(r.get('location')or{}).get('name')
    return dict(plate=p,site=l,utc_mid=t,dur=e.get('exposure_length'),date_verdict=v.verdict if v is not None else 'not tested',how=v.how if v is not None else '',day_correction=int(v.k) if v is not None else 0,side=v.side if v is not None else '',placeholder_time=t[11:19]==MID.get(l),**{'class':r.get('class') or ''},class_remark=c(r.get('class')),n_exposures=len(r.get('exposures')or[]),n_logbook=len(r.get('catalog_exposures')or[]),no_centre=(r.get('exposures')or[{}])[0].get('ctr_ra') in(0,None),solved_on_sky=any((m.get('flags') or '').strip() for m in r.get('mosaics') or []),strike_class=strike(r.get('class')))
def pair(a,b):
    U=lambda x: x['date_verdict'] not in('ok','one day early','one day late')
    if a['placeholder_time'] or b['placeholder_time']: v='placeholder time'
    elif 'impossible time' in(a['date_verdict'],b['date_verdict']): v='impossible time'
    elif U(a) or U(b):
        v='unclear'
        if a['side'] and a['side']==b['side']: v='unclear, same side (probably simultaneous, day unsure)'
        elif 'unclear time' in(a['date_verdict'],b['date_verdict']): v='unclear: time clash within camera'
    elif a['day_correction']!=b['day_correction']: v='one-sided: NOT simultaneous'
    elif a['day_correction']: v='both wrong the same way'
    else: v='both fine'
    return v
def run(rows,out):
    o=[]
    for r in rows:
        a,b=plate(r['A']),plate(r['B']); o.append(dict(name=r['name'],place=r.get('place',''),A=r['A'],B=r['B'],site=a['site'],utc_A=a['utc_mid'],utc_B=b['utc_mid'],verdict=pair(a,b),day_A=a['date_verdict'],day_B=b['date_verdict'],how_A=a['how'],how_B=b['how'],class_A=a['class'],class_B=b['class'],class_remark='; '.join(x for x in(a['class_remark'],b['class_remark']) if x and x!='no class in record'),nexp=f"{a['n_exposures']}/{a['n_logbook']} {b['n_exposures']}/{b['n_logbook']}",no_centre=a['no_centre'] or b['no_centre'],not_solved=' '.join(x['plate'] for x in(a,b) if not x['solved_on_sky']),strike_class='; '.join(f"{x['plate']}: {x['strike_class']}" for x in(a,b) if x['strike_class'])))
    o=pd.DataFrame(o); o.to_csv(out,index=False); return o
P=list(csv.DictReader(open(C+'code/plan_pairs.csv'))); ro={r['name']:i+1 for i,r in enumerate(csv.DictReader(open(C+'code/run_order.csv')))}
for r in P: r['place']=ro.get(r['name'],'')
pd.DataFrame([plate(p) for r in P for p in(r['A'],r['B'])]).to_csv(W+'dates_plates_v2.csv',index=False); o=run(P,W+'dates_pairs_v2.csv'); o['pl']=pd.to_numeric(o.place); o['nm']=o.site.str.contains('NM')
t=pd.DataFrame({'5466':o.verdict.value_counts(),'2100':o[o.pl.notna()].verdict.value_counts(),'first 600':o[o.pl<=600].verdict.value_counts(),'NM of 2100':o[o.pl.notna()&o.nm].verdict.value_counts()}).fillna(0).astype(int); print(t.to_string())
q=o[o.pl.notna()]; print(q[q.verdict.str.startswith('one-')].sort_values('pl')[['name','place','A','B','utc_A','day_A','day_B','how_A','how_B']].to_string()); k=q.class_A.isin(['P','F'])|q.class_B.isin(['P','F'])|q.class_A.str.startswith('M')|q.class_B.str.startswith('M'); print('P/F/M pairs in 2100:',k.sum(),list(q[k].name),' in 5466:',(o.class_A.isin(['P','F'])|o.class_B.isin(['P','F'])|o.class_A.str.startswith('M')|o.class_B.str.startswith('M')).sum())
print('strike class pairs, 5466:',(o.strike_class!='').sum(),' 2100:',(q.strike_class!='').sum()); print(q[q.strike_class!=''][['name','place','strike_class']].to_string()); print('pairs with a plate the archive never solved: 5466',(o.not_solved!='').sum(),'2100',(q.not_solved!='').sum(),'600',(q[q.pl<=600].not_solved!='').sum()); print('PRACTICE')
for f in('code/practice_pairs.csv','code/practice_reserve.csv','code/practice.csv','practice59'):
    if f=='practice59': L=[dict(name=r['pair'],A=r['plates'].split('+')[0],B=r['plates'].split('+')[1]) for r in csv.DictReader(open(C+'practice59.csv'))]
    else: L=list(csv.DictReader(open(C+f)))
    z=run(L,W+'rec/practice_v2_'+re.sub(r'\W','_',f)+'.csv'); print(f,len(z),z.verdict.value_counts().to_dict()); print(z[z.verdict!='both fine'][['name','A','B','utc_A','verdict','day_A','day_B','how_A','how_B']].to_string()); y=z[z.class_remark.str.contains('polar|focus|multiple|odd|list')]; print(y[['name','A','B','class_A','class_B']].to_string() if len(y) else 'classes fine')
