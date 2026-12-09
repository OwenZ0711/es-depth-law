"""Assemble notebook/es_depth_law.ipynb from notebook/src/*.txt and q/pipeline.q (single source of truth).

Cell markers in the source files:
  #%% md   markdown cell          #%% q    q cell (the notebook runs PyKX in q-first mode)
  #%% py   python cell (%%py)     #%% py0  plain python bootstrap cell (before q-first mode is active)
Inside a q cell a line `#include NAME` pulls the section `/ ## NAME` from q/pipeline.q.
"""
import os, re, glob, nbformat as nbf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def q_sections():
    out, name = {}, None
    for line in open(os.path.join(ROOT, 'q', 'pipeline.q')).read().split('\n'):
        m = re.match(r'/ ## (\w+)', line)
        if m: name = m.group(1); out[name] = []
        elif name is not None: out[name].append(line)
    return {k: '\n'.join(v).strip('\n') for k, v in out.items()}

def cells():
    for path in sorted(glob.glob(os.path.join(ROOT, 'notebook', 'src', '*.txt'))):
        kind, buf = None, []
        for line in open(path).read().split('\n') + ['#%% end']:
            m = re.match(r'#%% (\w+)', line)
            if m:
                if kind and kind != 'end': yield kind, '\n'.join(buf).strip('\n')
                kind, buf = m.group(1), []
            else: buf.append(line)

def build():
    qs = q_sections(); nb = nbf.v4.new_notebook(); out = []
    for kind, src in cells():
        if kind == 'md': out.append(nbf.v4.new_markdown_cell(src))
        elif kind == 'q':
            src = re.sub(r'^#include (\w+)$', lambda m: qs[m.group(1)], src, flags=re.M)
            out.append(nbf.v4.new_code_cell(src))
        elif kind == 'py': out.append(nbf.v4.new_code_cell('%%py\n' + src))
        elif kind == 'py0': out.append(nbf.v4.new_code_cell(src))
    nb.cells = out
    nb.metadata = {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}, 'language_info': {'name': 'python'}}
    dst = os.path.join(ROOT, 'notebook', 'es_depth_law.ipynb'); nbf.write(nb, dst); print('wrote', dst, len(out), 'cells')

if __name__ == '__main__': build()
