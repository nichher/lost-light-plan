"""same_result.py LIST.csv NUMBER OUT TMP : one USED pair searched twice with the same inner order: once in one go, once frozen and woken again every few seconds, as the 90-degree ceiling does. Is every result the same? Prints only yes or no and what differs, no contents.
The scans (PLATE.fits.fz, PLATE.json) of the pair lie in TMP; star lists in HP_GAIA. Refuses closed plates (guard)."""
import os,sys,csv,subprocess,time,signal,random,shutil,numpy as np
def same(a,b,where=''):
    if isinstance(a,dict): return [where+'keys'] if set(a)!=set(b) else [x for k in a if k!='secs' for x in same(a[k],b[k],f'{where}{k}.')]
    if isinstance(a,(list,tuple)): return [where+'length'] if len(a)!=len(b) else [x for i,(p,q) in enumerate(zip(a,b)) for x in same(p,q,where)][:3]
    if isinstance(a,np.ndarray): return [] if a.dtype==b.dtype and a.shape==b.shape and (a.tobytes()==b.tobytes() or np.array_equal(a,b,equal_nan=a.dtype.kind=='f')) else [where]
    try: return [] if a==b or (a!=a and b!=b) else [where]
    except ValueError: return [where]
if __name__=='__main__':
    if os.environ.get('REAL')!='yes': sys.exit('DRY: nothing started, nothing fetched. This would work on a pair of the list '+sys.argv[1]+'. To run it, set REAL=yes by hand')
    LI,k,O,T=os.path.abspath(sys.argv[1]),int(sys.argv[2]),os.path.abspath(sys.argv[3])+'/',os.path.abspath(sys.argv[4])+'/'; r=list(csv.DictReader(open(LI)))[k]; import guard; CL=guard.closed(); assert all(CL.get(r[p]) not in('new','never') for p in 'AB'),'closed plate'; import seal; H=os.path.dirname(os.path.abspath(__file__))+'/'; R=[]; random.seed(1)
    for way in('plain','paused'):
        D=O+way+'/'; os.makedirs(D,exist_ok=True); shutil.copy(H+'ngc_s.csv',D); p=subprocess.Popen([sys.executable,H+'search.py',LI,str(k),str(k+1)],env={**os.environ,'HP_HOME':D,'HP_TMP':T,'HP_KEYS':O+'keys','HP_KEEP':'1','HP_LOCK':O+'dl.lock','HP_ORDER':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True); n=0; t=time.time()
        while p.poll() is None:
            time.sleep(random.uniform(1,6))
            if way=='paused' and p.poll() is None: os.killpg(p.pid,signal.SIGSTOP); time.sleep(random.uniform(1,8) if n%10 else 100); os.killpg(p.pid,signal.SIGCONT); n+=1          # every tenth pause lasts 100 seconds
        K=seal.key(O+'keys','result.key'); f=D+f"res/{r['name']}.bin"; print(way,'pauses',n,'seconds',round(time.time()-t),'result there',os.path.exists(f)); R.append([seal.get(f,K)]+[seal.get(D+f'plates/{r[x]}.bin',K) for x in 'AB'])
    d=[x for a,b in zip(*R) for x in same(a,b)]; print('THE SAME' if not d else 'DIFFERENT: '+', '.join(sorted(set(d)))); sys.exit(bool(d))
