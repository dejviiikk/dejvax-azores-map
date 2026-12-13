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
# Regions: rural frame 1:19, cities 1:10 (user decision 2026-12-13). City boxes are rough estimates to verify in editor.
REGIONS = [
    {'name': 'Ponta Delgada', 'kind': 'city', 'ratio': 10, 'bbox_latlon': (37.72, 37.77, -25.72, -25.62), 'transition_m': 600},
    {'name': 'Angra do Heroismo', 'kind': 'city', 'ratio': 10, 'bbox_latlon': (38.64, 38.67, -27.25, -27.19), 'transition_m': 600},
    {'name': 'Horta', 'kind': 'city', 'ratio': 10, 'bbox_latlon': (38.51, 38.55, -28.65, -28.60), 'transition_m': 600},
]
RATIO_OUTSIDE = 19
REGIONS = [{'name': n, 'kind': 'rural', 'ratio': RATIO_OUTSIDE, 'bbox_latlon': b} for n, b in ISLANDS.items()] + REGIONS
M_PER_DEG = math.pi / 180 * EARTH

def project(lat, lon, ratio, a=ANCHOR):
    k = math.pi / 180 * EARTH / ratio
    return (a['x'] + (lon - a['lon']) * k * math.cos(math.radians(a['lat'])),
            a['z'] - (lat - a['lat']) * k)

def dist_to_bbox_m(lat, lon, bbox):
    """Real-world metres from the point to the box (0 inside)."""
    la0, la1, lo0, lo1 = bbox
    dlat = max(la0 - lat, 0, lat - la1)
    dlon = max(lo0 - lon, 0, lon - lo1)
    return math.hypot(dlat * M_PER_DEG, dlon * M_PER_DEG * math.cos(math.radians(lat)))

def ratio_at(lat, lon, regions=None):
    """Ratio (real metres per game unit) at a point: 1:10 inside a city, 1:19 elsewhere,
    in the transition band 1/ratio is interpolated linearly (so game scale 1/r varies linearly)."""
    inv = 1.0 / RATIO_OUTSIDE
    for r in (regions or REGIONS):
        if r['kind'] != 'city': continue
        d = dist_to_bbox_m(lat, lon, r['bbox_latlon'])
        band = r.get('transition_m', 0)
        if d <= 0: w = 1.0
        elif band > 0 and d < band: w = 1.0 - d / band
        else: continue
        inv = max(inv, (1 - w) / RATIO_OUTSIDE + w / r['ratio'])
    return 1.0 / inv

def city_game_box(region, anchor=ANCHOR):
    """Game-unit box (x0, z0, x1, z1) of a city at its own ratio, centred on its 1:19 projected centre."""
    la0, la1, lo0, lo1 = region['bbox_latlon']
    cx, cz = project((la0 + la1) / 2, (lo0 + lo1) / 2, RATIO_OUTSIDE, anchor)
    e = city_extent_sectors(region); hw, hh = e['size'][0] / 2, e['size'][1] / 2
    return (cx - hw, cz - hh, cx + hw, cz + hh)

def city_growth(region):
    """Units per side the city grows at its ratio vs 1:19; the surrounding 1:19 terrain must shift outward by this much."""
    la0, la1, lo0, lo1 = region['bbox_latlon']
    w19 = (lo1 - lo0) * M_PER_DEG * math.cos(math.radians((la0 + la1) / 2)) / RATIO_OUTSIDE
    h19 = (la1 - la0) * M_PER_DEG / RATIO_OUTSIDE
    e = city_extent_sectors(region)
    return {'x': round((e['size'][0] - w19) / 2), 'z': round((e['size'][1] - h19) / 2)}

def city_sectors(region, anchor=ANCHOR):
    """Sectors (sx, sz) touched by the city's game box plus its transition band at the city ratio."""
    x0, z0, x1, z1 = city_game_box(region, anchor)
    pad = region.get('transition_m', 0) / region['ratio']
    return {(sx, sz) for sx in range(math.floor((x0 - pad) / SECTOR), math.floor((x1 + pad) / SECTOR) + 1)
            for sz in range(math.floor((z0 - pad) / SECTOR), math.floor((z1 + pad) / SECTOR) + 1)}

def load_occupied_sectors():
    import csv
    f = R / 'data' / 'occupied_sectors.csv'
    return {(int(r['x']), int(r['y'])) for r in csv.DictReader(f.open(encoding='utf-8'))} if f.exists() else set()

def region_problems(regions=None, occupied=None, anchor=ANCHOR):
    """Static checks: city inside a rural frame, ratios sane, city bands do not overlap, extent in sectors."""
    regions = regions or REGIONS
    probs, cities = [], [r for r in regions if r['kind'] == 'city']
    rural = [r for r in regions if r['kind'] == 'rural']
    for c in cities:
        la0, la1, lo0, lo1 = c['bbox_latlon']
        if not any(r['bbox_latlon'][0] <= la0 and la1 <= r['bbox_latlon'][1] and r['bbox_latlon'][2] <= lo0 and lo1 <= r['bbox_latlon'][3] for r in rural):
            probs.append(f"{c['name']}: bbox not inside any rural region")
        if c['ratio'] >= RATIO_OUTSIDE: probs.append(f"{c['name']}: city ratio must be < {RATIO_OUTSIDE}")
        if c.get('transition_m', 0) < 0: probs.append(f"{c['name']}: negative transition_m")
    for i, a in enumerate(cities):
        for b in cities[i + 1:]:
            ba, bb = a['bbox_latlon'], b['bbox_latlon']
            if not (ba[1] < bb[0] or bb[1] < ba[0] or ba[3] < bb[2] or bb[3] < ba[2]): probs.append(f"{a['name']} overlaps {b['name']}")
    if occupied is not None:
        for c in cities:
            hit = sorted(city_sectors(c, anchor) & occupied)
            if hit: probs.append(f"{c['name']}: game box overlaps occupied sectors {hit[:5]}")
    for i, a in enumerate(cities):
        for b in cities[i + 1:]:
            shared = sorted(city_sectors(a, anchor) & city_sectors(b, anchor))
            if shared: probs.append(f"{a['name']} and {b['name']} share sectors {shared[:5]}")
    return probs

def city_extent_sectors(region):
    """Game size (units) and number of 4000-unit sectors a city covers at its own ratio."""
    la0, la1, lo0, lo1 = region['bbox_latlon']
    h = (la1 - la0) * M_PER_DEG / region['ratio']
    w = (lo1 - lo0) * M_PER_DEG * math.cos(math.radians((la0 + la1) / 2)) / region['ratio']
    return {'size': [round(w), round(h)], 'sectors_min': math.ceil(w / SECTOR) * math.ceil(h / SECTOR)}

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
           'regions': [dict(r, bbox_latlon=list(r['bbox_latlon'])) for r in REGIONS], 'islands_latlon_approx': ISLANDS, 'islands_game': t}
    for k, isl in t.items():
        sm = isl['Sao Miguel']
        print(k, 'Sao Miguel', sm['size_m'], 'm, sectors x', sm['sectors_x'], 'y', sm['sectors_y'], 'n=', sm['sector_count'],
              '| Flores x sectors', isl['Flores']['sectors_x'])
    if '--write' in sys.argv:
        (R / 'data' / 'geo_projection.json').write_text(json.dumps(cfg, indent=1) + '\n')

if __name__ == '__main__': main()
