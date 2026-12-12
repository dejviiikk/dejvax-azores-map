import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import compare_logs as cl

A = "00:00:01.000 : <ERROR> Bad model 0x1F at line 12\n00:00:02.000 : <WARNING> slow\n00:00:03.000 : Active local mod promods-eu-map-v285\n"
B_SAME = "00:00:09.100 : <ERROR> Bad model 0x2A at line 99\n00:00:09.200 : <WARNING> slow\n00:00:09.300 : Active local mod promods-eu-map-v285\n"
B_NEW = B_SAME + "00:00:10.000 : <ERROR> Sector failed to load\n"

class T(unittest.TestCase):
    def test_same_after_normalisation(self):
        r = cl.compare(cl.parse(A), cl.parse(B_SAME)); self.assertFalse(r['regression'])
    def test_new_error_is_regression(self):
        r = cl.compare(cl.parse(A), cl.parse(B_NEW)); self.assertTrue(r['regression']); self.assertEqual(len(r['errors']['new']), 1)
    def test_resolved_not_regression(self):
        r = cl.compare(cl.parse(B_NEW), cl.parse(A)); self.assertFalse(r['regression']); self.assertEqual(len(r['errors']['resolved']), 1)
    def test_mod_diff(self):
        r = cl.compare(cl.parse(A), cl.parse(A + "00:00:04.000 : Active local mod dejvax-azores-map-0.0.1-dev\n"))
        self.assertEqual(r['mods']['added'], ['dejvax-azores-map-0.0.1-dev'])

if __name__ == '__main__':
    unittest.main()
