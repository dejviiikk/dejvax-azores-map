#!/usr/bin/env python
"""Run unit tests + checker. Exit code 1 if either fails (checker FAIL on empty source is expected in 0.0.1 DEV)."""
import subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
rc1 = subprocess.call([sys.executable, '-I', '-m', 'unittest', 'discover', '-s', str(R / 'tests'), '-t', str(R)])
rc2 = subprocess.call([sys.executable, '-I', str(R / 'tools' / 'check_compat.py')])
sys.exit(1 if rc1 or rc2 else 0)
