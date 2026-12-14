#!/usr/bin/env python
"""Compatibility Checker for the Dejvax Azores Map package source/archive.

Each rule reports PASS/FAIL/SKIP honestly. Build is blocked by FAIL *and* SKIP.
  R1  manifest.sii present, required keys, referenced icon exists
  R2  no sector collides with data/occupied_sectors.csv (installed ProMods zip packages)
  R2b no sector collides with data/hashfs_sectors.csv (base game + DLC, tools/hashfs_inventory.py)
  R3  package does not contain map/europe.mbd
  R4  only allowed top-level entries, own sector files, own-prefixed def/ paths
  R5  def/*.sii parsed: valid text SII, balanced braces, every declared unit uses the own prefix
  R6  every sector has the full set aux/base/data/desc/snd, all non-empty
  R7  sector files structurally sane (shared header, desc size, no truncation)
Usage: python -I tools/check_compat.py [--src src/mod | --scs dist/x.scs]
"""
import argparse, csv, re, struct, sys, zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIX = 'dejvax_azores'
SEC = re.compile(r'^map/europe/sec([+-]\d{4})([+-]\d{4})\.([a-z]+)$')
SEC_EXT = ('aux', 'base', 'data', 'desc', 'snd')
ALLOWED_TOP = {'map', 'def', 'manifest.sii', 'description.txt', 'mod_icon.jpg'}
REQUIRED_KEYS = ('package_version', 'display_name', 'author', 'category', 'compatible_versions')
DESC_SIZE = 40
UNIT = re.compile(r'^\s*([A-Za-z_][\w]*)\s*:\s*([\w.]+)\s*\{', re.M)

def _load_csv(name):
    p = ROOT / 'data' / name
    if not p.exists(): return None
    with open(p, newline='') as f:
        return {(int(r['x']), int(r['y'])) for r in csv.DictReader(f)}

def load_occupied(): return _load_csv('occupied_sectors.csv')
def load_hashfs(): return _load_csv('hashfs_sectors.csv')

def list_names(src=None, scs=None):
    if scs:
        z = zipfile.ZipFile(scs)
        return z.namelist(), z.read
    base = Path(src)
    names = sorted(p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file())
    return names, (lambda n: (base / n).read_bytes())

def strip_sii_comments(t):
    t = re.sub(r'/\*.*?\*/', '', t, flags=re.S)
    return re.sub(r'(?m)(//|#).*$', '', t)

def check_sii(name, raw):
    """Return list of problems for one def/*.sii file."""
    if raw[:4] == b'BSII': return [f'{name}: binary SII not supported (use text SII)']
    try: t = strip_sii_comments(raw.decode('utf-8-sig'))
    except UnicodeDecodeError: return [f'{name}: not UTF-8 text']
    probs = []
    if not t.lstrip().startswith('SiiNunit'): probs.append(f'{name}: missing SiiNunit header')
    if t.count('{') != t.count('}'): probs.append(f'{name}: unbalanced braces')
    units = UNIT.findall(t)
    if not units and 'SiiNunit' in t: probs.append(f'{name}: no unit declarations')
    for typ, uname in units:
        if typ == 'SiiNunit': continue
        if PREFIX not in uname: probs.append(f'{name}: unit {typ} : {uname} lacks prefix {PREFIX}')
    for inc in re.findall(r'@include\s+"([^"]+)"', t):
        if PREFIX not in inc: probs.append(f'{name}: foreign @include {inc}')
    return probs

def duplicate_units(sii, read):
    """Unit identifiers (type + name) declared more than once, within or across def/*.sii files."""
    seen, probs = {}, []
    for n in sorted(sii):
        raw = read(n)
        if raw[:4] == b'BSII': continue
        try: t = strip_sii_comments(raw.decode('utf-8-sig'))
        except UnicodeDecodeError: continue
        for typ, uname in UNIT.findall(t):
            if typ == 'SiiNunit': continue
            key = (typ, uname)
            if key in seen: probs.append(f'{n}: duplicate unit {typ} : {uname} (first in {seen[key]})')
            else: seen[key] = n
    return probs

def desc_bounds_problem(stem, desc):
    """desc ints 1-4 = world bbox (x0,z0,x1,z1) * 256; it must contain the sector's own 4000 m square."""
    m = re.match(r'sec([+-]\d{4})([+-]\d{4})$', stem)
    if not m or len(desc) != DESC_SIZE: return None
    sx, sz = int(m.group(1)), int(m.group(2)); u = 4000 * 256
    x0, z0, x1, z1 = struct.unpack_from('<4i', desc, 4)
    if x0 <= sx * u and z0 <= sz * u and x1 >= (sx + 1) * u and z1 >= (sz + 1) * u: return None
    return f'{stem}.desc bounds [{x0 / 256:.0f},{z0 / 256:.0f},{x1 / 256:.0f},{z1 / 256:.0f}] do not contain the sector area ({sx * 4000},{sz * 4000})'

