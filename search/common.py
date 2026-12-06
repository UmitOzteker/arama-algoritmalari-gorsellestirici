"""Algoritmalarin ortak kullandigi yardimcilar: Tracer, sayi bicimleme, yol cikarma."""

import math

INF = math.inf


class Tracer:
    def __init__(self):
        self.steps = []

    def add(self, **ev):
        self.steps.append(ev)


def fmt(x):
    if x is None:
        return "-"
    if x == INF:
        return "∞"
    if float(x).is_integer():
        return str(int(x))
    return f"{x:.1f}"


def reconstruct_path(parent, n):
    """parent sozlugunden kokten n'ye giden yolu dondurur."""
    out = []
    while n is not None:
        out.append(n)
        n = parent[n]
    return out[::-1]
