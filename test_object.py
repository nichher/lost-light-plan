"""test_object.py : one real object on several pairs counts once (twins.same_object). Invented places"""
import twins,numpy as np
def u(r,d): r,d=np.radians(r),np.radians(d); return np.array([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
a,b,c,e=u(10,20),u(10,20+20/3600),u(10,20+80/3600),u(50,-20)
assert twins.same_object([('p',100,1.,[a]),('same place, next night',101,1.,[b]),('80 arcsec away',101,1.,[c]),('same place, 5 days later',105,1.,[a]),('80 arcsec on a coarse scan',101,3.,[c]),('one old, one new',100.5,1.,[a,e])])=={'same place, next night','80 arcsec on a coarse scan'}
S=[('first',100,1.,[a]),('second: a again, and e',101,1.,[a,e]),('third: only a',101.5,1.,[a])]; assert twins.repeats(S)=={('second: a again, and e',0),('third: only a',0)} and twins.same_object(S)=={'third: only a'}; print('ALL OK')          # if e leaves on other nights, the second pair has only the repeat left and leaves V too (summary.py)
