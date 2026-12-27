"""test_run.py : run.py with an invented archive and an invented search. No network, no plate"""
import os,csv,tempfile,threading,time,random,urllib.error,run,shutil
def world(pairs,bad={},gone=(),crash={},net=(),gb=1e9):
    d=tempfile.mkdtemp(dir='/dev/shm')+'/'; L=d+'l.csv'; w=csv.writer(open(L,'w')); w.writerow(('name','A','B')); w.writerows(pairs); st=dict(d=d,L=L,got=[],start=[],top=0,conn=0,most=0); lock=threading.Lock(); bad=dict(bad); crash=dict(crash); net=list(net)
    def fetch(p,tmp):
        with lock: st['conn']+=1; st['most']=max(st['most'],st['conn'])
        try:
            time.sleep(.004); st['got'].append(p)
            if net and net[0]==len(st['got']): net.pop(0); raise urllib.error.URLError('line lost')
            if p in gone: raise run.Missing('404')
            if bad.get(p,0)>0: bad[p]-=1; open(tmp+p+'.fits.fz.part','wb').write(b'x'); raise run.Broken('size')
            f=open(tmp+p+'.fits.fz','wb'); f.truncate(int(5e8)); f.close(); open(tmp+p+'.json','w').write('{}'); return int(5e8)
        finally:
            with lock: st['conn']-=1
    def search(L_,k,n):
        r=pairs[k]; assert all(os.path.exists(d+'t/'+p+'.fits.fz') for p in r[1:]),'plate missing'; st['start'].append(n); time.sleep(random.uniform(.002,.02)); st['top']=max(st['top'],sum(os.path.getsize(d+'t/'+x) for x in os.listdir(d+'t') if x.endswith('.fz')))
        if crash.get(n,0)>0: crash[n]-=1; open(d+'o/failed.txt','a').write(f'0 {n} X\n'); return 0
        open(d+f'o/res/{n}.bin','w').close(); return 0
    st['make']=lambda **k: run.Run(L,d+'o/',d+'t/',fetch=fetch,search=search,sleep=lambda s:st.setdefault('slept',[]).append(s),**{'workers':3,'gb':4.,**k}); os.makedirs(d+'o'); return st
run.hashlib.sha256=lambda *a:type('h',(),dict(update=lambda s,x:None,hexdigest=lambda s:'0'))()          # half-GB empty files: do not hash them in the test
P=[(f'p{i:02d}',f'a{i:02d}',f'b{i:02d}') for i in range(24)]; P[7]=('p07','a03','b07')          # plate a03 is used twice
s=world(P); n=s['make']().go(); assert n==24 and s['start']==sorted(s['start']) and s['got'].count('a03')==1 and s['most']==1 and s['top']<=4e9 and not [x for x in os.listdir(s['d']+'t') if x.endswith('.fz')]; print('24 pairs in order; shared plate fetched once; one connection; buffer never above %.1f of 4 GB; nothing left on disk'%(s['top']/1e9))
s=world(P,bad={'a05':2,'b09':3},gone=('a11',),crash={'p13':1,'p15':3},net=(4,20,21,22)); n=s['make']().go(); F=open(s['d']+'o/failed.txt').read(); R=os.listdir(s['d']+'o/res'); assert n==24 and 'p05.bin' in R and s['got'].count('b09')==3 and F.count('p09')==3 and 'p09.bin' not in R and F.count('p11')==3 and 'p13.bin' in R and 'p15.bin' not in R and F.count('p15')==3 and len(R)==21; print('broken twice: fine at the third try; three times: failed; no scan: failed; crash once: fine; crash three times: failed; line lost 4 times: waited',s['slept'],'no failure')
s=world(P); r=s['make'](); q=r.search; c=[0]
def stopper(*a):
    c[0]+=1
    if c[0]==8: r.halt('pulled the plug')
    return q(*a)
