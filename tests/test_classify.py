import unittest
from pathlib import Path

from ltpgal import classify, config

CFG = config.load(Path(__file__).resolve().parent.parent)


class ClassifyTest(unittest.TestCase):
    def fig(self, caption):
        return classify.figure(CFG, caption)

    def test_vdf_comparison(self):
        f = self.fig("VDF from the kinetic simulations (in gray) and reconstructed from the moment simulation results.")
        self.assertEqual(f["type"], "vdf")
        self.assertEqual(f["compares"], ["moments", "kinetic-solver"])
        self.assertIn("comparison", f["tags"])

    def test_first_mention_wins(self):
        f = self.fig("Perpendicular temperature profiles of the high-order moment closures compared to PIC simulations.")
        self.assertEqual(f["type"], "profiles")
        self.assertEqual(f["compares"], ["pic", "moments"])

    def test_kinetic_next_to_pic_is_not_a_second_method(self):
        self.assertEqual(self.fig("Colorplot from a fully kinetic 2D PIC simulation.")["compares"], ["pic"])

    def test_other(self):
        self.assertEqual(self.fig("The macroscopic parameters at t = 0.1.")["type"], "other")


if __name__ == "__main__":
    unittest.main()
