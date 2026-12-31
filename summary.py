"""summary.py LIST.csv [exposures.csv] : every number of the entry, from the sealed files. Run after `later.py tally` and `tally2` (before them, only the parts that need no viewing)."""
import sys,os,numpy as np,pandas as pd
from core import *
import seal,stats,settings,guard,limit,twins
KR=seal.key(os.environ['HP_KEYS'],'result.key'); L=pd.read_csv(sys.argv[1],dtype={'obs':str}); g=lambda n:seal.get(H+n+'.bin',KR) if os.path.exists(H+n+'.bin') else None
NF=H+'N_fixed.txt'; L=L[:int(open(NF).read().split()[0])] if os.path.exists(NF) else L; CL=guard.closed(); PLAN=any(CL.get(p) in('new','never') for p in L.A)
if PLAN and not os.path.exists(NF): sys.exit('N is not fixed yet')
R={r.name:g('res/'+r.name) for r in L.itertuples()}; drop=[n for n,x in R.items() if x is None]; R={n:x for n,x in R.items() if x}; T0,T2,O,AS_=g('tally'),g('tally2'),g('nights'),g('aster'); T=T0 and T0['T']; info={r.name:r for r in L.itertuples()}
dur={}
if len(sys.argv)>2: dur={(a,b):max(c,d) for a,b,c,d in pd.read_csv(sys.argv[2],usecols=['p1','p2','dur1','dur2']).itertuples(index=False,name=None)}
def minutes(x): m=np.nanmax(x['dur']) if np.isfinite(x['dur']).any() else dur.get((x['A'],x['B']),np.nan); return m if m==m else 1.3*x['ov']      # the longer exposure of the two: pessimistic
BS=limit.BS
lim=np.array([x['lim'] for x in R.values()]); FILM={n:film(x) for n,x in R.items()}; ar=np.array([x['area']*FILM[n]*x['ov']/60 for n,x in R.items()]); S1=np.array([x['lim']-.2-2.5*np.log10(minutes(x)*60) for x in R.values()])
OWN=pd.read_csv(os.path.dirname(os.path.abspath(__file__))+'/area_own.csv',index_col=0).area_own; UO={n:(x['area']*FILM[n]/OWN[n],(FILM[n]*(1-FILM[n])/max(len(x['open']),1))**.5*x['area']/OWN[n]) for n,x in R.items() if n in OWN.index}          # usable sky on both scans / sky that both plates share
if UO: print('usable area on the scans / shared outline: middle %.2f, largest %.2f (%s)'%(np.median([v for v,_ in UO.values()]),max(v for v,_ in UO.values()),max(UO,key=lambda n:UO[n][0])))
if any(v-2*e>1.05 for v,e in UO.values()): sys.exit('STOP: more usable area than both scans share, in '+', '.join(n for n,(v,e) in UO.items() if v-2*e>1.05))
print(f"pairs searched {len(R)}, not usable or not run {len(drop)}; usable area x time {ar.sum():.0f} square degrees x hours")
print('faintest star magnitude reached on both plates: middle pair %.1f, half of the pairs between %.1f and %.1f, best 5%% %.1f; weighted by area and time %.1f'%(*np.percentile(lim,[50,25,75,95]),(lim*ar).sum()/ar.sum()))
print('the same for a one-second flash: middle pair %.1f, best 5%% %.1f'%tuple(np.percentile(S1,[50,95])))
print(f"matches before the checks: real {sum(len(x['real']) for x in R.values())}, shifted {sum(len(x['shift']) for x in R.values())/NSH:.3f} per shift")
lab={}
for x in R.values():
    for *_,l in x['real']: k=l.split(' ')[0] or 'left after checks without lookup'; lab[k]=lab.get(k,0)+1
print('  real, by reason',lab); lab={}
for x in R.values():
    for *_,l in x['shift']: k=l.split(' ')[0] or 'left after checks without lookup'; lab[k]=lab.get(k,0)+1
