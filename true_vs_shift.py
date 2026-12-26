"""true_vs_shift.py LIST.csv : are the places compared alike? For random places in the usable (shrunken) area: number of unlisted spots of plate 2 within 0.5 degrees and share of working sky, at the true place and at the shifted
places. Depth is one number per plate, so it is the same for both by definition."""
import sys,seal; from core import *
k=seal.key(os.environ['HP_KEYS'],'result.key'); rng=np.random.default_rng(3); tot=[]
for n in pd.read_csv(sys.argv[1]).name:
    R=seal.get(H+f'res/{n}.bin',k); Y=seal.get(H+f"plates/{R['B']}.bin",k); X=seal.get(H+f"plates/{R['A']}.bin",k); w=R['inside']; S=offsets(R['two'],R['q']); M=turns(uv(R['ra'],R['de']),S); j=rng.integers(len(S),size=len(w)); b=np.einsum('nyx,ny->nx',M[j],w); t=cKDTree(Y['u']); f=lambda p:t.query_ball_point(p,np.radians(.5),return_length=True).mean(); g=cKDTree(Y['allu'].astype(float)); h=lambda p:g.query_ball_point(p,np.radians(.5),return_length=True).mean(); tot.append((f(w),f(b),h(w),h(b))); print(n,'unlisted spots per place: true %.3f shifted %.3f; all spots: true %.1f shifted %.1f; candidates of plate 1 inside the usable area %d of %d'%(*tot[-1],X['core'].sum(),len(X['core'])))
a=np.array(tot).mean(0); print('mean ratio shifted/true: unlisted %.3f, all %.3f'%(a[1]/a[0],a[3]/a[2]))
