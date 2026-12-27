"""mkinputs.py : night, pair of camera series and number of stations of the 2,100 pairs of run_order.csv (final list) -> null65_inputs.csv"""
import pandas as pd
L=pd.read_csv('run_order.csv',dtype={'obs':str}); se=lambda p:''.join(c for c in p if c.isalpha()); n=(pd.to_numeric(L.jd)+.2).round().astype(int)
pd.DataFrame(dict(name=L.name,night=pd.factorize(n)[0],cam=pd.factorize(L.A.map(se)+L.B.map(se))[0],two=(L.site1!=L.site2).astype(int))).to_csv('null65_inputs.csv',index=False)
