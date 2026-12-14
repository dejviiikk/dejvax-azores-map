import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import check_compat as cc

MAN = b'package_version: "0.0.1"\ndisplay_name: "x"\nauthor: "a"\ncategory[]: "map"\ncompatible_versions[]: "1.62.*"'
HEAD = bytes.fromhex('8b03000061047500') + b'\0' * 24
import struct
def desc_for(x, y, pad=0):
    u = 4000 * 256
    return struct.pack('<I4i', 3, x * u - pad, y * u - pad, (x + 1) * u + pad, (y + 1) * u + pad) + b'\0' * 20
DESC = desc_for(-43, 11)

def sector(x='-0043', y='+0011', **over):
    files = {}
    for e in cc.SEC_EXT:
        files[f'map/europe/sec{x}{y}.{e}'] = DESC if e == 'desc' else HEAD
    for e, v in over.items(): files[f'map/europe/sec{x}{y}.{e}'] = v
    return files

def run(files, occ=None, hfs=None):
    return {r: s for r, s, _ in cc.check(list(files), lambda n: files[n], occ, hfs)}

class T(unittest.TestCase):
    def test_collision_fails(self):
        r = run({'manifest.sii': MAN, **sector('-0001', '+0002')}, {(-1, 2)}, set()); self.assertEqual(r['R2'], 'FAIL')
    def test_hashfs_collision_fails(self):
        r = run({'manifest.sii': MAN, **sector()}, set(), {(-43, 11)}); self.assertEqual(r['R2b'], 'FAIL')
    def test_free_sector_passes(self):
        r = run({'manifest.sii': MAN, **sector()}, {(-1, 2)}, {(5, 5)})
        for k in ('R2', 'R2b', 'R6', 'R7', 'R4'): self.assertEqual(r[k], 'PASS', k)
    def test_missing_inventory_is_skip(self):
        r = run({'manifest.sii': MAN, **sector()}, None, None); self.assertEqual(r['R2'], 'SKIP'); self.assertEqual(r['R2b'], 'SKIP')
    def test_mbd_fails(self):
        self.assertEqual(run({'manifest.sii': MAN, 'map/europe.mbd': b''}, set())['R3'], 'FAIL')
    def test_foreign_file_fails(self):
        self.assertEqual(run({'manifest.sii': MAN, 'def/city/lisboa.sii': b''}, set())['R4'], 'FAIL')
    def test_empty_not_buildable(self):
        self.assertEqual(run({'manifest.sii': MAN}, set())['R6'], 'FAIL')
    def test_empty_sector_files_fail(self):
        self.assertEqual(run({'manifest.sii': MAN, **sector(base=b'')}, set(), set())['R6'], 'FAIL')
    def test_incomplete_sector_fails(self):
        f = {'manifest.sii': MAN, **sector()}; del f['map/europe/sec-0043+0011.snd']
        self.assertEqual(run(f, set(), set())['R6'], 'FAIL')
    def test_corrupt_header_fails(self):
        r = run({'manifest.sii': MAN, **sector(data=b'\xff' * 40)}, set(), set()); self.assertEqual(r['R7'], 'FAIL')
    def test_bad_desc_size_fails(self):
        self.assertEqual(run({'manifest.sii': MAN, **sector(desc=b'\x03' * 10)}, set(), set())['R7'], 'FAIL')
    def test_sii_own_prefix_passes(self):
        sii = b'SiiNunit\n{\ncity : city.dejvax_azores_pdl\n{\n name: "x"\n}\n}\n'
        self.assertEqual(run({'manifest.sii': MAN, 'def/city.dejvax_azores.sii': sii})['R5'], 'PASS')
    def test_sii_foreign_unit_fails(self):
        sii = b'SiiNunit\n{\ncity : city.lisboa\n{\n}\n}\n'
        self.assertEqual(run({'manifest.sii': MAN, 'def/dejvax_azores.sii': sii})['R5'], 'FAIL')
    def test_sii_unbalanced_fails(self):
        self.assertEqual(run({'manifest.sii': MAN, 'def/dejvax_azores.sii': b'SiiNunit\n{\ncity : dejvax_azores_a\n{\n}\n'})['R5'], 'FAIL')
    def test_sii_duplicate_unit_fails(self):
        u = b'city : city.dejvax_azores_a\n{\n}\n'
        self.assertEqual(run({'manifest.sii': MAN, 'def/dejvax_azores.sii': b'SiiNunit\n{\n' + u + u + b'}\n'})['R5'], 'FAIL')
    def test_sii_duplicate_across_files_fails(self):
        f = b'SiiNunit\n{\ncity : city.dejvax_azores_a\n{\n}\n}\n'
        self.assertEqual(run({'manifest.sii': MAN, 'def/dejvax_azores_1.sii': f, 'def/dejvax_azores_2.sii': f})['R5'], 'FAIL')
    def test_desc_bounds_at_origin_fail(self):
        r = run({'manifest.sii': MAN, **sector(desc=desc_for(0, 0))}, set(), set()); self.assertEqual(r['R7'], 'FAIL')
    def test_desc_bounds_with_padding_pass(self):
        r = run({'manifest.sii': MAN, **sector(desc=desc_for(-43, 11, 5000))}, set(), set()); self.assertEqual(r['R7'], 'PASS')
    def test_optional_layer_ok_and_bad_header_fails(self):
        ok = run({'manifest.sii': MAN, **sector(layer=HEAD + b'\xff' * 8)}, set(), set()); self.assertEqual(ok['R7'], 'PASS')
        bad = run({'manifest.sii': MAN, **sector(layer=b'\x01' * 32)}, set(), set()); self.assertEqual(bad['R7'], 'FAIL')
    def test_missing_icon_fails(self):
        self.assertEqual(run({'manifest.sii': MAN + b'\nicon: "mod_icon.jpg"'})['R1'], 'FAIL')

if __name__ == '__main__':
    unittest.main()


def test_r7_accepts_editor_empty_data_24b():
    """Recomputed terrain-only sectors have a 24 B header-only .data (0.0.3)."""
    import struct as st
    from check_compat import sector_problems
    head = b'\x00' * 8
    desc = st.pack('<i4i', 0, -43 * 4000 * 256, 12 * 4000 * 256, -42 * 4000 * 256, 13 * 4000 * 256)
    desc += b'\x00' * (40 - len(desc))
    files = {e: e for e in ('aux', 'base', 'data', 'desc', 'snd')}
    blobs = {'aux': head + b'\x00' * 20, 'base': head + b'\x00' * 20, 'data': head + b'\x00' * 16,
             'snd': head + b'\x00' * 20, 'desc': desc}
    comp, problems = sector_problems('sec-0043+0012', files, lambda f: blobs[f])
    assert not comp
    assert not [p for p in problems if 'too short' in p]
    blobs['data'] = head + b'\x00' * 8
    assert any('data too short' in p for p in sector_problems('sec-0043+0012', files, lambda f: blobs[f])[1])
