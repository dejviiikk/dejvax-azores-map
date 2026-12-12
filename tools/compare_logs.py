#!/usr/bin/env python
"""Compare two ETS2 logs (before/after a change): new/resolved error and warning categories, mod set,
map-load milestones. Numbers and addresses are normalised so the same message groups together.
Exit 1 if the AFTER log has error/warning categories (or count increases) that BEFORE did not.
Usage: python -I tools/compare_logs.py BEFORE.log AFTER.log [--json out.json]
"""
import argparse, collections, json, re, sys
from pathlib import Path

LINE = re.compile(r'^[\d:.]+ : <(ERROR|WARNING)> (.*)$')
MILESTONE = re.compile(r'Map loaded|Map sectors loading finished|Map base sectors successfully|Map \'.*\' loading started')

def norm(msg):
    msg = re.sub(r'0x[0-9A-Fa-f]+', '0xN', msg)
    return re.sub(r'\d+', 'N', msg)[:90]

def parse(text):
    cats = {'ERROR': collections.Counter(), 'WARNING': collections.Counter()}
    mods, miles = [], []
    for l in text.splitlines():
        if m := LINE.match(l): cats[m.group(1)][norm(m.group(2))] += 1
        if 'Active local mod' in l: mods.append(l.split('Active local mod', 1)[1].strip().split()[0])
        if MILESTONE.search(l): miles.append(re.sub(r'^[\d:.]+ : ', '', l).strip())
    return {'errors': cats['ERROR'], 'warnings': cats['WARNING'], 'mods': sorted(set(mods)), 'milestones': miles}

def diff_counters(a, b):
    new = {k: b[k] for k in b if k not in a}
    gone = {k: a[k] for k in a if k not in b}
    changed = {k: (a[k], b[k]) for k in a if k in b and a[k] != b[k]}
    return {'new': new, 'resolved': gone, 'changed': changed}

def compare(before, after):
    out = {kind: diff_counters(before[kind], after[kind]) for kind in ('errors', 'warnings')}
    out['mods'] = {'added': sorted(set(after['mods']) - set(before['mods'])), 'removed': sorted(set(before['mods']) - set(after['mods']))}
    out['milestones'] = {'before': before['milestones'], 'after': after['milestones']}
    out['totals'] = {k: (sum(before[k].values()), sum(after[k].values())) for k in ('errors', 'warnings')}
    out['regression'] = any(out[k]['new'] or any(b > a for a, b in out[k]['changed'].values()) for k in ('errors', 'warnings'))
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('before'); ap.add_argument('after'); ap.add_argument('--json')
    a = ap.parse_args()
    rd = lambda p: parse(Path(p).read_text(encoding='utf-8', errors='replace'))
    res = compare(rd(a.before), rd(a.after))
    for k in ('errors', 'warnings'):
        print(f'{k}: {res["totals"][k][0]} -> {res["totals"][k][1]}')
        for name in ('new', 'resolved'):
            for msg, n in res[k][name].items(): print(f'  {name:8} x{n}  {msg}')
        for msg, (x, y) in res[k]['changed'].items(): print(f'  changed  {x} -> {y}  {msg}')
    print('mods added:', res['mods']['added'], 'removed:', res['mods']['removed'])
    print('REGRESSION' if res['regression'] else 'no regression')
    if a.json: Path(a.json).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    return 1 if res['regression'] else 0

if __name__ == '__main__':
    sys.exit(main())
