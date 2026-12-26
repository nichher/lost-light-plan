"""test_kind.py : second_view.kind by hand"""
import second_view as s
mk=lambda y1,n1,y2,n2: {**{('a',i):[('f',i<y1)] for i in range(n1)},**{('b',i):[('s',i<y2)] for i in range(n2)}}
assert s.kind(mk(100,400,80,400),mk(100,400,80,400))[0]==1
assert abs(s.kind(mk(100,400,80,400),mk(120,400,80,400))[0]-1.2)<1e-9 and abs(s.kind(mk(100,400,80,400),mk(120,400,40,400))[0]-1.2)<1e-9          # the stricter viewer makes up for nothing
assert s.kind(mk(100,400,80,400),mk(50,400,40,400))[0]==1 and s.kind(mk(100,400,80,400),mk(130,400,100,400))[0]>1.5 and s.kind(mk(0,400,80,400),mk(5,400,80,400))[0]==float('inf')
assert s.kind(mk(25,100,20,100),mk(30,100,20,100))[0]>1.2 and s.kind({},{})[0]==float('inf')
a=mk(100,400,80,400); b=dict(a); b['a',399]=[('f',True),('f',True)]; assert s.kind(a,b)[1]['f'][2]==399; print('ALL OK')
