"""Development helper: run only the python cells of the notebook source against the local cache (no server needed)."""
import os, sys, time, pandas as pd
sys.path.insert(0, os.path.dirname(__file__)); from build_nb import cells, ROOT
os.chdir(os.path.join(ROOT, 'notebook')); os.environ['ES_OFI_CACHE'] = '1'; os.environ['MPLBACKEND'] = 'Agg'
vol = pd.read_parquet('../cache/volume.parquet').sort_values(['date', 'vol'], ascending=[True, False])
vol['front'] = vol.groupby('date')['sym'].transform('first'); vol = vol.sort_values(['date', 'sym']).reset_index(drop=True)
ns = {'vol': vol, '__name__': '__main__', 'display': lambda x: print(x.to_string() if hasattr(x, 'to_string') else x)}
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
figdir = os.path.join(ROOT, 'cache', 'figs'); os.makedirs(figdir, exist_ok=True); nfig = [0]
def _show(*a, **k):
    for n in plt.get_fignums():
        nfig[0] += 1; plt.figure(n).savefig(os.path.join(figdir, f'fig{nfig[0]}.png'), dpi=110, bbox_inches='tight')
    plt.close('all')
plt.show = _show
stop = sys.argv[1] if len(sys.argv) > 1 else None
for i, (kind, src) in enumerate(cells()):
    if kind != 'py': continue
    if stop and src.startswith('#STOP') : break
    t = time.time()
    try: exec(compile(src, f'<cell {i}>', 'exec'), ns)
    except Exception:
        import traceback; traceback.print_exc(); print('FAILED in cell', i, ':', src.split('\n')[0]); sys.exit(1)
    if time.time() - t > 3: print(f'[cell {i} took {time.time()-t:.1f}s]')
if len(sys.argv) > 2: exec(compile(open(sys.argv[2]).read(), sys.argv[2], 'exec'), ns)
