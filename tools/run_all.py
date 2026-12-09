"""Build the notebook from source, execute it against the course database, and export HTML.

    python tools/run_all.py              # build + execute + HTML (about 3 minutes)
    python tools/run_all.py --paper      # also build paper/paper.pdf (needs tectonic or latexmk)

The notebook is executed with the SAME Python interpreter that runs this script, so it does not
matter which Jupyter kernels are installed. Works on macOS, Linux and Windows.
"""
import json, os, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
NB = os.path.join(ROOT, 'notebook', 'es_depth_law.ipynb')

def kernel_for_this_interpreter():
    """Register a throw-away kernelspec that points at sys.executable (nothing is installed globally)."""
    d = tempfile.mkdtemp(prefix='es_depth_law_kernel_')
    os.makedirs(os.path.join(d, 'kernels', 'es-depth-law'))
    spec = {'argv': [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}'], 'display_name': 'es-depth-law', 'language': 'python'}
    json.dump(spec, open(os.path.join(d, 'kernels', 'es-depth-law', 'kernel.json'), 'w'))
    os.environ['JUPYTER_PATH'] = d + os.pathsep + os.environ.get('JUPYTER_PATH', '')
    return 'es-depth-law', d

def run_notebook():
    import nbformat
    from nbconvert.preprocessors import ExecutePreprocessor
    from nbconvert import HTMLExporter
    from build_nb import build
    build()
    name, tmp = kernel_for_this_interpreter()
    nb = nbformat.read(NB, as_version=4)
    t0 = time.time()
    print('executing the notebook (about 3 minutes, most of it server queries) ...', flush=True)
    try:
        ExecutePreprocessor(timeout=900, kernel_name=name).preprocess(nb, {'metadata': {'path': os.path.join(ROOT, 'notebook')}})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    nb.metadata['kernelspec'] = {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}
    nbformat.write(nb, NB)
    body, _ = HTMLExporter().from_notebook_node(nb)
    open(NB.replace('.ipynb', '.html'), 'w', encoding='utf-8').write(body)
    print(f'done in {time.time() - t0:.0f} s  ->  notebook/es_depth_law.ipynb, notebook/es_depth_law.html')

def build_paper():
    paper = os.path.join(ROOT, 'paper')
    if shutil.which('tectonic'): cmd = ['tectonic', 'paper.tex']
    elif shutil.which('latexmk'): cmd = ['latexmk', '-pdf', '-interaction=nonstopmode', 'paper.tex']
    else: raise SystemExit('No LaTeX engine found. Install tectonic (https://tectonic-typesetting.github.io) or upload the paper/ folder to Overleaf.')
    subprocess.run(cmd, cwd=paper, check=True)
    print('built paper/paper.pdf')

if __name__ == '__main__':
    if '--paper-only' not in sys.argv: run_notebook()
    if '--paper' in sys.argv or '--paper-only' in sys.argv: build_paper()
