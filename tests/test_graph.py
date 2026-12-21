import unittest

import numpy as np

from ltpgal.embed import neighbours, quantise
from ltpgal.graph import communities, components, layout


class GraphTest(unittest.TestCase):
    def test_layout_is_deterministic_and_normalised(self):
        edges = [(0, 1), (1, 2), (2, 0), (3, 4)]
        a, b = layout(5, edges), layout(5, edges)
        self.assertTrue(np.allclose(a, b))
        self.assertAlmostEqual(float(a.min()), 0.0)
        self.assertAlmostEqual(float(a.max()), 1.0)

    def test_layout_uses_groups(self):
        edges = [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3), (2, 3)]
        xy = layout(6, edges, [0, 0, 0, 1, 1, 1])
        inside = np.linalg.norm(xy[0] - xy[1]) + np.linalg.norm(xy[3] - xy[4])
        across = np.linalg.norm(xy[0] - xy[4]) + np.linalg.norm(xy[1] - xy[5])
        self.assertLess(inside, across)

    def test_components(self):
        self.assertEqual(components(6, [(0, 1), (1, 2), (3, 4)]), [0, 0, 0, 1, 1, 2])

    def test_two_cliques_joined_by_one_link(self):
        clique = lambda o: [(o + i, o + j) for i in range(4) for j in range(i + 1, 4)]
        groups = communities(8, clique(0) + clique(4) + [(3, 4)])
        self.assertEqual(len(set(groups[:4])), 1)
        self.assertEqual(len(set(groups[4:])), 1)
        self.assertNotEqual(groups[0], groups[4])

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
