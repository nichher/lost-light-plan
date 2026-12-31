"""gate_run.py contest|practice CODE OUT TMP [PAIR] : THE GATE BEFORE EVERY FREEZE. One USED pair goes through the very programs that are to be frozen (folder CODE), on the computer that will do the run, from the download to the sealed result. Without a passed gate nothing is frozen and no run starts. Why: on 25 December every test was green, and the search of version 6.2 would have failed on every real pair (trail.py had only seen arrays in memory).
  contest : the pair as an ordinary pair, and again as a planted copy with 10 hidden flashes; then, as if one of its spots were a survivor, the two downloads for survivors: photos of jackets and glass (jackets.py) and the pictures of 1 degree (tails.py)
  practice: `make` with an invented seed for this one pair, search with chance matches, collect, judge, score, at small numbers. THE GATE'S OWN QUOTA: 40 flashes of each kind are planted and 2 of each kind are asked for (the practice itself plants at most 10 of a kind in a pair). With 10 planted, one pair of 5 would miss 2 of some kind by luck alone; that happened on 26 December and said nothing about the programs
PAIR (default T186) must be one of the pairs that served to design the program (viewer_pairs.csv in CODE); plates of the contest, closed plates and pairs of a practice list are refused. HP_GAIA = star lists. Scans that lie in TMP are used, else they are fetched (0.93 GB, one at a time: reserve the archive). OUT must be new.
Works on a copy of CODE. Writes OUT/GATE_RUN.txt: PASSED or FAILED, the pair, the time, the SHA-256 of every program (.py, this one included, tests not) in CODE; the tables stand with theirs in CODE_SHA256. freeze.py --final and run.sh of the practice look for it. Prints counts and error texts of this used pair, no places"""
import os,sys,csv,json,time,shutil,hashlib,subprocess,platform,numpy
NUMPY='2.4.6'          # the version of the plan and of the practice: the gate must run in the environment of the run
def files(C): return sorted(f for f in os.listdir(C) if os.path.isfile(C+f) and f.endswith(('.py','.csv','.gz','.txt')) and not f.startswith(('test_','GATE','practice_run','practice_next','FREEZE','CODE_SHA')) and f not in('progress.md','one.csv','copies.csv'))
def hashes(C): return {f:hashlib.sha256(open(C+f,'rb').read()).hexdigest() for f in files(C) if f.endswith('.py')}
def passed(gate,C,way):
    """does the file GATE_RUN.txt say PASSED for exactly these programs? -> '' or the reason why not. gate_run.py itself counts too (until version 6.5 it was left out)"""
    if not os.path.exists(gate): return 'no gate run: one used pair must go end to end first (gate_run.py)'
    L=open(gate).read().splitlines(); h=dict((l.split()[1],l.split()[0]) for l in L if len(l.split())==2 and len(l.split()[0])==64); n=hashes(C)
    if not L or not L[0].startswith(f'GATE {way} PASSED'): return 'the gate run did not pass'
    if f'numpy {NUMPY}' not in L[0]: return f'the gate ran with another numpy than {NUMPY}'
    d=sorted(f for f in set(h)|set(n) if h.get(f)!=n.get(f)); return 'programs changed since the gate run: '+' '.join(d) if d else ''
