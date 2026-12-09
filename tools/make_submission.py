"""Assemble the three files to hand in and check them.

    python tools/make_submission.py            # checks + dist/es_depth_law_submission.zip
    python tools/make_submission.py --test     # also runs the notebook ALONE in an empty folder (about 3 minutes, needs the server)

The assignment asks for exactly three files: the notebook, its HTML export and the PDF report (six pages at most).
Nothing else in this repository is submitted, so the notebook must run with no other file around it.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {'es_depth_law.ipynb': os.path.join(ROOT, 'notebook', 'es_depth_law.ipynb'),
         'es_depth_law.html': os.path.join(ROOT, 'notebook', 'es_depth_law.html'),
         'es_depth_law_paper.pdf': os.path.join(ROOT, 'paper', 'paper.pdf')}
problems = []

def check(ok, what):
    print(f"[{'ok' if ok else 'FAIL'}] {what}")
    if not ok: problems.append(what)

def pdf_pages(path):
    if shutil.which('pdfinfo'):
        out = subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout
        m = re.search(r'Pages:\s+(\d+)', out)
        if m: return int(m.group(1))
    return len(re.findall(rb'/Type\s*/Page[^s]', open(path, 'rb').read()))

def static_checks():
    import nbformat
    for name, path in FILES.items(): check(os.path.exists(path), f'{name} exists')
    if problems: return
    nb = nbformat.read(FILES['es_depth_law.ipynb'], as_version=4)
    code = [c for c in nb.cells if c.cell_type == 'code']
    check(all(c.get('execution_count') for c in code if c.source.strip()), 'every code cell in the notebook has been executed')
    check(not any(o.get('output_type') == 'error' for c in code for o in c.get('outputs', [])), 'the notebook contains no error output')
    src = '\n'.join(c.source for c in code)
    local = re.findall(r'^\s*(?:from|import)\s+(build_nb|kx|dev_run|run_all|fetch)\b', src, re.M)
    check(not local, 'the notebook imports no module from this repository')
    check(os.path.getmtime(FILES['es_depth_law.html']) >= os.path.getmtime(FILES['es_depth_law.ipynb']) - 1, 'the HTML export is not older than the notebook')
    n = pdf_pages(FILES['es_depth_law_paper.pdf'])
    check(n <= 6, f'the PDF report has {n} pages (limit 6)')

def standalone_test():
    """Copy ONLY the notebook to an empty folder and execute it there with this interpreter."""
    import nbformat
    from nbconvert.preprocessors import ExecutePreprocessor
    work = tempfile.mkdtemp(prefix='es_depth_law_alone_'); kdir = tempfile.mkdtemp(prefix='es_depth_law_kernel_')
    try:
        shutil.copy(FILES['es_depth_law.ipynb'], work)
        os.makedirs(os.path.join(kdir, 'kernels', 'es-depth-law'))
        json.dump({'argv': [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}'], 'display_name': 'es-depth-law', 'language': 'python'},
                  open(os.path.join(kdir, 'kernels', 'es-depth-law', 'kernel.json'), 'w'))
        os.environ['JUPYTER_PATH'] = kdir + os.pathsep + os.environ.get('JUPYTER_PATH', ''); os.environ.pop('ES_OFI_CACHE', None)
        nb = nbformat.read(os.path.join(work, 'es_depth_law.ipynb'), as_version=4)
        t0 = time.time(); print('running the notebook alone in an empty folder ...', flush=True)
        try:
            ExecutePreprocessor(timeout=900, kernel_name='es-depth-law').preprocess(nb, {'metadata': {'path': work}}); ok = True
        except Exception as e:
            ok = False; print('   ', type(e).__name__, str(e)[:500])
        el = time.time() - t0
        check(ok, 'the notebook runs from start to finish with no other file present')
        check(el < 900, f'run time {el:.0f} s (limit 900 s)')
        check(os.listdir(work) == ['es_depth_law.ipynb'], 'the run wrote no file to disk')
    finally:
        shutil.rmtree(work, ignore_errors=True); shutil.rmtree(kdir, ignore_errors=True)

if __name__ == '__main__':
    static_checks()
    if '--test' in sys.argv and not problems: standalone_test()
    if problems: sys.exit('\nNot ready: ' + '; '.join(problems))
    out = os.path.join(ROOT, 'dist'); os.makedirs(out, exist_ok=True)
    z = os.path.join(out, 'es_depth_law_submission.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
        for name, path in FILES.items(): f.write(path, name)
    print(f'\nReady to hand in: dist/es_depth_law_submission.zip  ({", ".join(FILES)})')
