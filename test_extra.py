"""test_extra.py : the step 'extra' without network, on saved results of a seen pair. One survivor, four invented worlds: nothing special -> stays; JPL names a body at the place -> cannot count; neither plate can be tested for a second image (one site) -> cannot count;
JPL silent -> the step stops and writes no result. Also: a match with a second image on one plate is thrown out in the step 'nights', true and shifted alike. HP_HOME must be a scratch copy"""
import sys,os,seal,subprocess,numpy as np
H=os.environ['HP_HOME']; K=os.environ['HP_KEYS']; LIST='viewer_pairs.csv'; assert H.startswith('/dev/shm/')
if sys.argv[1:2]==['step']:
    w=sys.argv[2]; import cutouts,knock
    def ev(u,G,jd,Q,d,log,seen,memo,stop): d.update({jd+100.*k:False for k in range(1,190)})
    cutouts.everything=ev
    import bodies,pandas as pd; HIT=dict(name='17 Thetis',dist_arcsec=5.,mag=11.6,sigma3_arcsec=.1); JD=float(sys.argv[3]); day=lambda jd: round(jd-JD)
    bodies.jpl=lambda u,jd,o,d: None if w=='silent' else [HIT] if w=='body' and day(jd)==0 or w=='before' and day(jd)==-1 or w=='after' and day(jd)==1 else [dict(HIT,dist_arcsec=900.)]
    bodies.skybot=lambda u,jd,o: [dict(name='4 Vesta',dist_arcsec=20.,mag=7.)] if w=='skybot' and day(jd)==1 else []
    bodies.planets=lambda u,jd,o: []
    import csv; first={r['A'] for r in csv.DictReader(open(LIST))}; init=knock.Plate.__init__
    def new(s,P,*a): init(s,P,*a); s.pid=P['pid']
    knock.Plate.__init__=new
    def fake(s,u,G): return 'untested' if w=='untested' else 'second image' if w=='ghost' and s.pid in first else 'no repeat'
    knock.Plate.ask=fake; sys.argv=['later.py',LIST,'nights' if w=='ghost' else 'extra']; exec(compile(open('later.py').read(),'later.py','exec'),dict(__name__='__main__',__file__=os.path.abspath('later.py'))); sys.exit()
kr=seal.key(K,'result.key'); O=seal.get(H+'nights.bin',kr); T={}; pair=next(n for n,o in O.items() if o['real']); m=O[pair]['real'][0]; T={n:dict(never=[],once=[],undecided=0) for n in O}; T[pair]['never']=[(m[1],m[2],10,10)]; import csv; T[pair]['jd']=next((float(r['jd_A']),float(r['jd_B'])) for r in csv.DictReader(open(LIST)) if r['name']==pair); m[3]='NEVER'; m[5]={}; m[6]={}; JDP=repr(float(seal.get(H+f'res/{pair}.bin',kr)['jd']))
seal.put(O,H+'nights.bin',kr); seal.put(dict(T=T),H+'tally.bin',kr)
def go(w):
    for f in('extra.bin','extra_part.bin','extra_memo.bin','extra_sky.bin'): os.path.exists(H+f) and os.remove(H+f)
    r=subprocess.run([sys.executable,'-B',__file__,'step',w,JDP],capture_output=True,text=True); return r,(seal.get(H+'extra.bin',kr)[pair][0] if os.path.exists(H+'extra.bin') else None)
for w,other in(('plain',False),('body',True),('untested',True)):
    r,e=go(w); assert e is not None,r.stderr[-600:]; assert e['other']==other and not e['leaves'] and not e['few'],(w,e); print(w,': second image',e['second'],'body',e['body'][:1],'cannot count:',e['other'])
for w,other in(('before',True),('after',True),('skybot',True)):
    r,e=go(w); assert e is not None,r.stderr[-600:]; assert e['other']==other,(w,e); print(w,':',e['body'][:1],'cannot count:',e['other'])
r,e=go('silent'); assert e is None and r.returncode; print('JPL silent: no result written')
r,_=go('ghost'); P=seal.get(H+'nights.bin',kr); assert not r.returncode,r.stderr[-600:]; assert sum(len(o['real'])+len(o['shift']) for o in P.values())==0 and sum(sum(o['second']) for o in P.values())>0; print('second image on one plate only: thrown out',sum(o['second'][0] for o in P.values()),'true and',sum(o['second'][1] for o in P.values()),'shifted; none left'); print('ALL OK')
