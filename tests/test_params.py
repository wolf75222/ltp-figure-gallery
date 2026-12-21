import unittest

from ltpgal.params import extract, merge


class ParamsTest(unittest.TestCase):
    def test_units_lists_and_ranges(self):
        p = extract("Ion flux at 13.56 MHz for p = 10, 20 and 50 Pa, V_rf = 300 V, B = 20 mT, 100 W")
        self.assertEqual(p, {"frequency": [13560000.0], "pressure": [10.0, 20.0, 50.0], "voltage": [300.0],
                             "field": [0.02], "power": [100.0]})

    def test_conversion_and_tex(self):
        self.assertEqual(extract("$p=$ 100 mTorr and 1 Torr"), {"pressure": [13.33, 133.3]})

    def test_ignores_energies_and_implausible_values(self):
        self.assertEqual(extract("5 eV electrons, 3 V/m field, 1e9 V"), {})

    def test_merge(self):
        self.assertEqual(merge({"pressure": [1.0]}, {"pressure": [1.0, 2.0]}), {"pressure": [1.0, 2.0]})


if __name__ == "__main__":
    unittest.main()
