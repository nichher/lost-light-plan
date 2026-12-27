"""crowd.py : is it as crowded at the shifted places as at the true ones? Nine seen pairs, saved lists of sources. At 2,000 places of each common field: number of sources on plate 2 within 10 arcmin at the true place and at the places of 20 shifts"""
import csv,numpy as np,seal,core
from core import offsets,turns,uv
from scipy.spatial import cKDTree
K=seal.key('practice6_keys','result.key'); rng=np.random.default_rng(3); R10=np.radians(10/60); Z=[]; ZU=[]
print('pair   sources within 10 arcmin at the true place | shifted minus true, in %: mean, 16% to 84% of places and shifts, whole-shift means lowest and highest of 20 | the same for the unlisted spots, the only ones that can match | W')
for r in csv.DictReader(open('viewer_pairs.csv')):
    R=seal.get(f"practice6/home/res/{r['name']}.bin",K); Y=seal.get(f"practice6/home/plates/{r['B']}.bin",K); w=np.asarray(R['inside'],float); T=cKDTree(np.asarray(Y['allu'],float)); M=turns(uv(R['ra'],R['de']),offsets(R['two'],R['q'])); n0=np.array([len(x) for x in T.query_ball_point(w,R10)]); d=[]; V=np.asarray(Y['u'],float)[Y['near']>0]; TV=cKDTree(V); R1=np.radians(1.); a0=np.mean([len(x) for x in TV.query_ball_point(w,R1)]); a1=[]
    for k in rng.choice(len(M),20,replace=False): a1.append(np.mean([len(x) for x in TV.query_ball_point(w@M[k],R1)])); d.append([len(x) for x in T.query_ball_point(w@M[k],R10)])
    d=np.array(d); m=n0.mean(); q=(d-n0)/m*100; Z.append(q.mean()); print(f"{r['name']}  {m:6.1f} | {q.mean():+5.1f}  {np.percentile(q,16):+6.0f} to {np.percentile(q,84):+5.0f}   {q.mean(1).min():+5.1f} to {q.mean(1).max():+5.1f} | unlisted spots within 1 degree {a0:.2f}, shifted {100*(np.mean(a1)/a0-1):+.1f}% ({100*(min(a1)/a0-1):+.1f} to {100*(max(a1)/a0-1):+.1f}) | W {R['open_share']['W']:.2f}"); ZU.append(100*(np.mean(a1)/a0-1))
print(f'all: mean difference {np.mean(Z):+.2f}%, scatter from pair to pair {np.std(Z,ddof=1):.2f}%')
print(f'unlisted spots: mean difference {np.mean(ZU):+.2f}%, scatter from pair to pair {np.std(ZU,ddof=1):.2f}%')
