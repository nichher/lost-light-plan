"""test_planted.py DRYFOLDER : spots of planted hidden flashes must never get into the drawn chance matches of the practice. Runs search.drawn on saved plates of the dry run (design pairs) twice: as in the frozen code, and as before 24 December (the places of the planted flashes not handed over). The second must show the fault."""
import os,sys,glob,tempfile,shutil,numpy as np
S=os.path.abspath(sys.argv[1]); K=tempfile.mkdtemp(dir='/dev/shm'); shutil.copytree(S+'/keys',K+'/k'); os.environ.update(HP_HOME=S+'/out/',HP_KEYS=K+'/k')
try:
    import seal; from core import RM0,AS,uv,NU; import search
    class CH:          # near-by reasons need the star lists; they only take matches away. Here none is taken
        def judge(s,ms,*a): return [None]*len(ms)
    hk=seal.key(K+'/k/hidden','hide.key'); P=seal.get(K+'/k/hidden/plan.enc',hk); c={'now':[0,0],'old':[0,0]}
    for f in sorted(glob.glob(S+'/out/res/X*.bin')):
        n=os.path.basename(f)[:-4]; R=seal.get(f,search.KR); X,Y=(seal.get(S+f'/out/plates/{R[p]}.bin',search.KR) for p in 'AB'); T=[t['u'] for t in seal.get(K+f'/k/hidden/{n}.bin',hk)['truth'] if t['u'] is not None]; rp=3*RM0*R['q']
        for w,pl in(('now',T),('old',[])):
            o=search.drawn(dict(seed=P[n]['chance']['seed'],n=150),X,Y,R['bv'],uv(R['ra'],R['de']),CH(),pl,rp); c[w][0]+=len(o); c[w][1]+=sum(any(np.linalg.norm(Z['u'][i]-t)*AS<rp for t in T) for m in o for Z,i in zip((X,Y),m))
    print('chance matches drawn and spots of planted flashes in them: now',c['now'],', old code',c['old']); ok=c['now'][0]>50 and c['now'][1]==0 and c['old'][1]>0; print('ALL OK' if ok else 'FAULT'); sys.exit(not ok)
finally: shutil.rmtree(K,ignore_errors=True)
