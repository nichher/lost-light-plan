"""test_skypos.py : what happens to a plate whose archive sky position is wrong? Star tables of USED plates (all measured spots of the saved practice records, their real positions and brightness) get wrong positions on purpose, then run through the program's own sky solution (pair.refine) against the Gaia list
of the place where the record SAYS the plate is. No network, no picture. For each case: solved tiles, share of the plate where the solution works, depth, usable (depth above 8 and some usable area), and how far the spots end up from their true places"""
import os,sys,numpy as np,seal,pair; from core import *
k=seal.key(os.environ['HP_KEYS'],'result.key'); PXQ={}
pair.qscale=lambda pid: PXQ[pid]
def table(R,p):
    P=seal.get(H+f'plates/{R[p]}.bin',k); u=P['allu'].astype(float); u/=np.linalg.norm(u,axis=1,keepdims=True); G=P['allG'].astype(float); c=u.mean(0); c/=np.linalg.norm(c); r,d=inv(c); e=np.array([-np.sin(np.radians(r)),np.cos(np.radians(r)),0]); n=np.cross(c,e); t=u@c; g=t>np.cos(np.radians(40)); u,G,t=u[g],G[g],t[g]; px=P['px']
    x=-(u@e)/t*AS/px; y=(u@n)/t*AS/px; x-=x.min()-300; y-=y.min()-300; m=len(u); s=np.zeros((m,11),np.float32); s[:,0]=x; s[:,1]=y; s[:,2]=10**(-.4*(G-22)); s[:,3]=s[:,2]/20; s[:,4]=s[:,5]=2.; s[:,6]=20; s[:,8]=50.; s[:,9]=2.5; q=max(1.,px/6.33); return R[p],u,s,(int(y.max())+300,int(x.max())+300),(q,px),c,e,n
def rot(axis,deg): a=np.radians(deg); K_=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]]); return np.eye(3)+np.sin(a)*K_+(1-np.cos(a))*K_@K_
CASES=[('as it is',lambda u,c,e,n:u)]+[(f'shifted {a}',lambda u,c,e,n,v=v:u@rot(n,v).T) for a,v in(('3 arcmin',.05),('10 arcmin',1/6),('14 arcmin',14/60),('30 arcmin',.5),('2 degrees',2.),('4 degrees',4.),('20 degrees',20.))]+[(f'turned by {v} deg',lambda u,c,e,n,v=v:u@rot(c,v).T) for v in(.5,2,10,90,180)]+[('mirror image',lambda u,c,e,n:u-2*(u@e)[:,None]*e),('scale 1% wrong',lambda u,c,e,n:(lambda w:w/np.linalg.norm(w,axis=1,keepdims=True))(c+(u/(u@c)[:,None]-c)*1.01)),('scale 4% wrong',lambda u,c,e,n:(lambda w:w/np.linalg.norm(w,axis=1,keepdims=True))(c+(u/(u@c)[:,None]-c)*1.04)),('shift 2, turn 30, mirror',lambda u,c,e,n:((u-2*(u@e)[:,None]*e)@rot(c,30).T)@rot(n,2.).T),('scale 5% wrong',lambda u,c,e,n:(lambda w:w/np.linalg.norm(w,axis=1,keepdims=True))(c+(u/(u@c)[:,None]-c)*1.05)),
  ('half of the plate off by 30 arcmin',lambda u,c,e,n:np.where(((u@e)>0)[:,None],u@rot(n,.5).T,u)),('half of the plate off by 5 arcmin',lambda u,c,e,n:np.where(((u@e)>0)[:,None],u@rot(n,5/60).T,u))]
os.makedirs(H+'src',exist_ok=True); bad=0
ONLY=sys.argv[1:]
for name,p in(('T081','A'),('T073','B'),('T111','A'),('T074','B')):
    if ONLY and name not in ONLY: continue
    R=seal.get(H+f'res/{name}.bin',k); pid,u,s,shape,PXQ[R[p]],c,e,n=table(R,p); yr=2000+(R['jd']-2451545)/365.25; deep=seal.get(H+f'plates/{pid}.bin',k)['depth']>=11.7
    try: g=gaia(R['ra'],R['de'],R['rad'],yr,deep)
    except FileNotFoundError: print(name,'star list not on disk'); continue
    print(f"\n{name} plate {pid}, {len(u)} spots, {PXQ[pid][1]:.1f} arcsec per pixel, star list {'long' if deep else 'short'} ({len(g)} stars)")
    for lab,f in CASES:
        w=f(u,c,e,n); ra,de=inv(w); np.savez(H+f'src/{pid}.npz',s=s,ra=ra,de=de,shape=shape,rot=0); P=pair.refine(pid,g); reg=P['reg']; used_=P['second'].get('second_start',''); score=P['second'].get('score',''); off=np.linalg.norm(P['u']-u,axis=1)*AS; ok=reg if reg.any() else np.zeros(len(u),bool); r=15*PXQ[pid][0]; dep=P['depth']; use=dep==dep and min(dep,P['GM']-1.2)>8 and ok.any(); wrong=float((off[ok]>2*r).mean()) if ok.any() else 0.
        danger=use and ok.mean()*wrong>.02; bad+=danger; print(f"  {lab:36s} tiles {P['tiles']:3d}  works on {ok.mean():.2f} of the spots  depth {dep:5.2f}  spots with a listed star {P['mt'].mean():.2f}  {'USED' if use else 'NOT USED':8s} true-place error inside the working part: middle {np.median(off[ok]) if ok.any() else np.nan:5.1f} arcsec, off by more than {2*r:.0f}: {wrong:.3f} {('second start '+used_+' '+str(score)) if used_ else ''} {'<-- WRONG PLACE ACCEPTED' if danger else ''}",flush=True)
    # the record names the wrong field: the star list is of a place 25 degrees away or of another used pair's field. Nothing may fit
    for other in('T186','T085','T202'):
        if other==name: continue
        O=seal.get(H+f'res/{other}.bin',k)
        try: go=gaia(O['ra'],O['de'],O['rad'],yr,False)
        except FileNotFoundError: continue
        if uv(O['ra'],O['de'])@uv(R['ra'],R['de'])>np.cos(np.radians(R['rad']+O['rad'])): continue
        ra,de=inv(u); np.savez(H+f'src/{pid}.npz',s=s,ra=ra,de=de,shape=shape,rot=0); P=pair.refine(pid,go); print(f"  star list of the field of {other}: tiles {P['tiles']}, second start {P['second']}, {'USED <-- WRONG' if P['tiles']>=12 else 'NOT USED'}",flush=True); bad+=P['tiles']>=12
    os.remove(H+f'src/{pid}.npz')
print('cases in which more than 2% of the plate was used at a wrong place:',bad)
