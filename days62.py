"""days62.py : days from the start of the run to the final number, by number of pairs, against the latest days of part 9 -> days62.csv and a table in words (days62.txt).
Low end / high end. Search: the slower of the two paces in speed.txt (search on the laptop with the 90 C ceiling, download at 75 Mbit/s), pairs an hour / 13.5, less than half of it (an assumption). Pictures: half a day / one. Viewing: 1 / 2 days for 8,500 pictures (the plan's own figure), in proportion. Round fixed: day 19, 12:00 UTC.
Archive nights begin after the viewing: 3 / 15 minutes a match, one request at a time; shifted matches all if at most 500 are in shifts with 3 or more, else none. Hidden flashes (always 80 copies, 300 opened places): 2 / 5 days after the round. Writing: half a day / one."""
import os,csv,numpy as np
import settings; ALL=[r for f in('run_order.csv','reserve_order.csv') for r in csv.DictReader(open(f))]; settings.pairs=lambda: ALL
import plan_sim as ps
SPEED=min(map(float,open('speed.txt').read().split())); SLOWP=13.5; EYE=ps.VIEW['measured'][0]; LIM=dict(search=14,view=18,arch=26,hid=28,final=30); out=[]
for N in(600,1500,2100,3000,4000,4688):
    Z=ps.world(N); g=np.random.default_rng(N); pic=[]; sh=[]; none=0
    for _ in range(300):
        r=Z['mu']*g.gamma(2,.5,N)*(g.random(N)>=13/179); T=g.poisson(r.sum(),999); p=2*T.sum()+2*T[0]; u=599 if p>ps.MAXIMG else 999; pic.append(2*T[:u].sum()); V=g.binomial(T[:u],EYE); need=V[V>=3].sum(); none+=need>500; sh.append(0 if need>500 else need)
    pic=np.mean(pic); sh=np.mean(sh); tr=Z['mu'].sum()*EYE; r=dict(pairs=N,pictures=round(pic),shifted=round(sh),none=none/300)
    for lab,sp,dp,dv,mi,hi,wr in(('low',SPEED,.5,1.,3,2.,.5),('high',SLOWP,1.,2.,15,5.,1.)):
        s=N/sp/24; v=s+dp+dv*pic/8500; a=v+(sh+tr+1)*mi/1440; h=max(19.5-1,v)+hi; e=max(a,h)+wr; r.update({f'{lab}_{k}':round(x,1) for k,x in dict(search=s,view=v,arch=a,hid=h,final=e).items()}); r[lab+'_fits']=all(x<=LIM[k] for k,x in dict(search=s,view=v,arch=a,hid=h,final=e).items())
    out.append(r)
with open('days62.csv','w',newline='') as f: w=csv.DictWriter(f,out[0]); w.writeheader(); w.writerows(out)
S=lambda k: ' | '.join(f"{r['low_'+k]:.1f} to {r['high_'+k]:.1f}" for r in out)
L=['| pairs | '+' | '.join(f"{r['pairs']:,}" for r in out)+' |','|---|'+'---|'*len(out),'| pictures, both viewers | '+' | '.join(f"{r['pictures']:,}" for r in out)+' |','| shifted matches sent to the archive | '+' | '.join(str(r['shifted']) for r in out)+' |']
L+=[f'| {t} | {S(k)} |' for k,t in(('search','search ends, day (latest 14)'),('view','viewing ends (18)'),('arch','archive nights end (26)'),('hid','hidden flashes end (28)'),('final','**final number** (30)'))]
L+=['| fits | '+' | '.join('yes' if r['high_fits'] else 'only at the fast end' if r['low_fits'] else '**no**' for r in out)+' |']
open('days62.txt','w').write('\n'.join(L)+'\n'); print('\n'.join(L)); print([(r['pairs'],r['none']) for r in out])
