"""Check that this machine can run the notebook. Prints one line per requirement and how to fix a failure.

    python tools/check_env.py
"""
import importlib, socket, sys

SERVICE, PORT = 'tpr-mscf-kx.tepper.cmu.edu', 5001
PACKAGES = ['pykx', 'keyring', 'numpy', 'pandas', 'matplotlib', 'statsmodels', 'sklearn', 'nbformat', 'nbconvert', 'ipykernel']
ok_all = True

def report(ok, what, fix=''):
    global ok_all
    ok_all &= bool(ok)
    print(f"[{'ok' if ok else 'FAIL'}] {what}" + ('' if ok or not fix else f'\n       fix: {fix}'))
    return ok

report(sys.version_info >= (3, 10), f'Python {sys.version.split()[0]} (3.10 or newer)', 'use a newer Python environment')
missing = []
for p in PACKAGES:
    try: importlib.import_module(p)
    except Exception: missing.append(p)
report(not missing, 'required packages import' + (f' (missing: {", ".join(missing)})' if missing else ''), 'pip install -r requirements.txt')

if 'pykx' not in missing:
    import pykx as kx
    report(getattr(kx, 'licensed', False), 'PyKX runs in licensed mode', 'install the KDB-X Community licence as in class notebook 00.Installing_Q')

user = password = None
if 'keyring' not in missing:
    import keyring
    user = keyring.get_password(SERVICE, '__andrewid__')
    password = keyring.get_password(SERVICE, user) if user else None
    report(bool(user and password), 'course login found in the system keyring', 'python tools/set_credentials.py')

try:
    socket.create_connection((SERVICE, PORT), timeout=5).close(); reachable = True
except Exception:
    reachable = False
report(reachable, f'course kdb+ server reachable on port {PORT}', 'connect to the CMU network or the Cisco VPN')

if reachable and user and password and 'pykx' not in missing and getattr(kx, 'licensed', False):
    try:
        tables = kx.q('{[s] h:hopen (`$":tcps://' + SERVICE + ':' + str(PORT) + ':",s;20000); r:h"tables[]"; hclose h; r}', (user + ':' + password).encode())
        report(all(t in [str(x) for x in tables.py()] for t in ('book', 'trade')), 'test query on the CME Level 2 database')
    except Exception as e:
        report(False, 'test query on the CME Level 2 database', 'check the stored login (' + type(e).__name__ + ')')

print('\nAll checks passed: run  python tools/run_all.py' if ok_all else '\nFix the failed items above, then run this check again.')
sys.exit(0 if ok_all else 1)
