#!/usr/bin/env python
"""Own-sector bookkeeping: SHA-256 checksums, safe backups, draft/sector registry.

  checksums            write data/sector_checksums.json for src/mod/map/europe
  verify               compare current sector files against data/sector_checksums.json (exit 1 on drift)
  backup               copy src/mod/map to backups/<UTC>/ (never overwrites), write SHA256SUMS, re-verify the copy
  register DRAFT_ID LABEL SECTOR [SECTOR...]
                       record an exported draft in data/sector_registry.json (after mcp__ets2__export_map_sectors)
  drafts               print the registry
Back up BEFORE every export/overwrite of sector files (the MCP export itself refuses to overwrite).
Usage: python -I tools/sector_tool.py <command> [args]
"""
import datetime, hashlib, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECDIR = ROOT / 'src' / 'mod' / 'map' / 'europe'
SUMS = ROOT / 'data' / 'sector_checksums.json'
REG = ROOT / 'data' / 'sector_registry.json'

def sha256(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def current(): return {p.name: sha256(p) for p in sorted(SECDIR.glob('sec*')) if p.is_file()}
def utcnow(): return datetime.datetime.now(datetime.timezone.utc)

def cmd_checksums():
    cur = current(); SUMS.write_text(json.dumps(cur, indent=1), encoding='utf-8'); print(f'{len(cur)} file(s) -> {SUMS}'); return 0

def verify_against(files, expected):
    drift = [f'changed: {n}' for n in expected if n in files and files[n] != expected[n]]
    drift += [f'missing: {n}' for n in expected if n not in files] + [f'untracked: {n}' for n in files if n not in expected]
    return drift

def cmd_verify():
    if not SUMS.exists(): print('no data/sector_checksums.json; run checksums'); return 1
    drift = verify_against(current(), json.loads(SUMS.read_text(encoding='utf-8')))
    print('OK: sector files match recorded SHA-256' if not drift else '\n'.join(drift)); return 1 if drift else 0

def cmd_backup():
    files = current()
    if not files: print('nothing to back up'); return 1
    dest = ROOT / 'backups' / utcnow().strftime('%Y%m%dT%H%M%SZ')
    if dest.exists(): print('backup dir exists, refusing to overwrite'); return 1
    dest.mkdir(parents=True)
    for n in files: shutil.copy2(SECDIR / n, dest / n)
    copy = {p.name: sha256(p) for p in sorted(dest.glob('sec*'))}
    if copy != files: print('BACKUP VERIFY FAILED'); return 1
    (dest / 'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n, h in files.items()), encoding='utf-8')
    print(f'backed up {len(files)} file(s) to {dest} (verified)'); return 0

def load_reg(): return json.loads(REG.read_text(encoding='utf-8')) if REG.exists() else {'entries': []}

def cmd_register(args):
    if len(args) < 3: print(__doc__); return 2
    draft, label, sectors = args[0], args[1], args[2:]
    reg = load_reg()
    reg['entries'].append({'draftId': draft, 'label': label, 'sectors': sectors, 'exportedUtc': utcnow().isoformat(timespec='seconds'),
                           'sha256': {n: h for n, h in current().items() if any(n.startswith(s + '.') for s in sectors)}})
    REG.write_text(json.dumps(reg, indent=1, ensure_ascii=False), encoding='utf-8'); print('registered', draft, sectors); return 0

def cmd_drafts():
    for e in load_reg()['entries']: print(e['draftId'], e['exportedUtc'], e['sectors'], e['label'])
    return 0

def main(argv):
    if not argv: print(__doc__); return 2
    c, a = argv[0], argv[1:]
    return {'checksums': cmd_checksums, 'verify': cmd_verify, 'backup': cmd_backup, 'drafts': cmd_drafts}.get(c, lambda: cmd_register(a) if c == 'register' else (print(__doc__) or 2))()

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
