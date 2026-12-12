#!/usr/bin/env python
"""Summarise an ETS2 editor.log.txt / game.log.txt: mounted mods, map load milestones,
error categories, and HashFS archive entry counts (the game's own validation output)."""
import re, sys, json, collections
from pathlib import Path
log = Path(sys.argv[1]); out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('data')
txt = log.read_text(encoding='utf-8', errors='replace').splitlines()
mods = [re.search(r'Active local mod (\S+)', l).group(1) for l in txt if 'Active local mod' in l]
mounted = [re.search(r'package_name: ([^,]+)', l).group(1) for l in txt if 'has been mounted' in l]
hfs = {m.group(1): int(m.group(2)) for l in txt if (m := re.search(r'\[hashfs\] (\S+): Created and validated, (\d+) entries', l))}
cat = collections.Counter(re.sub(r'\d+', 'N', re.sub(r'0x[0-9A-Fa-f]+', '0xN', re.sub(r'^[\d:.]+ : <ERROR> ', '', l)))[:60] for l in txt if '<ERROR>' in l)
miles = [l for l in txt if re.search(r'Map loaded|Map sectors loading finished|Map base sectors successfully|Map \'.*\' loading started', l)]
res = {'active_mods': mods, 'mounted': mounted, 'errors': sum(cat.values()), 'warnings': sum('<WARNING>' in l for l in txt),
       'top_errors': cat.most_common(10), 'milestones': miles, 'hashfs_entries': hfs}
out.mkdir(exist_ok=True)
(out / 'log_analysis.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
(out / 'hashfs_entries.csv').write_text('archive,entries\n' + ''.join(f'{k},{v}\n' for k, v in sorted(hfs.items())), encoding='utf-8')
print(json.dumps({k: (v if k != 'hashfs_entries' else len(v)) for k, v in res.items() if k != 'active_mods'}, indent=1, ensure_ascii=False)); print(len(mods), 'active mods;', len(mounted), 'mounted; iberia present:', any('ib_rw' in m for m in mods))
