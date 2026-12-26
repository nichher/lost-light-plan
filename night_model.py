"""night_model.py : false FOUND from real objects that show on a share v of other nights. 10 such objects per list. Nights per place: (a) 10 equal nights for all; (b) plate records: number of deep enough nights among our own 600 pairs at the
field centre, each usable with chance 0.6, at most 20, filled up to 10 from the archive."""
import csv,numpy as np,stats
own=np.array([float(r['own']) for r in csv.DictReader(open('nights_own.csv')) if r['w']=='centre' and float(r['dl'])==0],int); rng=np.random.default_rng(11); M=20000
u=np.minimum(rng.binomial(own,.6),20); n=np.maximum(u,10); print('nights per place, model b: quartiles',np.percentile(n,[0,25,50,75,100]),' places that need the archive: %.2f'%(u<10).mean())
for v in(.05,.1,.2,.3,.5):
    o=[]
    for nights in(np.array([10]),n):
        c=0; 
        for _ in range(M):
            a,b=stats.objects(rng,0,v,nights) if False else (0,0); k=10; m=rng.choice(nights,k); s=rng.binomial(m,v); c+=((s==0).sum()-(s==1).sum())>=3
        o.append(c/M)
    e=[(1-v)**10*10,10*v*(1-v)**9*10]; print(f'shown on {v:.0%} of nights: Never minus Once >= 3 in {o[0]:.4f} (10 equal nights), {o[1]:.4f} (model b); mean Never {e[0]:.2f} Once {e[1]:.2f} with 10 nights')
