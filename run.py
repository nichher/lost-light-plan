"""run.py LIST.csv OUT TMP [--workers 4] [--buffer 80] : the main search. ONE downloader works ahead, `workers` pairs are searched beside it, a buffer on disk (GB) between them.
- Plates are fetched one at a time, strictly in list order, through polite.py. The downloader waits when the buffer is full. A plate used by several pairs is kept until the last of them is done; then it is deleted.
- On arrival: size as announced, SHA-256 written to arrivals.csv (Harvard gives no checksum to compare with), file must open as FITS. A broken file is fetched again at most twice; then the pair counts as failed.
- Lost line, sleeping computer, server errors: wait 1, 2, 5, 10, 30 minutes and try again without end; never a failure of the pair. 429: polite.py. After repeated 429 everything stops (exit 75).
- State is only on disk: results, failed.txt, plates. Start again with the same line after any stop. A second copy refuses to start.
- Pairs start in list order; N counts only the unbroken row from the first pair on (later.py fixn). No new pair starts after the last search day (RUNSTART). Prints and logs only time, pair, seconds, bytes, kind of error.
- `--laptop`: temperature, mains power and clock are read without a break (heat.Watch, a new number about every 2 seconds) and looked at every 3 seconds. At 90 degrees C or more all searches are frozen where they stand and no new pair starts; below 83 they go on (settings.py: HOT, COOL; or --hot DEGREES).
  The same on battery, without a fresh answer for 15 seconds, or if three looks in a row show a clock below half of the nominal one. The download goes on, except on battery. Every pause is written to pauses.log. A frozen search breaks no time limit: it has none, and it asks nobody (all star lists are fetched before the run, prefetch.py and gaiadeep.py).
  One search uses one thread. --workers 4 is enough: the line is slower than four searches. At most 6.
LAPTOP START, once: its Python 3.14 cannot build the package 'sep'. So:  uv venv --python 3.12 ~/ll && uv pip install --python ~/ll/bin/python -r requirements.txt   and start everything with ~/ll/bin/python (PY=~/ll/bin/python for run.sh). Then:  RUNSTART=YYYY-MM-DD ~/ll/bin/python run.py run_order.csv OUT TMP --laptop
- When the goal is reached the list is at its end: N never grows beyond it.
The list of the plan needs the file POSTED (guard.py): before that, not one plate is fetched."""
import sys,os,csv,json,time,threading,subprocess,hashlib,fcntl,calendar,urllib.error
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
class Broken(Exception): pass
class Missing(Exception): pass
WAITS=(60,120,300,600,1800)
def fetch_real(pid,tmp):
    import dl; return dl.once(pid,tmp)
