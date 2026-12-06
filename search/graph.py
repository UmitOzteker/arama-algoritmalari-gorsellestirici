"""Graf veri yapisi ve ortak sezgisel fonksiyon."""

import json
import math


class Graph:
    def __init__(self, nodes, edges):
        self.nodes = {k: (float(v[0]), float(v[1])) for k, v in nodes.items()}
        self.adj = {k: [] for k in self.nodes}
        self.cost = {}
        self.edges = []
        for u, v, c in edges:
            if u not in self.nodes or v not in self.nodes:
                raise ValueError(f"Kenar bilinmeyen dugum iceriyor: {u}-{v}")
            c = float(c)
            if c.is_integer():
                c = int(c)
            self.adj[u].append((v, c))
            self.adj[v].append((u, c))
            self.cost[(u, v)] = c
            self.cost[(v, u)] = c
            self.edges.append((u, v, c))
        for k in self.adj:
            self.adj[k].sort()  # komsular alfabetik sirada denenir

    @classmethod
    def from_json(cls, path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        g = cls(data["nodes"], data["edges"])
        return g, data.get("source"), data.get("destination")

    def dist(self, a, b):
        (x1, y1), (x2, y2) = self.nodes[a], self.nodes[b]
        return math.hypot(x1 - x2, y1 - y2)

    def h(self, n, goal):
        """A*, SMA* ve RBFS icin ORTAK sezgisel: kus ucusu (Oklid) mesafe."""
        return self.dist(n, goal)

    def path_cost(self, path):
        return sum(self.cost[(path[i], path[i + 1])] for i in range(len(path) - 1))

    def inadmissible_edges(self):
        """Maliyeti Oklid mesafesinden kucuk kenarlar (h'yi kabul edilemez yapar)."""
        return [(u, v, c) for u, v, c in self.edges if c + 1e-9 < self.dist(u, v)]
