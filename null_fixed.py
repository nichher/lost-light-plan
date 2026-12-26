"""null_fixed.py : false 'found' of the statistic alone at FIXED N = 600, 1500, 2100, 40,000 lists per setting. Settings that were worst in null_600.txt and null_5466.txt. What they mean:
W = 1.0: no sky is lost at a shift (real plates: 1.04 to 1.24). none: every match independent. common: some of the 999 shifts are richer in matches in ALL pairs at once (exponential spread). cameras: the same, but for each of 12 kinds of camera by itself.
With W = 1 the rank test is exact by symmetry: the true sky is one more shift. p <= 0.0075 needs at most 6 of 999 shifts as good or better, so the rate cannot pass 7/1000 = 0.70%, whatever the matches do together"""
import stats,os,re
from settings import ALPHA
M=40000; worst={}; OUT='null_fixed.txt'          # resumable: lines that are in the file are not made again
old=open(OUT).read().splitlines() if os.path.exists(OUT) else []; out=open(OUT,'a')
def say(t): print(t,file=out,flush=True)
if not old: say(f'share of {M} lists with p <= {ALPHA} and N >= 3; error of a line at 0.7%: {(.007*.993/M)**.5:.5f}')
s=0
for N in(600,1500,2100):
    f=N/600
    for gap in(0.,.1):
        for mu in(1.4*f,3*f,6*f):
            for dep in('none','common','cameras'):
                s+=1; key=f'N {N:5d}  W {1/(1-gap):.2f}  chance pairs {mu:5.1f}  {dep:8s} '; z=[l for l in old if l.startswith(key)]
                if z: worst[N,gap]=max(worst.get((N,gap),0),float(re.search(r'BOTH ([\d.]+)',z[0])[1])); continue
                c=stats.nul(N,999,gap,mu,dep,M,5000+s,True); worst[N,gap]=max(worst.get((N,gap),0),c[3]); say(key+f' N>=3 {c[0]:.3f}  rank {c[1]:.5f}  weights {c[2]:.5f}  BOTH {c[3]:.5f}  599 shifts used {c[4]:.2f}')
for k,v in worst.items(): say(f'largest at N {k[0]}, W {1/(1-k[1]):.2f}: {100*v:.3f}%')
