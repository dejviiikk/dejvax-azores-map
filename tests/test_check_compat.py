import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import check_compat as cc

MAN = b'package_version: "0.0.1"\ndisplay_name: "x"\nauthor: "a"\ncategory[]: "map"\ncompatible_versions[]: "1.62.*"'
def run(files, occ):
    return {r: s for r, s, _ in cc.check(list(files), lambda n: files[n], occ)}

class T(unittest.TestCase):
    def test_collision_fails(self):
        r = run({'manifest.sii': MAN, 'map/europe/sec-0001+0002.base': b''}, {(-1, 2)}); self.assertEqual(r['R2'], 'FAIL')
    def test_free_sector_passes(self):
        r = run({'manifest.sii': MAN, 'map/europe/sec-0043+0011.base': b''}, {(-1, 2)}); self.assertEqual(r['R2'], 'PASS'); self.assertEqual(r['R6'], 'PASS')
    def test_mbd_fails(self):
        self.assertEqual(run({'manifest.sii': MAN, 'map/europe.mbd': b''}, set())['R3'], 'FAIL')
    def test_foreign_file_fails(self):
        self.assertEqual(run({'manifest.sii': MAN, 'def/city/lisboa.sii': b''}, set())['R4/R5'], 'FAIL')
    def test_empty_not_buildable(self):
        self.assertEqual(run({'manifest.sii': MAN}, set())['R6'], 'FAIL')

if __name__ == '__main__':
    unittest.main()
