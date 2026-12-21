import unittest
from pathlib import Path

from ltpgal import config
from ltpgal.discover import _merge, from_arxiv, parse_atom

CFG = config.load(Path(__file__).resolve().parent.parent)

ATOM = """<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
<entry><id>http://arxiv.org/abs/2505.10456v2</id><published>2025-05-15T00:00:00Z</published>
<title>Comparison of high-order moment models for the ion dynamics in a bounded low-temperature plasma</title>
<summary>We compare quadrature-based moment methods with particle-in-cell simulations of a collisional sheath.</summary>
<author><name>A. Berger</name></author><author><name>T. Laguna</name></author>
<arxiv:doi>10.1063/5.0000001</arxiv:doi><arxiv:journal_ref>Phys. Plasmas 32 (2025)</arxiv:journal_ref></entry>
</feed>"""


def paper(**kw):
    base = {"id": "W1", "title": "A title", "authors": [], "more_authors": False, "year": 2025, "date": "",
            "venue": "", "venue_type": "journal", "doi": "", "arxiv": "", "citations": 0, "score": 1.0,
            "license": "", "oa": [], "abstract": ""}
    base.update(kw)
    return base


class DiscoverTest(unittest.TestCase):
    def test_parse_atom(self):
        e = parse_atom(ATOM)[0]
        self.assertEqual((e["arxiv"], e["doi"], e["date"]), ("2505.10456", "10.1063/5.0000001", "2025-05-15"))
        self.assertEqual(e["authors"], ["A. Berger", "T. Laguna"])

    def test_from_arxiv_scores_and_keeps_relevant(self):
        p = from_arxiv(CFG, parse_atom(ATOM)[0])
        self.assertEqual((p["venue_type"], p["arxiv"]), ("journal", "2505.10456"))
        self.assertGreater(p["score"], 3)

    def test_merge_by_arxiv_id_keeps_journal_record(self):
        pre = paper(id="arXiv-2505.10456", title="Moment models v1", venue_type="preprint", arxiv="2505.10456", citations=1)
        pub = paper(id="W9", title="Moment models (journal title)", arxiv="2505.10456", doi="10.1/x", citations=5)
        merged = _merge([pre, pub])
        self.assertEqual(len(merged), 1)
        self.assertEqual((merged[0]["id"], merged[0]["doi"], merged[0]["citations"]), ("W9", "10.1/x", 5))


if __name__ == "__main__":
    unittest.main()
