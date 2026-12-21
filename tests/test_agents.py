import json
import tempfile
import unittest
from pathlib import Path

from ltpgal import agents

DATA = {
    "meta": {"title": "LTP Figures", "description": "Reference figures from low-temperature plasma research", "figures": 3, "papers": 2},
    "taxonomy": {"plots": {"vdf": {"label": "Distribution function"}, "map-2d": {"label": "2D map"}}},
    "papers": {"W1": {"title": "Ion VDF in a sheath", "authors": ["A. B"], "year": 2020, "venue": "PSST", "doi": "10.1/x",
                      "topics": ["sheath"], "methods": ["pic"], "license": "cc-by"},
               "W2": {"title": "Maps", "authors": ["C. D"], "year": 2021, "venue": "", "topics": [], "methods": []}},
    "figures": [
        {"id": "W1-f1", "paper": "W1", "label": "Figure 1", "type": "vdf", "caption": "IVDF at $x=0$", "thumb": "media/a.webp",
         "palette": ["#1f77b4", "#ff7f0e"], "cycle": "matplotlib", "quantities": ["vdf"]},
        {"id": "W2-f1", "paper": "W2", "label": "Figure 1", "type": "map-2d", "caption": "Density", "images": ["https://x/y.png"],
         "palette": ["#440154"], "colormap": "viridis"},
        {"id": "W2-f2", "paper": "W2", "label": "Figure 2", "type": "map-2d", "caption": "Potential", "colormap": "RdBu"},
    ],
}


class AgentsTest(unittest.TestCase):
    def test_records_by_type_with_absolute_links(self):
        recs = agents.records(DATA, "https://site/")
        self.assertEqual(recs["vdf"][0]["image"], "https://site/media/a.webp")
        self.assertEqual(recs["vdf"][0]["source"], "https://doi.org/10.1/x")
        self.assertEqual(recs["map-2d"][0]["image"], "https://x/y.png")
        self.assertNotIn("colormap", recs["vdf"][0])  # empty fields are left out

    def test_styles(self):
        s = agents.styles(DATA["figures"])
        self.assertEqual(s["map-2d"]["colormaps"], [["viridis", 0.5], ["RdBu", 0.5]])
        self.assertEqual(s["all"]["cycles"], [["matplotlib", 1.0]])

    def test_write(self):
        with tempfile.TemporaryDirectory() as d:
            agents.write(Path(d), DATA, "", "https://site/")
            types = json.loads((Path(d) / "data" / "types.json").read_text())
            self.assertEqual([t["type"] for t in types], ["map-2d", "vdf"])
            self.assertIn("curl -s -o /tmp/figsearch.py https://site/figsearch.py", (Path(d) / "agent.md").read_text())
            self.assertIn('SITE = "https://site/"', (Path(d) / "figsearch.py").read_text())


if __name__ == "__main__":
    unittest.main()
