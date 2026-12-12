#!/usr/bin/env python
"""Read-only HashFS (v2) sector inventory for base game / DLC archives.

HashFS stores only CityHash64 hashes of paths, so we cannot list names. Instead we hash every candidate
`map/europe/sec<x><y>.base` inside a bounding box and report which hashes are present in the archive's
entry table. Nothing is extracted. Self-check: `map/europe.mbd` must be found in base_map.scs.

Usage: python -I tools/hashfs_inventory.py [--game DIR] [--out data] [--range X0 X1 Y0 Y1]
"""
import argparse, csv, json, struct, sys, zlib
from pathlib import Path

M = 0xFFFFFFFFFFFFFFFF
K0, K1, K2 = 0xc3a5c85c97cb3127, 0xb492b66fbe98f273, 0x9ae16a3b2f90404f
K3 = 0xc949d7c7509e6557

def _f64(b, i): return struct.unpack_from('<Q', b, i)[0]
def _f32(b, i): return struct.unpack_from('<I', b, i)[0]
def _rot(v, s): return v if s == 0 else ((v >> s) | (v << (64 - s))) & M
def _smix(v): return v ^ (v >> 47)
def _h16(u, v, mul):
    a = ((u ^ v) * mul) & M; a ^= a >> 47
    b = ((v ^ a) * mul) & M; b ^= b >> 47
    return (b * mul) & M
def _hash_len_16(u, v): return _h16(u, v, 0x9ddfea08eb382d69)

def _len_0_16(s):
    n = len(s)
    if n > 8:
        a = _f64(s, 0); b = _f64(s, n - 8)
        return _hash_len_16(a, _rot((b + n) & M, n)) ^ b
    if n >= 4:
        a = _f32(s, 0)
        return _hash_len_16((n + (a << 3)) & M, _f32(s, n - 4))
    if n > 0:
        a, b, c = s[0], s[n >> 1], s[n - 1]
        y = (a + (b << 8)) & 0xFFFFFFFF; z = (n + (c << 2)) & 0xFFFFFFFF
        return (_smix(((y * K2) ^ (z * K3)) & M) * K2) & M
    return K2

def _len_17_32(s):
    n = len(s)
    a = (_f64(s, 0) * K1) & M; b = _f64(s, 8)
    c = (_f64(s, n - 8) * K2) & M; d = (_f64(s, n - 16) * K0) & M
    return _hash_len_16((_rot((a - b) & M, 43) + _rot(c, 30) + d) & M,
                        (a + _rot(b ^ K3, 20) - c + n) & M)

def _wlp(s, i, a, b):
    w = _f64(s, i); x = _f64(s, i + 8); y = _f64(s, i + 16); z = _f64(s, i + 24)
    a = (a + w) & M; b = _rot((b + a + z) & M, 21); c = a
    a = (a + x + y) & M; b = (b + _rot(a, 44)) & M
    return (a + z) & M, (b + c) & M

def _len_33_64(s):
    n = len(s)
    z = _f64(s, 24)
    a = (_f64(s, 0) + (n + _f64(s, n - 16)) * K0) & M
    b = _rot((a + z) & M, 52); c = _rot(a, 37)
    a = (a + _f64(s, 8)) & M; c = (c + _rot(a, 7)) & M; a = (a + _f64(s, 16)) & M
    vf = (a + z) & M; vs = (b + _rot(a, 31) + c) & M
    a = (_f64(s, 16) + _f64(s, n - 32)) & M; z = _f64(s, n - 8)
    b = _rot((a + z) & M, 52); c = _rot(a, 37)
    a = (a + _f64(s, n - 24)) & M; c = (c + _rot(a, 7)) & M; a = (a + _f64(s, n - 16)) & M
    wf = (a + z) & M; ws = (b + _rot(a, 31) + c) & M
    r = _smix(((vf + ws) * K2 + (wf + vs) * K0) & M)
    return (_smix((r * K0 + vs) & M) * K2) & M

