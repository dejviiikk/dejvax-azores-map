#!/usr/bin/env python
"""Build dist/dejvax-azores-map-<ver>.scs (a plain ZIP, as ETS2 accepts for mods) + a .sha256 file.
Refuses to build if the compatibility checker reports FAIL *or* SKIP (an unchecked rule is not a pass).
The archive is deterministic (fixed timestamps, sorted entries), so equal sources give an equal SHA-256."""
import hashlib, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_compat as cc

def main():
    src = cc.ROOT / 'src' / 'mod'
    names, read = cc.list_names(src=src)
    res = cc.check(names, read, cc.load_occupied(), cc.load_hashfs())
    for r in res: print('%-6s %-5s %s' % r)
    bad = [r for r, s, _ in res if s in ('FAIL', 'SKIP')]
    if bad:
        print('BUILD REFUSED: checker did not PASS rules', bad); return 1
    ver = (cc.ROOT / 'VERSION').read_text().strip()
    out = cc.ROOT / 'dist' / f'dejvax-azores-map-{ver}.scs'
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_STORED) as z:
        for n in sorted(names):
            zi = zipfile.ZipInfo(n, date_time=(1980, 1, 1, 0, 0, 0)); zi.external_attr = 0o644 << 16
            z.writestr(zi, read(n))
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    out.with_name(out.name + '.sha256').write_text(f'{digest}  {out.name}\n', encoding='utf-8')
    print('built', out); print('sha256', digest); return 0

if __name__ == '__main__':
    sys.exit(main())
