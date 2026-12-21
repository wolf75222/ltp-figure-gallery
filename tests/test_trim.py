import unittest

from PIL import Image, ImageDraw

from ltpgal import trim


def canvas(w=400, h=300):
    return Image.new("RGB", (w, h), "white")


class TrimTest(unittest.TestCase):
    def test_frame_around_the_figure_goes(self):
        im = canvas()
        d = ImageDraw.Draw(im)
        d.rectangle([5, 5, 394, 294], outline="black", width=2)       # frame
        d.line([60, 250, 350, 250], fill="black", width=2)            # x axis
        d.line([60, 40, 60, 250], fill="black", width=2)              # y axis
        d.line([60, 250, 350, 60], fill="blue", width=3)              # curve
        d.text((20, 140), "y", fill="black")
        out, ok = trim.clean(im)
        self.assertTrue(ok)
        self.assertLess(out.width, 380)
        px = out.convert("L").load()
        self.assertTrue(all(px[x, 1] > 200 for x in range(out.width)))   # no frame line left at the top

    def test_plot_axes_stay(self):
        im = canvas()
        d = ImageDraw.Draw(im)
        d.rectangle([60, 20, 380, 250], outline="black", width=2)     # axes box, labels outside
        d.text((20, 130), "n (m-3)", fill="black")
        d.text((200, 270), "x (cm)", fill="black")
        d.line([60, 250, 380, 30], fill="red", width=3)
        out, ok = trim.clean(im)
        self.assertTrue(ok)
        info = {}
        trim.clean(im, info)
        self.assertEqual(info["drop"], [])

    def test_frame_cut_on_two_sides_goes(self):
        im = canvas()
        d = ImageDraw.Draw(im)
        d.line([5, 5, 5, 294], fill="black", width=2)                 # left and right sides of a frame
        d.line([394, 5, 394, 294], fill="black", width=2)
        d.ellipse([100, 60, 300, 240], outline="blue", width=4)
        info = {}
        out, ok = trim.clean(im, info)
        self.assertEqual(sorted(info["drop"]), ["left", "right"])
        self.assertLess(out.width, 230)

    def test_lone_line_is_no_figure(self):
        im = canvas()
        ImageDraw.Draw(im).line([200, 10, 200, 290], fill="gray", width=2)
        self.assertFalse(trim.clean(im)[1])
        self.assertFalse(trim.clean(canvas())[1])


if __name__ == "__main__":
    unittest.main()
