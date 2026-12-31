"""Hidden planted flashes. Nobody knows where they are before the main answers are hashed: the final seed mixes a secret (32 random bytes made and kept by Kitty, an AI; its labelled hash is posted in the freeze entry)
with a public random number (drand, network "quicknet") that comes out after the main answers are hashed.
  hide.py commit SEEDFILE                 prints the labelled hash to be posted (run by Kitty). SEEDFILE: one line, 64 hex characters
  hide.py post DAY0 SEEDHASH              before the freeze entry; DAY0 = the UTC day after it, YYYY-MM-DD: writes posted.json and prints its values as they go into the entry: SHA-256 of CODE_SHA256, chain hash, public key, both rounds, the labelled hash, numpy version. An existing posted.json is NEVER replaced
  (later.py LIST basis                    after the main viewing, before the main round: basis.csv = the pairs that count with their exposure; zones.enc = places to keep free. Their hashes are posted together with the hash of the main answers)
  hide.py fetch main|fallback FOLDER      asks all known sources for the round, keeps every reply in FOLDER, writes fetch_log.csv (time, source, answer, SHA-256). A copy from ANY other source may be put into FOLDER by hand
  hide.py copies LIST.csv MAIN KEYS SEEDFILE|none main|fallback FOLDER FREEZE_ENTRY ANSWERS_ENTRY     -> copies.csv (80 random names: 60 planted copies, 20 empty ones) and the closed plan KEYS/hidden/plan.enc; prints its SHA-256, and the SHA-256 of the plan written out as text (plan_text, appendix B), which anybody can work out again
                                          FREEZE_ENTRY, ANSWERS_ENTRY: copies of the two public entries, saved from the public pages by a person on the day of the planting (freezevalues.py). posted.json and all files here are checked against THEM, not only against each other
  hide.py vector                          the worked example of the rules, from an invented secret to the first draws
`copies` refuses if: the main answers, the basis, the closed places, the LIST (against run_order_sha256 of the freeze entry) or any value of the two public entries do not fit the files here, any file named in CODE_SHA256 has changed or a program used here is not named in it, the answers entry is not older than the main round, numpy has another version, the worked example does not come out, or a valid copy of the MAIN round is in FOLDER and the fallback was asked for."""
import sys,re,json,csv,math,hashlib,os,glob,time,numpy as np,seal,settings,drand_check,limit,freezevalues
HERE=os.path.dirname(os.path.abspath(__file__))+'/'; NCOPY,PER,NDECOY=60,10,20; NUMPY='2.4.6'; REQUIRED=('hide.py','freezevalues.py','seal.py','settings.py','drand_check.py','limit.py')
KIND=dict(S=300,U=160,F=80,L=10,D=10,s1=15,s10=10,s60=5,T2=5,A2=5)          # 600 in all, 10 a copy (300 with 80 S until 25 December: too few star-like ones came through the viewers to measure their share, why62.py)
B0=.36          # hidden flashes and pairs are drawn like the rate at this slope, between 0.30 and 0.43; the weights in limit.py put every slope right
SOURCES=('https://api.drand.sh','https://api2.drand.sh','https://api3.drand.sh','https://drand.cloudflare.com'); VECTOR='acab6fbe40368a925f40c179b06e32e742e35162b89665c6ede097d10847b736'
E6,E9=10**6,10**9; whole=lambda x,e: round(float(x)*e)/e          # nearest whole number of 1/e, as the number the program goes on with
sha=lambda b: hashlib.sha256(b).hexdigest()
LP=lambda *a: b''.join(len(x).to_bytes(4,'big')+x for x in a)          # every part with its length in front (4 bytes, big-endian)
def commit(s):
    """s: the 32 secret bytes. This hash is posted with the plan"""
    return sha(LP(b'lostlight-2026-hidden-commit-v1',s))
def mix(s,rnd,number,chain,code,basis):
    """secret bytes (32), public random value (32), round number, chain hash (32), SHA-256 of the posted CODE_SHA256 (32), SHA-256 of the posted basis.csv (32) -> final seed, 64 hex characters"""
    assert [len(x) for x in(s,rnd,chain,code,basis)]==[32]*5; return sha(LP(b'lostlight-2026-hidden-seed-v1',s,rnd,int(number).to_bytes(8,'big'),chain,code,basis))
def round_at(t,genesis,period):
    """number of the first round that comes out at or after the Unix time t (round 1 comes out at `genesis`)"""
    return freezevalues.round_at(t,genesis,period)
def beacon(files,number,check=drand_check.signed):
    """`files`: all copies we have, from any source. ONE valid copy is enough and must be used: right round, random value = SHA-256 of the signature, signature valid under the network's public key. -> 32 bytes, or None"""
    v={x for x in(drand_check.value(f,number,check) for f in files) if x}
    if len(v)>1: sys.exit('two different valid copies: impossible, stop')
    return v.pop() if v else None