def world(W,pids):
    """guard.py opens nothing before the freeze, and the gate comes before the freeze. So the gate works in its own copy of the folder with an INVENTED freeze entry, dated 2099: there the two used plates stand as 'open'; the plates of the contest open only at the time of the freeze entry, which lies in 2099, so here never. Checked at once, and taken away at the end"""
    import freezevalues as f
    L=open(W+'closed_plates.txt').read().splitlines(); assert not any(l.split()[1] in pids for l in L),'the used pair stands in closed_plates.txt'
    new=[l.split()[1] for l in L if l.startswith('new ')]; open(W+'closed_plates.txt','w').write('\n'.join(L+['open '+p for p in pids])+'\n')
    P=sorted((x for x in os.listdir(W) if x.endswith('.py')),key=lambda x:x.encode()); open(W+'CODE_SHA256','w').write(''.join(f.sha(W+x)+'  '+x+'\n' for x in P)); z='0'*64; import drand_check; open(W+'GATE_RUN.txt','w').write('INVENTED FOR THE GATE: no gate has passed yet\n'); h='https://invented.example/gate'
    v=dict(rules_sha256=z,plan_sha256=z,disclosure_sha256=z,gate_sha256=f.sha(W+'GATE_RUN.txt'),secret_hash=z,chain_hash=drand_check.CHAIN,run_order_sha256=f.sha(W+'run_order.csv'),closed_plates_sha256=f.sha(W+'closed_plates.txt'),code_sha256=f.sha(W+'CODE_SHA256'),registration='INVENTED FOR THE GATE',registration_time_utc='2099-01-10T00:00:00Z',last_change_utc='2099-01-01T00:00:00Z',last_change_url=h,version_posted_utc='2099-01-01T00:00:00Z',version_posted_url=h,invited_reviewers='none-posted',reviewer_comments='none',comment_answers_url=h,comments_answered_through_utc='2099-01-09T00:00:00Z',team_accounts='invented',repository=h,commit='0'*40,secret_made_with='python3 hide.py commit SEEDFILE',public_key=drand_check.KEY,numpy=NUMPY,run_start_utc='2099-01-12',run_command='gate',gate_command='gate',shares='gate',**f.dates('2099-01-12'))
    assert set(v)==set(f.FREEZE),sorted(set(v)^set(f.FREEZE))
    open(W+'POSTED','w').write('BEGIN LOST LIGHT VALUES\n'+''.join(f'{k} = {x}\n' for k,x in v.items())+f'END LOST LIGHT VALUES\nentry_url = {h}\nentry_time_utc = 2099-01-11T12:00:00Z\ncopied_by = gate_run.py, INVENTED\n')
    import guard; [guard.allowed(p) for p in pids]
    for p in (new[0],new[-1],next(l.split()[1] for l in L if l.startswith('never ')),'zz99999'):
        try: guard.allowed(p)
        except guard.Refused: continue
        raise RuntimeError('the guard let a plate through that must stay closed')
    print(f'guard: the two used plates open in this copy, plates of the contest refused')
