"""Development helper: run only the python cells of the notebook source against the local cache (no server needed)."""
import os, sys, time, pandas as pd
sys.path.insert(0, os.path.dirname(__file__)); from build_nb import cells, ROOT
os.chdir(os.path.join(ROOT, 'notebook')); os.environ['ES_OFI_CACHE'] = '1'; os.environ['MPLBACKEND'] = 'Agg'
if not (os.path.exists('../cache/bars.parquet') and os.path.exists('../cache/volume.parquet')):
    sys.exit('No local cache found. Build it once with:  python tools/fetch.py   (needs the course server)')
vol = pd.read_parquet('../cache/volume.parquet').sort_values(['date', 'vol'], ascending=[True, False])
vol['front'] = vol.groupby('date')['sym'].transform('first'); vol = vol.sort_values(['date', 'sym']).reset_index(drop=True)
ns = {'vol': vol, '__name__': '__main__', 'display': lambda x: print(x.to_string() if hasattr(x, 'to_string') else x)}
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
# ES_OFI_PAPERFIGS=1 writes vector figures for the paper (paper/figs/figN.pdf, no super-title) instead of the preview PNGs
PAPER = os.environ.get('ES_OFI_PAPERFIGS') == '1'
figdir = os.path.join(ROOT, 'paper', 'figs') if PAPER else os.path.join(ROOT, 'cache', 'figs'); os.makedirs(figdir, exist_ok=True); nfig = [0]
def _show(*a, **k):
    for n in plt.get_fignums():
        nfig[0] += 1; fig = plt.figure(n)
        if PAPER:
            if fig._suptitle is not None: fig._suptitle.set_visible(False)
            w, h = fig.get_size_inches(); fig.set_size_inches(8.8, h * 8.8 / w)   # print size: text is about 7 pt at full text width
            for ax in fig.axes:
                t = ax.get_title(loc='left')
                if len(t) > 46 and '\n' not in t:                                # wrap long panel titles so two panels do not collide
                    cut = min((i for i, ch in enumerate(t) if ch == ' '), key=lambda i: abs(i - len(t) // 2)); t = t[:cut] + '\n' + t[cut + 1:]
                ax.set_title(t, loc='left', fontsize=9)
                if ax.get_legend() is not None:
                    for txt in ax.get_legend().get_texts(): txt.set_fontsize(8)
            fig.tight_layout(); fig.savefig(os.path.join(figdir, f'fig{nfig[0]}.pdf'), bbox_inches='tight', pad_inches=0.02)
        else: fig.savefig(os.path.join(figdir, f'fig{nfig[0]}.png'), dpi=110, bbox_inches='tight')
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
