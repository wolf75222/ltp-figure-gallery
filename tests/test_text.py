import unittest

from ltpgal.text import first_hit, hits, norm, tex_to_text, mend_ligatures, tidy_spacing, vocabulary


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


class LigatureTest(unittest.TestCase):
    def test_mend_ligatures(self):
        vocab = vocabulary(["density profiles in the magnetic field", "a different effect", "the figure"])
        self.assertEqual(mend_ligatures("Radial pro fi les in the magnetic fi eld", vocab),
                         "Radial profiles in the magnetic field")
        self.assertEqual(mend_ligatures("E ff ect of di ff erent gases, in fi gure 2", vocab),
                         "Effect of different gases, in figure 2")
        self.assertEqual(mend_ligatures("the ff unknown", vocab), "the ff unknown")
        vocab |= {"backflow", "offset", "set"}
        self.assertEqual(mend_ligatures("with backfl ow, off set", vocab), "with backflow, off set")


    def test_tidy_spacing(self):
        self.assertEqual(tidy_spacing("The ( a ) electric field , and ( b ) density [ 12 ] with n . The ratio 0 . 5"),
                         "The (a) electric field, and (b) density [12] with n. The ratio 0 . 5")


class TexTest(unittest.TestCase):
    def test_subscripts_and_unknown_commands(self):
        self.assertEqual(tex_to_text(r"$P_{He\textsubscript{2}\textsuperscript{+}}$ ions"), "P_He_2^+ ions")
        self.assertEqual(tex_to_text(r"$\text{C}{\vphantom{\text{X}}}_{\smash[t]{\text{2}}}$"), "C_2")
        self.assertEqual(tex_to_text(r"$\ln(x)\ll 1$ in \ceN2 gas"), "ln(x)≪1 in N2 gas")

    def test_tex_to_text(self):
        self.assertEqual(tex_to_text(r"Density $n_{e}$ at $t=$ 1 $\text{\,}\mathrm{\SIUnitSymbolMicro s}$ and $T_{\parallel}$"),
                         "Density n_e at t= 1 µs and T_∥")


if __name__ == "__main__":
    unittest.main()
