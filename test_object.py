"""test_object.py : one real object on several pairs counts once (twins.same_object). Invented places"""
import twins,numpy as np
def u(r,d): r,d=np.radians(r),np.radians(d); return np.array([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
a,b,c,e=u(10,20),u(10,20+20/3600),u(10,20+80/3600),u(50,-20)
assert twins.same_object([('p',(100,100),1.,[(a,a)]),('same place, next night',(101,101),1.,[(b,b)]),('80 arcsec away',(101,101),1.,[(c,c)]),('same place, 5 days later',(105,105),1.,[(a,a)]),('80 arcsec on a coarse scan',(101,101),3.,[(c,c)]),('one old, one new',(100.5,100.5),1.,[(a,a),(e,e)])])=={'same place, next night','80 arcsec on a coarse scan'}
S=[('first',(100,100),1.,[(a,a)]),('second: a again, and e',(101,101),1.,[(a,a),(e,e)]),('third: only a',(101.5,101.5),1.,[(a,a)])]; assert twins.repeats(S)=={('second: a again, and e',0),('third: only a',0)} and twins.same_object(S)=={'third: only a'}; 
# two plates of one pair, a day apart in the list and 400 arcsec apart on the sky (two stations): either plate and either place joins
f=u(10,20+400/3600); assert twins.repeats([('p',(100,100.01),1.,[(a,a)]),('late plate near',(103.5,97.5),1.,[(f,b)]),('both far in time',(110,110.1),1.,[(a,a)])])=={('late plate near',0)}
for bad in([('p',100,1.,[(a,a)])],[('p',(100,100),1.,[a])],[('p',(100,float('nan')),1.,[(a,a)])],[('p',(100,100),0.,[(a,a)])],[('p',(100,100),1.,[(a*0,a)])]):
    try: twins.repeats(bad); raise SystemExit('accepted: '+repr(bad)[:60])
    except ValueError: pass
print('ALL OK')          # if e leaves on other nights, the second pair has only the repeat left and leaves V too (summary.py)
