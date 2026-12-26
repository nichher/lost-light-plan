"""polite.py : the only door to the Harvard archive. One request at a time for all workers (lock file). An answer 429 ('too many requests') is obeyed: ALL workers wait, as long as the archive asks for (Retry-After) and at least 1, 2, 4, 8 ... minutes, at most 6 hours.
Every 429 is written to archive_429.log with time and waiting time. After 6 of them in a row without a good answer in between, the program stops (Busy) and is started again by a person at least 24 hours later. No second address, no other route, no more workers. A pair is never counted as failed because of it."""
import os,time,json,fcntl,urllib.request,urllib.error,email.utils
H=os.environ.get('HP_HOME','/dev/shm/hp/'); STATE=os.environ.get('HP_POLITE',os.path.join(os.path.dirname(os.environ.get('HP_LOCK','')) or H,'archive_pause.json')); LOG=os.path.join(os.path.dirname(STATE),'archive_429.log'); MOST=6
class Busy(BaseException): """the archive asked for quiet too often: stop everything"""
def state():
    try: return json.load(open(STATE))
    except Exception: return dict(until=0.,row=0)
def asked(e):
    v=(e.headers or {}).get('Retry-After') if getattr(e,'headers',None) is not None else None
    if not v: return 0.
    try: return max(0.,float(v))
    except ValueError:
        try: return max(0.,email.utils.parsedate_to_datetime(v).timestamp()-time.time())
        except Exception: return 0.
def get(q,timeout,use=lambda r:r.read()):
    """sends q when it is our turn and nobody has to wait; `use` reads the answer while the lock is held. Errors other than 429 go to the caller"""
    while True:
        with open(os.environ.get('HP_LOCK',H+'dl.lock')+'.polite','w') as lk:
            fcntl.flock(lk,fcntl.LOCK_EX); s=state()
            if s['row']>=MOST and s['until']>time.time(): raise Busy
            w=s['until']-time.time()
            if w>0: time.sleep(w)
            try:
                with urllib.request.urlopen(q,timeout=timeout) as r: o=use(r)
                if s['row']: json.dump(dict(until=0.,row=0),open(STATE,'w'))
                return o
            except urllib.error.HTTPError as e:
                if e.code!=429: raise
                a=asked(e); row=s['row']+1; w=max(a,min(60*2**(row-1),21600)) if row<MOST else max(a,86400); json.dump(dict(until=time.time()+w,row=row),open(STATE,'w')); u=(q.full_url if hasattr(q,'full_url') else str(q)).split('?')[0]
                open(LOG,'a').write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())} 429 number {row} in a row, archive asked for {a:.0f} s, we wait {w:.0f} s, {u}\n")
                if row>=MOST: raise Busy
