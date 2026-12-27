"""mknights.py EXP.sqlite HITSDIR GEOMETRY.csv : frozen table of plates that may serve as other nights (plate records only). One exposure on the plate, scanned with a sky solution, 1935 to 3 Oct 1957, archive limit 10.5 or fainter.
Left out: plates of T001 to T240, controls, the 48 extra New Mexico pairs. Plates of the 600 (and, since 24 December, of the whole list of 2,100) are left out too: they are used from our own scans."""
import os
import sys,sqlite3,glob,numpy as np,pandas as pd
c=sqlite3.connect(sys.argv[1]); e=pd.read_sql("select * from e",c); e['pid']=e.series+e.num.astype(str).str.zfill(5); one=e.groupby('pid').size(); G=pd.read_csv(sys.argv[3]).set_index('series')
lim=np.zeros(e.id.max()+1); n=lim.copy()
for f in glob.glob(sys.argv[2]+'/*.npz'):
    z=np.load(f); m=z['m'][:,2]/100; ok=m>0; np.add.at(lim,z['id'][ok],m[ok]); np.add.at(n,z['id'][ok],1)
e['lim']=(lim/np.maximum(n,1))[e.id]; e=e[(e.wcs=='imwcs')&(e.lim>=10.5)&(e.pid.map(one)==1)&e.series.isin(G.index)&(e.sol>=0)].copy(); e['jd']=(pd.to_datetime(e.date.str.rstrip('Z').str.replace(':60.0',':59.9'),format='ISO8601',errors='coerce')-pd.Timestamp('2000-01-01T12:00')).dt.total_seconds()/86400+2451545
S=os.environ['LL_USED']; out={p for f in('test_order.csv','control_order.csv','nm_order.csv') for x in pd.read_csv(S+f)[['A','B']].values for p in x}|{l.split()[1] for l in open('closed_plates.txt')}
e['rad']=e.series.map(G.half_short_deg); e['px']=e.series.map(G.k*206265*.0011); e=e[(e.jd>2427800)&(e.jd<2436115)&~e.pid.isin(out)&e.ra.notna()&(e.dur>=20)]
e[['pid','sol','jd','ra','dec','rad','px','lim']].round({'jd':4,'ra':3,'dec':3,'rad':2,'px':2,'lim':2}).sort_values('pid').to_csv('nights_table.csv.gz',index=False,compression=dict(method='gzip',mtime=0)); print(len(e),'plates'); print(e.groupby('series').size().sort_values().tail(12).to_dict())
