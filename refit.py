"""refit.py : our own sky position of every plate, in a form others can use. The run writes refit/PLATE.bin, SEALED like all results until N is fixed. It holds nothing about spots without a listed star, matches, planted flashes or shifts: only listed stars go in.
  refit.py export FOLDER    after the contest results are posted: opens them all -> FOLDER/plates.csv (one line per plate) and FOLDER/PLATE.json (map). Refuses while N is not fixed or the file RESULTS_POSTED is missing"""
import sys,os,json,numpy as np
AS=np.degrees(1)*3600; CELL=16
def make(P,meta):
    """map: for a grid of 16 x 16 cells the pixel of the cell middle (full scan, x right, y down, counted from 0), the refitted J2000 position there, our offset from the archive position (arcsec east, north), scatter of the listed stars in the cell and their number"""
    from pair import uv,inv
    s,u,u0=P['s'],P['u'],P['u0']; good=P['mt']&~P['ex']&P['reg']; ny,nx=P['shape']; ix=np.minimum((s[:,0]/nx*CELL).astype(int),CELL-1); iy=np.minimum((s[:,1]/ny*CELL).astype(int),CELL-1); star=P['gu'][P['ng']]; rows=[]
    for a in range(CELL):
        for b in range(CELL):
            k=np.flatnonzero(good&(ix==a)&(iy==b)); x,y=(a+.5)*nx/CELL,(b+.5)*ny/CELL
            if len(k)<8: rows.append(dict(x=round(x,1),y=round(y,1),stars=len(k),works=False)); continue
            c=star[k].mean(0); c/=np.linalg.norm(c); r,_=inv(c); e=np.array([-np.sin(np.radians(r)),np.cos(np.radians(r)),0]); n=np.cross(c,e); A=np.c_[s[k,0]-x,s[k,1]-y,np.ones(len(k))]; f=lambda v:np.linalg.lstsq(A,np.c_[v@e,v@n],rcond=None)[0]; o,o0=f(star[k]),f(u0[k]); res=np.hypot(*(np.c_[star[k]@e,star[k]@n]-A@o).T)*AS; p=c+o[2,0]*e+o[2,1]*n; p/=np.linalg.norm(p); ra,de=inv(p)
            rows.append(dict(x=round(x,1),y=round(y,1),ra=round(float(ra),6),dec=round(float(de),6),offset_east=round(float((o[2,0]-o0[2,0])*AS),1),offset_north=round(float((o[2,1]-o0[2,1])*AS),1),scatter=round(float(np.median(res)),2),stars=len(k),works=True))
    M={k:v for k,v in (meta or {}).items() if k!='astrometry' and len(json.dumps(v,default=str))<3000}; a=(meta or {}).get('astrometry') or {}; M['astrometry']={k:v for k,v in a.items() if len(json.dumps(v,default=str))<400}
    w=[r for r in rows if r['works']]; q=lambda v,p:round(float(np.percentile(v,p)),1) if len(v) else None; off=[np.hypot(r['offset_east'],r['offset_north']) for r in w]
    return dict(plate=P['pid'],status='ok' if w else 'failed',reason='' if w else 'no part of the plate agrees with the star list',archive_record=M,scan_pixels=[int(nx),int(ny)],arcsec_per_pixel=round(float(P['px']),3),tiles_solved_of_144=int(P['tiles']),tiles_solved_at_archive_position=int(P['first_tiles']),second_start=P['second'],share_that_works=round(float(P['reg'][~P['ex']].mean()),3),scatter_against_Gaia_arcsec=dict(half=round(float(P['res'][0]),1),ninety_percent=round(float(P['res'][1]),1)) if np.isfinite(P['res']).all() else None,offset_from_archive_arcsec=dict(half=q(off,50),largest=q(off,100)),epoch_of_star_positions='year of the plate, Gaia DR3',map=rows)
def failed(pid,why,meta=None): return dict(plate=pid,status='failed',reason=why,archive_record={k:v for k,v in (meta or {}).items() if k!='astrometry' and len(json.dumps(v,default=str))<3000},map=[])
def export(H,KR,out):
    import csv,seal,glob
    if not os.path.exists(H+'N_fixed.txt') or not os.path.exists(H+'RESULTS_POSTED'): sys.exit('only after N is fixed and the contest results are posted (file RESULTS_POSTED, made by a person)')
    os.makedirs(out,exist_ok=True); w=[]
    for f in sorted(glob.glob(H+'refit/*.bin')):
        d=seal.get(f,KR); json.dump(d,open(f"{out}/{d['plate']}.json",'w'),default=str); w.append(dict(plate=d['plate'],status=d['status'],reason=d['reason'],share_that_works=d.get('share_that_works'),tiles_solved=d.get('tiles_solved_of_144'),tiles_at_archive_position=d.get('tiles_solved_at_archive_position'),second_start=json.dumps(d.get('second_start') or ''),scatter_half=(d.get('scatter_against_Gaia_arcsec') or {}).get('half'),offset_half=(d.get('offset_from_archive_arcsec') or {}).get('half'),offset_largest=(d.get('offset_from_archive_arcsec') or {}).get('largest')))
    c=csv.DictWriter(open(out+'/plates.csv','w'),w[0].keys(),lineterminator='\n'); c.writeheader(); c.writerows(w); print(len(w),'plates written to',out)
if __name__=='__main__':
    import seal; H=os.environ['HP_HOME']; export(H,seal.key(os.environ['HP_KEYS'],'result.key'),sys.argv[2]) if sys.argv[1:2]==['export'] else sys.exit(__doc__)
