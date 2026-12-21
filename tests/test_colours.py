import unittest

import numpy as np

from ltpgal import colours


def picture(lines: dict[str, int], size: int = 200) -> np.ndarray:
    """White image with horizontal antialiased lines: {colour: thickness}."""
    im = np.full((size, size, 3), 255.0)
    y = 20
    for hexa, width in lines.items():
        c = colours.rgb([hexa])[0]
        im[y:y + width] = c
        im[y - 1] = im[y + width] = 0.5 * c + 0.5 * 255  # antialiased edges
        y += 30
    im[:, :2] = 0  # a black axis
    return im.reshape(-1, 3)


class ColoursTest(unittest.TestCase):
    def test_palette_keeps_line_colours_not_their_edges(self):
        pal = colours.palette(picture({"#d62728": 3, "#1f77b4": 3}))
        self.assertEqual(len(pal), 2)
        got = colours.oklab(colours.rgb(pal))
        want = colours.oklab(colours.rgb(["#d62728", "#1f77b4"]))
        nearest = np.linalg.norm(want[:, None] - got[None], axis=2).min(1)
        self.assertLess(nearest.max(), 0.03)

    def test_palette_name(self):
        self.assertEqual(colours.palette_name(["#1f77b4", "#ff7f0e", "#2ca02c"]), "tab10 (matplotlib default)")
        self.assertEqual(colours.palette_name(["#0072bd", "#d95319"]), "MATLAB lines (default since R2014b)")
        self.assertEqual(colours.palette_name(["#4c72b0", "#dd8452", "#55a868"]), "seaborn deep (seaborn default)")
        self.assertEqual(colours.palette_name(["#ff0000", "#0000ff"]), "pure RGB")
        self.assertIsNone(colours.palette_name(["#123456"]))

    def test_colours_sampled_from_a_colormap(self):
        maps = {"viridis": ["#440154", "#31688e", "#35b779", "#fde725"]}
        luts = colours.colormap_luts(maps)
        sweep = ["#482878", "#365c8d", "#277f8e", "#1fa187", "#4ac16d", "#a0da39", "#d8e219"]  # viridis at 0.1 ... 0.95
        self.assertEqual(colours.palette_name(sweep, luts), "viridis (sampled)")
        self.assertIsNone(colours.palette_name(sweep, luts, has_colormap=True))

    def test_tab10_wins_over_tab20(self):
        self.assertEqual(colours.palette_name(["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]), "tab10 (matplotlib default)")
        self.assertEqual(colours.palette_name(["#a6cee3", "#1f78b4", "#b2df8a", "#33a02c", "#fb9a99"]), "ColorBrewer Paired")

    def test_colormap(self):
        luts = colours.colormap_luts({"viridis": ["#440154", "#31688e", "#35b779", "#fde725"]})
        ramp = np.repeat(np.linspace(0, 1, 200)[None, :], 50, axis=0)
        lut = colours.rgb(["#440154", "#31688e", "#35b779", "#fde725"])
        t = ramp * 3
        i = np.minimum(t.astype(int), 2)
        u = (t - i)[..., None]
        px = lut[i] * (1 - u) + lut[i + 1] * u
        self.assertEqual(colours.colormap(px.reshape(-1, 3), luts), "viridis")
        self.assertIsNone(colours.colormap(picture({"#d62728": 3}), luts))


if __name__ == "__main__":
    unittest.main()
