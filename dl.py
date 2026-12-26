"""dl.py PLATE [BIN] -> /dev/shm/hp/PLATE.fits.fz + PLATE.json (metadata). Public DASCH service, no key."""
import json,urllib.request,urllib.error,time,sys,os,shutil,polite
def pkg(pid,b=1):
    from guard import allowed; allowed(pid)
    r=urllib.request.Request("https://api.starglass.cfa.harvard.edu/public/dasch/dr7/mosaic_package",data=json.dumps(dict(plate_id=pid,binning=b)).encode(),headers={"Content-Type":"application/json","Accept":"application/json","User-Agent":"plate-pair-study/0.1"})
    for k in range(5):
        try:
            d=json.loads(polite.get(r,60))
            if 'baseFitsUrl' in d: return d
            raise RuntimeError(str(d)[:200])
        except Exception as e:
            print(pid,'pkg retry',repr(e)[:200],flush=True); time.sleep(20*(k+1))
    raise SystemExit('no package for '+pid)
def link(pid,b):
    from guard import allowed; allowed(pid)
    """documented public endpoint GET /plates/p/{id}/mosaic (the package endpoint sometimes returns links that are already expired)"""
    q=urllib.request.Request(f'https://api.starglass.cfa.harvard.edu/public/plates/p/{pid}/mosaic?bin_factor={b:02d}',headers={'User-Agent':'plate-pair-study/0.1','Accept':'application/json'})
    d=json.loads(polite.get(q,60)); return d['presigned_link'],d['object_size']
from guard import allowed
def fetch(pid,b=1,out=os.environ.get('HP_TMP','/dev/shm/hp').rstrip('/')):
    allowed(pid); fn=f'{out}/{pid}.fits.fz'
    if os.path.exists(fn): return fn
    for k in range(4):
        d=pkg(pid,b); d.pop('baseFitsUrl'); json.dump(d,open(f'{out}/{pid}.json','w')); t=time.time()
        try:
            url,size=link(pid,b)
            if size!=d['baseFitsSize']: raise RuntimeError(f'two services disagree on size {size} {d["baseFitsSize"]}')
            with open(fn+'.part','wb') as f: polite.get(urllib.request.Request(url,headers={'User-Agent':'plate-pair-study/0.1'}),60,lambda x: shutil.copyfileobj(x,f,1<<20))
            n=os.path.getsize(fn+'.part')
            if n!=d['baseFitsSize']: raise RuntimeError(f'size {n} != {d["baseFitsSize"]}')
            os.replace(fn+'.part',fn); print(pid,round(n/1e6),'MB',round(time.time()-t),'s',flush=True); return fn
        except Exception as e: print(pid,'dl retry',repr(e)[:200],flush=True); time.sleep(300 if '403' in repr(e) else 10*(k+1))   # the service may repeat an expired link for a while
    raise SystemExit('download failed '+pid)
def once(pid,out):
    """for run.py: one try. Raises run.Broken (wrong size, does not open), run.Missing (no scan), or the network error itself; polite.Busy after repeated 429. -> size"""
    import sys; R=sys.modules.get('__main__') if hasattr(sys.modules.get('__main__'),'Broken') else __import__('run'); allowed(pid); fn=f'{out}/{pid}.fits.fz'
    q=urllib.request.Request("https://api.starglass.cfa.harvard.edu/public/dasch/dr7/mosaic_package",data=json.dumps(dict(plate_id=pid,binning=1)).encode(),headers={"Content-Type":"application/json","Accept":"application/json","User-Agent":"plate-pair-study/0.1"})
    try: d=json.loads(polite.get(q,60)); url,size=link(pid,1)
    except urllib.error.HTTPError as e:
        if e.code in(400,404,410): raise R.Missing(str(e.code))
        raise
    if 'baseFitsUrl' not in d: raise R.Missing('no scan')
    d.pop('baseFitsUrl'); json.dump(d,open(f'{out}/{pid}.json','w'))
    with open(fn+'.part','wb') as f: polite.get(urllib.request.Request(url,headers={'User-Agent':'plate-pair-study/0.1'}),60,lambda x: shutil.copyfileobj(x,f,1<<20))
    n=os.path.getsize(fn+'.part')
    if n!=d['baseFitsSize'] or n!=size: raise R.Broken(f'size {n}')
    from astropy.io import fits
    try:
        with fits.open(fn+'.part') as h: ny,nx=h[1].shape; h[1].section[ny//2:ny//2+2]; h[1].section[ny-2:ny]
    except Exception as e: raise R.Broken(repr(e)[:80])
    os.replace(fn+'.part',fn); return n
if __name__=='__main__': fetch(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 1)
