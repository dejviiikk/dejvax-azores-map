#!/usr/bin/env python
"""Read-only inventory of ETS2 map sectors in installed ZIP-based map mods.

Only lists zip central directories; extracts nothing, copies no ProMods content.
Usage: python -I tools/inventory_sectors.py [--mod-dir DIR] [--out data]
"""
import argparse, json, os, re, sys, zipfile, csv
from pathlib import Path

SEC = re.compile(r'^map/europe/sec([+-]\d{4})([+-]\d{4})\.[a-z]+$')
DEFAULT_MOD = Path(os.path.expanduser('~/Documents/Euro Truck Simulator 2/mod'))

def read_manifest(z):
    out = {}
    try:
        txt = z.read('manifest.sii').decode('utf-8', 'replace')
    except KeyError:
        return out
    for key in ('display_name', 'package_version', 'author', 'category'):
        m = re.search(r'%s\s*:\s*"?([^"\r\n]+)"?' % key, txt)
        if m: out[key] = m.group(1).strip()
    out['compatible_versions'] = re.findall(r'compatible_versions\[\d*\]\s*:\s*"([^"]+)"', txt)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod-dir', default=str(DEFAULT_MOD))
    ap.add_argument('--out', default=str(Path(__file__).resolve().parent.parent / 'data'))
    a = ap.parse_args()
    ref = Path(__file__).resolve().parent / 'promods_reference.txt'
    allow = {l.strip() for l in ref.read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')}
    packages, skipped, excluded = {}, [], []
    for p in sorted(Path(a.mod_dir).iterdir()):
        if p.suffix.lower() not in ('.scs', '.zip'): continue
        if p.name not in allow:          # e.g. Iberia Rework: not part of the reference configuration
            excluded.append(p.name); continue
        try:
            z = zipfile.ZipFile(p)
        except zipfile.BadZipFile:
            skipped.append(p.name); continue   # HashFS archive: not listable here
        stems, mbd = set(), False
        for n in z.namelist():
            m = SEC.match(n)
            if m: stems.add((int(m.group(1)), int(m.group(2))))
            if n == 'map/europe.mbd': mbd = True
        if stems or mbd:
            packages[p.name] = {'manifest': read_manifest(z), 'stems': stems, 'ships_mbd': mbd}
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    union = set().union(*[v['stems'] for v in packages.values()]) if packages else set()
    summary = {'union_count': len(union), 'skipped_hashfs': skipped, 'excluded_not_in_reference': excluded, 'packages': {}}
    for name, v in packages.items():
        s = v['stems']
        summary['packages'][name] = {
            'manifest': v['manifest'], 'ships_europe_mbd': v['ships_mbd'], 'sector_count': len(s),
            'bbox': [min(x for x, _ in s), min(y for _, y in s), max(x for x, _ in s), max(y for _, y in s)] if s else None,
            'overlap_with_others': len(s & set().union(*[w['stems'] for k, w in packages.items() if k != name])) if len(packages) > 1 else 0}
    if union:
        summary['union_bbox'] = [min(x for x, _ in union), min(y for _, y in union), max(x for x, _ in union), max(y for _, y in union)]
    (out / 'sector_inventory_summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8')
    with open(out / 'occupied_sectors.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['x', 'y', 'packages'])
        for xy in sorted(union):
            w.writerow([xy[0], xy[1], ';'.join(n for n, v in packages.items() if xy in v['stems'])])
    print(json.dumps(summary, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    sys.exit(main())
