"""Star lists must be whole. gaia_counts.csv: number of Gaia DR3 stars per slice from separate COUNT(*) queries. listcheck.py [FOLDER] checks every stored list (default HP_GAIA and HP_GAIA+'2') and
reports lists of exactly 50,000 rows; exit code 1 if any list is wrong."""
import os,sys,csv,glob,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))+'/'; C={int(r['k']):(int(r['bright']),int(r['deep'])) for r in csv.DictReader(open(HERE+'gaia_counts.csv'))}
MAG={}
for r in csv.DictReader(open(HERE+'gaia_counts_mag.csv')): MAG[int(r['k']),int(float(r['b']))]=int(r['n'])
TOL=(0,3)      # the long list is cut by sky cell; a star or two on a border may go to the neighbour cell
def magcheck(f,k,d):
    """every half magnitude of a list against the separate count; the half magnitude that is cut by the border at 13.2 is compared as a whole number only through the total"""
    a=np.load(f,mmap_mode='r'); g=np.asarray(a['g'],float)/(1000. if d else 1.); n=np.bincount(np.floor(g*2+1e-6).astype(int),minlength=31)
    for b in(range(0,26) if d==0 else range(27,29)):
        w=MAG.get((k,b),0)
        if abs(int(n[b])-w)>3+.002*w: return f'star list {f}: magnitude {b/2}-{b/2+.5}: {n[b]} stars, Gaia counts {w}'
    return ''
def faint_end(g,depth,GM):
    """the list must go on getting richer up to its end, and must end at least 1.2 magnitudes below the depth in use (the depth is capped to make this true)"""
    a,b=((g['g']>=GM-1)&(g['g']<GM-.5)).sum(),((g['g']>=GM-.5)&(g['g']<GM)).sum()
    if b<a: raise RuntimeError(f'star list gets poorer towards its faint end: {a} then {b}')
    if depth>GM-1.2+1e-6: raise RuntimeError('star list ends too close to the depth of the plate')
def lists(P,ks,deep=False):
    for k in ks:
        for d in((0,1) if deep else (0,)):
            f=f"{P.rstrip('/')}{'2' if d else ''}/{k:03d}.npy"; n=len(np.load(f,mmap_mode='r'))
            if abs(n-C[k][d])>TOL[d]: raise RuntimeError(f'star list {f}: {n} stars, Gaia counts {C[k][d]}')
            w=magcheck(f,k,d)
            if w: raise RuntimeError(w)
def field(g,ra,de,rad,least=8):
    """every part of the field (cells of 3.4 square degrees) must hold catalogue stars"""
    from astropy_healpix import HEALPix; import astropy.units as u
    hp=HEALPix(nside=32,order='nested'); n=np.bincount(hp.lonlat_to_healpix(g['ra']*u.deg,g['de']*u.deg),minlength=hp.npix); c=hp.cone_search_lonlat(ra*u.deg,de*u.deg,max(rad-3,.5)*u.deg); lo,la=hp.healpix_to_lonlat(c); from pair import uv
    c=c[uv(lo.deg,la.deg)@uv(ra,de)>np.cos(np.radians(max(rad-3,.5)))]
    if len(c) and n[c].min()<least: raise RuntimeError(f'part of the field has no catalogue stars ({(n[c]<least).sum()} of {len(c)} cells)')
    return int(n[c].min()) if len(c) else -1
if __name__=='__main__':
    P=(sys.argv[1] if len(sys.argv)>1 else os.environ['HP_GAIA']).rstrip('/'); bad=0
    for d,p in((0,P),(1,P+'2')):
        F=sorted(glob.glob(p+'/[0-9][0-9][0-9].npy')); fifty=0
        for f in F: n=len(np.load(f,mmap_mode='r')); fifty+=n==50000; w=C[int(f[-7:-4])][d]; e=abs(n-w)>TOL[d]; m=magcheck(f,int(f[-7:-4]),d); bad+=e or bool(m); e and print('WRONG',f,n,'stars, should be',w); m and print('WRONG',m)
        print(f'{p}: {len(F)} lists checked, {fifty} of exactly 50,000 rows')
    sys.exit(bad>0)
