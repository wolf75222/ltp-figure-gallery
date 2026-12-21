import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from ltpgal.feeds import write

DATA = {
    "meta": {"title": "LTP Figures"},
    "taxonomy": {"topics": {"sheath": {"label": "Sheaths"}}, "plots": {"vdf": {"label": "Distribution function"}}},
    "papers": {"W1": {"title": "Ion VDF <near> the sheath", "authors": ["A Berger"], "year": 2026, "topics": ["sheath"]}},
    "figures": [{"id": "W1-f1", "paper": "W1", "label": "Figure 1", "type": "vdf", "caption": "IVDF & PIC",
                 "thumb": "media/W1-f1.webp", "added": "2026-12-20", "anchor": "https://arxiv.org/html/1#S1.F1"}],
}


class FeedsTest(unittest.TestCase):
    def test_feeds_are_valid_atom(self):
        with tempfile.TemporaryDirectory() as d:
            out = write(Path(d), DATA, "https://example.org/g")
            self.assertEqual(set(out), {"all", "topic:sheath", "type:vdf"})
            root = ET.parse(Path(d) / out["all"]).getroot()
            ns = {"a": "http://www.w3.org/2005/Atom"}
            entry = root.find("a:entry", ns)
            self.assertEqual(entry.find("a:link", ns).get("href"), "https://example.org/g/#fig=W1-f1")
            self.assertIn("Ion VDF <near> the sheath", entry.find("a:title", ns).text)


if __name__ == "__main__":
    unittest.main()
