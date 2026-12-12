#!/usr/bin/env python
"""Build dist/dejvax-azores-map-<ver>.scs (a plain ZIP, as ETS2 accepts for mods).
Refuses to build if the compatibility checker fails (e.g. no real sector)."""
import sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_compat as cc

def main():
    src = cc.ROOT / 'src' / 'mod'
    names, read = cc.list_names(src=src)
    res = cc.check(names, read, cc.load_occupied())
    for r in res: print('%-6s %-5s %s' % r)
    if any(s == 'FAIL' for _, s, _ in res):
        print('BUILD REFUSED: checker failed.'); return 1
    ver = (cc.ROOT / 'VERSION').read_text().strip()
    out = cc.ROOT / 'dist' / f'dejvax-azores-map-{ver}.scs'
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_STORED) as z:
        for n in sorted(names): z.writestr(n, read(n))
    print('built', out); return 0

if __name__ == '__main__':
    sys.exit(main())
