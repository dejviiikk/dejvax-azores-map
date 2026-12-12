#!/usr/bin/env python
"""Verify from an ETS2 editor/game log that all four ProMods maps (EU, Middle-East, Maghreb, The Great Steppe)
and our package were mounted and the map loaded, and that no error line refers to our package/sector.
Reference package list: tools/promods_reference.txt. Writes data/promods_verification.json.
Exit 0 only if everything passes. Usage: python -I tools/verify_promods.py <editor.log.txt> [--out data]
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GROUPS = {'ProMods Europe': ('promods-eu-',), 'ProMods Middle-East': ('promods-me-',),
          'ProMods Maghreb': ('promods-ma-', 'cnx-pm-eu-'), 'ProMods The Great Steppe': ('promods-tgs-',)}
OWN = 'dejvax-azores-map'

def reference():
    return [l.strip().rsplit('.', 1)[0] for l in (ROOT / 'tools' / 'promods_reference.txt').read_text(encoding='utf-8').splitlines()
            if l.strip() and not l.startswith('#')]

def is_own_error(l):
    return '<ERROR>' in l and (OWN in l.replace('dejvax-azores-env', '') or 'sec-0043+0011' in l)

def verify(text):
    lines = text.splitlines()
    mounted = {m.group(1) for l in lines if (m := re.search(r'has been mounted\. \(package_name: ([^,]+),', l))}
    ref = reference()
    maps = {}
    for name, prefixes in GROUPS.items():
        want = [p for p in ref if p.startswith(prefixes)]
        missing = [p for p in want if p not in mounted]
        maps[name] = {'expected': len(want), 'mounted': len(want) - len(missing), 'missing': missing, 'pass': bool(want) and not missing}
    own = sorted(m for m in mounted if m.startswith(OWN))
    own_err = [l for l in lines if is_own_error(l)]
    res = {'maps': maps, 'own_package_mounted': own, 'map_loaded': any('Map loaded' in l for l in lines),
           'own_errors': own_err[:20], 'other_error_count': sum('<ERROR>' in l for l in lines) - len(own_err)}
    res['pass'] = all(m['pass'] for m in maps.values()) and bool(own) and res['map_loaded'] and not own_err
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('log'); ap.add_argument('--out', default=str(ROOT / 'data'))
    a = ap.parse_args()
    res = verify(Path(a.log).read_text(encoding='utf-8', errors='replace'))
    Path(a.out).mkdir(exist_ok=True)
    (Path(a.out) / 'promods_verification.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    for k, v in res['maps'].items(): print('%-26s %s %d/%d %s' % (k, 'PASS' if v['pass'] else 'FAIL', v['mounted'], v['expected'], v['missing'] or ''))
    print('own package:', res['own_package_mounted'], '| map loaded:', res['map_loaded'], '| own errors:', len(res['own_errors']))
    print('RESULT', 'PASS' if res['pass'] else 'FAIL'); return 0 if res['pass'] else 1

if __name__ == '__main__':
    sys.exit(main())
