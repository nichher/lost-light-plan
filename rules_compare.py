import os
import sys; sys.path.insert(0,'.')
import seal,core; from core import *
k=seal.key(os.environ['HP_KEYS'],'result.key'); L=pd.read_csv('practice.csv'); RR=[('fixed',1.),('fixed',1.5),('fixed',2.),('adaptive',1.)]; rows=[]; ch=[]
for n in L.name:
    if not os.path.exists(H+f'res/{n}.bin'): continue
    R=seal.get(H+f'res/{n}.bin',k); X,Y=[seal.get(H+f"plates/{R[p]}.bin",k) for p in 'AB']; S=offsets(R['two'],R['q']); c=uv(R['ra'],R['de']); CH=Checks(); sm=np.hypot(*S.T).max()
    # density of possible matches: unlisted sources of the two plates within 2 shift lengths, no local reason
    core.RULE=('fixed',1.); q=[]
    P=[e for e in R['open'] if e['stage']>=4 and e['shape'] in 'SUF' and e['mag']<R['lim']]
    for r in RR:
        core.RULE=r; m=match(X,Y,R['bv'],c,S); m=[x for x,l in zip(m,CH.judge(m,X,Y,'local')) if l=='']; sh=sum(x[0]>0 for x in m); re=sum(x[0]==0 for x in m)
        a=[]
        for z in range(20):
            u=X['u'][z%len(X['u'])]; h=region(X,Y,u,R['bv']); rm=RM0*r[1]*R['q']; ar=0. if len(h)<3 else .5*abs(sum(h[i][0]*h[(i+1)%len(h)][1]-h[(i+1)%len(h)][0]*h[i][1] for i in range(len(h)))); pe=0. if len(h)<2 else sum(np.linalg.norm(h[i]-h[(i+1)%len(h)]) for i in range(len(h))); a.append(ar+pe*rm+np.pi*rm**2)
        ch.append((n,R['two'],r,sh,re,np.mean(a)))
        for e in P: rows.append((n,R['two'],r,e['shape'],bool(agree(X,Y,e['u'],e['v'],R['bv'],R['q'])),e['auto']))
    w=match.__wrapped__ if hasattr(match,'__wrapped__') else None
    big=2*sm; t=cKDTree(Y['u'][Y['near']>CLEAR0*R['q']]); a=X['u'][(X['near']>CLEAR0*R['q'])&X['core']]; cnt=sum(map(len,t.query_ball_point(a,big/AS))); ch[-1]+=(); print(n,'motion',[round(float(np.linalg.norm(z['turn'])),0) for z in(X,Y)],'h',[round(z['h'],2) for z in(X,Y)],'pairs of spots within',round(big),'arcsec:',cnt,'-> expected raw per shift per 1000 arcsec^2',cnt/(np.pi*big**2)*1000,flush=True); q0=cnt/(np.pi*big**2)
    for i in range(4): ch[-1-i]=ch[-1-i]+(q0*ch[-1-i][5],)
D=pd.DataFrame(rows,columns=['n','two','rule','shape','ok','auto']); D['rule']=D.rule.map(lambda r:r[0]+(' '+str(r[1]) if r[0]=='fixed' else '')); print(D.pivot_table(index='rule',columns='shape',values='ok').round(3)); print(D[D['shape'].isin(['U','F'])].pivot_table(index='rule',columns='n',values='ok').round(2).to_string())
C=pd.DataFrame(ch,columns=['n','two','rule','left','real','area','raw']); C['rule']=C.rule.map(lambda r:r[0]+(' '+str(r[1]) if r[0]=='fixed' else '')); print(C.groupby(['rule','two']).agg(pairs=('n','size'),left999=('left','sum'),real=('real','sum'),area=('area','mean'),raw=('raw','mean')).round(4).to_string()); C.to_pickle('/dev/shm/llw/C.pkl'); D.to_pickle('/dev/shm/llw/D.pkl')
