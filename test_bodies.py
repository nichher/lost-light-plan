"""test_bodies.py : the question for known bodies (bodies.py) with invented services; no network. test_bodies.py live : the real services, on places that are not in the list: (4) Vesta in 1949, and a place in the same field without a bright body"""
import sys,math,json,bodies as b
uv=lambda r,d:(math.cos(math.radians(d))*math.cos(math.radians(r)),math.cos(math.radians(d))*math.sin(math.radians(r)),math.sin(math.radians(d)))
T=(2433129.9375,2433129.93889,60.,60.); U=uv(300.,40.)
if sys.argv[1:]==['live']:
    import horizons,time
    I=b.interval(*T); r,d,v,*_=horizons.place('4;',I[1],'074'); print('Vesta on',I[1],round(r,3),round(d,3),'V',v); t=time.time()
    for nm,u,w in(('Vesta',uv(r,d),False),('0.5 degrees away',uv(r,d+.5),True)):
        may,why,rows=b.ask(u,T,'074',12.,{}); print(nm,'| may count:',may,'|',why[:4],'| named:',sorted({(x['service'],y['name'],round(y['dist_arcsec'])) for x in rows if x['interval']==0 and x['epoch']=='middle' for y in x['bodies'] if y['dist_arcsec']<1300}),round(time.time()-t),'s'); assert may==w
    print('LIVE OK'); sys.exit()
REAL=(b.skybot,b.jpl,b.planets,b.web); C=[]
def world(sky=lambda jd:[],jp=lambda jd:[],pl=lambda jd:[]): b.skybot=lambda u,jd,o:(C.append(jd),sky(jd))[1]; b.jpl=lambda u,jd,o,d:jp(jd); b.planets=lambda u,jd:pl(jd)
def go(memo=None,now=lambda:0.,T=T,depth=12.): return b.ask(U,T,'074',depth,{} if memo is None else memo,now)
nan=float('nan'); I=b.interval(*T); assert abs((I[2]-I[0])*1440-58)<.1
world(); may,why,rows=go(); assert may and not why and len(rows)==27 and len(set(C))==9; assert sorted({round(j-I[1]) for j in C})==[-1,0,1]
S=dict(name='x',dist_arcsec=120.,mag=13.2); J=dict(S,sigma_arcsec=0.); P=dict(name='moon',dist_arcsec=7200.,circle_arcsec=7200.)
for day in(-1,0,1):          # the edges count as a hit, on each day and at the end of the interval alone
    at=lambda z:(lambda jd:[z] if abs(jd-I[2]-day)<1e-6 else []); far=lambda z,**k:dict(z,**k)
    for kw,w in(({'sky':at(S)},False),({'sky':at(far(S,dist_arcsec=120.1))},True),({'sky':at(far(S,mag=13.3))},True),({'jp':at(J)},False),({'jp':at(far(J,dist_arcsec=126.,sigma_arcsec=2.))},False),({'jp':at(far(J,dist_arcsec=126.1,sigma_arcsec=2.))},True),({'pl':at(P)},False),({'pl':at(far(P,dist_arcsec=7201.))},True),
                 ({'sky':at(far(S,dist_arcsec=250.,mag=nan))},False),({'jp':at(far(J,dist_arcsec=900.,sigma_arcsec=nan))},False),({'jp':at(far(J,dist_arcsec=nan))},False),({'pl':at(far(P,circle_arcsec=0.))},False)): world(**kw); assert go()[0]==w,(day,kw,go())
world(); assert not go(depth=nan)[0]
for bad in((T[0],T[1]+.1,60.,60.),(nan,T[1],60.,60.),(T[0],T[1],0.,60.),(T[0],T[1],60.,nan)): assert go(T=bad)[:2]==(False,['no recorded interval/time zone'])
M={}; world(jp=lambda jd:None)          # JPL silent: wait; answers already given are kept; after 24 hours the survivor cannot count
try: go(M); raise SystemExit('did not wait')
except b.Wait: pass
C.clear()
try: go(M,lambda:86399.); raise SystemExit('did not wait')
except b.Wait: assert not C
may,why,_=go(M,lambda:86400.); assert not may and 'failed/incomplete jpl' in why[0]
world(); assert go(M,lambda:90000.)[0]          # it answered late: the answer counts
b.skybot,b.jpl,b.planets,_=REAL; row=' 4 | Vesta | 1 | 2 | MB | 6.5 | 0.1 | %s | 0 | 0 |'; H='# Flag: 1\n# Ticket: 1\n'
def ans(st,t): b.web=lambda *a:(st,t); return b.skybot(U,2433129.9,'074')
assert ans(204,'')==[] and ans(200,'') is None and ans(200,'# Flag: -1\nerror') is None and ans(200,'# Flag: 1\n') is None and ans(500,H+row%'1') is None and ans(200,H+'4 | Ves') is None; assert ans(200,H+'\n'.join(row%k for k in(10,20,30,40,50))+'\n')[4]['dist_arcsec']==50.; z=ans(200,H+(row%'9').replace('6.5','-')); assert z[0]['mag']!=z[0]['mag']
def jp(st,j): b.web=lambda *a:(st,json.dumps(j)); return b.jpl(U,2433129.9,'074',12.)
assert jp(200,dict(summary={},warning='no matching records'))==[] and jp(200,dict(summary={})) is None and jp(200,dict(error='x')) is None and jp(200,dict(summary={},n_second_pass=3,data_second_pass=[['4 Vesta (A807 FA)']])) is None
print('ALL OK')
