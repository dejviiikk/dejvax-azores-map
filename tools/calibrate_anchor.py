#!/usr/bin/env python
"""Offline anchor fit from measured reference points (cross-check for MCP calibrate_geo_projection).

Input JSON: [{"name": "...", "lat": 38.78, "lon": -9.49, "x": -94000, "z": 44000}, ...] (game coordinates measured in the editor).
Model: fixed ratio (default 1:19), no rotation, translation only, cos(lat) taken at the westmost point
(closest to the Azores). Prints residuals; --write stores the anchor in data/geo_projection.json
(verified=true only when max residual <= --max-residual, default 500 units).
Usage: python -I tools/calibrate_anchor.py points.json [--ratio 19] [--max-residual 500] [--write]
"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo_projection as g

def fit_anchor(points, ratio=g.RATIO_OUTSIDE):
    if len(points) < 2: raise ValueError('need at least 2 reference points')
    ref = min(points, key=lambda p: p['lon'])
    k = g.M_PER_DEG / ratio
    cosr = math.cos(math.radians(ref['lat']))
    tx = [p['x'] - (p['lon'] - ref['lon']) * k * cosr for p in points]
    tz = [p['z'] + (p['lat'] - ref['lat']) * k for p in points]
    x0, z0 = sum(tx) / len(tx), sum(tz) / len(tz)
    anchor = {'name': f"calibrated at {ref.get('name', 'ref')}", 'lat': ref['lat'], 'lon': ref['lon'], 'x': round(x0, 1), 'z': round(z0, 1)}
    res = []
    for p in points:
        px, pz = g.project(p['lat'], p['lon'], ratio, anchor)
        res.append({'name': p.get('name'), 'dx': round(px - p['x'], 1), 'dz': round(pz - p['z'], 1), 'err': round(math.hypot(px - p['x'], pz - p['z']), 1)})
    errs = [r['err'] for r in res]
    return anchor, res, {'rms': round(math.sqrt(sum(e * e for e in errs) / len(errs)), 1), 'max': max(errs)}

def preview_anchor(lat, lon, anchor, ratio=g.RATIO_OUTSIDE):
    """Anchor for preview_geo_import: a point near the data (<250 km) with its projected game position."""
    x, z = g.project(lat, lon, ratio, anchor)
    return {'lat': lat, 'lon': lon, 'x': round(x, 1), 'z': round(z, 1)}

def main(argv):
    if not argv or argv[0].startswith('-'): print(__doc__); return 2
    pts = json.loads(Path(argv[0]).read_text(encoding='utf-8'))
    opt = lambda n, d: float(argv[argv.index(n) + 1]) if n in argv else d
    ratio, limit = opt('--ratio', g.RATIO_OUTSIDE), opt('--max-residual', 500)
    anchor, res, st = fit_anchor(pts, ratio)
    for r in res: print(r)
    print('rms', st['rms'], 'max', st['max'], 'anchor', anchor)
    ok = st['max'] <= limit
    print('verified' if ok else f'NOT verified (max residual {st["max"]} > {limit}); use only the nearest points')
    print('preview anchor Ponta Delgada:', preview_anchor(37.7412, -25.6756, anchor, ratio))
    if '--write' in argv:
        f = g.R / 'data' / 'geo_projection.json'; cfg = json.loads(f.read_text(encoding='utf-8'))
        cfg['anchor'] = dict(anchor, verified=ok); cfg['calibration'] = {'points': pts, 'residuals': res, 'stats': st, 'ratio': ratio}
        f.write_text(json.dumps(cfg, indent=1, ensure_ascii=False) + '\n', encoding='utf-8'); print('written', f)
    return 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
