"""test_fixn.py : the rule for N, with empty made-up result files (no real result exists). Nothing may run before N is fixed; N = pairs tried in unbroken order; goal = the whole list; before the last search day N stays open; fewer than 600 -> no result"""
import os,sys,subprocess,tempfile,datetime,shutil,settings
P=[r['name'] for r in settings.pairs()]; assert len(P)==settings.GOAL; day=lambda d:(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=d)).strftime('%Y-%m-%d'); bad=0
def run(done,failed,step,*a,fix=None):
    d=tempfile.mkdtemp(dir='/dev/shm')+'/'; os.makedirs(d+'res'); [open(d+f'res/{n}.bin','w').close() for n in done]; open(d+'failed.txt','w').write(''.join(f'0 {n} X\n' for n,k in failed for _ in range(k))); shutil.copy('ngc_s.csv',d)
    if fix: open(d+'N_fixed.txt','w').write(fix)
    r=subprocess.run([sys.executable,'-B','later.py' if step!='summary' else 'summary.py','run_order.csv',*([step] if step!='summary' else []),*a],capture_output=True,text=True,env=dict(os.environ,HP_HOME=d)); o=(r.stdout+r.stderr).strip().splitlines(); shutil.rmtree(d); return o[-1] if o else ''
def check(lab,got,want):
    global bad; ok=want in got; bad+=not ok; print('ok  ' if ok else 'WRONG',lab,'->',got[:170])
for st in('nights','lookups','view','archive','tally','extra','copies','summary'): check('N not fixed, step '+st,run(P[:700],[],st),'N is not fixed yet')
check('700 done, day 10',run(P[:700],[],'fixn',day(10)),'N stays open'); check('700 done, day 14 (still a search day)',run(P[:700],[],'fixn',day(14)),'N stays open'); check('700 done, day 16',run(P[:700],[],'fixn',day(16)),'700 pairs count')
check('goal reached on day 10',run(P,[],'fixn',day(10)),f'{settings.GOAL} pairs count'); check('hole at 651, later ones done',run(P[:650]+P[651:900],[],'fixn',day(16)),'650 pairs count'); check('651 given up after 3 tries',run(P[:650]+P[651:900],[(P[650],3)],'fixn',day(16)),'900 pairs count')
check('651 failed only twice',run(P[:650]+P[651:900],[(P[650],2)],'fixn',day(16)),'650 pairs count'); check('599 done',run(P[:599],[],'fixn',day(16)),'there is no result'); check('fixed twice',run(P[:800],[],'fixn',day(16),fix='700 pairs count\n'),'N is fixed already')
print('ALL OK' if not bad else f'{bad} WRONG'); sys.exit(bad>0)
