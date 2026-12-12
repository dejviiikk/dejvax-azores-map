#!/usr/bin/env python
"""Complete automatic validation. Steps (all must pass, exit 1 otherwise):
  1 unit tests   2 compatibility checker (R1-R7, SKIP counts as failure)   3 sector SHA-256 drift check
  4 build   5 rebuild + identical SHA-256 (determinism)   6 checker on the built .scs
Editor/game integration checks need a log: python -I tools/verify_promods.py <editor.log.txt>."""
import subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
PY = [sys.executable, '-I']

def run(name, cmd):
    rc = subprocess.call(cmd); print(f'--- {name}: {"PASS" if rc == 0 else "FAIL"}\n'); return rc == 0

def sha():
    f = next((R / 'dist').glob('*.scs.sha256'), None)
    return f.read_text().split()[0] if f else None

ok = run('unit tests', PY + ['-m', 'unittest', 'discover', '-s', str(R / 'tests'), '-t', str(R)])
ok &= run('checker', PY + [str(R / 'tools' / 'check_compat.py')])
ok &= run('sector checksums', PY + [str(R / 'tools' / 'sector_tool.py'), 'verify'])
b1 = run('build', PY + [str(R / 'tools' / 'build.py')]); ok &= b1
if b1:
    first = sha(); b2 = run('rebuild', PY + [str(R / 'tools' / 'build.py')]); same = b2 and sha() == first
    print(f'--- determinism: {"PASS" if same else "FAIL"} ({first})\n'); ok &= same
    scs = next((R / 'dist').glob('*.scs'))
    ok &= run('checker on built .scs', PY + [str(R / 'tools' / 'check_compat.py'), '--scs', str(scs)])
print('VALIDATION', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