r.search=stopper; n1=r.go(); open(s['d']+'t/a20.fits.fz.part','w').write('half'); open(s['d']+'t/b20.fits.fz','w').write('half without ok'); g=len(s['got']); n2=s['make']().go(); assert n1<24 and n2==24 and len(os.listdir(s['d']+'o/res'))==24 and len(s['start'])==len(set(s['start'])); print('stopped after',n1,'pairs in order, started again: all 24 done, no pair twice, half files thrown away')
s=world(P); t=[0.]; n=s['make'](end=10.,now=lambda:t.__setitem__(0,t[0]+.05) or t[0]).go(); assert 0<n<24; print('last search day: stopped with',n,'pairs in order')
import polite; s=world(P); r=s['make'](); r.fetch=lambda p,t:(_ for _ in ()).throw(polite.Busy()); r.go(); assert 'quiet' in r.stop and not os.path.exists(s['d']+'o/failed.txt'); print('repeated 429: everything stops, no pair counts as failed')
# heat and power: readings come from a list; a frozen search does not go on
R0=[(70,True),(91,True),(85,True),(79,True),(60,False),(60,True),(None,None),(50,True)]; s=world(P); r=s['make'](heat=lambda:R0.pop(0) if len(R0)>1 else R0[0]); got=[r.look() for _ in range(8)]; assert got==['','91 degrees','85 degrees','','no mains power','','no answer about temperature or power',''],got; print('pause at 91, still at 85, on again at 79; battery: pause; no answer: pause')
R1=[(89,True,110),(90,True,110),(84,True,5),(82,True,120),(88,True,40),(88,True,41),(88,True,39),(84,True,5),(82,True,120),(99,True,110),(70,False,100),(70,True,100)]; s1=world(P); r1=s1['make'](heat=lambda:R1.pop(0),hot=90,cool=83,slow=50,looks=3); got=[r1.look() for _ in range(12)]; assert got==['','90 degrees','84 degrees','','','','clock 39%, 88 degrees','84 degrees','','99 degrees','no mains power',''],got; print('settings of the run: one look at 90 is enough for a pause, on again below 83; a slow clock needs three looks')
import heat,os; os.environ['HP_WATCH_CMD']='for t in 80 81 92; do echo "$t 1 105"; sleep .3; done; sleep 30'; w=heat.Watch(old=2.); time.sleep(1.2); a=w.now(); time.sleep(2.2); b=w.now(); w.stop(); assert a==(92,True,105) and b==(None,None,None),(a,b); print('watch: the last line counts; no fresh line: no answer, so pause')
import subprocess,sys; p=subprocess.Popen(['sleep','30'],start_new_session=True); run.PROC.add(p); st=lambda:open(f'/proc/{p.pid}/stat').read().split()[2]; H=[(95,True)]; r.heat=lambda:H[0]; r.look(); time.sleep(.1); a=st(); H[0]=(75,True); r.look(); time.sleep(.1); b=st(); p.kill(); run.PROC.clear(); assert a=='T' and b=='S'; print('a real process is frozen at 95 and woken at 75')
s=world(P); H=[(95,True)]; r=s['make'](heat=lambda:H[0]); r.finished=False; z=threading.Timer(.5,lambda:H.__setitem__(0,(70,True)) or r.look()); z.start(); n=r.go(); assert n==24; print('started hot: waited, then all 24 pairs')
o=subprocess.run([sys.executable,'-B','run.py','run_order.csv','/dev/shm/tr_o','/dev/shm/tr_t'],capture_output=True,text=True); assert 'not frozen' in o.stdout+o.stderr and not os.listdir('/dev/shm/tr_t'); print('list of the plan before the freeze:',(o.stdout+o.stderr).strip())
for x in os.listdir('/dev/shm'):
    if x.startswith('tmp') and os.path.exists(f'/dev/shm/{x}/l.csv'): shutil.rmtree('/dev/shm/'+x)
shutil.rmtree('/dev/shm/tr_o'); shutil.rmtree('/dev/shm/tr_t'); print('ALL OK')
