import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import geo_projection as g
import calibrate_anchor as c

TRUE = {'lat': 38.7076, 'lon': -9.1366, 'x': -91000.0, 'z': 45000.0}  # same lat as the westmost test point (model uses cos at that latitude)
def pts(noise=0.0):
    out = []
    for n, la, lo in (('A', 38.7076, -9.1366), ('B', 37.9515, -8.8760), ('C', 41.1406, -8.6118), ('D', 37.0144, -7.9659)):
        x, z = g.project(la, lo, 19, TRUE)
        out.append({'name': n, 'lat': la, 'lon': lo, 'x': x + noise, 'z': z - noise})
    return out

class Fit(unittest.TestCase):
    def test_exact_data_zero_residual(self):
        a, res, st = c.fit_anchor(pts()); self.assertLess(st['max'], 1.0)
    def test_recovers_offset(self):
        a, res, st = c.fit_anchor(pts(250.0))  # same shift on every point -> still zero residual
        self.assertLess(st['max'], 1.0)
    def test_outlier_raises_residual(self):
        p = pts(); p[2]['x'] += 3000
        self.assertGreater(c.fit_anchor(p)[2]['max'], 500)
    def test_needs_two_points(self):
        with self.assertRaises(ValueError): c.fit_anchor(pts()[:1])
    def test_preview_anchor_matches_projection(self):
        a, _, _ = c.fit_anchor(pts()); pa = c.preview_anchor(37.7412, -25.6756, a)
        x, z = g.project(37.7412, -25.6756, 19, a); self.assertAlmostEqual(pa['x'], x, delta=0.1)
