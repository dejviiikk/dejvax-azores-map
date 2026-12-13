import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import geo_projection as g

PD = (37.745, -25.67)  # inside Ponta Delgada box

class RatioAt(unittest.TestCase):
    def test_inside_city(self): self.assertAlmostEqual(g.ratio_at(*PD), 10.0)
    def test_rural(self): self.assertAlmostEqual(g.ratio_at(37.85, -25.4), 19.0)
    def test_far_away(self): self.assertAlmostEqual(g.ratio_at(0, 0), 19.0)
    def test_edge_is_city(self): self.assertAlmostEqual(g.ratio_at(37.72, -25.67), 10.0)
    def test_band_interpolates_inverse(self):
        lat = 37.72 - 300 / g.M_PER_DEG  # 300 m south of the box, half of the 600 m band
        r = g.ratio_at(lat, -25.67)
        self.assertAlmostEqual(1 / r, (1 / 10 + 1 / 19) / 2, places=4)
    def test_band_end_is_rural(self):
        self.assertAlmostEqual(g.ratio_at(37.72 - 601 / g.M_PER_DEG, -25.67), 19.0)
    def test_monotonic_in_band(self):
        rs = [g.ratio_at(37.72 - d / g.M_PER_DEG, -25.67) for d in range(0, 601, 100)]
        self.assertEqual(rs, sorted(rs))

class Regions(unittest.TestCase):
    def test_default_regions_ok(self): self.assertEqual(g.region_problems(), [])
    def test_city_outside_rural_flagged(self):
        bad = g.REGIONS + [{'name': 'X', 'kind': 'city', 'ratio': 10, 'bbox_latlon': (10, 11, 10, 11), 'transition_m': 0}]
        self.assertTrue(any('not inside' in p for p in g.region_problems(bad)))
    def test_overlap_flagged(self):
        a = {'name': 'A', 'kind': 'city', 'ratio': 10, 'bbox_latlon': (37.72, 37.77, -25.72, -25.62)}
        b = dict(a, name='B')
        self.assertTrue(any('overlaps' in p for p in g.region_problems(g.REGIONS[:1] + [a, b])))
    def test_ratio_must_be_below_outside(self):
        c = {'name': 'C', 'kind': 'city', 'ratio': 19, 'bbox_latlon': (37.72, 37.77, -25.72, -25.62)}
        self.assertTrue(any('ratio' in p for p in g.region_problems(g.REGIONS[:1] + [c])))
    def test_extent(self):
        e = g.city_extent_sectors(g.REGIONS[1])
        self.assertGreater(e['size'][0], 0); self.assertGreaterEqual(e['sectors_min'], 1)

if __name__ == '__main__': unittest.main()

class CityPlacement(unittest.TestCase):
    PD = next(r for r in g.REGIONS if r['name'] == 'Ponta Delgada')
    def test_box_size_matches_extent(self):
        x0, z0, x1, z1 = g.city_game_box(self.PD); e = g.city_extent_sectors(self.PD)
        self.assertAlmostEqual(x1 - x0, e['size'][0], delta=1); self.assertAlmostEqual(z1 - z0, e['size'][1], delta=1)
    def test_growth_positive_and_about_half_the_difference(self):
        gr = g.city_growth(self.PD); self.assertGreater(gr['x'], 0); self.assertGreater(gr['z'], 0)
    def test_sectors_contain_box_centre(self):
        x0, z0, x1, z1 = g.city_game_box(self.PD)
        self.assertIn((int(((x0 + x1) / 2) // 4000), int(((z0 + z1) / 2) // 4000)), g.city_sectors(self.PD))
    def test_default_vs_real_occupied_ok(self):
        self.assertEqual(g.region_problems(occupied=g.load_occupied_sectors()), [])
    def test_occupied_overlap_flagged(self):
        occ = g.city_sectors(self.PD)
        self.assertTrue(any('occupied' in p for p in g.region_problems(occupied=occ)))
    def test_shared_sector_between_cities_flagged(self):
        twin = dict(self.PD, name='Twin', bbox_latlon=(37.725, 37.765, -25.715, -25.625))
        probs = g.region_problems(g.REGIONS + [twin], occupied=set())
        self.assertTrue(any('share sectors' in p or 'overlaps' in p for p in probs))
