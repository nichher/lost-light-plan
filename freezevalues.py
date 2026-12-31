"""freezevalues.py : reads the values of a PUBLIC entry (freeze entry, answers entry) and checks the files here against them. Used by guard.py and hide.py.
  freezevalues.py check FILE         reads a copy of the freeze entry, works out the run start and both rounds a second time, compares every hash with the files here
The file is a copy of the public page (ResearchHub, or the public repository if that place was down), saved by a PERSON from the page itself, never written by a program of ours. For the planting it is saved again from the page on that day; the copy made at the freeze is not enough.
Read are lines `name = value` between the lines `BEGIN LOST LIGHT VALUES` and `END LOST LIGHT VALUES`, and three lines that the person adds under them from what the page shows: `entry_url`, `entry_time_utc` (time printed by the host, 2027-01-10T15:04:05Z), `copied_by`. A name that is missing, unknown, there twice, or has a value of the wrong form: refused."""
import re,sys,os,json,time,calendar,hashlib
HERE=os.path.dirname(os.path.abspath(__file__))+'/'; H64='[0-9a-f]{64}'; DAY=r'20\d\d-[01]\d-[0-3]\d'; UTC=DAY+r'T[0-2]\d:[0-5]\d:[0-5]\dZ'; GENESIS,PERIOD=1692803367,3; SAME=re.compile(H64)
ADDED=dict(entry_url=r'https://\S+',entry_time_utc=UTC,copied_by=r'\S.*')
FREEZE=dict(rules_sha256=H64,plan_sha256=H64,run_order_sha256=H64,closed_plates_sha256=H64,code_sha256=H64,gate_sha256=H64,disclosure_sha256=H64,registration=r'\S.*',registration_time_utc=UTC,last_change_utc=UTC,last_change_url=r'https://\S+',version_posted_utc=UTC,version_posted_url=r'https://\S+',invited_reviewers=r'\S.*',reviewer_comments=r'\S.*',comment_answers_url=r'https://\S+',comments_answered_through_utc=UTC,team_accounts=r'\S.*',repository=r'https://\S+',commit='[0-9a-f]{40}',secret_hash=H64,secret_made_with=re.escape('python3 hide.py commit SEEDFILE'),chain_hash=H64,public_key='[0-9a-f]{192}',numpy=r'\d+\.\d+\.\d+',run_start_utc=DAY,main_round=r'[1-9]\d*',main_time_utc=UTC,fallback_round=r'[1-9]\d*',fallback_time_utc=UTC,run_command=r'\S.*',gate_command=r'\S.*',shares=r'\S.*')
ANSWERS=dict(answers_sha256=H64,basis_sha256=H64,zones_sha256=H64)
sha=lambda f: hashlib.sha256(open(f,'rb').read()).hexdigest()

def codecheck(here,required=()):
    """every file named in CODE_SHA256 here must be unchanged, in the one form of part 6: 64 small hex, two blanks, name, line feed; names in byte order, no name twice, no link, nothing outside this folder. required: names that must be named, so a program that is used cannot be left out. -> bad names, empty if all fit"""
    if os.path.islink(here+'CODE_SHA256'): return ['CODE_SHA256']
    try: raw=open(here+'CODE_SHA256','rb').read()
    except OSError: return ['CODE_SHA256']
    if not raw.endswith(b'\n') or b'\r' in raw: return ['CODE_SHA256']
    bad=[]; seen=[]
    for l in raw[:-1].split(b'\n'):
        m=re.fullmatch(rb'([0-9a-f]{64})  ([^ \t][^\t]*[^ \t]|[^ \t])',l)
        if not m: bad.append('CODE_SHA256'); continue
        h,f=m[1].decode(),m[2].decode('utf-8','surrogateescape')
        if m[2] in seen or (seen and m[2]<seen[-1]): bad.append(f)
        seen.append(m[2]); parts=f.split('/'); q=here.rstrip('/')
        for x in parts:
            q+='/'+x
            if x in('','.', '..') or '\\' in f or os.path.islink(q): bad.append(f); break
        else:
            if os.path.isabs(f) or not os.path.isfile(q) or sha(q)!=h: bad.append(f)
    return bad+[f+' (not in CODE_SHA256)' for f in required if f.encode() not in seen]