def choose(files,which,b,check=drand_check.signed):
    m=beacon(files,b['main_round'],check)
    if which=='main': return (m,b['main_round']) if m else sys.exit('no valid signed copy of the main round here')
    if m: sys.exit('a valid copy of the main round is here: the fallback does not count')
    f=beacon(files,b['fallback_round'],check); return (f,b['fallback_round']) if f else sys.exit('no valid signed copy of the fallback round here')
def secret(f):
    """the 32 bytes in SEEDFILE. One form only, at the making of the hash and at the planting: one line of exactly 64 characters 0-9 a-f, with or without one line feed at its end"""
    b=open(f,'rb').read()
    if not re.fullmatch(b'[0-9a-f]{64}\n?',b): sys.exit('the secret must be 32 bytes written as one line of 64 lowercase hex characters, nothing else in the file')
    if len(set(bytes.fromhex(b[:64].decode())))<8: sys.exit('this is not a random secret')
    return bytes.fromhex(b[:64].decode())
def readseed(f,want):
    """'none': the secret was not shown in time, or does not fit. Then 32 zero bytes stand in its place"""
    if f=='none': return bytes(32)
    s=secret(f)
    if commit(s)!=want: sys.exit('the secret does not fit the posted hash')
    return s
def gen(seed,t='plan'): return np.random.Generator(np.random.PCG64(int.from_bytes(hashlib.sha256(seed+t.encode('ascii')).digest(),'big')))
def plan(seed,names,w,kind=KIND,ncopy=NCOPY,per=PER,ndecoy=NDECOY):
    """seed: the 64 ASCII characters of the FINAL seed; names, w: the pairs that count in the order of basis.csv and their exposure -> {copy name: dict(pair, pi, flashes)}. d = magnitudes above the limit of the pair, density like 10^(-B0 d) from 0 to 2.2, q = that density; v = the same place in the units of search.py (limit - 2.2 + 1.9 v)
    d, direction and gap are kept as whole millionths, places and pi as whole billionths, and everything after is worked out from those. So the plan is the same on every processor: the logarithms of numpy differ in the last bit from one processor to the next, also with the same numpy version (found on 27 December)"""
    r=gen(seed); w=np.asarray(w,float); w=w/w.sum(); c=r.choice(len(names),size=ncopy,replace=True,p=w); k=r.permutation([x for x,n in kind.items() for _ in range(n)])[:per*ncopy]; P={}; j=0; z=1-10**(-B0*limit.BAND)
    for i in c:
        f=[]
        for a in range(per): d=whole(-np.log10(1-z*r.random())/B0,E6); f.append(dict(shape=str(k[j+a]),d=d,q=float(B0*math.log(10)*10**(-B0*d)/z),v=(limit.BAND-d)/1.9,pa=whole(r.random()*np.pi,E6),gap=whole(1+3*r.random(),E6),place=[[whole(x,E9) for x in p] for p in r.random((80,2))],seed=int(r.integers(2**62))))
        j+=per; P[r.bytes(8).hex()]=dict(pair=names[int(i)],pi=whole(w[i],E9),flashes=f)
    u=sorted({names[int(i)] for i in c}); e=min(ndecoy,len(u))
    for n in r.choice(u,e,replace=False): P[r.bytes(8).hex()]=dict(pair=str(n),flashes=[])
    if len(P)!=ncopy+e: sys.exit('two copies got the same random name: stop, a new post is needed')
    return P
def plan_text(P):
    """the plan as text, whole numbers only (appendix B). One line a copy, in the order drawn: copy NAME PAIR PI; under it one line a flash: flash KIND D DIRECTION GAP SEED Z1 P1 Z2 P2 ... Z80 P80. D, DIRECTION, GAP in millionths, PI, Z, P in billionths; one blank between two parts, every line ends with a line feed, ASCII. An empty copy has PI 0 and no flash"""
    n=lambda x,e: str(round(x*e)); o=[]
    for c,p in P.items():
        o.append(f"copy {c} {p['pair']} {n(p.get('pi',0),E9)}")
        o+=[' '.join(['flash',f['shape'],n(f['d'],E6),n(f['pa'],E6),n(f['gap'],E6),str(f['seed']),*[n(x,E9) for z in f['place'] for x in z]]) for f in p['flashes']]
    return '\n'.join(o)+'\n'
def basis(f):
    """basis.csv: name,area,hours,limit,minutes -> names, exposure = area x hours x rate at slope B0 at the limit of the pair"""
    B=list(csv.DictReader(open(f))); return [b['name'] for b in B],[float(b['area'])*float(b['hours'])*float(limit.rate(B0,float(b['limit']),float(b['minutes']))) for b in B]
