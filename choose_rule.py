"""choose_rule.py LIST.csv : expected finds of round (U) and sharp (F) flashes for the four match rules, relative to star copies under the old rule. Uses open planted flashes and shifted matches only; true matches are not read."""
import sys,seal,core; from core import *
k=seal.key(os.environ['HP_KEYS'],'result.key'); L=pd.read_csv(sys.argv[1]); RR=[('fixed',1.),('fixed',1.5),('fixed',2.),('adaptive',1.)]; PAL=20.0-2.5*np.log10(47.5*60); o={}
B=(.16,.30,.43,.60); 
for n in L.name:
    R=seal.get(H+f'res/{n}.bin',k); X,Y=[seal.get(H+f"plates/{R[p]}.bin",k) for p in 'AB']; sh=.2+2.5*np.log10(np.nanmax(R['dur'])*60)
    for s in 'SMUF':
        E=[e for e in R['open'] if e['shape']==s and e['tried']]; m=np.array([e['mag'] for e in E])
        for r in RR:
            core.RULE=r; g=np.array([e['stage']>=4 and e['auto'] and bool(agree(X,Y,e['u'],e['v'],R['bv'],R['q'])) for e in E],float)
            for b in B: o[n,s,r,b]=R['area']*R['ov']/60*(R['lim']+.5-8)*float((b*np.log(10)*10**(-b*(PAL-(m-sh)))*g).mean())
f=lambda s,r,b:sum(o[n,s,r,b] for n in L.name)
print('expected finds relative to star copies with the 15 arcsec rule (model images scaled down by S/M):')
for r in RR:
    print(r[0],r[1],{b:{s:round(f(s,r,b)*(min(1,f('S',r,b)/f('M',r,b)) if s in 'UF' else 1)/f('S',RR[0],b),2) for s in 'SUF'} for b in B},' without that scaling, b 0.43:',{s:round(f(s,r,.43)/f('S',RR[0],.43),2) for s in 'UF'})