def cityhash64(s: bytes) -> int:
    n = len(s)
    if n <= 32:
        return _len_0_16(s) if n <= 16 else _len_17_32(s)
    if n <= 64:
        return _len_33_64(s)
    x = _f64(s, n - 40); y = (_f64(s, n - 16) + _f64(s, n - 56)) & M
    z = _hash_len_16((_f64(s, n - 48) + n) & M, _f64(s, n - 24))
    v = _wlp(s, n - 64, n, z); w = _wlp(s, n - 32, (y + K1) & M, x)
    x = (x * K1 + _f64(s, 0)) & M
    ln = (n - 1) & ~63; i = 0
    while True:
        x = (_rot((x + y + v[0] + _f64(s, i + 8)) & M, 37) * K1) & M
        y = (_rot((y + v[1] + _f64(s, i + 48)) & M, 42) * K1) & M
        x ^= w[1]; y = (y + v[0] + _f64(s, i + 40)) & M
        z = (_rot((z + w[0]) & M, 33) * K1) & M
        v = _wlp(s, i, (v[1] * K1) & M, (x + w[0]) & M)
        w = _wlp(s, i + 32, (z + w[1]) & M, (y + _f64(s, i + 16)) & M)
        z, x = x, z
        i += 64; ln -= 64
        if ln == 0: break
    return _hash_len_16((_hash_len_16(v[0], w[0]) + _smix(y) * K1 + z) & M, (_hash_len_16(v[1], w[1]) + x) & M)

def entry_hashes(path):
    with open(path, 'rb') as f:
        h = f.read(0x38)
        if h[:4] != b'SCS#': raise ValueError('not HashFS')
        ver, salt = struct.unpack_from('<HH', h, 4)
        if ver != 2 or h[8:12] != b'CITY': raise ValueError(f'unsupported HashFS version {ver}')
        count, tlen = struct.unpack_from('<II', h, 12)
        (start,) = struct.unpack_from('<Q', h, 28)
        f.seek(start); raw = zlib.decompress(f.read(tlen))
    return salt, {struct.unpack_from('<Q', raw, i * 16)[0] for i in range(count)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', default='D:/SteamLibrary/steamapps/common/Euro Truck Simulator 2')
    ap.add_argument('--out', default=str(Path(__file__).resolve().parent.parent / 'data'))
    ap.add_argument('--range', nargs=4, type=int, default=[-70, 70, -70, 70], metavar=('X0', 'X1', 'Y0', 'Y1'))
    a = ap.parse_args()
    game = Path(a.game); x0, x1, y0, y1 = a.range
    archives = sorted(game.glob('*.scs'))
    found, selfcheck, skipped = {}, None, []
    for p in archives:
        try:
            salt, hs = entry_hashes(p)
        except (ValueError, zlib.error, struct.error) as e:
            skipped.append((p.name, str(e))); continue
        if p.name == 'base_map.scs':
            selfcheck = cityhash64(b'map/europe.mbd') in hs
        sec = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)
               if cityhash64(f'map/europe/sec{x:+05d}{y:+05d}.base'.encode()) in hs]
        if sec: found[p.name] = sec
    out = Path(a.out); out.mkdir(exist_ok=True)
    if not selfcheck:
        print('SELF-CHECK FAILED: cannot find map/europe.mbd in base_map.scs; hash implementation or format wrong. Nothing written.')
        return 2
    with open(out / 'hashfs_sectors.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['x', 'y', 'archive'])
        for name, secs in sorted(found.items()):
            for x, y in secs: w.writerow([x, y, name])
    meta = {'selfcheck_europe_mbd': True, 'probed_range': a.range, 'archives_scanned': len(archives) - len(skipped),
            'skipped': skipped, 'sectors_per_archive': {k: len(v) for k, v in found.items()}}
    (out / 'hashfs_sectors_summary.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(meta, indent=1, ensure_ascii=False)); return 0

if __name__ == '__main__':
    sys.exit(main())