def main(way,C,O,T,pair):
    C,O,T=[os.path.abspath(x)+'/' for x in(C,O,T)]; os.makedirs(O); os.makedirs(T,exist_ok=True); W=O+'code/'; shutil.copytree(C,W,ignore=shutil.ignore_patterns('__pycache__','sizes','sim_old','null_w_out','practice6*','practice_keys','saved_llw3','records','viewer_b')); H=hashes(C); sys.path.insert(0,W); os.chdir(W)
    r=next(x for x in csv.DictReader(open('viewer_pairs.csv')) if x['name']==pair); import guard; CL=guard.closed()
    if any(CL.get(r[p]) in('new','never') for p in 'AB'): sys.exit('a closed plate: refused')
    for f in('practice_pairs.csv','practice_reserve.csv'):          # lists of the practice that ended void; no practice is planned any more, so they may be missing
        if os.path.exists(f) and any(pair==x['name'] or {r['A'],r['B']}&{x['A'],x['B']} for x in csv.DictReader(open(f))): sys.exit('this pair is in a practice list: refused')
    env={**os.environ,'HP_HOME':O+'out/','HP_TMP':T,'HP_KEYS':O+'keys','HP_LOCK':O+'out/dl.lock','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}; os.makedirs(O+'out'); os.makedirs(O+'keys/hidden',mode=0o700); os.chmod(O+'keys',0o700)
    for p in(r['A'],r['B']):
        if os.path.exists(T+p+'.fits.fz') and os.path.exists(T+p+'.json'):
            open(T+p+'.ok','w').close(); os.makedirs(T+'again',exist_ok=True)
            for x in('.fits.fz','.json'):          # tails.py needs the scans once more; without these it fetches them again
                if way=='contest' and not os.path.exists(T+'again/'+p+x): os.link(T+p+x,T+'again/'+p+x)
    if way=='contest': world(W,(r['A'],r['B']))
    def run(*a,ok=True):
        p=subprocess.run([sys.executable,'-B',*a],cwd=W,env=env,capture_output=True,text=True); t=(p.stdout+p.stderr).strip(); print(f"{a[0] if a[0]!='-c' else 'count'} {a[1] if a[0]=='practice.py' else ''}: exit {p.returncode}. {t[-420:]}",flush=True)
        if p.returncode and ok: raise RuntimeError(f'{a[0]} ended with {p.returncode}: '+t[-1500:])
        return t
    def table(f,rows): w=csv.DictWriter(open(W+f,'w',newline=''),rows[0].keys(),lineterminator='\n'); w.writeheader(); w.writerows(rows)
    import seal; hk=seal.key(O+'keys/hidden','hide.key'); kr=seal.key(O+'keys','result.key')
    def search(f,names):
        t0=time.time(); run('run.py',f,O+'out',T,'--workers','1'); bad=[]
        for n in names:
            if not os.path.exists(O+f'out/res/{n}.bin'): g=O+f'out/failed_{n}.bin'; bad.append(n+': '+(seal.get(g,kr)[-900:] if os.path.exists(g) else 'no result and no error text'))
        if bad or os.path.exists(O+'out/failed.txt'): raise RuntimeError('\n'.join(bad) or 'a try failed: '+open(O+'out/failed.txt').read())
        print(f'searched {len(names)} in {time.time()-t0:.0f} s, no failed try'); return [seal.get(O+f'out/res/{n}.bin',kr) for n in names]
    if way=='contest':
        import hide; P=hide.plan(b'gate run, an invented seed',[pair],[1.],kind=dict(S=5,U=3,F=1,s1=1),ncopy=1,per=10,ndecoy=0); X='X'+pair; seal.put({X:dict(avoid=[],**next(iter(P.values())))},O+'keys/hidden/plan.enc',hk); table('one.csv',[{**r,'name':X},r]); c,a=search('one.csv',[X,pair]); t=seal.get(O+f'keys/hidden/{X}.bin',hk)['truth']
        for z in(c,a): ok={s:sum(e['stage']==6 for e in z['open'] if e['shape']==s) for s in 'SMUF'}; print(f"{z['name']}: depth {z['depth'][0]:.2f} {z['depth'][1]:.2f}, area {z['area']:.0f}, true matches {len(z['real'])}, shifted {len(z['shift'])}, open flashes through {ok}, number for tails {[tuple(round(float(x[v]),2) for v in('stack','line') if v in x) or x for x in z['tail']]}"); assert sum(ok.values())>0 and len(z['tail'])==2 and not any('error' in x for x in z['tail']) and z['area']>0,'the result is empty'
        assert len(t)==10 and any(x['u'] is not None for x in t),'no hidden flash was planted'; assert a['depth']==c['depth'],'copy and pair have different depths'
        O2=O+'out/'; n=[len(seal.get(O2+f'plates/{r[p]}.bin',kr)['u']) for p in 'AB']; assert min(n)>0,'no spot to try'; seal.put({pair:[dict(a=n[0]//2,b=n[1]//2,leaves=False,few=False,other=False)]},O2+'extra.bin',kr); env.update(REAL='yes',HP_TMP=T+'again'); run('jackets.py','one.csv','fetch'); J=list(csv.DictReader(open(O2+'jackets.csv'))); print('photos of jackets and glass:',[(x['jackets'],x['glass']) for x in J]); [x.update(verdict='agrees') for x in J]; table('../out/jackets.csv',J)
        run('tails.py','one.csv','fetch'); Q=list(csv.DictReader(open(O2+'tails.csv'))); assert len(J)==len(Q)==2 and all(os.path.getsize(O2+'tails/'+x['picture'])>20000 for x in Q),'a picture for the survivor question is missing or empty'
    else:
        env.update(HP_REFS='120',PRACTICE_DRY='2,10,50'); q=list(csv.DictReader(open('practice_pairs.csv')))[0]; row={**r,'scans':'fine+mid','cloud':False,'hold':False,'per':40,'chance':40}; table('practice_pairs.csv',[{k:row[k] for k in q}]); L=open('practice_reserve.csv').readline(); open('practice_reserve.csv','w').write(L); open('seed','w').write('5a'*32); run('practice.py','make','seed'); one=list(csv.DictReader(open('practice_run.csv')))[0]['name']; z,=search('practice_run.csv',[one]); t=seal.get(O+f'keys/hidden/{one}.bin',hk)['truth']; print(f"depth {z['depth'][0]:.2f} {z['depth'][1]:.2f}, planted {len(t)}, chance matches {len(z['chance'])}, open flashes kept as numbers {len(z['extra'])}"); assert len(t)==120 and z['chance'] and z['extra'],'the result is empty'
        q="""import os,seal; g=dict(__file__=os.getcwd()+'/practice.py',__name__='x'); exec(compile(open('practice.py').read(),'practice.py','exec'),g); H=os.environ['HP_HOME'].rstrip('/')+'/'; KY=os.environ['HP_KEYS']; g.update(seal=seal,H=H,KY=KY,hk=seal.key(KY+'/hidden','hide.key'),KR=seal.key(KY,'result.key'),HERE=os.getcwd()+'/'); _,F,C,n,_=g['items'](); print('used pair, counts:',', '.join(f"{g['NAMES'][k]} planted {n['planted'][k]}, matched {n['matched'][k]}, left after the checks {sum(f['what']==k for f in F)}" for k in g['KINDS']),'; chance matches',len(C),'; asked for: 2 of each kind and 10')"""
        run('-c',q,ok=False)          # for information: which kind is short, if collect ends void
        for s in(['collect'],['judge'],['score','c']): x=run('practice.py',*s)
        assert 'C PASSES' in x or 'C FAILS' in x,'no score'
    return H
if __name__=='__main__':
    way,C,O,T=sys.argv[1:5]; pair=sys.argv[5] if len(sys.argv)>5 else 'T186'; assert way in('contest','practice'); C,O,T=[os.path.abspath(x)+'/' for x in(C,O,T)]          # before main() changes the folder
    if numpy.__version__!=NUMPY: sys.exit(f'numpy {numpy.__version__} is here, {NUMPY} is needed: wrong environment, nothing was started')
    if os.path.exists(O): sys.exit('OUT exists already: take a new folder')
    try: H=main(way,C,O,T,pair); w='PASSED'; why=''
    except (Exception,SystemExit) as e: H=hashes(C); w='FAILED'; why=f'{type(e).__name__}: {e}\n'
    for x in('POSTED','CODE_SHA256','GATE_RUN.txt'): os.path.exists(O+'code/'+x) and os.remove(O+'code/'+x)          # the invented entry does not outlive the gate
    os.makedirs(O,exist_ok=True); open(O+'GATE_RUN.txt','w').write(f"GATE {way} {w} {pair} {time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())} {platform.system()} {platform.machine()} python {platform.python_version()} numpy {numpy.__version__}\n"+''.join(f'{h}  {f}\n' for f,h in sorted(H.items()))+why); print(why+f'GATE {way} {w}. SHA-256 of GATE_RUN.txt',hashlib.sha256(open(O+'GATE_RUN.txt','rb').read()).hexdigest()); sys.exit(w!='PASSED')
