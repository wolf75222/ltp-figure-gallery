import unittest

from ltpgal.sources.arxiv import parse

HTML = """
<figure id="S2.F1" class="ltx_figure"><img src="x1.png" class="ltx_graphics">
<figcaption class="ltx_caption"><span class="ltx_tag ltx_tag_figure">Figure 1: </span>Ion density
<math alttext="n_{i}" display="inline"><semantics><mi>n</mi></semantics></math> across the sheath.</figcaption></figure>
<figure id="S3.F2" class="ltx_figure">
  <figure id="S3.F2.sf1" class="ltx_figure ltx_figure_panel"><object type="image/svg+xml" data="a.svg"></object>
    <figcaption class="ltx_caption">(a) PIC</figcaption></figure>
  <figure id="S3.F2.sf2" class="ltx_figure ltx_figure_panel"><img src="b.png"></figure>
  <figcaption class="ltx_caption"><span class="ltx_tag ltx_tag_figure">Figure 2: </span>IVDF comparison.</figcaption>
</figure>
<figure id="S3.T1" class="ltx_table"><figcaption>Table 1: not a figure</figcaption></figure>
"""


class ArxivParserTest(unittest.TestCase):
    def setUp(self):
        self.figs = parse(HTML, "https://arxiv.org/html/2501.00001v1")

    def test_top_level_figures_only(self):
        self.assertEqual([f["label"] for f in self.figs], ["Figure 1", "Figure 2"])

    def test_caption_keeps_tex_and_drops_label(self):
        self.assertEqual(self.figs[0]["caption"], "Ion density $n_{i}$ across the sheath.")
        self.assertEqual(self.figs[1]["caption"], "IVDF comparison.")

    def test_images_resolved_including_svg_panels(self):
        self.assertEqual(self.figs[0]["images"], ["https://arxiv.org/html/x1.png"])
        self.assertEqual([u.rsplit("/", 1)[1] for u in self.figs[1]["images"]], ["a.svg", "b.png"])
        self.assertTrue(self.figs[1]["anchor"].endswith("#S3.F2"))


class BaseHrefTest(unittest.TestCase):
    def test_images_follow_base_href(self):
        html = '<head><base href="/html/2509.08063v1/"/></head>' + HTML
        figs = parse(html, "https://arxiv.org/html/2509.08063")
        self.assertEqual(figs[0]["images"], ["https://arxiv.org/html/2509.08063v1/x1.png"])
        self.assertEqual(figs[0]["anchor"], "https://arxiv.org/html/2509.08063#S2.F1")


if __name__ == "__main__":
    unittest.main()
