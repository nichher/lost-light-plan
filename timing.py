"""timing.py NAME : processor seconds of each part of one pair (a USED pair), measured inside the real program. Download and disk apart"""
import sys,os,time,json,csv,functools; name=sys.argv[1]; LISTF=sys.argv[2] if len(sys.argv)>2 else 'ten.csv'
import search as S,core,ext,pair,dl,narrow,guard,seal,refit; import pandas as pd
r=next(x for x in pd.read_csv(LISTF,dtype={'obs':str}).itertuples(index=False) if x.name==name); CL=guard.closed(); assert all(CL.get(p) not in('new','never') for p in(r.A,r.B))
T={}; stack=[]
def wrap(mod,f,lab):
    g=getattr(mod,f)
    @functools.wraps(g)
    def h(*a,**k):
        c0,w0=time.process_time(),time.time(); stack.append([0.,0.])
        try: return g(*a,**k)
        finally:
            c,w=time.process_time()-c0,time.time()-w0; ic,iw=stack.pop(); t=T.setdefault(lab,[0.,0.,0]); t[0]+=c-ic; t[1]+=w-iw; t[2]+=1
            if stack: stack[-1][0]+=c; stack[-1][1]+=w
    setattr(mod,f,h)
wrap(S,'fetch','1 download'); wrap(S.ext,'run','2 unpack the scan + find the marks'); wrap(S,'loadplate','3 sky position (star list match, refit)'); wrap(S.gaiaall,'need','0 star lists'); wrap(S,'gaia','0 star lists'); wrap(S.listcheck,'lists','0 star lists'); wrap(S.listcheck,'field','0 star lists')
wrap(S,'prep','4 star images and motion (for planted flashes)'); wrap(S,'inject','5 plant 550 flashes and find them again'); wrap(S,'finish','6 brightness scale'); wrap(S,'record','7 candidate lists and pictures'); wrap(S,'match','8 matching, true + 999 shifts'); wrap(S.Checks,'judge','9 checks'); wrap(S,'open_share','10 open share W'); wrap(S.refit,'make','11 position map for sharing'); wrap(S.seal,'put','12 sealing')
os.makedirs(S.H+'src',exist_ok=True); [os.makedirs(S.H+d,exist_ok=True) for d in('res','plates','refit')]; c,w=time.process_time(),time.time(); wrap(S,'one','13 the rest'); S.one(r); size=sum(os.path.getsize(S.D+p+'.fits.fz') for p in(r.A,r.B)); tc,tw=time.process_time()-c,time.time()-w; S.clean(r)
print(f'\n{name}: {size/1e6:.0f} MB, processor {tc:.0f} s, clock {tw:.0f} s')
for l,(a,b,n) in sorted(T.items(),key=lambda z:int(z[0].split()[0])): print(f'  {l:52s} processor {a:6.1f} s  clock {b:6.1f} s  calls {n}')
