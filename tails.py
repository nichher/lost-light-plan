"""tails.py : one last question for every true survivor that would count for "found": does a straight faint line run from a brighter star to or through this place, on either plate? Why: a telescope that stops following the sky while the shutter is open draws a faint tail from every bright star (ka02572). Two cameras on ONE mount then draw the same tails at the same places. A piece of a tail would match at the true place and in no shift, so the error share does not cover it; the check for second images reaches only 10 arcmin.
  tails.py LIST fetch    after jackets.csv is filled: asks for the scans of the two plates again, one at a time, cuts a square of 1 degree around the place, deletes the scan. HP_HOME/tails/*.png and tails.csv with empty answers. Prints no places
     A picture: left the scan as it is, right the same, smoothed. The place is the middle, between four short marks.
  Then somebody answers in tails.csv, column line: yes / no / unclear. A line through the place counts also if the star it comes from lies outside the picture. UNCLEAR COUNTS AS YES. Yes on one plate is enough: the survivor cannot count for "found". It stays in the limit. The answer can only work against us.
  read(HP_HOME) and state() are used by summary.py"""
import csv,os,sys,numpy as np
COL=['pair','a','b','plate','picture','line','remark']; SIDE=1.          # degrees
def read(H):
    """{(pair, a, b): [(plate, answer)]}; an empty or unknown answer stops"""
    f=H+'tails.csv'
    if not os.path.exists(f): return None
    o={}
    for r in csv.DictReader(open(f)):
        v=r['line'].strip().lower()
        if v not in('yes','no','unclear'): sys.exit(f"tails.csv: no valid answer for {r['plate']}")
        o.setdefault((r['pair'],int(r['a']),int(r['b'])),[]).append((r['plate'],v))
    return o
def state(J,k,e):
    """'' = no line on both plates; 'not read'; else the reason why it cannot count"""
    v=(J or {}).get((k,e['a'],e['b']),[])
    if len({p for p,_ in v})<2: return 'not read'
    return next((f"a faint line from a brighter star at this place on {p}"+(' (unclear, counted as yes)' if x=='unclear' else '') for p,x in v if x!='no'),'')
def picture(h,x,y,px):
    """h: opened scan (or array); x, y: the place in pixels; px: arcsec per pixel -> picture, two squares side by side. What lies off the scan is black"""
    from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter
    ny,nx=h.shape; c,d=int(round(x)),int(round(y)); R=int(np.ceil(SIDE*1800/px)); a=np.full((2*R+1,2*R+1),np.nan); x0,x1,y0,y1=max(c-R,0),min(c+R+1,nx),max(d-R,0),min(d+R+1,ny); a[y0-d+R:y1-d+R,x0-c+R:x1-c+R]=np.asarray(getattr(h,'section',h)[y0:y1,x0:x1]).astype(float); m=np.isfinite(a)&(a>0);
    if m.mean()<.02: raise ValueError('the place is not on this scan')
    b=np.where(m,a,np.median(a[m])); k=max(1,int(round(720/len(a)))); S=[]
    for z in(b,gaussian_filter(b,1.8)):
        t=np.median(z[m]); u=1.48*np.median(abs(z[m]-t))+1e-9; z=z-gaussian_filter(np.clip(z,t-3*u,t+3*u),len(a)/8); q=np.median(z[m]); s=1.48*np.median(abs(z[m]-q))+1e-9; z=np.where(m,np.clip((z-q+2*s)/(10*s),0,1)*255,0).astype(np.uint8); S.append(Image.fromarray(z).resize((len(a)*k,)*2,Image.NEAREST))
    w=S[0].width; o=Image.new('L',(2*w+12,w),90); [o.paste(s,(i*(w+12),0)) for i,s in enumerate(S)]; D=ImageDraw.Draw(o); g=max(12,round(70/px)*k)
    for i in(0,1):
        u,v=i*(w+12)+w/2,w/2
        for ex,ey in((1,1),(1,-1),(-1,1),(-1,-1)): D.line((u+ex*g,v+ey*g,u+ex*(g+14),v+ey*(g+14)),fill=255,width=2)          # slanting marks, so that they do not look like part of a line along the rows
    return o
def wanted(L,X,J):
    """survivors that would still count after all nights, asteroids, second images and jackets"""
    import jackets; return [(k,e) for k,v in X.items() for e in v if not(e['leaves'] or e['few'] or e['other']) and not jackets.state(J,k,e)]
if __name__=='__main__':
    if os.environ.get('REAL')!='yes': sys.exit('DRY: nothing started, nothing fetched. This would work on the survivors of '+sys.argv[1]+'. To run it, set REAL=yes by hand')
    import seal,dl,jackets; from astropy.io import fits
    H=os.environ['HP_HOME']; K=seal.key(os.environ['HP_KEYS'],'result.key'); L={r['name']:r for r in csv.DictReader(open(sys.argv[1]))}; X=seal.get(H+'extra.bin',K); J=jackets.read(H); D=H+'tails/'; T=os.environ['HP_TMP'].rstrip('/')+'/'; os.makedirs(D,mode=0o700,exist_ok=True); os.makedirs(T,exist_ok=True)
    if os.path.exists(H+'tails.csv'): sys.exit('tails.csv is there already')
    if any('not read' in jackets.state(J,k,e) for k,v in X.items() for e in v if not(e['leaves'] or e['few'] or e['other'])): sys.exit('read the jackets first (jackets.py)')
    W=wanted(L,X,J); need={}; rows=[]
    for k,e in W: need.setdefault(L[k]['A'],[]).append((k,e,'a')); need.setdefault(L[k]['B'],[]).append((k,e,'b'))
    for p,Z in need.items():
        P=seal.get(H+f'plates/{p}.bin',K); dl.fetch(p)
        with fits.open(T+p+'.fits.fz') as h:
            for k,e,s in Z: f=f"{k}_{e['a']}_{e['b']}_{p}.png"; picture(h[1],*P['xy'][e[s]],P['px']).save(D+f); rows.append([k,e['a'],e['b'],p,f,'',''])
        [os.remove(T+p+x) for x in('.fits.fz','.json') if os.path.exists(T+p+x)]
    with open(H+'tails.csv','w',newline='') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(COL); w.writerows(sorted(rows))
    print('survivors to look at',len(W),'; pictures',len(rows))