PROC=set()
def search_real(listf,k,name):
    p=subprocess.Popen(['nice',sys.executable,'-u',HERE+'search.py',listf,str(k),str(k+1)],env=dict(os.environ,HP_KEEP='1',HP_PARENT=str(os.getpid()),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True); PROC.add(p)
    try: return p.wait()
    finally: PROC.discard(p)
class Run:
    def __init__(s,listf,out,tmp,workers=4,gb=80.,end=float('inf'),fetch=fetch_real,search=search_real,sleep=time.sleep,now=time.time,heat=None,hot=90,cool=80,slow=0,looks=1,every=3.):
        s.f,s.o,s.t,s.n,s.max,s.end=listf,out,tmp,workers,gb*1e9,end; s.fetch,s.search,s.sleep,s.now=fetch,search,sleep,now; s.L=list(csv.DictReader(open(listf))); s.c=threading.Condition(); s.busy=set(); s.stop=False; s.tries={}; s.net=0; s.dlerr={}; s.heat,s.hot,s.cool=heat,hot,cool; s.slow,s.looks,s.row,s.every=slow,looks,0,every; s.pause=''; s.froze=set()
        for d in('res','plates','src','refit'): os.makedirs(out+d,exist_ok=True)
        os.makedirs(tmp,exist_ok=True); s.fail={}
        if os.path.exists(out+'failed.txt'):
            for l in open(out+'failed.txt'): n=l.split()[1]; s.fail[n]=s.fail.get(n,0)+1
        for x in os.listdir(tmp):          # half files of an earlier stop; plates nobody needs any more
            if x.endswith('.part'): os.remove(tmp+x)
        s.need=[(k,r) for k,r in enumerate(s.L) if not s.over(r['name'])]; keep={p for _,r in s.need for p in(r['A'],r['B'])}
        for x in os.listdir(tmp):
            if x.endswith(('.fits.fz','.json')) and x.split('.')[0] not in keep: os.remove(tmp+x)
            if x.endswith('.fits.fz') and x.split('.')[0] in keep and not os.path.exists(tmp+x[:-8]+'.ok'): os.remove(tmp+x)
    def over(s,n): return os.path.exists(s.o+f'res/{n}.bin') or s.fail.get(n,0)>=3
    def here(s,p): return os.path.exists(s.t+p+'.ok') and os.path.exists(s.t+p+'.fits.fz')
    def used(s): return sum(os.path.getsize(s.t+x) for x in os.listdir(s.t) if x.endswith(('.fits.fz','.part')))
    def drop(s,p):
        for e in('.ok','.fits.fz','.json','.fits.fz.part'):
            try: os.remove(s.t+p+e)
            except FileNotFoundError: pass
    def failed(s,n,why): s.fail[n]=s.fail.get(n,0)+1; open(s.o+'failed.txt','a').write(f'{s.now():.0f} {n} {why}\n')
    def halt(s,why):
        with s.c: s.stop=s.stop or why; s.c.notify_all()
    def get(s,p):
        """-> None if the plate is here now, else the reason why it cannot be had"""
        import polite; bad=0; k=0
        while not s.stop:
            t=s.now()
            try: size=s.fetch(p,s.t); h=hashlib.sha256(); f=open(s.t+p+'.fits.fz','rb'); [h.update(x) for x in iter(lambda:f.read(1<<22),b'')]; f.close(); open(s.o+'arrivals.csv','a').write(f'{s.now():.0f},{p},{size},{h.hexdigest()},{s.now()-t:.0f}\n'); open(s.t+p+'.ok','w').close(); s.net=0; return None
            except polite.Busy: s.halt('the archive asks for quiet'); return None
            except Broken:
                bad+=1; s.drop(p)
                if bad>=3: return 'broken file, three times'
            except Missing: return 'no scan'
            except (urllib.error.URLError,OSError,ValueError) as e:          # line, server, sleep
                s.drop(p); open(s.o+'line.log','a').write(f'{s.now():.0f} {p} {type(e).__name__}\n'); s.sleep(WAITS[min(k,len(WAITS)-1)]); k+=1
    def look(s):
        """one look at heat and power -> reason for a pause, or ''"""
        t,m,*c=s.heat(); c=c[0] if c else None; slow=t is not None and c is not None and c<s.slow and not s.pause; s.row=s.row+1 if slow else 0; bad=t is not None and (t>=s.hot or s.row>=s.looks)          # a clock can only be judged while the searches run
        r='no mains power' if m is False else 'no answer about temperature or power' if t is None or m is None else f'{t} degrees' if s.pause.endswith('degrees') and t>=s.cool else (f'clock {c}%, ' if c is not None and c<s.slow else '')+f'{t} degrees' if bad and not s.pause.endswith('degrees') else ''
        import signal
        if bool(r)!=bool(s.pause): open(s.o+'pauses.log','a').write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())} {'pause: '+r if r else 'goes on'} at {t} degrees\n")
        s.pause=r
        for p in list(PROC):
            try:
                if r and p not in s.froze: os.killpg(p.pid,signal.SIGSTOP); s.froze.add(p)
                if not r and p in s.froze: os.killpg(p.pid,signal.SIGCONT); s.froze.discard(p)
            except ProcessLookupError: s.froze.discard(p)
        s.wake(); return r
    def watcher(s):
        while not s.finished: s.look(); s.quit.wait(s.every)
    def loader(s):
        for k,r in s.need:
            for p in(r['A'],r['B']):
                with s.c:
                    while not s.stop and s.used()>=s.max-1.2e9 and s.busyplates(k): s.c.wait(5)
                while s.pause=='no mains power' and not s.stop: s.sleep(5)
                if s.stop or s.now()>=s.end: s.done_loading=True; s.wake(); return
                if s.here(p): continue
                e=s.get(p)
                if e: s.dlerr[p]=e
                s.wake()
        s.done_loading=True; s.wake()
    def busyplates(s,k):
        """something is still waiting to be searched or in work, so waiting for room makes sense"""
        return any(not s.over(r['name']) and s.here(r['A']) and s.here(r['B']) for j,r in s.need if j<=k) or bool(s.busy)
    def wake(s):
        with s.c: s.c.notify_all()
    def next(s):
        with s.c:
            while True:
                if s.stop: return None
                if s.pause: s.c.wait(5); continue
                if s.now()>=s.end: s.stop='last search day is over: no new pair starts'; s.c.notify_all(); return None
                left=False
                for k,r in s.need:
                    n=r['name']
                    if s.over(n) or n in s.busy: continue
                    left=True; e=s.dlerr.get(r['A']) or s.dlerr.get(r['B'])
                    if e or (s.here(r['A']) and s.here(r['B'])): s.busy.add(n); return k,r,e
                    break          # strictly in order: nobody overtakes the first pair that waits for its plates
                if not left: return None
                s.c.wait(5)
    def worker(s):
        while True:
            z=s.next()
            if z is None: return
            k,r,e=z; n=r['name']
            if e:
                while s.fail.get(n,0)<3: s.failed(n,e.replace(' ','_'))
            else:
                b=s.fail.get(n,0); c=s.search(s.f,k,n)
                while c==76 and not s.stop and not s.over(n): s.sleep(30); c=s.search(s.f,k,n)          # an old search still holds this pair: wait, no failure
                if c==75: s.halt('the archive asks for quiet')
                elif not os.path.exists(s.o+f'res/{n}.bin'):
                    f=s.o+'failed.txt'; m=sum(l.split()[1]==n for l in open(f)) if os.path.exists(f) else 0          # search.py writes its own line
                    if m>b: s.fail[n]=m
                    else: s.failed(n,'crash')
            with s.c:
                s.busy.discard(n)
                if s.over(n):
                    for p in(r['A'],r['B']):
                        if not any(p in(q['A'],q['B']) and not s.over(q['name']) for _,q in s.need): s.drop(p)
                s.c.notify_all()
    def go(s):
        s.done_loading=False; s.finished=False; s.quit=threading.Event(); s.heat and (s.look(),threading.Thread(target=s.watcher,daemon=True).start()); T=[threading.Thread(target=s.loader,daemon=True)]+[threading.Thread(target=s.worker) for _ in range(s.n)]; [t.start() for t in T]; [t.join() for t in T[1:]]; s.halt(s.stop or 'end of list'); s.finished=True; s.quit.set(); T[0].join(5); n=0
        for r in s.L:
            if not s.over(r['name']): break
            n+=1
        return n
