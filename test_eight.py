"""test_eight.py : the 45 arcsec rule of the eight stars (eight.py). Invented survivors"""
import math,eight
def off(p,sec):          # turn a unit vector by sec arcsec
    a=math.radians(sec/3600); q=(-p[1],p[0],0.); r=math.hypot(*q); return tuple(p[i]*math.cos(a)+q[i]/r*math.sin(a) for i in range(3))
J=(2433129.9375,2433129.93889)
for s in eight.STARS:
    P=[eight.star_place(s,j) for j in J]
    for d,w in((44,False),(44.9999,False),(46,True)): ok,l=eight.counts([off(P[0],d),off(P[1],d)],J); assert ok==w or w and not ok and ('nearest of eight: '+s[0]+' ') not in l,(s,d,l)          # 46 arcsec from one star may lie nearer to another of the eight
    assert not eight.counts([off(P[0],100),off(P[1],44)],J)[0]
far=eight.star_place(eight.STARS[0],J[0]); now=eight.star_place(eight.STARS[0],2457205.); print('Wolf 28 moved %.0f arcsec from 1949 to 2015'%eight.separation_arcsec(far,now)); assert 190<eight.separation_arcsec(far,now)<200
X=[(1.,0.,0.)]*2; S=[('s',X)]+[(str(i),[(0.,0.,1.)]*2) for i in range(7)]; t=lambda a:(math.cos(math.radians(a/3600)),math.sin(math.radians(a/3600)),0.)
assert [eight.counts_for_found([t(a)]*2,S)[0] for a in(44,46)]==[False,True] and not eight.counts_for_found([t(100),t(44)],S)[0]
for bad in(lambda:eight.counts_for_found(X,S[:7]),lambda:eight.counts_for_found(X,S+S[:1]),lambda:eight.counts_for_found([(2.,0.,0.)]*2,S),lambda:eight.counts_for_found([(float('nan'),0.,0.)]*2,S),lambda:eight.counts(X,(2433000.,)),lambda:eight.counts(X,(2433000.,float('nan')))):
    try: bad(); raise SystemExit('accepted a bad input')
    except ValueError: pass
print('ALL OK')
