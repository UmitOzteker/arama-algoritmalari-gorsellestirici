"""Calistirma:  python -m unittest discover tests"""

import os
import unittest

from search import ALGORITHMS, Graph, Tracer, timed_run

GRAPH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "graph.json")
OPTIMAL = ["UCS", "BDS", "A*", "SMA*", "RBFS"]


class TestAlgorithms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.G, cls.s, cls.t = Graph.from_json(GRAPH)

    def test_heuristic_admissible(self):
        self.assertEqual(self.G.inadmissible_edges(), [])

    def test_default_problem(self):
        for name in OPTIMAL:
            res = ALGORITHMS[name](self.G, self.s, self.t)
            self.assertEqual(res["cost"], 103, name)
            self.assertEqual(self.G.path_cost(res["path"]), res["cost"], name)
        ids = ALGORITHMS["IDS"](self.G, self.s, self.t)
        self.assertEqual(ids["path"], ["S", "B", "I", "L", "T"])   # en az kenarli yol

    def test_all_pairs_optimal(self):
        nodes = sorted(self.G.nodes)
        for a in nodes:
            for b in nodes:
                costs = {n: ALGORITHMS[n](self.G, a, b)["cost"] for n in OPTIMAL}
                self.assertEqual(len(set(costs.values())), 1, f"{a}->{b}: {costs}")

    def test_trace_matches_untraced(self):
        for name, func in ALGORITHMS.items():
            tr = Tracer()
            self.assertEqual(func(self.G, self.s, self.t, tr), func(self.G, self.s, self.t), name)
            self.assertTrue(tr.steps[-1].get("done"), name)

    def test_no_solution(self):
        G = Graph({"X": [0, 0], "Y": [1, 0], "Z": [5, 5]}, [["X", "Y", 1]])
        for name, func in ALGORITHMS.items():
            self.assertIsNone(func(G, "X", "Z", Tracer())["path"], name)

    def test_sma_star_small_memory(self):
        self.assertIsNone(ALGORITHMS["SMA*"](self.G, self.s, self.t, memory=4)["path"])
        self.assertEqual(ALGORITHMS["SMA*"](self.G, self.s, self.t, memory=6)["cost"], 103)

    def test_timed_run(self):
        res, sec, reps = timed_run("A*", self.G, self.s, self.t, min_total=0.001)
        self.assertGreater(sec, 0)
        self.assertGreaterEqual(reps, 1)


if __name__ == "__main__":
    unittest.main()