if __name__=='__main__':
    import argparse; q=argparse.ArgumentParser(); q.add_argument('list'); q.add_argument('out'); q.add_argument('tmp'); q.add_argument('--workers',type=int,default=4); q.add_argument('--buffer',type=float,default=80.); q.add_argument('--laptop',action='store_true'); q.add_argument('--hot',type=int,default=0); q=q.parse_args(); q.workers=min(q.workers,6); a=(q.list,q.out,q.tmp); w,g=q.workers,q.buffer; listf,out,tmp=os.path.abspath(a[0]),os.path.abspath(a[1])+'/',os.path.abspath(a[2])+'/'; os.makedirs(out,exist_ok=True); os.makedirs(tmp,exist_ok=True)
    lk=open(out+'run.lock','w')
    try: fcntl.flock(lk,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except OSError: sys.exit('a run is already going in this folder')
    os.environ.update(HP_HOME=out,HP_TMP=tmp,HP_LOCK=out+'dl.lock'); os.environ.setdefault('HP_GAIA',out+'gaia'); os.environ.setdefault('HP_KEYS',os.path.expanduser('~/.lostlight')); end=float('inf'); import guard,settings,shutil
    if any(r[p] in guard.CLOSED for r in csv.DictReader(open(listf)) for p in('A','B')):
        if not guard.posted(): sys.exit('the plan is not posted: nothing is fetched')
        if not os.environ.get('RUNSTART'): sys.exit('set RUNSTART=YYYY-MM-DD, the day the run starts')
        end=calendar.timegm(time.strptime(os.environ['RUNSTART'],'%Y-%m-%d'))+(settings.LASTDAY+1)*86400
    shutil.copy(HERE+'ngc_s.csv',out); import heat; WA=heat.Watch() if q.laptop else None
    for _ in range(60):          # the first answer takes a few seconds
        if WA is None or WA.now()[0] is not None: break
        time.sleep(1)
    R=Run(listf,out,tmp,w,g,end,heat=WA.now if WA else None,hot=q.hot or settings.HOT,cool=min(settings.COOL,(q.hot or 999)-5),slow=settings.SLOW,looks=3); n=R.go(); WA and WA.stop(); print(f'stopped: {R.stop}. Pairs tried in unbroken order: {n} of {len(R.L)}'); sys.exit(75 if 'quiet' in R.stop else 0)