def vector():
    s=bytes(range(32)); rnd=hashlib.sha256(bytes(range(48))).digest(); n=123456; ch=bytes.fromhex(drand_check.CHAIN); c=hashlib.sha256(b'invented code list').digest(); b=hashlib.sha256(b'invented basis').digest(); f=mix(s,rnd,n,ch,c,b); num=int.from_bytes(hashlib.sha256(f.encode('ascii')+b'plan').digest(),'big'); P=plan(f.encode('ascii'),['P%02d'%i for i in range(60)],[1+i%7 for i in range(60)]); k=list(P); a=P[k[0]]; x=a['flashes'][0]
    return [('secret (bytes 0 to 31)',s.hex()),('posted (labelled) hash',commit(s)),('`randomness` (invented)',rnd.hex()),('round (invented)',str(n)),('chain hash',drand_check.CHAIN),('SHA-256 of CODE_SHA256 (invented)',c.hex()),('SHA-256 of basis.csv (invented)',b.hex()),('final seed',f),('n of the generator',str(num)),('first copy, pair',f"{k[0]}, {a['pair']}"),('its 10 flashes: kind, magnitudes above the limit',', '.join(f"{x['shape']} {x['d']:.6f}" for x in a['flashes'])),('first flash: direction, gap, first place, number for the noise',f"{x['pa']:.6f}, {x['gap']:.6f}, ({x['place'][0][0]:.6f}, {x['place'][0][1]:.6f}), {x['seed']}"),('last (empty) copy, pair',f"{k[-1]}, {P[k[-1]]['pair']}"),('first line of the plan as text',plan_text(P).split('\n')[0]),('second line, its first 8 parts',' '.join(plan_text(P).split('\n')[1].split(' ')[:8])),('lines and bytes of the text',f"{plan_text(P).count(chr(10))}, {len(plan_text(P))}"),('SHA-256 of the plan as text',sha(plan_text(P).encode('ascii')))]
def ready(b,basisfile,fz,an,listfile):
    """b: posted.json; fz, an: values of the public freeze entry and answers entry (freezevalues.py). Everything here against what is public; the first difference stops"""
    freezevalues.against(fz,run_order_sha256=sha(open(listfile,'rb').read()),code_sha256=b['code_sha256'],secret_hash=b['secret_hash'],chain_hash=b['chain_hash'],public_key=b['public_key'],numpy=b['numpy'],main_round=b['main_round'],main_time_utc=b['main_time'],fallback_round=b['fallback_round'],fallback_time_utc=b['fallback_time']); M=os.path.dirname(os.path.abspath(basisfile))+'/'
    freezevalues.against(an,answers_sha256=sha(open(M+'view/answers.csv','rb').read()),basis_sha256=sha(open(basisfile,'rb').read()),zones_sha256=sha(open(M+'zones.enc','rb').read()))
    if np.__version__!=NUMPY or b['numpy']!=NUMPY: sys.exit(f'numpy {np.__version__} is here, {b["numpy"]} was posted')
    if b['chain_hash']!=drand_check.CHAIN or b['public_key']!=drand_check.KEY: sys.exit('chain hash or key differ from the post')
    if sha(open(HERE+'CODE_SHA256','rb').read())!=b['code_sha256']: sys.exit('CODE_SHA256 differs from the post')
    bad=freezevalues.codecheck(HERE,REQUIRED)
    if bad: sys.exit('code differs from CODE_SHA256: '+', '.join(bad))
    if sha(open(basisfile,'rb').read())!=open(basisfile+'.sha256').read().split()[0]: sys.exit('basis.csv differs from the post')
    if vector()[-1][1]!=VECTOR: sys.exit('the worked example does not come out: another numpy or a changed program')
