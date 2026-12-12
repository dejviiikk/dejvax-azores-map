import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import verify_promods as vp

def log(packages, extra=''):
    ls = [f'00:00:01.000 : [mod_package_manager] Mod "X" has been mounted. (package_name: {p}, version: 1, source: User mods)' for p in packages]
    return '\n'.join(ls) + '\n00:01:00.000 : Map loaded\n' + extra

ALL = vp.reference() + ['dejvax-azores-map-0.0.1']

class T(unittest.TestCase):
    def test_all_pass(self):
        r = vp.verify(log(ALL)); self.assertTrue(r['pass']); self.assertEqual(len(r['maps']), 4)
    def test_missing_map_fails(self):
        r = vp.verify(log([p for p in ALL if not p.startswith('promods-tgs-')])); self.assertFalse(r['pass'])
        self.assertFalse(r['maps']['ProMods The Great Steppe']['pass'])
    def test_missing_own_package_fails(self):
        self.assertFalse(vp.verify(log(vp.reference()))['pass'])
    def test_own_error_fails(self):
        r = vp.verify(log(ALL, '00:01:01.000 : <ERROR> Bad item in sec-0043+0011')); self.assertFalse(r['pass'])
    def test_foreign_error_ignored(self):
        r = vp.verify(log(ALL, '00:01:01.000 : <ERROR> Terrain point count mismatch uid 0x1')); self.assertTrue(r['pass'])
    def test_no_map_loaded_fails(self):
        self.assertFalse(vp.verify(log(ALL).replace('Map loaded', 'x'))['pass'])

if __name__ == '__main__':
    unittest.main()
