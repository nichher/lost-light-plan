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
def world(sky=lambda jd:[],jp=lambda jd:[],pl=lambda jd:[]): b.skybot=lambda u,jd,o:(C.append(jd),sky(jd))[1]; b.jpl=lambda u,jd,o,d:jp(jd); b.planets=lambda u,jd,o:pl(jd)
def go(memo=None,now=lambda:0.,T=T,depth=12.): return b.ask(U,T,'074',depth,{} if memo is None else memo,now)
nan=float('nan'); I=b.interval(*T); assert abs((I[2]-I[0])*1440-58)<.1
world(); may,why,rows=go(); assert may and not why and len(rows)==27 and len(set(C))==9; assert sorted({round(j-I[1]) for j in C})==[-1,0,1]
S=dict(name='x',dist_arcsec=120.,mag=13.2); J=dict(S,sigma3_arcsec=0.); P=dict(name='moon',dist_arcsec=7200.,circle_arcsec=7200.)
for day in(-1,0,1):          # the edges count as a hit, on each day and at the end of the interval alone
    at=lambda z:(lambda jd:[z] if abs(jd-I[2]-day)<1e-6 else []); far=lambda z,**k:dict(z,**k)
    for kw,w in(({'sky':at(S)},False),({'sky':at(far(S,dist_arcsec=120.1))},True),({'sky':at(far(S,mag=13.3))},True),({'jp':at(J)},False),({'jp':at(far(J,dist_arcsec=126.,sigma3_arcsec=6.))},False),({'jp':at(far(J,dist_arcsec=126.1,sigma3_arcsec=6.))},True),({'pl':at(P)},False),({'pl':at(far(P,dist_arcsec=7201.))},True),
                 ({'sky':at(far(S,dist_arcsec=250.,mag=nan))},False),({'jp':at(far(J,dist_arcsec=900.,sigma3_arcsec=nan))},False),({'jp':at(far(J,dist_arcsec=nan))},False),({'pl':at(far(P,circle_arcsec=0.))},False)): world(**kw); assert go()[0]==w,(day,kw,go())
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
b.skybot,b.jpl,b.planets,_=REAL; row=' 4 | Vesta | 1 | 2 | MB | 6.5 | 0.1 | %s | 0 | 0 |'; H='# Flag: 1\n# Ticket: 1\n# Num | Name | RA(h) | DE(deg) | Class | Mv | Err(arcsec) | d(arcsec) | dRA(arcsec/h) | dDEC(arcsec/h) | Dg(ua) | Dh(ua) \n'          # as SkyBoT wrote it on 31 December 2026
def ans(st,t): b.web=lambda *a:(st,t); return b.skybot(U,2433129.9,'074')
assert ans(204,'')==[] and ans(200,'') is None and ans(200,'# Flag: -1\nerror') is None and ans(200,'# Flag: 1\n') is None and ans(200,'# Flag: 0\n') is None and ans(200,H) is None and ans(200,H.replace('Flag: 1','Flag: 0')+row%'1') is None and ans(200,H.replace(' Err(arcsec) |','')+row%'1') is None and ans(500,H+row%'1') is None and ans(200,H+'4 | Ves') is None; assert ans(200,H+'\n'.join(row%k for k in(10,20,30,40,50))+'\n')[4]['dist_arcsec']==50.; z=ans(200,H+(row%'9').replace('6.5','-')); assert z[0]['mag']!=z[0]['mag']
def jp(st,j): b.web=lambda *a:(st,json.dumps(j)); return b.jpl(U,2433129.9,'074',12.)
assert jp(200,dict(summary={},warning='no matching records'))==[] and jp(200,dict(summary={})) is None and jp(200,dict(error='x')) is None and jp(200,dict(summary={},n_second_pass=3,data_second_pass=[['4 Vesta (A807 FA)']])) is None
# names: exactly this body or nobody
import horizons as h
for n,w in(('4 Vesta (A807 FA)','4;'),('212 Medea (A880 CA)','212;'),('87394 (2000 QF72)','87394;'),('12611 Ingres (2555 P-L)','12611;'),('(2008 DD100)','DES=2008 DD100;'),('2023 DW','DES=2023 DW;'),('(2023 DW)','DES=2023 DW;'),('(3141 T-2)','DES=3141 T-2;'),('2023 Asaph (1952 SA)','2023;'),('1998 AB','DES=1998 AB;'),('433','433;'),('9816 von Matt (1960 FE)','9816;'),("594913 'Aylo'chaxnim (2020 AV2)",'594913;'),
           ('67P/Churyumov-Gerasimenko','DES=67P;CAP;'),('73P/Schwassmann-Wachmann 3-AE','DES=73P-AE;CAP;'),('141P/Machholz 2-I','DES=141P-I;CAP;'),('429P/LINEAR-Hill','DES=429P;CAP;'),('299P/Catalina-PANSTARRS','DES=299P;CAP;'),('C/2020 P4-B','DES=C/2020 P4-B;CAP;'),('C/1946 K1 (Pajdusakova-Rotbart-Weber)','DES=C/1946 K1;CAP;'),('P/2016 A3 (PANSTARRS)','DES=P/2016 A3;CAP;')): assert h.command(n)==w,(n,h.command(n))
