"""records_rule.py : which pairs leave the list because of their archive RECORDS, before anything is searched. Plate records only; no image. Run again: same files in, same list out.
In: plan_pairs.csv (5,466 pairs in the fixed order), run_order_v61.csv (old search order), records/ = the work of the plate check (DATE_RULE_v2.txt, dates_v2.py, pairs_dates_v2.py and their output: a verdict on the date of every plate from the order of the plate numbers of its camera).
A pair is STRUCK if, first reason that fits:
  1 placeholder: a plate has exactly the local midnight of its site as its time (New Mexico 07:00:00 UT), or a time in daylight
  2 class: Harvard's own table of classes says that a plate is not a plain single exposure in focus (F focus, P polar adjustment, M multiple, S soft focus, T out of focus, i trailed, D prism, G grating), or the class is not in that table (Mi, PC, PCR), or the record or the logbook of a plate does not have exactly one exposure
  3 never solved: the archive never matched one of the plates to the stars (no scan of it has a sky-solution flag), so its field centre is unchecked
  4 different days: the corrections of the two dates differ (one day early, late, none)
  5 time clash: a plate begins before the plate before it in the same camera ended, or the like (step back under 10 or over 30 hours)
  6 date unclear or not testable, on one plate or both, unless the same-step rule holds
SAME STEP (then the pair stays; both dates may be wrong, but in the same way): both plates are 'unclear' because of a step back in the numbers of their own camera; both stand on the same side of it (before / after); neither run of plates touches a second unclear step; and the two cameras stepped back from the same recorded night to the same recorded night (night = noon to noon, New Mexico, 19:00 UT).
Pairs with the same correction on both plates stay too. Plates without a class stay and are counted.
Out: struck.csv (name, place in the old order, reason), stays_doubt.csv (stays, but the day may be wrong: every survivor there and on every New Mexico pair is checked for the day before and after), run_order.csv (new), closed_plates.txt (new; struck plates stay closed for good), records_rule.txt.
New order: the old one without the struck pairs; then pairs 2,101 ... of plan_pairs.csv in their fixed order, by the same rule, until there are 2,100 again. A struck pair never comes back."""
import csv,gzip,hashlib,collections,datetime as dt
C=lambda f: list(csv.DictReader(gzip.open(f,'rt') if f.endswith('gz') else open(f))); H=lambda f: hashlib.sha256(open(f,'rb').read()).hexdigest(); GOAL=2100
P=C('plan_pairs.csv'); old=C('run_order_v61.csv'); V={r['name']:r for r in C('records/dates_pairs_v2.csv')}; PL={r['plate']:r for r in C('records/dates_plates_v2.csv')}; seg=collections.defaultdict(list); D={}
for r in C('records/dates_all_v2.csv.gz'):
    if r['seg']!='-1': k=(r['s'],r['t']>='1948-06' and r['s'] in 'ai fa ka kb kc kd ke kf kg kh'.split(),int(r['seg'])); seg[k].append(r); D[r['id']]=(k,r)
T=lambda s: dt.datetime.fromisoformat(s.rstrip('Z').replace(':60.0',':59.9')); night=lambda r: (T(r['t'])-dt.timedelta(hours=19)).date()
doubt=lambda k: k in seg and seg[k][0]['how'].startswith('unclear')
def step(p):
    """-> (side, recorded night before the step, recorded night after it) or None"""
    if p not in D: return None
    (s,n,j),r=D[p]
    if r['verdict']!='unclear' or r['side'] not in('S1','S2'): return None
    a,b=(j,j+1) if r['side']=='S1' else (j-1,j); q=[(s,n,x) for x in(a-1,a,b,b+1)]
    if not(doubt(q[1]) and doubt(q[2])) or doubt(q[0]) or doubt(q[3]): return None
    x,y=night(seg[q[1]][-1]),night(seg[q[2]][0]); return (r['side'],x,y) if x>y or (x==y and T(seg[q[1]][-1]['t'])>T(seg[q[2]][0]['t'])) else None
