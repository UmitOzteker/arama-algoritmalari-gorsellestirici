"""Algoritma tablosu ve saf calisma suresi olcumu."""

import time

from .ucs import ucs
from .ids import ids
from .bds import bds
from .astar import astar
from .sma_star import sma_star
from .rbfs import rbfs

ALGORITHMS = {
    "UCS": ucs,
    "IDS": ids,
    "BDS": bds,
    "A*": astar,
    "SMA*": sma_star,
    "RBFS": rbfs,
}


def timed_run(name, G, s, t, min_total=0.05, max_reps=1000, **kw):
    """Algoritmayi gorsellestirme KAYDI OLMADAN calistirip saf calisma suresini olcer.
    Cok kisa sureler icin tekrarli calistirip ortalama alinir."""
    func = ALGORITHMS[name]
    reps = 0
    res = None
    start = time.perf_counter()
    while True:
        res = func(G, s, t, None, **kw)
        reps += 1
        elapsed = time.perf_counter() - start
        if elapsed >= min_total or reps >= max_reps:
            break
    return res, elapsed / reps, reps