print('  all 999 shifts, by reason',lab)
OS=pd.DataFrame({n:x['open_share'] for n,x in R.items()}).T; print('GAPS. share of the usable area closed by star gaps, edges and bad regions: plate 1 middle %.2f, plate 2 %.2f. Open on both at the true place %.2f, at a shift %.2f. W = true / shift: middle %.2f, from %.2f to %.2f (gaps alone %.2f)'%(*OS[['gap1','gap2','true','shifted','W']].median(),OS.W.min(),OS.W.max(),OS.gapW.median()))
if '-v' in sys.argv: print(OS.round(3).to_string())
if O:
    def f(M):
        o={}
        for m in M: k=m[3]+(', explained by lookup: '+m[4].split(' ')[0] if m[4] and m[3]!='permanent' else ', left' if m[3]!='permanent' else ''); o[k]=o.get(k,0)+1
        return o
    print('other nights and lookups: real',f([m for o in O.values() for m in o['real']])); print('   shifted (all 999)',f([m for o in O.values() for m in o['shift']]))
# found share of open planted flashes
STEP=['not seen on both','seen on both','bright enough','right shape','no star near','places agree','passes automatic checks','no other night shows it']
nn=sum(a for o in O.values() for a,b in o['places']) if O else 1; PN=sum(b for o in O.values() for a,b in o['places'])/max(nn,1) if O else 0      # chance that one night shows something at a clean random place
if O: print('other nights in our own plates at random clean places: middle %.0f, places with 10 or more %.2f; one night shows something by chance in %.4f of cases'%(np.median([a for o in O.values() for a,b in o['places']]),np.mean([a>=10 for o in O.values() for a,b in o['places']]),PN))
rows=[]
for n,x in R.items():
    for k,e in enumerate(x['open']):
        if not e['tried'] and e['shape']=='S': continue          # no star of this brightness near by
        s=e['stage'] if e['tried'] else 0          # off the edge of a scan: lost, like a hidden flash there. So area x found share holds only sky that is on both plates
        w=FILM[n] if e['shape']=='S' else 1.
        if s==6 and O: a,b=O[n]['open'][k] or (10,1); s=7 if b==0 else 6; w*=(1-PN)**max(0,10-a)      # nights still to come from the archive are taken as average nights
        rows.append((n,e['shape'],e['mag'],e['mag']-x['lim'],s,w))
P=pd.DataFrame(rows,columns=['n','shape','mag','rel','s','w']); top=7 if O else 6; P['ok']=(P.s>=top)*P.w; print('\nFOUND SHARE of open planted flashes, last step counted:',STEP[top])
rb=[-9,-2.5,-2,-1.5,-1,-.5,0]; bn=pd.cut(P.rel,rb); print('by brightness (magnitudes brighter than the limit of the pair):'); print(P[P.rel<0].pivot_table(index='shape',columns=bn[P.rel<0],values='ok',aggfunc='mean',observed=False).reindex(list(SHAPES)).round(2).to_string())
print('by star magnitude:'); print(P[P.rel<0].pivot_table(index='shape',columns=pd.cut(P.mag[P.rel<0],[8,9,10,11,12,13,14]),values='ok',aggfunc='mean',observed=False).reindex(list(SHAPES)).round(2).to_string())
print('where they are lost (share reaching each step, brighter than the limit):'); q=P[P.rel<0]; print(pd.DataFrame({STEP[s]:q.groupby('shape').s.apply(lambda v:(v>=s).mean()) for s in range(1,top+1)}).reindex(list(SHAPES)).round(2).to_string())
# the limit: limit.py, appendix A of the rules. 'ok' of a hidden flash = the event that counts as a survivor in the limit: Never or undecided after both viewers and the first nights
KS=('S','M','U','F','L','D','s1','s10','s60','T1','T2','T3','T5','A2','B2'); PR={n:dict(at=x['area']*x['ov']/60,lim=x['lim'],t=minutes(x)) for n,x in R.items()}; 
OP={k:(v.mag.values,v.ok.values.astype(float)) for k,v in P.groupby(['n','shape'])}; HID=[dict(h,ok=h.get('lim_ok',h['eye'])) for h in T2['hidden']] if T2 else None
if T2:
    h=pd.DataFrame(HID); und=T2['undecided'][0]/max(T2['undecided'][1],1); print('\nHIDDEN planted flashes in %d copies (%d without any): %d; matched %d, left after local checks %d, after lookups and our own nights %d, passed both viewers and the first nights as Never %d, as Never or undecided %d. Undecided for lack of nights: %.2f of the matches'%(T2['copies'],T2['decoys'],len(h),h.matched.sum(),h.left.sum(),h.live.sum(),h.eye.sum(),h.ok.sum(),und)); T2.get('given_up') and print('   copies given up after three failures: %d; all their hidden flashes are counted above as lost'%T2['given_up']); print(h.groupby('shape')[['matched','live','eye','ok']].mean().round(2).join(h.groupby('shape').size().rename('n')).to_string())
