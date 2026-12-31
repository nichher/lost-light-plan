"""test_later.py HOME KEYS : the steps view, archive, tally, summary on saved results of seen pairs, without network: the archive is replaced by 'no picture'. Then every match that passed the viewers ends undecided: it must count for the limit and as a shifted hit, and never for 'found'.
Also: the choice of 599 shifts is made from the picture count, before viewing."""
import sys,os,csv,subprocess,seal,numpy as np
H=os.environ['HP_HOME']; K=os.environ['HP_KEYS']; LIST='viewer_pairs.csv'
if sys.argv[1:2]==['step']:
    import cutouts; cutouts.ask=lambda *a:None; cutouts.time.sleep=lambda s:None; mx=int(sys.argv[3]); sys.argv=['later.py',LIST,sys.argv[2]]; src=open('later.py').read().replace('MAXIMG=settings.MAXIMG','MAXIMG=%d'%mx); exec(compile(src,'later.py','exec'),dict(__name__='__main__',__file__=os.path.abspath('later.py'))); sys.exit()
def step(n,mx=8000): r=subprocess.run([sys.executable,'-B',__file__,'step',n,str(mx)],capture_output=True,text=True); print(n+':',(r.stdout+r.stderr[-400:]).strip()); return r
def clean():
    import shutil
    for f in('used.bin','must.bin','tally.bin','view_viewers.bin'): os.path.exists(H+f) and os.remove(H+f)
    shutil.rmtree(H+'view',ignore_errors=True); os.path.exists(K+'/view.bin') and os.remove(K+'/view.bin')
kr=seal.key(K,'result.key'); O=seal.get(H+'nights.bin',kr)
for o in O.values():
    for M in(o['real'],o['shift']):
        for m in M: del m[7:]; m[3]='open' if m[3] in('undecided','NEVER','ONCE','permanent') else m[3]; m[5]={}; m[6]={}
seal.put(O,H+'nights.bin',kr); clean(); step('view',30); u=seal.get(H+'used.bin',kr); assert u['used']==599 and u['pictures999']>30; clean(); step('view'); u=seal.get(H+'used.bin',kr); assert u['used']==999
r=list(csv.reader(open(H+'view/answers.csv'))); z=seal.get(K+'/view.bin',seal.key(K,'view.key')); real={h for o in O.values() for m in o['real']+o['shift'] if m[4]=='' for h in((o['A'],m[1]),(o['B'],m[2]))}          # the test looks into its own key: yes to every match, no to every other ordinary spot
csv.writer(open(H+'view/answers.csv','w'),lineterminator='\n').writerows([r[0]]+[(x[0],'yes' if z['key'][x[0]] in real or z['key'][x[0]][1]%2 else 'no') for x in r[1:]])
[os.path.exists(H+x) and os.remove(H+x) for x in('basis.csv','basis.csv.sha256','zones.enc','zones.enc.sha256')]; r=step('basis'); assert not r.returncode; import hide; nb,wb=hide.basis(H+'basis.csv'); assert len(nb)==len(O) and min(wb)>0 and step('basis').returncode; Zn=seal.get(H+'zones.enc',kr); assert sum(map(len,Zn.values()))==sum(m[4]=='' for o in O.values() for m in o['real']); print('basis: pairs',len(nb),', places kept free',sum(map(len,Zn.values())))
step('archive'); step('tally'); T=seal.get(H+'tally.bin',kr)['T']; nr=sum(m[4]=='' for o in O.values() for m in o['real']); assert sum(len(t['never']) for t in T.values())==0 and sum(t['undecided'] for t in T.values())==nr>0; sh=sum(len(t['shift']) for t in T.values()); assert sh==len({(n,m[0]) for n,o in O.items() for m in o['shift'] if m[4]==''}); print('undecided true matches',nr,'; shifted hits',sh,': all counted')
t2=seal.get(H+'tally2.bin',kr); [h.update(pi=1/9,q=1/2.2,lim_ok=h['eye']) for h in t2['hidden']]; seal.put(t2,H+'tally2.bin',kr)          # saved before version 6.2: the chances of the draw are filled in
s=subprocess.run([sys.executable,'-B','summary.py',LIST],capture_output=True,text=True); print(s.stderr[-600:]); q=s.stdout; print('\n'.join(l[:230] for l in q[q.index('LIMIT (95'):].splitlines() if 'LIMIT' in l or 'MAIN' in l or 'p by' in l or 'expected from' in l or 'OUTCOME' in l)); assert 'OUTCOME: INCONCLUSIVE' in q
def last(t):          # the last lines of summary.py for this tally2 (None: not made yet)
    seal.put(t,H+'tally2.bin',kr) if t else os.remove(H+'tally2.bin'); return subprocess.run([sys.executable,'-B','summary.py',LIST],capture_output=True,text=True,check=True).stdout
q=last({k:v for k,v in t2.items() if k!='kind'}); assert 'NO LIMIT CAN BE STATED' in q and q.count('not stated: no limit')==4 and 'RULED OUT' not in q and 'OUTCOME: LIMIT' not in q and 'X 0 X5 0' in q          # a hidden test without KIND is not KIND = 1
q=last({**t2,'kind':(1.2,{})}); assert 'KIND = 1.20' in q and 'not stated' not in q; q=last({**t2,'kind':(1.51,{})}); assert q.count('not stated: no limit')==4 and 'OUTCOME: LIMIT' not in q
q=last(None); assert q.count('not stated: the hidden test is not done')==4 and 'NOT FINAL' in q and 'RULED OUT' not in q and 'OUTCOME: LIMIT' not in q; print('no KIND, KIND above 1.5, no hidden test: no limit is stated. ALL OK')
