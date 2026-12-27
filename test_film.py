"""test_film.py : guards against the border fault of version 5 (sky beyond the plate edge counted as searched). Seen pairs only, no network. HP_KEYS as usual; works in a scratch folder.
1. A planted flash that falls off a scan must count as lost: in copies of the saved results half of the FOUND flashes are marked 'fell off the scan'. The expected finds X printed by summary.py must fall by the same share, and the usable area x time too.
2. The usable area (on film) can never be larger than the sky that the outlines of both scans share (own size of the scans, plate_sizes.py), 5% allowed for the spread of sizes in a series and the error of 490 flashes; the older code planted fewer, so there two errors are allowed on top. 9 pairs of this code and 226 of the older one."""
import os,sys,re,json,shutil,subprocess,tempfile,numpy as np,pandas as pd
K=os.environ['HP_KEYS']; D=tempfile.mkdtemp(dir='/dev/shm')+'/'; os.environ['HP_HOME']=D; shutil.copy('saved_llw3/ngc_s.csv',D)
import seal,core; KR=seal.key(K,'result.key'); LIST='viewer_pairs.csv'; L=pd.read_csv(LIST); Y=pd.read_csv('area_own.csv',index_col=0); bad=[]
try:
    os.makedirs(D+'plates'); os.makedirs(D+'res'); S={n:seal.get(f'saved_llw3/res/{n}.bin',KR) for n in L.name}
    def X():
        for n,R in S.items(): seal.put(R,D+f'res/{n}.bin',KR)
        q=subprocess.run([sys.executable,'-B','summary.py',LIST],capture_output=True,text=True); assert not q.returncode,q.stderr[-500:]
        return float(re.search(r'usable area x time (\d+)',q.stdout)[1]),{s:float(re.search(rf'^  {s} .*?b=0.43: X ([\d.e+-]+)',q.stdout,re.M)[1]) for s in('U','F')}
    a0,x0=X(); g=np.random.default_rng(1); n0=n1=0
    for R in S.values():
        for e in R['open']:
            if e['tried'] and e['stage']==6 and e['shape'] in 'UF':
                n0+=1
                if g.random()<.5: e['tried']=False; n1+=1
    a1,x1=X(); print(f'flashes found {n0}, half of them moved off the scan ({n1}): X falls to',{s:round(x1[s]/x0[s],2) for s in x0},f'; usable area x time falls from {a0:.0f} to {a1:.0f}'); assert all(.3<x1[s]/x0[s]<.7 for s in x0) and a1<a0
    for n in L.name:
        R=seal.get(f'saved_llw3/res/{n}.bin',KR); r=R['area']*core.film(R)/Y.area_own[n]; bad+=[(n,round(r,2))]*int(r>1.05); print(f"{n} usable, on film / shared outline {r:.2f}  (without the repair {R['area']/Y.area_own[n]:.2f})")
    S0=os.environ['LL_USED']+'res/'; Q={}
    for f in os.listdir(S0):
        if re.fullmatch(r'T0\d\d\.json',f): r=json.load(open(S0+f)); Q[r['name']]=r
    for n,r in json.load(open('../lap_open/all.json')).items(): Q.setdefault(n,r)
    J=[n for n in Q if n in Y.index and Q[n]['plant']]; z=pd.Series({n:Q[n]['area']*np.mean([t for _,t,_ in Q[n]['plant']])/Y.area_own[n] for n in J}); er=pd.Series({n:(lambda p,m:(p*(1-p)/m)**.5*Q[n]['area']/Y.area_own[n])(np.mean([t for _,t,_ in Q[n]['plant']]),len(Q[n]['plant'])) for n in J}); print(f'older code, {len(z)} pairs: middle {z.median():.2f}, 95% {z.quantile(.95):.2f}, largest {z.max():.2f}, above 1.05: {(z>1.05).sum()}',{n:(round(z[n],2),'error',round(er[n],2),'flashes',len(Q[n]['plant'])) for n in z.index[z>1.05]})
    k=z-2*er>1.05; bad+=list(z[k].items()); print('TOO LARGE:',bad) if bad else print('ALL OK'); sys.exit(bool(bad))
finally: shutil.rmtree(D)
