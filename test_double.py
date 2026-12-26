"""test_double.py [FOLDER_WITH_OLD_CODE] : two faults of 24 December. No network, no plate.
1. Many searches start at once in a fresh key folder: nobody may see an empty or half-written key. 200 rounds, 8 processes.
2. run.py is killed hard (-9) in the middle: its searches must end with it, also frozen ones; started again, no pair is searched twice at the same time, and none counts as failed."""
import os,sys,subprocess,tempfile,shutil,time,signal
C=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__)); D=tempfile.mkdtemp(dir='/dev/shm')+'/'; good=True
try:
    t="import sys,os,time,hashlib; sys.path.insert(0,sys.argv[1]); import seal\nfor k in range(200):\n    while time.time()<float(sys.argv[3])+k*.02: pass\n    try: print(k,hashlib.sha256(seal.key(sys.argv[2]+str(k),'result.key')).hexdigest()[:12])\n    except BaseException as e: print(k,'BAD',type(e).__name__)\n"
    P=[subprocess.Popen([sys.executable,'-B','-c',t,C,D+'k',str(time.time()+3)],stdout=subprocess.PIPE,text=True) for _ in range(8)]; o=[l.split(None,1) for p in P for l in p.communicate()[0].splitlines()]; r={}; [r.setdefault(a,set()).add(b) for a,b in o]; bad=sum(len(v)>1 for v in r.values()); left=sum(len(os.listdir(D+x)) for x in os.listdir(D)); print('1. rounds with a bad key:',bad,'of',len(r),'; key files left',left); good&=bad==0 and left==200
    W=D+'code/'; os.makedirs(W); [os.symlink(C+'/'+f,W+f) for f in os.listdir(C) if os.path.isfile(C+'/'+f) and f!='search.py']; s=open(C+'/search.py').read(); i=s.index("if __name__=='__main__':"); O=D+'o/'; T=D+'t/'; os.makedirs(T); os.makedirs(O)
    open(W+'search.py','w').write(s[:i]+f"def one(r):\n    import time\n    L=lambda x: open({D+'log'!r},'a').write(f'{{x}} {{r.name}} {{os.getpid()}}\\n')\n    L('start'); time.sleep(6); L('end'); seal.put(1,H+f'res/{{r.name}}.bin',KR)\n"+s[i:])
    open(D+'l.csv','w').write('name,A,B,obs\n'+''.join(f'I{k},zz{k}a,zz{k}b,801\n' for k in range(4)))
    for k in range(4):
        for x in 'ab': open(T+f'zz{k}{x}.fits.fz','w').write('x'); open(T+f'zz{k}{x}.ok','w').write('x'); open(T+f'zz{k}{x}.json','w').write('{}')
    go=lambda: subprocess.Popen([sys.executable,'-B',W+'run.py',D+'l.csv',O,T,'--workers','4'],env={**os.environ,'HP_KEYS':D+'keys'},stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True); log=lambda:[l.split() for l in open(D+'log')] if os.path.exists(D+'log') else []
    p=go(); t0=time.time()
    while len(log())<4 and time.time()-t0<60: time.sleep(.2)
    ids=[int(l[2]) for l in log()]; os.kill(ids[0],signal.SIGSTOP); p.kill(); p.wait(); time.sleep(1.5)
    def lives(i):
        try: return open(f'/proc/{i}/stat').read().split()[2] not in 'Z'
        except FileNotFoundError: return False
    n=sum(map(lives,ids)); print('2. searches started',len(ids),'; still alive after the hard stop:',n); good&=n==0 and len(ids)==4
    p=go()
    try: p.wait(90)
    except subprocess.TimeoutExpired: p.kill(); print('   the second start did not end'); good=False
    [os.kill(i,signal.SIGKILL) for i in ids if lives(i)]; L=log(); e=[l[1] for l in L if l[0]=='end']; f=os.path.exists(O+'failed.txt'); print('   after the second start: finished',len(e),'searches of 4 pairs; failures noted:',f); good&=sorted(e)==['I0','I1','I2','I3'] and not f
    # 3. start/stop drill: every search also starts a child of its own (ours never do); six hard stops of run.py at odd moments. A child that lives on must not hold the lock; no pair may run twice at the same time or be finished twice; the children never touch a result
    t=open(W+'search.py').read(); i=t.rindex("def one(r):"); j=t.index("if __name__=='__main__':"); open(W+'search.py','w').write(t[:i]+f"def one(r):\n    import time,subprocess\n    L=lambda x: open({D+'log3'!r},'a').write(f'{{x}} {{r.name}} {{os.getpid()}} {{time.time()}}\\n')\n    subprocess.Popen(['sleep','97531']); L('start')\n    for _ in range(15): time.sleep(.2); L('at')\n    seal.put(1,H+f'res/{{r.name}}.bin',KR); L('end')\n"+t[j:]); shutil.rmtree(O); os.makedirs(O); n0=[.3,1.4,2.4,.8,2.9,1.9]; cnt=lambda: sum(l[:5]=='start' for l in open(D+'log3')) if os.path.exists(D+'log3') else 0
    go3=lambda: subprocess.Popen(['bash','-c',f'"{sys.executable}" -B "{W}run.py" "{D}l.csv" "{O}" "{T}" --workers 4 & echo $!; wait'],env={**os.environ,'HP_KEYS':D+'keys'},stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    for k in range(4):
        for x in 'ab': open(T+f'zz{k}{x}.fits.fz','w').write('x'); open(T+f'zz{k}{x}.ok','w').write('x'); open(T+f'zz{k}{x}.json','w').write('{}')
    for w in n0:
        c0=cnt(); p=go3(); pid=int(p.stdout.readline()); t0=time.time()
        while cnt()==c0 and lives(pid) and time.time()-t0<60: time.sleep(.05)
        time.sleep(w); lives(pid) and os.kill(pid,signal.SIGKILL); p.wait()
    p=go3(); pid=int(p.stdout.readline()); t0=time.time()
    while lives(pid) and time.time()-t0<120: time.sleep(.5)
    lives(pid) and os.kill(pid,signal.SIGKILL); L=[l.split() for l in open(D+'log3')]; e=sorted(l[1] for l in L if l[0]=='end'); runs={}; [runs.setdefault((l[1],l[2]),[]).append(float(l[3])) for l in L]; two=sum(a<b and a[0]==b[0] and max(runs[a][0],runs[b][0])<min(runs[a][-1],runs[b][-1]) for a in runs for b in runs); kids=[int(q) for q in os.listdir('/proc') if q.isdigit() and lives(int(q)) and open(f'/proc/{q}/cmdline').read()=='sleep\x0097531\x00']; f=os.path.exists(O+'failed.txt')
    print('3. drill: searches started',len(runs),'; finished',len(e),'of 4; two at once on one pair:',two,'; children left alive by the stops',len(kids),'; failures noted:',f); [os.kill(q,signal.SIGKILL) for q in kids]; good&=e==['I0','I1','I2','I3'] and two==0 and not f and len(kids)>=6
    print('ALL OK' if good else 'FAULT'); sys.exit(not good)
finally: shutil.rmtree(D,ignore_errors=True)
