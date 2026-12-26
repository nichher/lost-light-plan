"""size62.py : which number of pairs? Chance of "found" (a third real, slope 0.43) if the viewers pass more or fewer chance matches than in the rehearsal (7.7%; 95%: 4.3 to 12.6), or if there are half or twice as many chance matches. Flash rates of the rehearsal. 3,000 lists a number, error up to 1 point -> size62.txt"""
import csv,json,numpy as np,settings
ALL=[r for f in('run_order.csv','reserve_order.csv') for r in csv.DictReader(open(f))]; settings.pairs=lambda: ALL
import plan_sim as ps
assert ps.MALL==180; PA=ps.VIEW['measured'][1]; S=(900,1200,1500,2100,3000); print('| viewers pass, chance matches | '+' | '.join(f'{n:,}' for n in S)+' |\n|---|'+'---|'*len(S),flush=True)
for eye,more in((.043,1.),(.06,1.),(.077,1.),(.1,1.),(.126,1.),(.077,.5),(.077,2.)):
    row=[]
    for N in S:
        Z=ps.world(N); c=[]
        for k in 'FUS': g=np.random.default_rng([N,int(eye*1000),int(more*10),'SUF'.index(k)]); c.append(100*np.mean([ps.one(g,Z,.43,1/3,k,eye,PA,.0035,0,0.,more=more)[6] for _ in range(3000)]))
        row.append(' / '.join(f'{x:.0f}' for x in c))
    print(f'| {100*eye:.1f}%, x {more:g} | '+' | '.join(row)+' |',flush=True)
