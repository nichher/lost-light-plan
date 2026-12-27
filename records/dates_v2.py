"""dates.py: DATE_RULE_v2.txt as a program. Records only. Writes rec/dates_all_v2.csv (every plate of the cameras)."""
import sqlite3,pandas as pd,numpy as np,collections
W=os.environ['LL_RECORDS']; NM='ai fa ka kb kc kd ke kf kg kh'.split(); SA='am bi rb ax'.split(); OTH='ac rh ir mc rl b a mf pz adh'.split()
db=sqlite3.connect(os.environ['LL_EXP']); e=pd.read_sql("select distinct series s,num,date t,dur from e where date>='1944-06'",db)
import json,gzip,os
X=[]
for f in('plan','rest'):
    if os.path.exists(W+f'rec/{f}.jsonl.gz'):
        for l in gzip.open(W+f'rec/{f}.jsonl.gz','rt'):
            r=json.loads(l)
            for c in(r.get('catalog_exposures') or [])[:1]:
                if c.get('datetime') and c['datetime']<'1957-10-04': X.append((r['plate_id'].rstrip('0123456789'),int(''.join(z for z in r['plate_id'] if z.isdigit())),c['datetime'],c['exposure_length']))
e=pd.concat([e,pd.DataFrame(X,columns=['s','num','t','dur'])]); e['m']=(pd.to_datetime(e.t.str.rstrip('Z').str.replace(':60.0',':59.9'),format='ISO8601',errors='coerce')-pd.Timestamp('1944-01-01')).dt.total_seconds()/3600
e=e.dropna(subset=['m']); e['dur']=e.dur.fillna(0); e=e[e.dur<600].sort_values(['s','num','m']).drop_duplicates(['s','num']); e['id']=e.s+e.num.astype(str).str.zfill(5); e['nm']=e.s.isin(NM)&(e.t>='1948-06')
e['ph']=e.nm&(e.t.str[11:19]=='07:00:00'); G=1/6
def sunalt(m,lat,lon):
    n=(m/24)+16071-10957.5; g=np.radians((357.528+.9856003*n)%360); l=np.radians((280.46+.9856474*n)%360+1.915*np.sin(g)+.02*np.sin(2*g)); ep=np.radians(23.439); ra=np.arctan2(np.cos(ep)*np.sin(l),np.cos(l)); de=np.arcsin(np.sin(ep)*np.sin(l)); st=np.radians((280.46062+360.98564737*n)%360+lon); la=np.radians(lat); return np.degrees(np.arcsin(np.sin(la)*np.sin(de)+np.cos(la)*np.cos(de)*np.cos(st-ra)))
la=np.where(e.nm,32.3,np.where(e.s.isin(SA+['a','b','mf','pz','adh']),-29.04,42.5)); lo=np.where(e.nm,-106.7,np.where(e.s.isin(SA+['a','b','mf','pz','adh']),26.4,-71.56)); m44=e.m.values-16071*24+(pd.Timestamp('1944-01-01')-pd.Timestamp('1926-01-01')).days*0
e['sun']=sunalt(e.m.values+((pd.Timestamp('1944-01-01')-pd.Timestamp('1970-01-01')).days-16071)*24,la,lo); e['bad']=e.sun>-6
def segs(g):
    s=(g.m-g.dur/120).values; f=(g.m+g.dur/120).values; cut=['start']; st=[0]
    for i in range(1,len(g)):
        if s[i]<f[i-1]-G: st.append(i); cut.append('back')
        elif s[i]-s[i-1]>10: st.append(i); cut.append('new')
    st.append(len(g)); return s,f,[dict(a=st[j],b=st[j+1],cut=cut[j],k=0,how='') for j in range(len(cut))]
D={}; clean=collections.defaultdict(list)
for (s,n),g in e[(~e.ph)&(~e.bad)&(e.s.isin(SA+OTH+NM))].groupby(['s','nm']):
    if s in NM and not n: g=g[g.t<'1948-06']
    if len(g)<30: continue
    g=g.reset_index(drop=True); D[s,n]=(g,)+segs(g); S=D[s,n][3]
    for j,x in enumerate(S):
        if x['cut']!='back' and (j+1>=len(S) or S[j+1]['cut']!='back'): clean[s,n]+=list(D[s,n][1][x['a']:x['b']])
