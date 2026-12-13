#!/usr/bin/env python
"""Geographic projection config + scale comparison (1:10, 1:15, 1:19) for the Azores.

Local equirectangular projection around an anchor; ETS2 axes: X east, Z south, sector = 4000 units.
game_units = real_metres / ratio (1 game unit = 1 in-game metre). ANCHOR IS AN UNVERIFIED ESTIMATE
(Cabo da Roca ~ sector x=-24, docs/SECTOR_REGISTRY.md) until measured in the editor and re-fitted with
MCP `calibrate_geo_projection`. Island boxes are approximate public lat/lon extents.
Usage: python -I tools/geo_projection.py [--write]
"""
import json, math, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SECTOR = 4000.0
EARTH = 6371008.8
ANCHOR = {'name': 'Cabo da Roca (estimate)', 'lat': 38.7804, 'lon': -9.4986, 'x': -94000.0, 'z': 44000.0, 'verified': False}
ISLANDS = {  # lat_min, lat_max, lon_min, lon_max (approx.)
    'Santa Maria': (36.93, 37.02, -25.18, -25.02), 'Sao Miguel': (37.70, 37.92, -25.86, -25.13),
    'Terceira': (38.63, 38.81, -27.38, -27.03), 'Graciosa': (39.00, 39.11, -28.08, -27.93),
    'Sao Jorge': (38.52, 38.77, -28.40, -27.72), 'Pico': (38.37, 38.58, -28.55, -28.00),
    'Faial': (38.50, 38.62, -28.80, -28.58), 'Flores': (39.40, 39.53, -31.30, -31.12),
    'Corvo': (39.66, 39.72, -31.12, -31.08)}
RATIOS = (10, 15, 19)

def project(lat, lon, ratio, a=ANCHOR):
    k = math.pi / 180 * EARTH / ratio
    return (a['x'] + (lon - a['lon']) * k * math.cos(math.radians(a['lat'])),
            a['z'] - (lat - a['lat']) * k)

def table():
    out = {}
    for r in RATIOS:
        isl = {}
        for n, (la0, la1, lo0, lo1) in ISLANDS.items():
            x0, z1 = project(la0, lo0, r); x1, z0 = project(la1, lo1, r)
            sx0, sx1, sz0, sz1 = (math.floor(v / SECTOR) for v in (x0, x1, z0, z1))
            isl[n] = {'x': [round(x0), round(x1)], 'z': [round(z0), round(z1)],
                      'size_m': [round(x1 - x0), round(z1 - z0)], 'sectors_x': [sx0, sx1], 'sectors_y': [sz0, sz1],
                      'sector_count': (sx1 - sx0 + 1) * (sz1 - sz0 + 1)}
        out[f'1:{r}'] = isl
    return out

def main():
    t = table()
    cfg = {'projection': 'local equirectangular', 'sector_size': SECTOR, 'anchor': ANCHOR,
           'ratio_selected': 19, 'ratio_outside_cities': 19, 'ratio_in_cities': 10, 'ratio_note': 'user, 2026-12-13: 1:19 outside cities, 1:10 in cities (as SCS does)', 'ratio_approved_by': 'user, 2026-12-13', 'ratios_compared': list(RATIOS), 'axes': 'x east, z south (z=-north)',
           'islands_latlon_approx': ISLANDS, 'islands_game': t}
    for k, isl in t.items():
        sm = isl['Sao Miguel']
        print(k, 'Sao Miguel', sm['size_m'], 'm, sectors x', sm['sectors_x'], 'y', sm['sectors_y'], 'n=', sm['sector_count'],
              '| Flores x sectors', isl['Flores']['sectors_x'])
    if '--write' in sys.argv:
        (R / 'data' / 'geo_projection.json').write_text(json.dumps(cfg, indent=1) + '\n')

if __name__ == '__main__': main()