for n in('','Vesta','(2008 DD100','4 Vesta (what)','S/2003 J 2','73P-A/X 3-B'):
    try: raise SystemExit(f'guessed a body for {n!r}: '+h.command(n))
    except ValueError: pass
assert h.sexa(40.)=='40-00-00.00' and h.sexa(39.9999999)=='40-00-00.00' and h.sexa(23.99999999,24)=='00-00-00.00' and h.sexa(12.5125)=='12-30-45.00' and all(float(h.sexa(k/977).split('-')[2])<60 for k in range(20000))
OK=dict(summary={},n_second_pass=1,data_second_pass=[['4 Vesta (A807 FA)','','','','','','6.5']]); keep=h.place; place=lambda *z:setattr(h,'place',lambda c,jd,o:z)
place(300.,40.+130/3600,6.5,9.,3.); z=jp(200,OK)[0]; assert abs(z['dist_arcsec']-130)<.01 and z['sigma3_arcsec']==9.; assert not b.may_count_for_found(True,12.,[dict(service=s,interval=i,epoch=e,ok=True,bodies=[dict(z,dist_arcsec=129.)] if s=='jpl' else []) for s in('skybot','jpl','planet_moon') for i in(-1,0,1) for e in('start','middle','end')])[0]
assert b.may_count_for_found(True,12.,[dict(service=s,interval=i,epoch=e,ok=True,bodies=[z] if s=='jpl' else []) for s in('skybot','jpl','planet_moon') for i in(-1,0,1) for e in('start','middle','end')])[0]          # 130 > 120 + 9: the 3 sigma of Horizons is taken once, not three times
place(300.,41.,6.5,1.,1.); assert jp(200,OK) is None; place(300.,40.,6.5,1.,1.); assert jp(200,dict(OK,data_second_pass=[['no such form']])) is None and b.jpl(uv(10.,89.5),2433129.9,'074',12.) is None; h.place=keep
# planets and the Moon from the observatory, against JPL Horizons (asked 31 December 2026, astrometric J2000, 1949-08-01 10:33:36)
for o,n,r,d in(('074','moon',216.21027,-15.32253),('H06','moon',214.87745,-16.06824),('801','moon',215.35347,-16.18365),('074','venus',159.94067,10.01571),('801','venus',159.94111,10.01341)):
    x={k['name']:k['dist_arcsec'] for k in b.planets(uv(r,d),2433129.94,o)}[n]; assert x<4,(o,n,x)
assert [k for k in b.planets(uv(215.32725,-15.74709),2433129.94,'074') if k['name']=='moon'][0]['dist_arcsec']>3000          # the place from the middle of the Earth is 0.96 degrees off
assert b.planets(U,2433129.94,'XXX') is None and b.planets(U,nan,'074') is None
b.skybot=lambda *a:[]; b.jpl=lambda *a:[]; M={}
try: b.ask(U,T,'XXX',12.,M,lambda:0.); raise SystemExit('did not wait')
except b.Wait: may,why,_=b.ask(U,T,'XXX',12.,M,lambda:86400.); assert not may and 'planet_moon' in why[0]
for bad in((2*U[0],2*U[1],2*U[2]),(nan,0.,1.),(1.,0.)): assert b.ask(bad,T,'074',12.,{})[:2]==(False,['the place is not a unit vector'])
print('ALL OK')
