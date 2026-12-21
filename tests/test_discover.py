import unittest
from pathlib import Path

from ltpgal import config
from ltpgal.catalogues.arxiv import from_arxiv, parse_atom
from ltpgal.catalogues.common import licence_from_url
from ltpgal.catalogues.hal import from_hal
from ltpgal.catalogues.ntrs import from_ntrs
from ltpgal.catalogues.zenodo import from_zenodo, licence_from_id
from ltpgal.discover import _merge, select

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


    def test_from_hal_keeps_relevant_theses_with_full_text(self):
        doc = {"halId_s": "tel-01234567", "en_title_s": ["Particle-in-cell simulations of a Hall thruster plasma"],
               "title_s": ["Simulations particulaires d'un propulseur de Hall"], "authFullName_s": ["A. Doe"],
               "producedDateY_i": 2021, "en_abstract_s": ["We study electron transport in a Hall thruster with PIC simulations."],
               "fileMain_s": "https://theses.hal.science/tel-01234567/document",
               "licence_s": "http://creativecommons.org/licenses/by-nc/4.0/"}
        p = from_hal(CFG, doc)
        self.assertEqual((p["id"], p["venue_type"], p["license"]), ("HAL-tel-01234567", "thesis", "cc-by-nc"))
        self.assertEqual(p["oa"][0]["url"], doc["fileMain_s"])
        self.assertIsNone(from_hal(CFG, dict(doc, fileMain_s="")))
        self.assertIsNone(from_hal(CFG, dict(doc, en_title_s=["Wine tasting"], en_abstract_s=["Grapes."])))

    def test_licence_from_url(self):
        self.assertEqual(licence_from_url("https://creativecommons.org/publicdomain/zero/1.0/"), "public-domain")
        self.assertEqual(licence_from_url("http://hal.archives-ouvertes.fr/licences/copyright/"), "")


    def test_from_zenodo(self):
        rec = {"id": 42, "metadata": {"title": "Particle-in-cell simulation of a capacitively coupled plasma sheath",
               "description": "<p>We simulate the sheath of an argon discharge with PIC/MCC.</p>",
               "resource_type": {"subtype": "preprint"}, "license": {"id": "cc-by-4.0"}, "publication_date": "2023-04-01",
               "creators": [{"name": "Doe, A."}], "access_right": "open"},
               "files": [{"key": "paper.pdf", "links": {"self": "https://zenodo.org/api/records/42/files/paper.pdf/content"}}]}
        p = from_zenodo(CFG, rec)
        self.assertEqual((p["id"], p["venue_type"], p["license"]), ("Zenodo-42", "preprint", "cc-by"))
        self.assertIsNone(from_zenodo(CFG, dict(rec, files=[])))
        self.assertEqual(licence_from_id("cc0-1.0"), "public-domain")
        self.assertEqual(licence_from_id("other-nc"), "")


    def test_select_prefers_readable_papers_and_caps_theses(self):
        closed = paper(id="W1", score=9.0)
        open_ = paper(id="W2", score=4.0, oa=[{"url": "x"}])
        preprint = paper(id="W3", score=3.5, arxiv="2501.00001")
        theses = [paper(id="T%d" % i, score=5.0 - i / 10, venue_type="thesis", oa=[{"url": "t"}]) for i in range(3)]
        got = [p["id"] for p in select([closed, open_, preprint] + theses, 5, 2)]
        self.assertEqual(got, ["T0", "T1", "W2", "W3", "W1"])


    def test_from_ntrs(self):
        rec = {"id": 2017, "title": "Plasma oscillations of a Hall thruster measured with high-speed imaging",
               "abstract": "Breathing mode of the Hall thruster plasma and electron transport.", "stiType": "CONFERENCE_PAPER",
               "distribution": "PUBLIC", "copyright": {"determinationType": "GOV_PUBLIC_USE_PERMITTED"},
               "publications": [{"publicationDate": "2016-07-25T00:00:00"}],
               "authorAffiliations": [{"meta": {"author": {"name": "Huang, W."}}}],
               "downloads": [{"mimetype": "application/pdf", "links": {"pdf": "/api/citations/2017/downloads/2017.pdf"}}]}
        p = from_ntrs(CFG, rec)
        self.assertEqual((p["id"], p["venue_type"], p["license"], p["year"]), ("NTRS-2017", "conference", "public-domain", 2016))
        self.assertTrue(p["oa"][0]["url"].startswith("https://ntrs.nasa.gov/api/"))
        self.assertIsNone(from_ntrs(CFG, dict(rec, distribution="LIMITED")))


if __name__ == "__main__":
    unittest.main()
