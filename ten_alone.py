"""ten_alone.py LIST.csv NUMBER OUT TMP : do 10 hidden flashes in one copy disturb each other? One USED pair is searched 11 times with the same name and inner order: once with 10 hidden flashes, then with each of them alone at the same place.
Same program answer = found or not on each plate, matched or not, and the reason of the local checks. Differences of brightness are printed too. Prints no places. Scans of the pair (PLATE.fits.fz, PLATE.json) lie in TMP; star lists in HP_GAIA; WORKERS (default 4) searches at once. Refuses closed plates (guard)."""
import os,sys,csv,subprocess,shutil,secrets,copy,numpy as np
from concurrent.futures import ThreadPoolExecutor
if __name__=='__main__':
    if os.environ.get('REAL')!='yes': sys.exit('DRY: nothing started, nothing fetched. This would work on a pair of the list '+sys.argv[1]+'. To run it, set REAL=yes by hand')
    LI,k,O,T=os.path.abspath(sys.argv[1]),int(sys.argv[2]),os.path.abspath(sys.argv[3])+'/',os.path.abspath(sys.argv[4])+'/'; r=dict(list(csv.DictReader(open(LI)))[k]); import guard; CL=guard.closed(); assert all(CL.get(r[p]) not in('new','never') for p in 'AB'),'closed plate'
    import seal,hide; H=os.path.dirname(os.path.abspath(__file__))+'/'; nm=r['name']; r['name']='X'+nm; AS=206264.8; os.makedirs(O,exist_ok=True); f=O+'one.csv'; w=csv.DictWriter(open(f,'w'),r.keys(),lineterminator='\n'); w.writeheader(); w.writerow(r); del w
    P=hide.plan(('ten alone '+nm).encode(),[nm],[1.],kind=dict(S=5,U=3,F=1,s1=1),ncopy=1,per=10,ndecoy=0); ten=next(iter(P.values()))['flashes']
    def go(way,fl):
        D,K=O+way+'/',O+'keys_'+way; os.makedirs(D,exist_ok=True); os.makedirs(K+'/hidden',mode=0o700,exist_ok=True); os.chmod(K,0o700); shutil.copy(H+'ngc_s.csv',D); seal.put({r['name']:dict(pair=nm,pi=1.,flashes=fl,avoid=[])},K+'/hidden/plan.enc',seal.key(K+'/hidden','hide.key'))
        subprocess.run([sys.executable,H+'search.py',f,'0','1'],env={**os.environ,'HP_HOME':D,'HP_TMP':T,'HP_KEYS':K,'HP_KEEP':'1','HP_LOCK':O+'dl.lock','HP_ORDER':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        g=D+f"res/{r['name']}.bin"
        if not os.path.exists(g): sys.exit(way+': no result, see '+D+'failed.txt')
        x=seal.key(K,'result.key'); return seal.get(g,x),[seal.get(D+f'plates/{r[p]}.bin',x) for p in 'AB'],seal.get(K+f"/hidden/{r['name']}.bin",seal.key(K+'/hidden','hide.key'))['truth']
    def answer(z,u,q):
        R,L,_=z; c=[]
        for p in L: d=np.linalg.norm(p['u']-u,axis=1)*AS if len(p['u']) else np.zeros(0); c.append(sorted((round(float(p['G'][i]),2),round(float(p['el'][i]),2)) for i in np.flatnonzero(d<90*q)))
        m=[str(x[2]) for x in R['real'] if np.linalg.norm(L[0]['u'][x[0]]-u)*AS<90*q]; return c,sorted(m)
    A=go('ten',ten); U=[t['u'] for t in A[2]]; v=[u for u in U if u is not None]; q=A[0]['q']; d=[np.linalg.norm(a-b)*AS/60 for i,a in enumerate(v) for b in v[:i]]; print(f"{nm}: flashes with a place {len(v)} of 10; smallest distance between two {min(d):.1f} arcmin (rule: at least {450*q/60:.1f})")
    def alone(j):
        a=copy.deepcopy(ten[j]); u=U[j]; places=a['place']
        return go(f'one{j}',[a])
    J=[j for j in range(10) if U[j] is not None]
    with ThreadPoolExecutor(int(os.environ.get('WORKERS','4'))) as e: Z=dict(zip(J,e.map(alone,J)))
    bad=0
    for j in J:
        u1=Z[j][2][0]['u']
        if np.linalg.norm(u1-U[j])*AS>.01: print(f'flash {j} {ten[j]["shape"]}: another place when alone (its first place was taken in the ten), not compared'); continue
        a,b=answer(A,U[j],q),answer(Z[j],U[j],q); s=[len(x) for x in a[0]]==[len(x) for x in b[0]] and a[1]==b[1]; bad+=not s; dg=max([abs(x[0]-y[0]) for p,o in zip(a[0],b[0]) for x,y in zip(p,o)] or [0.]) if s else float('nan'); print(f"flash {j} {ten[j]['shape']}, {ten[j]['d']:.2f} mag above the limit: spots {[len(x) for x in a[0]]} / alone {[len(x) for x in b[0]]}; match {a[1] or 'none'} / alone {b[1] or 'none'}; {'SAME' if s else 'DIFFERENT'}; brightness differs by at most {dg:.2f}")
    print('ALL THE SAME' if not bad else f'{bad} DIFFERENT'); sys.exit(bool(bad))
