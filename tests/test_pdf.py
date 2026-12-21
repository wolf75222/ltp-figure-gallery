import unittest

try:
    import pymupdf
except ImportError:  # optional in CI without PyMuPDF
    pymupdf = None

from ltpgal.sources.pdf import extract

BODY = ("The sheath forms between the bulk plasma and the wall, and the ions are accelerated to the Bohm speed "
        "before entering it. We compare the moment model with particle-in-cell results in this section. ") * 3


def make_pdf(two_columns: bool) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    x0, x1 = (50, 290) if two_columns else (60, 535)
    page.insert_textbox(pymupdf.Rect(x0, 60, x1, 200), BODY, fontsize=9.5)
    plot = pymupdf.Rect(x0 + 20, 220, x1 - 20, 400)
    page.draw_rect(plot, color=(0, 0, 0))
    page.draw_polyline([(plot.x0 + 10 * k, plot.y1 - 3 * k * (1 + k % 3)) for k in range(18)], color=(0.8, 0.1, 0.1))
    page.insert_text((plot.x0 + 40, 415), "position x (cm)", fontsize=7)
    page.insert_textbox(pymupdf.Rect(x0, 430, x1, 470), "Figure 1. Ion density across the sheath.", fontsize=8)
    page.insert_textbox(pymupdf.Rect(x0, 480, x1, 640), BODY, fontsize=9.5)
    if two_columns:
        page.insert_textbox(pymupdf.Rect(305, 60, 545, 700), BODY * 3, fontsize=9.5)
    return doc.tobytes()


@unittest.skipIf(pymupdf is None, "PyMuPDF not installed")
class PdfExtractTest(unittest.TestCase):
    def check(self, two_columns: bool):
        figs = extract(make_pdf(two_columns))
        self.assertEqual(len(figs), 1)
        f = figs[0]
        self.assertEqual((f["num"], f["page"]), (1, 0))
        self.assertTrue(f["caption"].startswith("Ion density across the sheath"))
        x0, y0, x1, y1 = f["bbox"]
        self.assertLessEqual(y0, 222)
        self.assertGreaterEqual(y1, 412)   # axis label included
        self.assertLess(y1, 431)           # caption excluded
        self.assertGreater(y0, 199)        # body text above excluded
        if two_columns:
            self.assertLess(x1, 300)       # stays in its column

    def test_single_column(self):
        self.check(False)

    def test_two_columns(self):
        self.check(True)


    def test_chapter_numbers(self):
        from ltpgal.sources.pdf import CAPTION, number
        self.assertEqual(number(CAPTION.match("Figure 3.2: Ion density").group(1)), (3002, "Figure 3.2"))
        self.assertEqual(number(CAPTION.match("Fig. 12. Sheath").group(1)), (12, "Figure 12"))
        self.assertEqual(number(CAPTION.match("Figure A.1 – Mesh").group(1))[1], "Figure A.1")


if __name__ == "__main__":
    unittest.main()
