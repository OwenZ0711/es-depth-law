"""Development helper: pull every contract-day once and cache the bar table locally (cache/ is git-ignored)."""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
from kx import *
load_pipeline(); connect()
os.makedirs(os.path.join(ROOT, 'cache'), exist_ok=True)      # cache/ is git-ignored, so a fresh clone does not have it
t0 = time.time()
dates = kx.q('{[h] (get h)"date"}', 'h')
vol = kx.q('{[h;d] raze {[h;x] (get h)(volume;x)}[h] each d}', 'h', dates).pd().reset_index()
vol = vol[vol.sym.isin(['ESU8', 'ESZ8']) & (vol.ntr > 0)]
vol.to_parquet(os.path.join(ROOT, 'cache', 'volume.parquet'))
out = []
for d, s in zip(vol.date, vol.sym):
    t1 = time.time()
    r = kx.q('{[h;d;s] flatten features (get h)(day;chunk;ofi;d;s;10)}', 'h', kx.q(d.strftime('%Y.%m.%d')), s).pd()
    out.append(r); print(d.date(), s, len(r), f'{time.time()-t1:.1f}s', flush=True)
import pandas as pd
bars = pd.concat(out, ignore_index=True); bars.to_parquet(os.path.join(ROOT, 'cache', 'bars.parquet'))
print('total rows', len(bars), f'total {time.time()-t0:.0f}s')
