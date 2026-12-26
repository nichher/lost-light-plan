"""test_failtext.py : the reason of a refusal stands in failed.txt as ONE word, readers still find the pair in the second word; other errors show their kind only; copies without a result are named, never dropped silently"""
import re,os,tempfile,types
s=open('search.py').read(); i=s.index('def reason(e):'); g={}; exec(s[i:s.index("if __name__=='__main__':",i)],g); r=g['reason']
assert r(RuntimeError('no usable common area'))==':no_usable_common_area' and r(ValueError('spot at 12.3 45.6'))=='' and r(RuntimeError())=='' and len(r(RuntimeError('x '*400)))<=121
class Child(RuntimeError): pass
assert r(Child('secret'))==''
line=f"1 N0001 RuntimeError{r(RuntimeError('too few clean stars to measure widths on am1'))}\n"; assert len(line.split())==3 and line.split()[1]=='N0001'
l=open('later.py').read(); i=l.index('def whole(K,HC):'); g=dict(os=os); exec(l[i:l.index("if step in('copies'",i)],g); D=tempfile.mkdtemp()+'/'; K=[types.SimpleNamespace(name=n) for n in('Xa','Xb','Xc')]
os.makedirs(D+'Xa/res'); open(D+'Xa/res/Xa.bin','w').close(); [os.makedirs(D+n) for n in('Xb','Xc')]; open(D+'Xb/failed.txt','w').write('1 Xb RuntimeError:a_b\n'*3); open(D+'Xc/failed.txt','w').write('1 Xc E\n'*2)
a,b,c=g['whole'](K,D); assert [x.name for x in a]==['Xa'] and b==['Xb'] and c==['Xc']
# found share of the invented hidden flashes 0.3 against 0.5 of the open ones, so that F stays below its cap of 1. A copy given up counts as lost: F and X go down, never up; the same as if none of its flashes had been found
import numpy as np,limit; l=open('later.py').read(); i=l.index('def lost(pair'); g={}; exec(l[i:l.index("if step in('copies'",i)],g); r=np.random.default_rng(4); PR={f'N{i}':dict(at=100.,lim=11.,t=60.) for i in range(40)}; OP={(n,k):(r.uniform(8,11.5,100),np.full(100,.5)) for n in PR for k in 'SMUF'}
def copy(i): return dict(pair=f'N{i}',pi=1/40),[dict(shape='SUF'[j%3],q=1/2.2,d=float(r.uniform(0,2.2))) for j in range(12)]
C=[copy(i) for i in range(20)]; H=lambda c,p: [dict(h,lim_ok=bool(r.random()<p),ok=False) for h in g['lost'](*c,11.)]; A=[H(c,.3) for c in C]; L=g['lost'](*C[0],11.); assert len(L)==12 and not any(h['lim_ok'] or h['eye'] for h in L) and all(abs(h['mag']-(11.-h['d']))<1e-9 for h in L)
f=lambda z: limit.limit(PR,OP,[dict(h,ok=h['lim_ok']) for h in z],('S','M','U','F'),.30,draws=300); full=f(sum(A,[])); gone=f(sum(A[1:],[])+L); left=f(sum(A[1:],[])); 
for k in 'SUF': assert gone[1][k]<=full[1][k] and gone[1][k]<left[1][k] and gone[0][k][0]<left[0][k][0] and gone[3]==full[3]==20          # equal to 'full' only where that copy had nothing found of this kind
assert sum(gone[1].values())<sum(full[1].values())
print('a copy given up of 20: F',{k:(round(left[1][k],3),round(gone[1][k],3)) for k in 'SUF'},'(left out / counted as lost)')
# nothing in the contest depends on filled classes: no quota, no reserve, no 'void' in the programs of the contest
for f in('run.py','search.py','later.py','summary.py','hide.py','stats.py','limit.py'): assert not re.search(r"VOID|QUOTA|RESERVE",open(f).read()),f
print('ALL OK')
