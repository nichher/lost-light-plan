"""overlap.py LIST.csv HEIDELBERG.csv ROOTS.txt : is any plate of the plan named in the files of our other searches? Reads text files under the folders in ROOTS.txt (one a line), prints counts and file names; names in lists are no proof that a plate was opened, a hit must be looked at"""
import re,os,csv,sys
P={r[k]:r['name'] for r in csv.DictReader(open(sys.argv[1])) for k in 'AB'}
hb={x for r in csv.reader(open(sys.argv[2])) for x in r if re.fullmatch(r'B\d+[a-z]',x)}
rx=re.compile(r'(?<![A-Za-z0-9])(?:[a-z]{1,4}\d{5}|B\d{4,5}[ab])(?![A-Za-z0-9])'); hits={}; n=0
roots=[l.strip() for l in open(sys.argv[3])]
for root in roots:
    for d,ds,fs in (os.walk(root) if os.path.isdir(root) else [(os.path.dirname(root),[],[os.path.basename(root)])]):
        ds[:]=[x for x in ds if x not in('.git','__pycache__','node_modules')]
        for f in fs:
            p=os.path.join(d,f)
            if '/contest/' in p or not os.path.isfile(p) or os.path.getsize(p)>30e6 or f.endswith(('.fz','.fits','.npy','.png','.jpg','.npz','.bin','.whl','.so','.tif')): continue
            n+=1; t=open(p,'rb').read().decode('latin1')+' '+f; w=set(rx.findall(t)); s={x for x in w if x in P}; b=w&hb
            if s or b: hits[p]=(len(s),len(b),sorted(s)[:4])
print(n,'files,',len(P),'plates, heidelberg list',len(hb))
for p,s in sorted(hits.items()): print(*s,p)