def sector_problems(stem, files, read):
    """files: ext -> path. Returns (completeness_problems, structure_problems)."""
    comp, struct = [], []
    for e in SEC_EXT:
        if e not in files: comp.append(f'{stem}.{e} missing')
        elif len(read(files[e])) == 0: comp.append(f'{stem}.{e} is empty')
    if comp: return comp, struct
    data = {e: read(files[e]) for e in SEC_EXT}
    if len(data['desc']) != DESC_SIZE: struct.append(f'{stem}.desc is {len(data["desc"])} B, expected {DESC_SIZE}')
    # Editor (Recompute + Save) writes an item-less .data as a 24 B header, like an empty .layer;
    # aux/base/snd keep a 28 B minimum (verified on recomputed terrain-only sectors, 0.0.3).
    for e, minimum in (('aux', 28), ('base', 28), ('data', 24), ('snd', 28)):
        if len(data[e]) < minimum: struct.append(f'{stem}.{e} too short ({len(data[e])} B)')
    bp = desc_bounds_problem(stem, data['desc'])
    if bp: struct.append(bp)
    if 'layer' in files: data['layer'] = read(files['layer'])  # optional; written by the editor after Recompute
    heads = {e: data[e][:8] for e in ('aux', 'base', 'data', 'snd', 'layer') if e in data and len(data[e]) >= 8}
    if len(set(heads.values())) > 1: struct.append(f'{stem}: inconsistent file headers {sorted(h.hex() for h in set(heads.values()))}')
    return comp, struct

def check(names, read, occupied, hashfs=None):
    res = []
    add = lambda rule, status, msg: res.append((rule, status, msg))
    names = list(names)
    # R1
    if 'manifest.sii' in names:
        t = read('manifest.sii').decode('utf-8', 'replace')
        miss = [k for k in REQUIRED_KEYS if k not in t]
        icon = re.search(r'icon\s*:\s*"([^"]+)"', t)
        if icon and icon.group(1) not in names: miss.append(f'icon file {icon.group(1)}')
        add('R1', 'FAIL' if miss else 'PASS', f'manifest problems: {miss}' if miss else 'manifest keys present')
    else:
        add('R1', 'FAIL', 'manifest.sii missing')
    sectors = defaultdict(dict)
    for n in names:
        if m := SEC.match(n): sectors[(int(m.group(1)), int(m.group(2)))][m.group(3)] = n
    stems = set(sectors)
    # R2 / R2b
    for rule, occ, label, hint in (('R2', occupied, 'installed ProMods packages', 'run tools/inventory_sectors.py'),
                                   ('R2b', hashfs, 'base game/DLC (HashFS)', 'run tools/hashfs_inventory.py')):
        if occ is None: add(rule, 'SKIP', f'inventory of {label} missing; {hint}')
        elif not stems: add(rule, 'SKIP', 'no own sectors to compare')
        else:
            col = sorted(stems & occ)
            add(rule, 'FAIL' if col else 'PASS', f'colliding sectors with {label}: {col}' if col else f'{len(stems)} own sector(s), no collision with {len(occ)} in {label}')
    # R3
    add('R3', 'FAIL' if 'map/europe.mbd' in names else 'PASS', 'map/europe.mbd must not be shipped' if 'map/europe.mbd' in names else 'no europe.mbd')
    # R4
    bad = [n for n in names if n.split('/')[0] not in ALLOWED_TOP]
    bad += [n for n in names if n.startswith('map/') and not SEC.match(n)]
    bad += [n for n in names if n.startswith('def/') and PREFIX not in n]
    add('R4', 'FAIL' if bad else 'PASS', f'foreign/unprefixed files: {bad[:10]}' if bad else 'only own files')
    # R5
    sii = [n for n in names if n.startswith('def/') and n.endswith('.sii')]
    probs = [p for n in sii for p in check_sii(n, read(n))]
    probs += duplicate_units(sii, read)
    add('R5', 'FAIL' if probs else 'PASS',
        '; '.join(probs[:6]) if probs else (f'{len(sii)} SII file(s) parsed, own prefix only' if sii else 'no def/ SII files (nothing to check)'))
    # R6 / R7
    if not stems:
        add('R6', 'FAIL', 'no real map sector present: package is not buildable'); add('R7', 'SKIP', 'no sectors')
    else:
        comp, struct = [], []
        for xy, files in sorted(sectors.items()):
            c, s = sector_problems('sec%+05d%+05d' % xy, files, read); comp += c; struct += s
        add('R6', 'FAIL' if comp else 'PASS', '; '.join(comp[:6]) if comp else f'{len(stems)} sector(s), full aux/base/data/desc/snd set, non-empty')
        add('R7', 'FAIL' if struct else ('SKIP' if comp else 'PASS'), '; '.join(struct[:6]) if struct else ('blocked by R6' if comp else 'sector headers consistent'))
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--src', default=str(ROOT / 'src' / 'mod')); ap.add_argument('--scs')
    a = ap.parse_args()
    names, read = list_names(None if a.scs else a.src, a.scs)
    res = check(names, read, load_occupied(), load_hashfs())
    for r in res: print('%-6s %-5s %s' % r)
    return 1 if any(s in ('FAIL', 'SKIP') for _, s, _ in res) else 0

if __name__ == '__main__':
    sys.exit(main())
