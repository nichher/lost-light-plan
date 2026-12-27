"""freeze.py make | make --final | check : CODE_SHA256, the list of everything that freezes.
The files are those named in CODE_FILES.txt. CODE_SHA256 has one line for each: 64 small hexadecimal characters, two blanks, the name, a line feed; ORDER BY NAME, byte by byte (LC_ALL=C sort). All of them are public in the repository; what is held back is in WITHHELD.md with its reason and is not in the list.
make: writes CODE_SHA256.draft. make --final: writes CODE_SHA256, only if the gate was passed with exactly these programs (GATE_RUN.txt) and no file of the list is missing; an existing CODE_SHA256 is never replaced. check: works out every hash again from the files here and compares with CODE_SHA256 (or the draft); anybody can do that in a copy of the repository."""
import hashlib,os,sys
HERE=os.path.dirname(os.path.abspath(__file__))+'/'; sha=lambda f: hashlib.sha256(open(f,'rb').read()).hexdigest()
def names():
    N=open(HERE+'CODE_FILES.txt').read().split(); assert N==sorted(N,key=lambda x:x.encode()) and len(N)==len(set(N)),'CODE_FILES.txt: order by name, no name twice'; return N
def text():
    miss=[f for f in names() if not os.path.isfile(HERE+f)]
    if miss: sys.exit('missing: '+' '.join(miss))
    return ''.join(f'{sha(HERE+f)}  {f}\n' for f in names())
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['make']:
        t=text(); fin='--final' in a; import gate_run; g=gate_run.passed(HERE+'GATE_RUN.txt',HERE,'contest')          # rule of 25 December: no freeze before one used pair went end to end through exactly these programs on the laptop
        if g and fin: sys.exit('NOT FROZEN: '+g)
        if g: print('NOT READY FOR THE FREEZE: '+g)
        if fin:
            try: open(HERE+'CODE_SHA256','x').write(t)
            except FileExistsError: sys.exit('CODE_SHA256 exists already: it is never replaced')
        else: open(HERE+'CODE_SHA256.draft','w').write(t)
        r=max((f for f in names() if f.startswith('RULES_v')),key=lambda f:[int(x) for x in f[7:-3].split('.')]); print('\n'.join(f'{k} = {v}' for k,v in(('rules_sha256',sha(HERE+r)),('plan_sha256',sha(HERE+'PLAN.md')),('disclosure_sha256',sha(HERE+'DISCLOSURE.md')),('run_order_sha256',sha(HERE+'run_order.csv')),('code_sha256'+('' if fin else ' (draft)'),hashlib.sha256(t.encode()).hexdigest()),*((('gate_sha256',sha(HERE+'GATE_RUN.txt')),) if os.path.exists(HERE+'GATE_RUN.txt') else ()))))
    elif a[:1]==['check']:
        f='CODE_SHA256' if os.path.exists(HERE+'CODE_SHA256') else 'CODE_SHA256.draft'; old=open(HERE+f).read(); t=text(); d=sorted(set(old.splitlines())^set(t.splitlines())); print(f,sha(HERE+f),'agrees with all',len(names()),'files' if t==old else ''); sys.exit(0 if t==old else 'DIFFERS: '+'; '.join(d)[:2000])
    else: sys.exit(__doc__)
