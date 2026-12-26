"""No plate of the new list may be asked for before the plan is posted. `closed_plates.txt`: 'new' = plates of new_pairs_600.csv, 'never' = the 48 extra New Mexico pairs.
A file POSTED in this folder (made by a person after the public post, never by a program) opens the 'new' plates. It must hold the SHA-256 of CODE_SHA256."""
import os,hashlib
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
CLOSED={p:t for t,p in(l.split() for l in open(HERE+'closed_plates.txt'))}
class Refused(SystemExit): pass
def posted():
    f=HERE+'POSTED'
    if not os.path.exists(f) or not os.path.exists(HERE+'CODE_SHA256'): return False
    return hashlib.sha256(open(HERE+'CODE_SHA256','rb').read()).hexdigest() in open(f).read()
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
    if t=='new' and not posted(): raise Refused(f'plate {pid} is closed until the plan is posted')
    if t=='new' and codecheck(): raise Refused('code differs from the posted SHA-256 list')