site=lambda s,n: 'NM' if n else 'SA' if s in SA+['a','b','mf','pz','adh'] else 'OR'
C={k:np.sort(np.array(v)) for k,v in clean.items()}
def votes(key,t,k):
    oth=[C[q] for q in C if q!=key and site(*q)==site(*key)]
    if not oth: return 0
    o=np.sort(np.concatenate(oth)); c=lambda t: int((np.searchsorted(o,t+1/30)-np.searchsorted(o,t-1/30)>0).sum()); return c(t+24*k)-c(t)
stat=collections.Counter(); out=[]
for key,(g,s,f,S) in D.items():
    un={}; day=[j for j in range(1,len(S)) if S[j]['cut']=='back' and 10<=s[S[j]['a']-1]-s[S[j]['a']]<=30]
    side={}
    for j in range(1,len(S)):
        if S[j]['cut']=='back' and j not in day:
            for i in(S[j]['a']-1,S[j]['a']): un[i]='time'
    open_=set(day)
    def poss(j):
        x,y=S[j-1],S[j]; E=j+1>=len(S) or f[y['b']-1]+24<=s[S[j+1]['a']]+24*S[j+1]['k']+G; L=j<2 or s[x['a']]-24>=f[S[j-2]['b']-1]+24*S[j-2]['k']-G; return E,L
    ch=True
    while ch:
        ch=False
        for j in sorted(open_):
            if S[j]['k']==1 or S[j-1]['k']==-1: open_.discard(j); ch=True; continue       # solved by a neighbour's correction
            E,L=poss(j)
            if E!=L:
                q=S[j] if E else S[j-1]; q['k']=1 if E else -1; q['how']='by order'; open_.discard(j); ch=True
    for j in sorted(open_):
        E,L=poss(j); x,y=S[j-1],S[j]
        if not(E and L):
            for q in(x,y): q['how']='unclear: both impossible'
            side[j-1]='S1'; side[j]='S2'; continue
        if key[1] and s[y['a']]%24>=12-.003 and s[y['a']]%24<19: y['k']=1; y['how']='by noon pattern'; continue
        ve=votes(key,s[y['a']:y['b']],1); vl=votes(key,s[x['a']:x['b']],-1); hint=' (other cameras hint: '+('later part early' if ve>vl else 'earlier part late')+')' if abs(ve-vl)>=2 and max(ve,vl)>0 else ''
        if 1:
            for q in(x,y): q['how']='unclear: both possible'+hint
            side[j-1]='S1'; side[j]='S2'
    for j,x in enumerate(S):
        for i in range(x['a'],x['b']):
            v={1:'one day early',-1:'one day late',0:'ok'}[x['k']]
            if x['how'].startswith('unclear'): v='unclear'
            if v=='ok' and un.get(i): v='unclear time'
            out.append((g.id[i],key[0],g.t[i],g.dur[i],v,x['how'] or ('clash with next plate' if un.get(i) else ''),x['k'],side.get(j,''),j))
o=pd.DataFrame(out,columns='id s t dur verdict how k side seg'.split()); ib=e[e.bad&~e.ph]; o=pd.concat([o,pd.DataFrame(dict(id=ib.id,s=ib.s,t=ib.t,dur=ib.dur,verdict='impossible time',how='sun up',k=0,side='',seg=-1))]); ph=e[e.ph]; o=pd.concat([o,pd.DataFrame(dict(id=ph.id,s=ph.s,t=ph.t,dur=ph.dur,verdict='placeholder time',how='exactly local midnight',k=0,side='',seg=-1))]); o.to_csv(W+'rec/dates_all_v2.csv',index=False)
t=o[o.t>='1945'].groupby(['s','verdict']).size().unstack(fill_value=0); t['all']=t.sum(axis=1); print(t.to_string()); print(o[o.k!=0].groupby(['s','how']).size().unstack(fill_value=0).to_string())
