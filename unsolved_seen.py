"""unsolved_seen.py : plates that the archive never matched to the stars (empty sky-solution flag). How did those we had ALREADY opened do in our own searches? T001 to T240 (older rules, saved numbers only; records of the plate check). No request, no picture -> unsolved_seen.txt
nA = usable star-like spots on a plate, regA = share of them in regions where our own refit works, depthA = faintest quarter-magnitude step with half of the listed stars found, resA = middle distance from the stars in arcsec"""
import os
import json,glob,csv,gzip,numpy as np
S=os.environ['LL_USED']; Q={}; R={}
for f in glob.glob(S+'res/T0??.json'): r=json.load(open(f)); Q[r['name']]=r
for n,r in json.load(open('../lap_open/all.json')).items(): Q.setdefault(n,r)
for f in('plan','rest'):
    for l in gzip.open(os.environ['LL_RECORDS']+f'rec/{f}.jsonl.gz','rt'): r=json.loads(l); R[r['plate_id']]=r
sol=lambda p: any((m.get('flags') or '').strip() for m in R[p].get('mosaics') or []); G={True:[],False:[]}; miss=0; pairs={True:[0,0],False:[0,0]}
for t in csv.DictReader(open(S+'test_order.csv')):
    if t['A'] not in R or t['B'] not in R: miss+=1; continue
    k=sol(t['A']) and sol(t['B']); pairs[k][0]+=1; pairs[k][1]+=t['name'] in Q
    for h in 'AB':
        q=Q.get(t['name']); G[sol(t[h])].append((t['name'],t[h],None if q is None else (q['reg'+h],q['depth'+h],q['res'+h][0],q['n'+h],q['px']['AB'.index(h)])))
o=[f'pairs T001 to T240 without a saved record for both plates: {miss}']
for k,n in((True,'solved by the archive'),(False,'never solved')):
    g=G[k]; d=[x[2] for x in g if x[2]]; f=lambda i: '-' if not d else '%.2f (%.2f to %.2f)'%tuple(np.nanpercentile([x[i] for x in d],[50,10,90])); o.append(f'{n}: plates {len(g)}, with a result in our search {len(d)}; share of spots where our refit works, middle (10 to 90%): {f(0)}; depth {f(1)}; distance from the stars {f(2)} arcsec'+(f'; share of plates with refit on less than half of the spots {np.mean([x[0]<.5 for x in d]):.2f}' if d else ''))
o.append(f'pairs with both plates solved: {pairs[True][0]}, with a result {pairs[True][1]}; with a plate never solved: {pairs[False][0]}, with a result {pairs[False][1]}'); o+=[f'  never solved: {a} {b} '+('no result (pair failed)' if c is None else 'refit works for %.2f of the spots, depth %.2f, %.1f arcsec, %d spots'%c[:4]) for a,b,c in G[False]]
open('unsolved_seen.txt','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
