"""test_jackets.py : the answers from jackets and glass, without network"""
import tempfile,os,jackets
D=tempfile.mkdtemp(dir='/dev/shm')+'/'; h=','.join(jackets.COL)+'\n'; row=lambda p,v:f'N1,3,4,{p},1,1,,,,,,,{v}\n'; e=dict(a=3,b=4)
def t(*r): open(D+'jackets.csv','w').write(h+''.join(row(*x) for x in r)); return jackets.state(jackets.read(D),'N1',e)
assert jackets.read(D) is None and jackets.state(None,'N1',e)=='not read'
assert t(('x1','agrees'),('x2','agrees'))=='' and t(('x1','illegible'),('x2','no photo'))=='' and t(('x1','agrees'))=='not read'
assert 'contradiction' in t(('x1','agrees'),('x2','Contradiction')) and 'second exposure' in t(('x1','second exposure'),('x2','agrees')) and jackets.state(jackets.read(D),'N2',e)=='not read'
try: t(('x1',''),('x2','agrees')); raise RuntimeError('an empty verdict was accepted')
except SystemExit as x: print('refused:',x)
os.remove(D+'jackets.csv'); os.rmdir(D); print('ALL OK')
