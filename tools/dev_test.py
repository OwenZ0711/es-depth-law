import sys, time; sys.path.insert(0, __import__('os').path.dirname(__file__))
from kx import *
kx.q('\\c 30 220')
load_pipeline()
# unit tests of the OFI function on a hand-computed book
print('atom test  :', kx.q('ofi[100 100 100.25 100;5 8 2 8f;100.5 100.5 100.5 100.25;4 1 1 6f]'), ' expect 0 6 2 -8')
print('nested test:', kx.q('ofi[(100 99.75;100 99.75;100.25 100;100 99.75);(5 7f;8 7f;2 8f;8 7f);4#enlist 100.5 100.75;4#enlist 4 9f]'), ' expect (0 0;3 0;2 8;-2 -8)')
# bid fixed, ask up one tick and back at two levels: the ask-price-up branch and the ask side at a deeper level
print('ask test   :', kx.q('ofi[4#enlist 100 99.75;4#enlist 5 7f;(100.5 100.75;100.5 100.75;100.75 101;100.5 100.75);(4 9f;1 9f;9 6f;3 9f)]'), ' expect (0 0;3 0;1 9;-3 -9)')
connect()
t0=time.time(); v=kx.q('{[h;f;d] raze {[h;f;x] (get h)(f;x)}[h;f] each d}', 'h', kx.q('volume'), kx.q('2018.09.13 2018.09.14')); print('volume', round(time.time()-t0,1),'s'); print(v)
for d,s,M in [('2018.09.05','ESU8',10),('2018.09.05','ESZ8',10)]:
    t0=time.time(); r=kx.q('{[h;d;s;M] (get h)(day;chunk;ofi;d;s;M)}','h',kx.q(d),s,M); el=time.time()-t0
    print(d,s,'M=',M,'rows',len(r),f'{el:.1f}s'); 
    f=kx.q('{flatten features x}', r); 
    if s=='ESU8': print(kx.q('{meta x}',f)); print(kx.q('{select from x where time within (2018.09.05D13:30;2018.09.05D13:30:40)}', f).pd().T.to_string())
    df=f.pd(); df=df[(df.time.dt.time>=__import__('datetime').time(13,30))&(df.spr==1)].dropna(subset=['dP','ad'])
    import numpy as np
    print(' valid bars',len(df),'R2 ofi1',round(np.corrcoef(df.ofi1,df.dP)[0,1]**2,3),'R2 ti',round(np.corrcoef(df.ti,df.dP)[0,1]**2,3),'mean ad',round(df.ad.mean(),1),'null counts',int(df.isna().sum().sum()))
