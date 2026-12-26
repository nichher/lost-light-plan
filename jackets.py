"""jackets.py : the paper jackets and the writing on the glass of the plates of true survivors (a second exposure days later may stand only there: ai40302). Can only take a survivor out of "found"; in the limit it stays.
  jackets.py LIST fetch    after the step `extra` of later.py: for every survivor that would still count, asks the archive for the photos of jacket and glass of both plates (HP_HOME/jackets/), one request at a time, and writes jackets.csv with empty answers. Prints no places
  Then somebody reads the photos and fills jackets.csv. night, start, end, minutes, second (another plate number or a second exposure), trail: what stands there, or 'illegible', or 'nothing'. verdict: agrees / contradiction / second exposure / illegible / no photo
     contradiction = another night, or times with which the two shutters were not open together. Illegible and no photo do not take a survivor out; they are printed with it.
  read(HP_HOME) is used by summary.py"""
import csv,os,sys
COL=['pair','a','b','plate','jackets','glass','night','start','end','minutes','second','trail','verdict']; OK=('agrees','illegible','no photo'); OUT=('contradiction','second exposure')
def read(H):
    """{(pair, a, b): list of (plate, verdict)}; an empty or unknown verdict stops"""
    f=H+'jackets.csv'
    if not os.path.exists(f): return None
    o={}
    for r in csv.DictReader(open(f)):
        v=r['verdict'].strip().lower()
        if v not in OK+OUT: sys.exit(f"jackets.csv: no valid verdict for {r['plate']}")
        o.setdefault((r['pair'],int(r['a']),int(r['b'])),[]).append((r['plate'],v))
    return o
def state(J,k,e):
    """'' = nothing against it; 'not read' ; else the reason why it cannot count"""
    v=(J or {}).get((k,e['a'],e['b']),[])
    if len({p for p,_ in v})<2: return 'not read'
    return next((f'{x} on the jacket or glass of {p}' for p,x in v if x in OUT),'')
if __name__=='__main__':
    import sys
    if os.environ.get('REAL')!='yes': sys.exit('DRY: nothing started, nothing fetched. This would work on the survivors of '+sys.argv[1]+'. To run it, set REAL=yes by hand')
    import json,time,shutil,urllib.request,seal,guard,polite
    H=os.environ['HP_HOME']; K=seal.key(os.environ['HP_KEYS'],'result.key'); L={r['name']:r for r in csv.DictReader(open(sys.argv[1]))}; X=seal.get(H+'extra.bin',K); D=H+'jackets/'; os.makedirs(D,mode=0o700,exist_ok=True)
    if os.path.exists(H+'jackets.csv'): sys.exit('jackets.csv is there already')
    ask=lambda u:urllib.request.Request(u,headers={'User-Agent':'plate-pair-study/0.1','Accept':'*/*'}); rows=[]; seen={}
    for k,v in X.items():
        for e in v:
            if e['leaves'] or e['few'] or e['other']: continue
            for p in(L[k]['A'],L[k]['B']):
                if p not in seen:
                    guard.allowed(p); x=json.loads(polite.get(ask('https://api.starglass.cfa.harvard.edu/public/plates/p/'+p),90)); x=x.get('data',x); n=[]
                    for w,l in(('jacket_images','jacket'),('plate_images','glass')):
                        z=x.get(w) or []; n.append(len(z))
                        for i,q in enumerate(z):
                            with open(D+f'{p}_{l}{i}.jpg','wb') as o: polite.get(ask(q['url']),120,lambda r: shutil.copyfileobj(r,o,1<<20))
                            time.sleep(1)
                    seen[p]=n
                n=seen[p]; rows.append([k,e['a'],e['b'],p,*n,'','','','','','','' if sum(n) else 'no photo'])
    with open(H+'jackets.csv','w',newline='') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(COL); w.writerows(rows)
    print('survivors to read',len({tuple(r[:3]) for r in rows}),'; plates',len(seen),'; without any photo',sum(not sum(n) for n in seen.values()))