N=sum(bool(t['never']) for t in T.values()) if T else 0; NU_=sum(bool(t['never']) or t['undecided']>0 for t in T.values()) if T else 0; ul=stats.ul(NU_); E={s:[] for s in KS}; ELOW={s:[] for s in KS}
print('\nLIMIT: only flashes in the tested band (from 2.2 magnitudes above the limit of the pair down to the limit, not brighter than magnitude 8) count in X. Loss after the automatic steps, F = hidden / open, weighted like X'+('' if T2 else ' (hidden test not done yet: F = 1)'))
import second_view; KIND=T2['kind'][0] if T2 and 'kind' in T2 else float('inf') if T2 else 1.; NOLIM=not KIND<=second_view.STOP; EARLY=not T2          # a hidden test without KIND is not KIND = 1: no limit. Before the hidden test (EARLY) X and X5 are shown with F = 1 as a first look, and nothing is stated from them
if T2: print('SECOND VIEWING against the first (same chance matches): '+('NOT COMPARED: NO LIMIT CAN BE STATED' if 'kind' not in T2 else f'KIND = {KIND:.2f}; '+('ABOVE 1.5: NO LIMIT CAN BE STATED, whatever stands below' if NOLIM else 'X and X5 below are divided by it')))
for b in BS:
    o,f,ef,ncl=limit.limit(PR,OP,HID,KS,b); o={k:(0.,0.) if NOLIM else (v[0]/KIND,v[1]/KIND) for k,v in o.items()}; un=limit.untested(PR,OP,KS,b); [(E[s].append(o[s][0]),ELOW[s].append(o[s][1])) for s in KS]; print(f'  slope {b}: F',{k:round(v,3) for k,v in f.items()},*(('| hidden flashes count like',{k:round(v) for k,v in ef.items()},f'equal ones, in {ncl} clusters') if ncl else ()),'| outside the band, no limit there: '+', '.join(f'{k} {100*un[k][0]:.0f}% brighter, {100*un[k][1]:.0f}% fainter' for k in 'SUF'))
print(f"\nLIMIT (95%). {N} pairs in Never, {NU_} pairs in Never or undecided, so U = {ul:.2f}. X = expected finds in the tested band if a third of the Palomar marks were real, X5 = its lower end (5%) of {limit.NDRAW} draws. Largest real share = U / (3 X5), for the tested band. Ruled out at 95% if X5 >= U")
for s in KS: print(f'  {s:3s} '+'  '.join(f'b={b}: X {E[s][i]:.4g} X5 {ELOW[s][i]:.4g} largest share {ul/3/ELOW[s][i] if ELOW[s][i] else np.inf:.2g}' for i,b in enumerate(BS)))
if AS_:
    a=[dict(n=n,**k) for n,v in AS_.items() for k in v]; e=sum(k['expect'] for k in a); f=[k for k in a if k['hit'] and k['hit'][0]<60*R[k['n']]['q']]
    print(f"\nASTEROIDS inside the pairs and near or above the limit {len(a)}; should be found {e:.1f}, found {len(f)}; moving less than one star width: should {sum(k['expect'] for k in a if k['trail']<1):.1f}, found {sum(k['trail']<1 for k in f)}")
    if f: print('   middle distance %.1f arcsec, middle clock error %.0f minutes, middle brightness difference %.1f'%tuple(np.median([[k['hit'][i] for k in f],],axis=1)[0] for i in range(3)))
    if '-v' in sys.argv: [print('   ',k['n'],k['name'],round(k['G'],1),'limit',round(R[k['n']]['lim'],1),'expect',round(k['expect'],2),k['hit']) for k in a]
