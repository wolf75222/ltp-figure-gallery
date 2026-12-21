import unittest

from ltpgal.prompt import authors_short, image_url, make

DATA = {
    "meta": {"url": "https://example.org/gallery/", "prompts": {
        "recreate": {"label": "Recreate", "text": "Study {image} ({label}, {type}) from {title} by {authors}, {year}: {caption} [{colors}]"},
        "board": {"label": "Board", "text": "{count} figures:", "figure": "{n}. {image} {label}"}}},
    "taxonomy": {"plots": {"vdf": {"label": "Distribution function"}}},
    "papers": {"W1": {"title": "Moments", "authors": ["Anatole Berger", "Pedro Alvarez"], "year": 2026,
                      "venue": "Phys. Plasmas", "doi": "10.1/x", "license": "cc-by"},
               "W2": {"title": "Closed", "authors": ["A B"], "year": 2020, "license": ""}},
    "figures": [],
}
ARXIV_FIG = {"id": "W1-f1", "paper": "W1", "label": "Figure 1", "type": "vdf", "caption": "IVDF.",
             "images": ["https://arxiv.org/html/1/x1.png"], "anchor": "https://arxiv.org/html/1#S1.F1"}
PDF_FIG = {"id": "W2-f2", "paper": "W2", "label": "Figure 2", "type": "vdf", "caption": "Profiles.",
           "full": "media/W2-f2.full.webp", "anchor": "https://hal.science/x.pdf#page=3"}


class PromptTest(unittest.TestCase):
    def test_single(self):
        text = make(DATA, [ARXIV_FIG])
        self.assertEqual(text, "Study https://arxiv.org/html/1/x1.png (Figure 1, distribution function) from Moments "
                               "by Berger & Alvarez, 2026: IVDF. [as in the image]")

    def test_local_media_only_linked_when_public(self):
        self.assertEqual(image_url(DATA["meta"], PDF_FIG, DATA["papers"]["W2"]), "https://hal.science/x.pdf#page=3")
        open_paper = dict(DATA["papers"]["W2"], license="cc-by")
        self.assertEqual(image_url(DATA["meta"], PDF_FIG, open_paper), "https://example.org/gallery/media/W2-f2.full.webp")

    def test_board(self):
        text = make(DATA, [ARXIV_FIG, PDF_FIG])
        self.assertTrue(text.startswith("2 figures:\n\n1. https://arxiv.org/html/1/x1.png Figure 1\n2. "))

    def test_authors(self):
        self.assertEqual(authors_short({"authors": ["A Berger", "B C", "D E"]}), "Berger et al.")


if __name__ == "__main__":
    unittest.main()
