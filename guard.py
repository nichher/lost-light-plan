"""No plate of the list may be asked for before the freeze. `closed_plates.txt`: 'new' = the 4,200 plates of run_order.csv, 'never' = every other plate that is closed for good (struck pairs, pairs of New Mexico used before, plates touched in practice), 'open' = a plate that may be opened (named one by one; a plate that does not stand in the file is not opened).
What opens the 'new' plates: the file POSTED in this folder = a copy of the public freeze entry, saved from the public page by Nick (never by a program), see freezevalues.py. All of this must hold:
 the entry agrees with itself (day 0, `run_start_utc` = the UTC day after the time that the host printed; both rounds by the formula; the registration after the last change and not after the entry; what the entry says about comments of reviewers is of the right form (rules part 9; a person checks it against the page)); its code_sha256 is the SHA-256 of CODE_SHA256 here; its run_order_sha256 is that of run_order.csv here and its closed_plates_sha256 that of closed_plates.txt here; its gate_sha256 is that of GATE_RUN.txt here, its numpy version is the one in use, its chain hash and public key are those of drand_check.py; for a 'new' plate the time that the host printed for the entry has come (`entry_time_utc`; the plates open at the freeze, not at day 0); and no file named in CODE_SHA256 has changed, checked before the list is read.
WHAT IT CANNOT DO: it reads a file on our own machine. It cannot see whether the entry is really public. That is on Nick, who saves the page and names himself in it, and anybody can compare: the entry is public with the time of its host."""
import os,re,csv,time,numpy,freezevalues,drand_check
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
RUN_ORDER_PLATE_COLUMNS=('A','B')  # the two plate columns of run_order.csv; empty refuses
class Refused(SystemExit): pass
def why(now=None,start=True):
    """'' if the plates of the list are open, else the reason why not"""
    f=HERE+'POSTED'
    if not os.path.exists(f) or not os.path.exists(HERE+'CODE_SHA256'): return 'the plan is not frozen: no freeze entry here'
    if codecheck(): return 'code differs from the posted SHA-256 list'          # also for run.py and later.py, which ask only posted()
    try: listcheck(closed())
    except Refused as e: return str(e)
    try: v=freezevalues.freeze(f); freezevalues.against(v,code_sha256=freezevalues.sha(HERE+'CODE_SHA256'),run_order_sha256=freezevalues.sha(HERE+'run_order.csv'),closed_plates_sha256=freezevalues.sha(HERE+'closed_plates.txt'),gate_sha256=freezevalues.sha(HERE+'GATE_RUN.txt') if os.path.exists(HERE+'GATE_RUN.txt') else 'no gate record',numpy=numpy.__version__,chain_hash=drand_check.CHAIN,public_key=drand_check.KEY)
    except SystemExit as e: return 'the freeze entry does not fit: '+str(e)
    if start and (time.time() if now is None else now)<freezevalues.unix(v['entry_time_utc']): return 'the plates of the list open with the freeze entry, at '+v['entry_time_utc']
    return ''
def posted(now=None): return why(now)==''
def start():
    """day 0 in the freeze entry (`run_start_utc`, the UTC day after it). It opens nothing; run.py takes the last search day from it"""
    return freezevalues.freeze(HERE+'POSTED')['run_start_utc']
def codecheck():
    """every file named in CODE_SHA256 must be unchanged, and the programs that open plates must be named in it"""
    return freezevalues.codecheck(HERE,('drand_check.py','freezevalues.py','guard.py'))
def closed():
    """closed_plates.txt, read afresh at every asking (never at import): one form only, `new|never|open PLATE` a line, no plate twice, no empty line. A list that cannot be read whole opens nothing"""
    try: lines=open(HERE+'closed_plates.txt',encoding='utf-8').read().splitlines()
    except (OSError,UnicodeDecodeError) as e: raise Refused('closed_plates.txt cannot be read: '+str(e))
    c={}
    for l in lines:
        m=re.fullmatch(r'(new|never|open) (\S+)',l)
        if not m or m[2] in c: raise Refused('closed_plates.txt is not in its one form, or a plate stands twice')
        c[m[2]]=m[1]
    if not c: raise Refused('closed_plates.txt is empty')
    return c
def listcheck(c):
    """the 'new' plates are exactly the plates of run_order.csv, same plates and same count; no plate of run_order.csv stands as 'open' or 'never'. Anything unreadable or ambiguous refuses"""
    if not RUN_ORDER_PLATE_COLUMNS: raise Refused('run_order.csv plate columns are not named in guard.py: not opened')
    try:
        with open(HERE+'run_order.csv',newline='',encoding='utf-8') as f:
            rd=csv.DictReader(f); head=rd.fieldnames; rows=list(rd)
    except (OSError,UnicodeDecodeError,csv.Error) as e: raise Refused('run_order.csv cannot be read: '+str(e))
    if not head or len(set(head))!=len(head): raise Refused('run_order.csv header is missing or names a column twice')
    plates=[]
    for r in rows:
        if None in r or any(v is None for v in r.values()): raise Refused('run_order.csv has a row that does not fit its header')
        for k in RUN_ORDER_PLATE_COLUMNS:
            if k not in r: raise Refused('run_order.csv has no column '+k)
            if not re.fullmatch(r'\S+',r[k] or ''): raise Refused('run_order.csv plate name is empty or has a blank: '+repr(r[k]))
            plates.append(r[k])
    if not plates: raise Refused('run_order.csv names no plates')
    if len(set(plates))!=len(plates): raise Refused('a plate stands twice in run_order.csv')
    new={p for p,t in c.items() if t=='new'}; run=set(plates)
    bad=sorted(p for p in run if c.get(p) in('open','never'))
    if bad: raise Refused('a plate of run_order.csv stands as open or never in closed_plates.txt: '+', '.join(bad[:5]))
    if len(new)!=len(run) or new!=run:
        raise Refused("the 'new' plates are not the plates of run_order.csv: %d new, %d in run_order.csv; only in 'new': %s; only in run_order.csv: %s"%(len(new),len(run),', '.join(sorted(new-run)[:5]) or '-',', '.join(sorted(run-new)[:5]) or '-'))
    return run
def allowed(pid,now=None):
    """code first, the list only after it: a changed program or a changed list opens nothing. A plate that does not stand in the list is not opened"""
    if codecheck(): raise Refused('code differs from the posted SHA-256 list')
    c=closed(); listcheck(c); t=c.get(pid)
    if t=='never': raise Refused(f'plate {pid} is closed')
    if t is None: raise Refused(f'plate {pid} does not stand in closed_plates.txt: not opened')
    w=why(now,start=(t=='new'))
    if w: raise Refused(f'plate {pid} is closed: {w}')