if T:
    n=list(T); sv=[(k,T[k]['jd'],T[k]['q'],T[k]['place']) for k in n if T[k]['never']]; twin,rep=twins.same_object(sv),twins.repeats(sv); x0=np.array([bool(T[k]['never']) and k not in twin for k in n],int); N=int(x0.sum()); once=int(sum(bool(T[k]['once']) and not T[k]['never'] for k in n)); TK=np.zeros(NSH+1,int); AL=TK.copy(); W=np.array([T[k]['W'] for k in n]); used=T0['used']; h=np.array([sum(j<=used for j in T[k]['shift']) for k in n])
    for k in n: TK[T[k]['shift']]+=1; AL[T[k]['alive']]+=1
    TK=TK[1:used+1]; pr,pw=stats.p_rank(x0,TK,W),stats.p_weight(x0,h,W,used); p1=max(pr,pw); X=g('extra'); import jackets; JK=jackets.read(H); JS={(k,e['a'],e['b']):jackets.state(JK,k,e) for k,v in (X or {}).items() for e in v if not(e['leaves'] or e['few'] or e['other'])}; import tails; TL=tails.read(H); TS={(k,e['a'],e['b']):tails.state(TL,k,e) for k,v in (X or {}).items() for e in v if JS.get((k,e['a'],e['b']))==''}; wait='not read' in JS.values(); waitT='not read' in TS.values(); TN=open(os.path.dirname(os.path.abspath(__file__))+'/tail_number.txt').read().strip()=='yes'
    for k,v in (X or {}).items():
        for e in v: e['jacket']=JS.get((k,e['a'],e['b']),''); e['tail']=TS.get((k,e['a'],e['b']),''); e['other']=e['other'] or e['jacket'] not in('','not read') or e['tail'] not in('','not read')
    x1=np.array([any((k,i) not in rep and not any(e['a']==m[0] and e['b']==m[1] and (e['leaves'] or e['few'] or e['other']) for e in (X or {}).get(k,[])) for i,m in enumerate(T[k]['never'])) for k in n],int); N1=int(x1.sum()); p1=stats.after_extra(x0,x1,h,W,TK) if N else p1; y,s=np.sum([T[k]['viewed'] for k in n],axis=0)
    print(f"\nMAIN COUNT: NEVER = {N} pairs (no other night shows it), ONCE = {once} pairs (exactly one night shows it), difference {N-once}; undecided for lack of nights {sum(T[k]['undecided']>0 for k in n)}; pairs that only repeat an object of another pair, counted in the limit alone: {len(twin)}")
    print(f"  expected from chance: {float((h*W).sum()/used):.3f} pairs, corrected with W; all shifted matches that passed the viewers count as hits, W not below 1 (before eyes and archive nights: {AL[1:used+1].mean():.3f} per shift, largest {AL[1:used+1].max()}; the viewer kept {y} of {s} shifted matches)")
    print('  taken out as second images of a bright star (true, shifted):',*np.sum([o.get('second',[0,0]) for o in O.values()],axis=0) if O else '')
    print(f"  shifts used: {used}"); print(f"  {'fewer than 3 pairs: p is set to 1. ' if N<stats.NMIN else ''}p by rank {pr:.3g}, p by weights {pw:.3g}; the larger one counts: {p1:.3g} (needed: {stats.ALPHA} or less, and a difference of {stats.NMIN} or more)"); out=stats.outcome(N1 if (X is not None and not wait and not waitT) or not N else 0,once,p1,NU_)
    print(f"  STEP 'ALL NIGHTS' for true survivors: "+('no survivors' if not N else 'NOT DONE YET, so nothing can be called found' if X is None else 'JACKETS NOT READ YET (jackets.py), so nothing can be called found' if wait else 'NOT YET LOOKED FOR FAINT LINES (tails.py), so nothing can be called found' if waitT else f'Never {N} -> {N1}, difference to Once now {N1-once}; p is the larger of before and after: {p1:.3g}. The limit keeps {NU_}, undecided ones included'))
    for k,v in (X or {}).items():
        for e in v: print('    ',k,'usable nights',e['nights'],'shown on',len(e['shown']),'leaves' if e['leaves'] else 'UNDECIDED: fewer than 95 usable nights, so it cannot count for the word found' if e['few'] else 'CANNOT COUNT for found: '+(e['jacket'] if e['jacket'] else e['tail'] if e['tail'] else 'known body, or an answer missing: '+'; '.join(e['body'][:3]) if e['body'] else 'within 45 arcsec of one of the eight stars of DISCLOSURE.md' if float(e['eight'].split()[-2])<=45 else 'second image of a bright star not excluded') if e['other'] else 'stays','| second image:',*e['second'],'|',e['eight'],'| asteroids, comets, planets named (20 arcmin):',e['near'][:4],[round(d) for d in e['shown']][:6],*(['| number for tails (information only), plates A and B:',*[' '.join(f'{a} {z[a]:.2f}' for a in('stack','line') if a in z) or 'none' for z in R[k].get('tail',[])]] if TN else []))
    for k in n:
        for w in('never','once'):
            for m in T[k][w]: r=info[k]; q=seal.get(H+f'plates/{r.A}.bin',KR); print('  survivor',w.upper(),k,r.A,r.B,r.site1,'/',r.site2,'place',*np.round(inv(q['u'][m[0]]),4),'magnitude',round(float(q['G'][m[0]]),1),'nights',m[2:])
    if any(T[k]['never'] for k in n):          # rules, part 2 point 3 and part 8: said with every survivor, never left out
        import csv; f=os.path.dirname(os.path.abspath(__file__))+'/records/dates_pairs_v2.csv'; DV={r['name']:r for r in csv.DictReader(open(f))} if os.path.exists(f) else {}
        for k in n:
            if T[k]['never']: d=DV.get(k); print('  date of',k,'JD %.4f'%R[k]['jd'],'| date rule:',f"{d['verdict']} (plate A {d['day_A']}, plate B {d['day_B']})" if d else 'no record','| \"ok\" means no contradiction in the numbering, not a proven date')
        print('  A body of the solar system on a night that is dated wrong by more than a day is not excluded.\n  In early practice small squares of other plates were asked for that we can no longer list; a survivor inside such a square on one of its own plates cannot count for found (DISCLOSURE.md).')
    for w,v in (g('view_viewers') or {}).items(): print(f"  viewer {'one' if w=='f' else 'two'}: said yes to {sum(v['ordinary'])} of {len(v['ordinary'])} ordinary spots; same answer for {sum(v['twice'])} of {len(v['twice'])} pictures shown twice")
    if N>1:
        cam=[{''.join(c for c in p if c.isalpha()) for p in(info[k].A,info[k].B)} for k in n if T[k]['never']]; st=[info[k].site1.split(', ')[-1] for k in n if T[k]['never']]
        if set.intersection(*cam): print('  WARNING: all survivors share the camera',set.intersection(*cam))
        if len(set(st))==1: print('  WARNING: all survivors come from one site',st[0])
    out='INCONCLUSIVE' if (NOLIM or EARLY) and out=='LIMIT' else out; print('  OUTCOME:',out,'(NOT FINAL: the hidden test is not done, so no limit is stated)' if EARLY else '')
    if True:                      # the limit is printed for every outcome
        for i,b in enumerate(BS): m=min(ELOW['S'][i],ELOW['U'][i],ELOW['F'][i]); print(f"    slope {b}: a third of the marks real is {'not stated: the hidden test is not done' if EARLY else 'not stated: no limit' if NOLIM else 'RULED OUT' if m>=ul else 'not ruled out'} (star copies, round and sharp flashes; smallest X5 {m:.3g}, needed {ul:.2f})")
