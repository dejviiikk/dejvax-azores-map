#!/usr/bin/env python
"""Compatibility Checker for the Dejvax Azores Map package source/archive.

Rules (each reports PASS/FAIL/SKIP honestly):
  R1 manifest.sii present and has required keys
  R2 no sector stem collides with data/occupied_sectors.csv (union of installed packages)
  R3 package does not contain map/europe.mbd
  R4 only own-prefixed identifiers in def/ and only allowed top-level dirs
  R5 no foreign files (ProMods/base/DLC) -- anything outside map/<own sectors>, def/ own prefix, manifest, icon
  R6 at least one real sector exists (otherwise package is NOT buildable)
Usage: python -I tools/check_compat.py [--src src/mod | --scs dist/x.scs]
"""
import argparse, csv, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIX = 'dejvax_azores'
SEC = re.compile(r'^map/europe/sec([+-]\d{4})([+-]\d{4})\.[a-z]+$')
ALLOWED_TOP = {'map', 'def', 'manifest.sii', 'description.txt', 'mod_icon.jpg'}

def load_occupied():
    p = ROOT / 'data' / 'occupied_sectors.csv'
    if not p.exists(): return None
    return {(int(r['x']), int(r['y'])) for r in csv.DictReader(open(p))}

def list_names(src=None, scs=None):
    if scs: return zipfile.ZipFile(scs).namelist(), (lambda n: zipfile.ZipFile(scs).read(n))
    base = Path(src)
    names = [p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()]
    return names, (lambda n: (base / n).read_bytes())

def check(names, read, occupied):
    res = []
    def add(rule, status, msg): res.append((rule, status, msg))
    if 'manifest.sii' in names:
        t = read('manifest.sii').decode('utf-8', 'replace')
        miss = [k for k in ('package_version', 'display_name', 'author', 'category', 'compatible_versions') if k not in t]
        add('R1', 'FAIL' if miss else 'PASS', f'manifest missing keys: {miss}' if miss else 'manifest keys present')
    else:
        add('R1', 'FAIL', 'manifest.sii missing')
    stems = {(int(m.group(1)), int(m.group(2))) for n in names if (m := SEC.match(n))}
    if occupied is None:
        add('R2', 'SKIP', 'data/occupied_sectors.csv missing; run tools/inventory_sectors.py')
    elif not stems:
        add('R2', 'SKIP', 'no own sectors to compare')
    else:
        col = sorted(stems & occupied)
        add('R2', 'FAIL' if col else 'PASS', f'colliding sectors: {col}' if col else f'{len(stems)} own sector(s), no collision with {len(occupied)} installed')
    add('R3', 'FAIL' if 'map/europe.mbd' in names else 'PASS', 'map/europe.mbd must not be shipped' if 'map/europe.mbd' in names else 'no europe.mbd')
    bad = [n for n in names if n.split('/')[0] not in ALLOWED_TOP]
    bad += [n for n in names if n.startswith('map/') and not SEC.match(n)]
    bad += [n for n in names if n.startswith('def/') and PREFIX not in n]
    add('R4/R5', 'FAIL' if bad else 'PASS', f'foreign/unprefixed files: {bad[:10]}' if bad else 'only own files')
    add('R6', 'PASS' if stems else 'FAIL', f'{len(stems)} sector stem(s)' if stems else 'no real map sector present: package is not buildable')
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--src', default=str(ROOT / 'src' / 'mod')); ap.add_argument('--scs')
    a = ap.parse_args()
    names, read = list_names(None if a.scs else a.src, a.scs)
    res = check(names, read, load_occupied())
    for r in res: print('%-6s %-5s %s' % r)
    return 1 if any(s == 'FAIL' for _, s, _ in res) else 0

if __name__ == '__main__':
    sys.exit(main())
