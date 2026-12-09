"""Development helper: open the course kdb+ database from plain Python (credentials stay in the keyring)."""
import os, time
import keyring, pykx as kx
SERVICE = 'tpr-mscf-kx.tepper.cmu.edu'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def connect(port=5001, name='h', timeout_ms=30000):
    u = keyring.get_password(SERVICE, '__andrewid__'); p = keyring.get_password(SERVICE, u)
    try:
        kx.q('{[n;s;t] n set hopen (`$":tcps://' + SERVICE + ':",s;t)}', name, (str(port) + ':' + u + ':' + p).encode(), timeout_ms)
    except Exception as e:
        raise SystemExit('connect failed: ' + type(e).__name__ + ' ' + str(e).replace(p, '***').replace(u, '<id>')[:200])

def load_pipeline():
    # q's load command cannot take a path that contains a space, so load by relative path from the repository root
    cwd = os.getcwd(); os.chdir(ROOT)
    try: kx.q('system "l q/pipeline.q"')
    finally: os.chdir(cwd)
