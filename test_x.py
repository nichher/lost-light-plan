"""test_x.py : (regression check of the whole of summary.py; since version 6.2 hidden flashes are drawn by hide.plan and the truth holds the tested band only) an invented sky with a known rate, borders and losses. Does summary.py give back the number of flashes that would really come through?
400 invented pairs: limit, area, share of the area that is on both scans (0.55 to 1), site; true chance to be found by kind, brightness and site; share lost at the shape step by kind; 5% of star copies cannot be planted. The invented results have the form of the real ones; summary.py is run on them unchanged.
Truth: sum over pairs of area ON BOTH SCANS x hours x integral of rate x chance to be found x share kept. 40 skies, each with new planted flashes (550 open a pair; 1,500 hidden of each kind, so that the hidden error is small): mean ratio X / truth and its error for every kind and slope. Then 40 skies with the 60 hidden of the plan, to show the size of the bias of 'the lower of the two'."""
import os,sys,re,csv,shutil,tempfile,subprocess,numpy as np,seal,hide,limit
K=tempfile.mkdtemp(dir='/dev/shm'); H=K+'/h/'; os.makedirs(H+'res'); os.environ.update(HP_HOME=H,HP_KEYS=K+'/k'); os.makedirs(K+'/k',mode=0o700); shutil.copy('saved_llw3/ngc_s.csv',H); KR=seal.key(K+'/k','result.key'); from core import SHAPES
T0=seal.get('saved_llw3/res/T186.bin',seal.key('practice6_keys','result.key')); g=np.random.default_rng(int(os.environ.get('SEED','5'))); N=int(os.environ.get('NP','400')); RATE=107875/502.4/36/3; PAL=20.0-2.5*np.log10(47.5*60); BS=(.30,.43)
site=[('Bloemfontein','Bloemfontein'),('Dona Ana, NM','Soledad, NM'),('Oak Ridge','Oak Ridge')]; PS=(.95,.7,.85); KEEP=dict(S=.6,U=.75,F=.9); A=dict(S=.6,M=.6,U=.55,F=.5); DIAG=[]; SK=dict(lim=(10.5,1.),area=(200,1500),film=(.55,1),mix=(.43,.45,.12),mid=.6,w=.25)
if os.environ.get('SKY')=='3': PS=(.8,.5,.9); KEEP=dict(S=.5,U=.65,F=.8); A=dict(S=.4,M=.5,U=.5,F=.75); SK=dict(lim=(10.,1.2),area=(50,2000),film=(.3,1),mix=(.3,.6,.1),mid=.5,w=.5)          # a third sky, first run after the weights of star copies were mended
if os.environ.get('SKY')=='2': PS=(.6,.95,.75); KEEP=dict(S=.85,U=.5,F=.7); A=dict(S=.45,M=.5,U=.7,F=.65); SK=dict(lim=(11.,1.3),area=(100,2500),film=(.4,1),mix=(.6,.25,.15),mid=.9,w=.4)          # a second sky, built differently, first run after the last change of summary.py
KD=SITEF=LOFF=0.; ZP=0.          # loss after the automatic steps: KEEP x (1 - KD (1.1 - d)/1.1) x (1 + SITEF for site 2 of 3), d = magnitudes above the limit; LOFF: error of the limit from pair to pair; ZP: error of the brightness scale common to a whole sky
def keep(s,d,j): return np.clip(KEEP[s]*(1-KD*(1.1-d)/1.1)*(1+(SITEF if j==1 else 0.)),0,1)
def found(s,d,q): return A.get(s,.4)*q/(1+np.exp(-(d-SK['mid'])/SK['w']))*(d>0)
def sky(nh):
    P=[]
    for i in range(N): j=g.choice(3,p=SK['mix']); P.append(dict(name=f'I{i:04d}',lim=float(np.clip(g.normal(*SK['lim']),9,13)),area=float(g.uniform(*SK['area'])),film=float(g.uniform(*SK['film'])),j=j))
    with open(K+'/l.csv','w') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow('name A B ra de rad jd ov obs site1 site2 area0 f jd_A jd_B dur_A dur_B'.split()); w.writerows([p['name'],f"rb9{i:04d}",f"am9{i:04d}",10,-30,18.4,2432000.5+3*i,60.,'074',*site[p['j']],p['area'],4.,2432000.5+3*i,2432000.5+3*i,60.,60.] for i,p in enumerate(P))
    shutil.rmtree(H+'res'); os.makedirs(H+'res'); tr={}
    for p in P:
        E=[]
        for s,n in SHAPES.items():
            for m in g.uniform(8,p['lim']+.5,n): t=g.random()<p['film']*(.95 if s=='S' else 1); E.append(dict(shape=s,mag=float(m),tried=bool(t),stage=6 if t and g.random()<found(s,p['lim']-m,PS[p['j']]) else 0))
        seal.put({**T0,'name':p['name'],'A':'rb1','B':'am1','lim':p['lim'],'area':p['area'],'ov':60.,'dur':(60.,60.),'open':E},H+f"res/{p['name']}.bin",KR); sh=.2+2.5*np.log10(3600); x=np.linspace(p['lim']-2.2,p['lim'],1400); x=x[x>=8]; dx=x[1]-x[0]
        for s in KEEP:
            for b in BS: tr[s,b]=tr.get((s,b),0)+RATE*p['area']*p['film']*dx*(b*np.log(10)*10**(-b*(PAL-(x-sh)))*found(s,p['lim']-x,PS[p['j']])*keep(s,p['lim']-x,p['j'])).sum()*(1 if s=='S' else min(1.,A['S']/A['M']))          # model images are found A[M]/A[S] times too easily in this sky: real round and sharp flashes are found less often than the planted ones by that factor (c of the formula)

    h=[]; W_=[p['area']*float(limit.rate(hide.B0,p['lim'],60.)) for p in P]; Q=hide.plan(g.bytes(16).hex().encode(),[p['name'] for p in P],W_,kind=dict(S=nh,U=nh,F=nh),ncopy=nh*3//5,per=5); by={p['name']:p for p in P}
    for c in Q.values():
        for f in c['flashes']: p=by[c['pair']]; s,r=f['shape'],f['d']; o=bool(g.random()<p['film'] and g.random()<found(s,r,PS[p['j']])); e=bool(o and g.random()<keep(s,r,p['j'])); h.append(dict(pair=p['name'],shape=s,mag=p['lim']-r,rel=-r,matched=o,left=o,live=o,eye=e,lim_ok=e,pi=c['pi'],q=f['q'],d=r))
    seal.put(dict(undecided=(0,1),hidden=h,copies=60,decoys=0,kind=(1.,{})),H+'tally2.bin',KR); q=subprocess.run([sys.executable,'-B','summary.py',K+'/l.csv'],capture_output=True,text=True)
    if 'LIMIT (95' not in q.stdout: sys.exit(q.stderr[-900:])
    lo=eval(re.search(r'slope 0.43: F (\{.*?\})',q.stdout)[1].replace('np.float64','')); o={}; DIAG.append([lo[s]/KEEP[s] for s in KEEP])
    for s in KEEP:
        l=re.search(rf'^  {s} +(b=.*)$',q.stdout,re.M)[1]
        for b in BS: x=re.search(rf'b={b}: X ([\d.e+-]+) X5 ([\d.e+-]+)',l); o[s,b]=(float(x[1])/tr[s,b],float(x[2])/tr[s,b])
    return o
try:
    M=int(sys.argv[1]) if len(sys.argv)>1 else 40; ok=True
    for nh,t in((1500,'1,500 hidden flashes of each kind'),(80,'80 hidden flashes of each kind, as in the plan'))[:1 if os.environ.get('ONLY') else 2]:
        z=[sky(nh) for _ in range(M)]; print(f'{M} skies, {N} pairs, {t}: X / truth')
        for s in KEEP: 
            for b in BS: v=np.array([q[s,b] for q in z]); m,e=v[:,0].mean(),v[:,0].std(ddof=1)/M**.5; print(f'  {s} slope {b:.2f}: mean {m:.3f} +- {e:.3f}, scatter of one sky {v[:,0].std(ddof=1):.3f}; X5 / truth mean {v[:,1].mean():.3f}, X5 above the truth in {(v[:,1]>1).mean():.0%}'); ok&=(nh==80) or abs(m-1)<max(.03,3*e)
        d=np.array(DIAG); DIAG.clear(); print('  loss after the automatic steps, F / truth:',', '.join(f'{k} {a:.3f} +- {b:.3f} (one sky {c:.3f})' for k,a,b,c in zip(KEEP,d.mean(0),d.std(0,ddof=1)/M**.5,d.std(0,ddof=1))))
        sys.stdout.flush()
    print('ALL OK' if ok else 'X IS WRONG'); ok or sys.exit(1)
finally: shutil.rmtree(K)
