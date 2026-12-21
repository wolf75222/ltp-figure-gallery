import unittest

from ltpgal.text import first_hit, hits, norm


class TextTest(unittest.TestCase):
    def test_norm_ignores_case_and_punctuation(self):
        self.assertEqual(norm("PIC/MCC"), "pic mcc")
        self.assertEqual(norm("E×B drift"), "e x b drift")
        self.assertEqual(norm("Ar+ ions"), "ar+ ions")

    def test_plural_and_prefix(self):
        text = norm("Moment methods and realizability of closures")
        self.assertEqual(hits(["moment method", "realizab*", "closure"], text), ["moment method", "realizab*", "closure"])

    def test_word_boundaries(self):
        self.assertEqual(hits(["PIC"], norm("picture of a typical setup")), [])
        self.assertEqual(hits(["Ar"], norm("an argon discharge")), [])

    def test_first_hit_position(self):
        text = norm("Density profiles compared with the distribution function")
        self.assertLess(first_hit(["profile*"], text), first_hit(["distribution function*"], text))


if __name__ == "__main__":
    unittest.main()
