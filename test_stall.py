"""Silent archive: no request leaves the machine. First run: two different pictures fail -> Stall after 2 silences; second run: a picture that failed before counts as not usable, a new one stalls again; a 404 is 'no picture' at once."""
import os,tempfile,subprocess,sys
if len(sys.argv)<2:
    d=tempfile.mkdtemp()+'/'; out=[]
    for k in(1,2,3):
        p=subprocess.run([sys.executable,'-B',__file__,str(k)],env=dict(os.environ,STALLDIR=d,HP_HOME=os.path.dirname(os.path.abspath(__file__))+'/',HP_KEYS=d),capture_output=True,text=True); print(p.stdout.strip()); assert p.returncode==0,p.stderr[-800:]; out.append(p.stdout.split('answers ')[1].split(' requests ')); assert out[-1][1].split()[0].isdigit()
    assert out==[["['STALL']",'8 waited 700 s\n'],["[None, 'STALL']",'12 waited 900 s\n'],['[None, None]','2 waited 0 s\n']],out          # a child that dies, or another count, fails here
    print('ALL OK'); sys.exit()
import time,urllib.request,urllib.error,cutouts as c
os.environ['HP_POLITE']=os.environ['STALLDIR']+'p.json'; c.polite.STATE=os.environ['HP_POLITE']; c.polite.LOG=os.environ['STALLDIR']+'log'; c.FAILED=os.environ['STALLDIR']+'f.json'; c.EARLIER=set(__import__('json').load(open(c.FAILED))) if os.path.exists(c.FAILED) else set(); os.environ['HP_LOCK']=os.environ['STALLDIR']+'lk'; slept=[]; time.sleep=slept.append; n=[0]; code=404 if sys.argv[1]=='3' else 0
def no(*a,**k):
    n[0]+=1
    if code: raise urllib.error.HTTPError('x',code,'x',None,None)
    raise TimeoutError
urllib.request.urlopen=no; c.allowed=lambda p:True; out=[]
for ra in((10.,11.) if sys.argv[1]!='2' else (10.,12.)):
    try: out.append(c.ask('x1',0,ra,0.))
    except c.Stall: out.append('STALL'); break
print('run',sys.argv[1],'answers',out,'requests',n[0],'waited',sum(slept),'s')
