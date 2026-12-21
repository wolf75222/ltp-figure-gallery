import unittest

import numpy as np

from ltpgal.embed import neighbours, quantise
from ltpgal.graph import communities, layout


class GraphTest(unittest.TestCase):
    def test_layout_is_deterministic_and_normalised(self):
        edges = [(0, 1), (1, 2), (2, 0), (3, 4)]
        a, b = layout(5, edges), layout(5, edges)
        self.assertTrue(np.allclose(a, b))
        self.assertAlmostEqual(float(a.min()), 0.0)
        self.assertAlmostEqual(float(a.max()), 1.0)

    def test_communities(self):
        groups = communities(7, [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3)])
        self.assertEqual(groups[:3], [groups[0]] * 3)
        self.assertNotEqual(groups[0], groups[3])
        self.assertEqual(groups[6], -1)


class VectorsTest(unittest.TestCase):
    def test_neighbours_skip_same_paper_and_empty_rows(self):
        v = np.array([[1, 0], [1, 0.05], [0.9, 0.1], [0, 1], [np.nan, np.nan]], dtype=np.float16)
        nb = neighbours(v, ["a", "a", "b", "c", "d"], k=2)
        self.assertEqual(nb[0], [2])          # row 1 is the same paper, row 3 is orthogonal
        self.assertEqual(nb[4], [])

    def test_quantise(self):
        q = np.frombuffer(quantise(np.array([[3, 4]], dtype=np.float16)), dtype=np.int8)
        self.assertEqual(q.tolist(), [76, 102])


if __name__ == "__main__":
    unittest.main()