def unix(t):
    """UTC text -> Unix time. A day or a time that does not exist (30 February, 24:61) refuses, it does not crash and is not carried over"""
    try: n=calendar.timegm(time.strptime(t,'%Y-%m-%dT%H:%M:%SZ' if 'T' in t else '%Y-%m-%d'))
    except ValueError: sys.exit('no such day or time: '+t)
    if utc(n)[:len(t)]!=t: sys.exit('no such day or time: '+t)          # second 60 or 61
    return n
def utc(t): return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t))
def round_at(t,genesis=GENESIS,period=PERIOD):
    """number of the first round that comes out at or after the Unix time t (round 1 comes out at `genesis`)"""
    return 1+max(0,-((genesis-t)//period) if t>genesis else 0)
def dates(start):
    """run start YYYY-MM-DD (00:00 UTC, the first moment of day 0) -> times and rounds of the public number: noon UTC of day 19 and of day 22"""
    o={}
    for k,d in(('main',19),('fallback',22)): t=unix(start)+d*86400+43200; o[k+'_time_utc']=utc(t); o[k+'_round']=str(round_at(t))
    return o
def read(f,want):
    """-> {name: value}, or stops"""
    if not os.path.exists(f): sys.exit(f'{os.path.basename(f)} is missing: a copy of the public entry, saved by a person')
    L=open(f,encoding='utf-8').read().splitlines(); a=[i for i,l in enumerate(L) if l.strip()=='BEGIN LOST LIGHT VALUES']; b=[i for i,l in enumerate(L) if l.strip()=='END LOST LIGHT VALUES']
    if len(a)!=1 or len(b)!=1 or a[0]>b[0]: sys.exit('the entry must hold exactly one block of values')
    v={}; form={**want,**ADDED}
    for part,names in((L[a[0]+1:b[0]],want),(L[b[0]+1:],ADDED)):
        for l in part:
            m=re.fullmatch(r'\s*([a-z0-9_]+) = (.*?)\s*',l)
            if not m:
                if l.strip() and names is want: sys.exit('a line in the block that is not `name = value`: '+l[:60])
                continue
            if m[1] not in names:
                if names is want: sys.exit('unknown name in the block: '+m[1])
                continue
            if m[1] in v: sys.exit('twice in the entry: '+m[1])
            v[m[1]]=m[2]
    for k,p in form.items():
        if k not in v: sys.exit('missing in the entry: '+k)
        if not re.fullmatch(p,v[k]): sys.exit(f'wrong form in the entry: {k}')
        if p in(UTC,DAY): unix(v[k])
    return v
def freeze(f):
    """the freeze entry with everything that follows from its own numbers"""
    v=read(f,FREEZE); start=utc(unix(v['entry_time_utc'])//86400*86400+86400)[:10]
    if v['run_start_utc']!=start: sys.exit(f"the entry came out on {v['entry_time_utc'][:10]}, so the run starts on {start}; the entry says {v['run_start_utc']}. Such an entry does not count: a new one is needed")
    for k,x in dates(start).items():
        if v[k]!=x: sys.exit(f'{k} in the entry is {v[k]}, by the formula it is {x}')
    reg,last=unix(v['registration_time_utc']),unix(v['last_change_utc'])
    if unix(v['version_posted_utc'])>last: sys.exit('order in time: the version was posted after its last change')
    if (last==unix(v['version_posted_utc']))!=(v['last_change_url']==v['version_posted_url']):
        sys.exit('last_change and version_posted disagree: with no change they are the same posting, same time and same address; with a change, both differ')
    if not last+72*3600<=reg<=unix(v['entry_time_utc']): sys.exit('order in time: last change, at least 72 hours, registration, freeze entry')
    if unix(v['comments_answered_through_utc'])>reg: sys.exit('a comment answered through a time after the registration')
    # reviewer evidence (rules part 9) is parsed and checked in BOTH branches:
    # garbage evidence refuses also when registration is 7 days or more after
    # the last change. Only completeness (every invited reviewer commented)
    # is waived by the 7 days. A person still checks the evidence against
    # the public page; this checks it is complete in form and in order.
    want=[]
    if v['invited_reviewers']!='none-posted':
        want=re.findall(r'<(https://\S+?)>',v['invited_reviewers'])
        if not want or len(set(want))!=len(want): sys.exit('invited_reviewers must name each reviewer once, as name <account address>')
    seen={}
    if v['reviewer_comments']!='none':
        for e in v['reviewer_comments'].split('; '):
            p=[x.strip() for x in e.split('|')]
            if len(p)!=4: sys.exit('reviewer_comments entry must be account | comment | time | rules_sha256: '+e[:60])
            if p[0] in seen: sys.exit('reviewer commented twice in the evidence: '+p[0])
            if p[0] not in want: sys.exit('reviewer comment from an account not on the invited list: '+p[0])
            if not re.fullmatch(r'https://\S+',p[1]) or not re.fullmatch(UTC,p[2]): sys.exit('reviewer comment address or time of the wrong form: '+e[:60])
            if not last<unix(p[2])<reg: sys.exit('reviewer comment not after the last change and before the registration: '+p[0])
            if p[3]!=v['rules_sha256']: sys.exit('reviewer comment does not name the current rules_sha256: '+p[0])
            seen[p[0]]=unix(p[2])
    if seen and unix(v['comments_answered_through_utc'])<max(seen.values()): sys.exit('the answer index does not reach the latest reviewer comment')
    # reviewer/7-day clock: 7 days since the last change, or every invited
    # reviewer commented on the current rules after the last change and
    # before the registration.
    if reg<last+7*86400 and (not want or set(seen)!=set(want)):
        if v['invited_reviewers']=='none-posted': sys.exit('no reviewer list was posted and 7 days have not passed since the last change')
        sys.exit('not every invited reviewer has commented on this version, and 7 days have not passed since the last change')
    return v
def against(v,**here):
    """every value that a program holds against the public one"""
    for k,x in here.items():
        if str(x)!=v[k]: sys.exit(f'{k}: here {x}, in the public entry {v[k]}')
def answers(f,main_round_time):
    v=read(f,ANSWERS)
    if unix(v['entry_time_utc'])>=unix(main_round_time): sys.exit('the answers entry came out after the main round of the public number: this hidden test is dead')
    return v
if __name__=='__main__' and sys.argv[1:2]==['check']:
    v=freeze(sys.argv[2]); against(v,code_sha256=sha(HERE+'CODE_SHA256'),run_order_sha256=sha(HERE+'run_order.csv'),closed_plates_sha256=sha(HERE+'closed_plates.txt')); bad=codecheck(HERE); bad and sys.exit('code differs from CODE_SHA256: '+', '.join(bad)); C={l[66:].rstrip('\n'):l[:64] for l in open(HERE+'CODE_SHA256')}
    against(v,rules_sha256=C[max(k for k in C if k.startswith('RULES_v'))],plan_sha256=C['PLAN.md'],disclosure_sha256=C['DISCLOSURE.md']); import gate_run,numpy,drand_check; g=gate_run.passed(HERE+'GATE_RUN.txt',HERE,'contest'); g and sys.exit('GATE_RUN.txt: '+g); against(v,gate_sha256=sha(HERE+'GATE_RUN.txt'),numpy=numpy.__version__,chain_hash=drand_check.CHAIN,public_key=drand_check.KEY); print('the entry agrees with itself and with the files here. Run start',v['run_start_utc'],'00:00 UTC; main round',v['main_round'],v['main_time_utc'],'; fallback',v['fallback_round'],v['fallback_time_utc'])