if __name__=='__main__':
    if sys.argv[1]=='commit': print(commit(secret(sys.argv[2])))
    if sys.argv[1]=='vector': print('\n'.join(f'| {a} | `{v}` |' for a,v in vector()))
    if sys.argv[1]=='post':
        import calendar; t0=calendar.timegm(time.strptime(sys.argv[2],'%Y-%m-%d')); re.fullmatch('[0-9a-f]{64}',sys.argv[3]) or sys.exit('the labelled hash must be 64 lowercase hex characters'); b=dict(code_sha256=sha(open(HERE+'CODE_SHA256','rb').read()),secret_hash=sys.argv[3],network='quicknet',chain_hash=drand_check.CHAIN,public_key=drand_check.KEY,genesis=1692803367,period=3,numpy=NUMPY)
        for k,d in(('main',19),('fallback',22)): t=t0+d*86400+43200; b[k+'_time']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t)); b[k+'_round']=round_at(t,b['genesis'],b['period'])
        bad=freezevalues.codecheck(HERE,REQUIRED)
        if bad: sys.exit('code differs from CODE_SHA256: '+', '.join(bad))
        try: h=open(HERE+'posted.json','x')
        except FileExistsError: sys.exit('posted.json exists already: it is never replaced. If the freeze entry did not come out on the UTC day before day 0 (`run_start_utc`), a person moves the old file away and says so in the new entry')
        with h: json.dump(b,h,indent=1)
        print('\n'.join(f'{k} = {v}' for k,v in(('code_sha256',b['code_sha256']),('secret_hash',b['secret_hash']),('secret_made_with','python3 hide.py commit SEEDFILE'),('chain_hash',b['chain_hash']),('public_key',b['public_key']),('numpy',b['numpy']),('run_start_utc',sys.argv[2]),('main_round',b['main_round']),('main_time_utc',b['main_time']),('fallback_round',b['fallback_round']),('fallback_time_utc',b['fallback_time']))))
    if sys.argv[1]=='fetch':
        import urllib.request; D=sys.argv[3].rstrip('/')+'/'; os.makedirs(D,exist_ok=True); n=json.load(open(HERE+'posted.json'))[sys.argv[2]+'_round']; new=not os.path.exists(D+'fetch_log.csv')
        with open(D+'fetch_log.csv','a') as l:
            if new: l.write('time,round,source,answer,sha256\n')
            for s in SOURCES:
                u=f'{s}/{drand_check.CHAIN}/public/{n}'; t=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
                try: a=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python'}),timeout=30).read(); f=D+f"{n}_{s.split('/')[2]}_{t.replace(':','')}.json"; open(f,'wb').write(a); l.write(f"{t},{n},{s},{'valid' if drand_check.value(f,n) else 'NOT VALID'},{sha(a)}\n")
                except Exception as e: l.write(f'{t},{n},{s},{type(e).__name__},\n')
        print(open(D+'fetch_log.csv').read())
    if sys.argv[1]=='copies':
        L,M,K,SF,WH,FO=sys.argv[2],sys.argv[3].rstrip('/')+'/',sys.argv[4].rstrip('/'),sys.argv[5],sys.argv[6],sys.argv[7].rstrip('/')+'/'; fz=freezevalues.freeze(sys.argv[8]); an=freezevalues.answers(sys.argv[9],fz['main_time_utc']); F=K+'/hidden'; a=M+'view/answers_sha256.txt'; assert WH in('main','fallback')
        if not os.path.exists(a) or open(a).read().split()[0]!=sha(open(M+'view/answers.csv','rb').read()): sys.exit('the main viewing answers are not hashed yet, or were changed')
        if os.path.exists(F+'/plan.enc'): sys.exit('a plan exists already; it is never replaced')
        b=json.load(open(HERE+'posted.json')); ready(b,M+'basis.csv',fz,an,L); rnd,n=choose([f for f in glob.glob(FO+'*') if not f.endswith('.csv')],WH,b); s=mix(readseed(SF,b['secret_hash']),rnd,n,bytes.fromhex(b['chain_hash']),bytes.fromhex(b['code_sha256']),bytes.fromhex(sha(open(M+'basis.csv','rb').read()))); print('final seed',s)
        if sha(open(M+'zones.enc','rb').read())!=open(M+'zones.enc.sha256').read().split()[0]: sys.exit('zones.enc differs from the post')
        P=plan(s.encode('ascii'),*basis(M+'basis.csv')); print('SHA-256 of the plan as text',sha(plan_text(P).encode('ascii'))); Z=seal.get(M+'zones.enc',seal.key(K,'result.key')); by={}; O=[]
        for r in csv.DictReader(open(L)):
            if r['name'] in by: sys.exit('a pair stands twice in the list: '+r['name'])
            by[r['name']]=r
        for c,p in P.items():
            if p['pair'] not in by: sys.exit('a pair of basis.csv does not stand in the list: '+p['pair'])
            r=dict(by[p['pair']]); p['avoid']=Z.get(p['pair'],[]); r['name']='X'+c; O.append(r)      # places of matches of the main search that both viewers passed: nothing is planted near them
        bad=freezevalues.codecheck(HERE,REQUIRED)
        if bad: sys.exit('code differs from CODE_SHA256: '+', '.join(bad))
        if sha(open(L,'rb').read())!=fz['run_order_sha256'] or sha(open(M+'basis.csv','rb').read())!=an['basis_sha256'] or sha(open(M+'zones.enc','rb').read())!=an['zones_sha256']: sys.exit('the list, the basis or the closed places changed while the plan was made: nothing is written')
        O.sort(key=lambda r:r['name']); w=csv.DictWriter(open('copies.csv','w'),O[0].keys(),lineterminator='\n'); w.writeheader(); w.writerows(O)
        print(len(O),'copies listed in copies.csv. SHA-256 of the closed plan',seal.put({'X'+c:p for c,p in P.items()},F+'/plan.enc',seal.key(F,'hide.key')))
