"""test_refit.py : the shared map, on a used plate whose archive position is spoiled (shift 2 degrees, turn 30, mirror). The map must give the true sky position at the middle of each cell"""
import sys,os,json,numpy as np; sys.argv=['x']; src=open('test_skypos.py').read(); src=src[:src.index("os.makedirs(H+'src'")]; exec(src); import refit
R=seal.get(H+'res/T186.bin',k); pid,u,s,shape,PXQ[R['A']],c,e,n=table(R,'A'); g=gaia(R['ra'],R['de'],R['rad'],2000+(R['jd']-2451545)/365.25,True); os.makedirs(H+'src',exist_ok=True)
for lab,w in(('archive position right',u),('archive position spoiled',((u-2*(u@e)[:,None]*e)@rot(c,30).T)@rot(n,2.).T)):
    ra,de=inv(w); np.savez(H+f'src/{pid}.npz',s=s,ra=ra,de=de,shape=shape,rot=0); P=pair.refine(pid,g); P['pid']=pid; d=refit.make(P,dict(scanNumber=1,astrometry=dict(b01HeaderGz='x'*500,nSolutions=1))); m=[r for r in d['map'] if r['works']]; px=PXQ[pid][1]
    T=cKDTree(s[:,:2]); er=[]
    for r in m:
        i=T.query((r['x'],r['y']),12)[1]; A=np.c_[s[i,0]-r['x'],s[i,1]-r['y'],np.ones(12)]; t=np.linalg.lstsq(A,u[i],rcond=None)[0][2]; t/=np.linalg.norm(t); er.append(np.linalg.norm(t-uv(r['ra'],r['dec']))*AS)
    print(lab,{a:b for a,b in d.items() if a not in('map','archive_record')}); print('   cells',len(m),'of 256; map against true place: middle %.1f, largest %.1f arcsec'%(np.median(er),max(er)),' offset map says middle %.0f arcsec'%d['offset_from_archive_arcsec']['half']); assert np.percentile(er,95)<15; assert 'b01HeaderGz' not in json.dumps(d)
os.remove(H+f'src/{pid}.npz'); txt=json.dumps(d).lower(); assert not any(x in txt for x in('match','flash','unlisted','candidate')); print('ALL OK')
