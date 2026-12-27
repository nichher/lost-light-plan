"""No plate of the list may be asked for before the freeze. `closed_plates.txt`: 'new' = the 4,200 plates of run_order.csv, 'never' = every other plate that is closed for good (struck pairs, pairs of New Mexico used before, plates touched in practice).
What opens the 'new' plates: the file POSTED in this folder = a copy of the public freeze entry, saved from the public page by Nick (never by a program), see freezevalues.py. All of this must hold:
 the entry agrees with itself (run start = the day after the time that the host printed; both rounds by the formula; at least 72 hours from the last change to the registration; registration before the entry); its code_sha256 is the SHA-256 of CODE_SHA256 here; its run_order_sha256 is that of run_order.csv here; the run start (00:00 UTC) has come.
WHAT IT CANNOT DO: it reads a file on our own machine. It cannot see whether the entry is really public. That is on Nick, who saves the page and names himself in it, and anybody can compare: the entry is public with the time of its host."""
import os,hashlib,time,freezevalues
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
CLOSED={p:t for t,p in(l.split() for l in open(HERE+'closed_plates.txt'))}
class Refused(SystemExit): pass
def why(now=None):
    """'' if the plates of the list are open, else the reason why not"""
    f=HERE+'POSTED'
    if not os.path.exists(f) or not os.path.exists(HERE+'CODE_SHA256'): return 'the plan is not frozen: no freeze entry here'
    try: v=freezevalues.freeze(f); freezevalues.against(v,code_sha256=freezevalues.sha(HERE+'CODE_SHA256'),run_order_sha256=freezevalues.sha(HERE+'run_order.csv'))
    except SystemExit as e: return 'the freeze entry does not fit: '+str(e)
    if (time.time() if now is None else now)<freezevalues.unix(v['run_start_utc']): return 'the run starts on '+v['run_start_utc']+' at 00:00 UTC'
    return ''
def posted(now=None): return why(now)==''
def start():
    """day of the run start in the freeze entry. run.py takes the last search day from it"""
    return freezevalues.freeze(HERE+'POSTED')['run_start_utc']
def codecheck():
    """every file named in CODE_SHA256 must be unchanged"""
    bad=[]
    for l in open(HERE+'CODE_SHA256'):
        h,f=l.split()
        if not os.path.exists(HERE+f) or hashlib.sha256(open(HERE+f,'rb').read()).hexdigest()!=h: bad.append(f)
    return bad
def allowed(pid):
    t=CLOSED.get(pid)
    if t=='never': raise Refused(f'plate {pid} is closed')
    if t=='new':
        w=why()
        if w: raise Refused(f'plate {pid} is closed: {w}')
        if codecheck(): raise Refused('code differs from the posted SHA-256 list')