def reason(r):
    a,b=PL[r['A']],PL[r['B']]; q=(a,b)
    if 'impossible time' in (a['date_verdict'],b['date_verdict']): return 'placeholder','time in daylight'
    if any(x['utc_mid'][11:19]=='07:00:00' and 'NM' in x['site'] or x['placeholder_time']=='True' for x in q): return 'placeholder',''
    if any(x['strike_class'] or x['class'] in('F','P','D','S','T') or 'M' in x['class'] or 'G' in x['class'] or 'i' in x['class'] for x in q): return 'class',' '.join(x['class'] or '-' for x in q)
    if any(x['n_exposures']!='1' or x['n_logbook']!='1' for x in q): return 'class','not one exposure'
    if any(x['solved_on_sky']!='True' for x in q): return 'never solved',' '.join(x['plate'] for x in q if x['solved_on_sky']!='True')
    v=[x['date_verdict'] for x in q]; clear=('ok','one day early','one day late')
    if all(x in clear for x in v): return ('different days',' / '.join(v)) if a['day_correction']!=b['day_correction'] else ('','both '+v[0] if a['day_correction']!='0' else '')
    if 'unclear time' in v: return 'time clash',' / '.join(v)
    s,t=step(r['A']),step(r['B'])
    if s and s==t: return '',f'same step back, {s[0]}, {s[1]} to {s[2]}'
    return 'date unclear',' / '.join(v)
if __name__=='__main__':
    R={r['name']:reason(r) for r in P}; pl={r['name']:i for i,r in enumerate(old,1)}; by={r['name']:r for r in P}; new=[r for r in old if not R[r['name']][0]]; more=[r for r in P[GOAL:] if not R[r['name']][0]]; add=GOAL-len(new); new+=more[:add]; assert len(new)==GOAL and {r['name'] for r in old}=={r['name'] for r in P[:GOAL]}
    w=csv.writer(open('struck.csv','w'),lineterminator='\n'); w.writerow(['name','place_old','A','B','reason','detail']); w.writerows([n,pl.get(n,''),by[n]['A'],by[n]['B'],*R[n]] for n in by if R[n][0]); w=csv.writer(open('stays_doubt.csv','w'),lineterminator='\n'); w.writerow(['name','place_new','A','B','why']); pn={r['name']:i for i,r in enumerate(new,1)}; w.writerows([n,pn.get(n,''),by[n]['A'],by[n]['B'],R[n][1]] for n in by if not R[n][0] and R[n][1])
    w=csv.DictWriter(open('run_order.csv','w'),list(P[0]),lineterminator='\n'); w.writeheader(); w.writerows(new); w=csv.DictWriter(open('reserve_order.csv','w'),list(P[0]),lineterminator='\n'); w.writeheader(); w.writerows(more[add:])
    use={p for r in new for p in(r['A'],r['B'])}; L=[l.split() for l in open('closed_plates_v61.txt')]; assert use<={p for _,p in L}; open('closed_plates.txt','w').write(''.join(f"{'new' if p in use else 'never'} {p}\n" for _,p in L))
    c=lambda S: collections.Counter(R[r['name']][0] or 'stays' for r in S); o=['struck, by reason: all 5,466 '+str(dict(c(P)))+'; old 2,100 '+str(dict(c(old)))+'; old first 600 '+str(dict(c(old[:600]))),f'pairs that moved up from the reserve: {add}, the last one was number {P.index(new[-1])+1} of plan_pairs.csv; left in reserve {len(more)-add}',f"new first 600: {len({r['name'] for r in new[:600]}&{r['name'] for r in old[:600]})} of the old first 600",'stay although the day may be wrong: '+str(dict(collections.Counter(R[r['name']][1].split(',')[0] for r in new if R[r['name']][1]))),'plates of the new list without a class '+str(sum(PL[p]['class']=='' for p in use))+', with a class that nobody explains '+str(dict(collections.Counter(PL[p]['class'] for p in use if PL[p]['class'] and PL[p]['class'] not in('L','Lg') and not PL[p]['class'].startswith('L'))))]
    t={}; [t.setdefault(V[n]['verdict'],collections.Counter()).update([R[n][0] or 'stays']) for n in by]; o+=['verdict of the plate check -> here: '+'; '.join(f'{k}: {dict(v)}' for k,v in t.items())]; o+=[f'{H(f)}  {f}' for f in('records/DATE_RULE_v2.txt','records/dates_v2.py','records/pairs_dates_v2.py','records/harvard_class.json','records/dates_all_v2.csv.gz','records/dates_plates_v2.csv','records/dates_pairs_v2.csv','records_rule.py','plan_pairs.csv','run_order_v61.csv','struck.csv','stays_doubt.csv','run_order.csv','reserve_order.csv','closed_plates.txt')]; open('records_rule.txt','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
