"""test_kind.py : second_view.kind by hand"""
import second_view as s
mk=lambda y1,n1,y2,n2: {**{('a',i):[('f',i<y1)] for i in range(n1)},**{('b',i):[('s',i<y2)] for i in range(n2)}}
assert s.kind(mk(100,400,80,400),mk(100,400,80,400))[0]==1
assert abs(s.kind(mk(100,400,80,400),mk(120,400,80,400))[0]-1.2)<1e-9 and abs(s.kind(mk(100,400,80,400),mk(120,400,40,400))[0]-1.2)<1e-9          # the stricter viewer makes up for nothing
assert s.kind(mk(100,400,80,400),mk(50,400,40,400))[0]==1 and s.kind(mk(100,400,80,400),mk(130,400,100,400))[0]>1.5 and s.kind(mk(0,400,80,400),mk(5,400,80,400))[0]==float('inf')
assert s.kind(mk(25,100,20,100),mk(30,100,20,100))[0]>1.2 and s.kind({},{})[0]==float('inf')
a=mk(100,400,80,400); b=dict(a); b['a',399]=[('f',True),('f',True)]; assert s.kind(a,b)[1]['f'][2]==399; 
for c,w in(((60,65,5,10),1.21424409),((60,65,0,5),1.17608),((50,100,0,50),2.38750),((5,10,0,5),3.7137),((1,2,0,1),8.27360),((1,1,1,1),7.27360),((60,60,0,0),1.04509),((60,0,60,0),.04509),((300,300,0,0),1.00902),((1,0,1,0),2.70554)): assert abs(s.upper(*c)/w-1)<2e-4,(c,s.upper(*c))          # worked out apart by Kitty from the text of the rules alone
assert s.upper(0,5,0,5)==float('inf') and s.one([True]*60+[False]*240,[True]*55+[False]*5+[True]*10+[False]*230)[0]==s.upper(60,65,5,10) and s.one([True]*80+[False]*320,[True]*100+[False]*300)[0]==1.25
print('ALL OK')
