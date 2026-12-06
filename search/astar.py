"""A* — graf aramasi, f = g + h (tutarli sezgisel)."""

from .common import fmt, reconstruct_path as _path


def _astar_fringe(frontier, parent, G, t):
    rows = sorted(frontier.items(), key=lambda kv: (kv[1] + G.h(kv[0], t), kv[0]))
    lines = ["FRINGE (öncelik kuyruğu, f = g + h'ye göre artan):"]
    if not rows:
        lines.append("   (boş)")
    for i, (n, g) in enumerate(rows, 1):
        h = G.h(n, t)
        lines.append(f"  {i:>2}. {n:<3} g={fmt(g):>5}  h={h:>5.1f}  f={g + h:>6.1f}   yol: {'-'.join(_path(parent, n))}")
    return "\n".join(lines)


def astar(G, s, t, tr=None):
    frontier = {s: 0}            # dugum -> g
    parent = {s: None}
    closed = set()
    hh = lambda n: G.h(n, t)
    if tr:
        tr.add(kind="init", msg=f"Başlangıç düğümü {s} fringe'e eklendi (g=0, h={hh(s):.1f}).",
               frontier=set(frontier), closed=set(), fringe=_astar_fringe(frontier, parent, G, t))
    while frontier:
        n = min(frontier, key=lambda x: (frontier[x] + hh(x), x))
        g = frontier.pop(n)
        if tr:
            tr.add(kind="select", cur=n, curpath=_path(parent, n),
                   msg=f"SEÇİM: {n} fringe'den çıkarıldı (en küçük f = {fmt(g)} + {hh(n):.1f} = {g + hh(n):.1f}).",
                   frontier=set(frontier), closed=set(closed), fringe=_astar_fringe(frontier, parent, G, t))
        if n == t:
            p = _path(parent, n)
            if tr:
                tr.add(kind="goal", cur=n, curpath=p, done=True, path=p, cost=g,
                       msg=f"HEDEF BULUNDU: {n}. Yol maliyeti = {fmt(g)}",
                       frontier=set(frontier), closed=set(closed), fringe=_astar_fringe(frontier, parent, G, t))
            return {"path": p, "cost": g}
        closed.add(n)
        notes, succ = [], []
        for m, c in G.adj[n]:
            succ.append(m)
            ng = g + c
            if m in closed:
                notes.append(f"  {m}: kapalı listede → atlandı")
            elif m not in frontier:
                frontier[m] = ng
                parent[m] = n
                notes.append(f"  {m}: eklendi  g={fmt(ng)}  h={hh(m):.1f}  f={ng + hh(m):.1f}")
            elif ng < frontier[m]:
                notes.append(f"  {m}: daha iyi yol, g {fmt(frontier[m])} → {fmt(ng)}  (f={ng + hh(m):.1f})")
                frontier[m] = ng
                parent[m] = n
            else:
                notes.append(f"  {m}: yeni g={fmt(ng)} ≥ mevcut g={fmt(frontier[m])} → değişiklik yok")
        if tr:
            tr.add(kind="expand", cur=n, succ=succ, curpath=_path(parent, n),
                   msg=f"GENİŞLETME: {n} ardılları inceleniyor:\n" + "\n".join(notes or ["  (ardıl yok)"]),
                   frontier=set(frontier), closed=set(closed), fringe=_astar_fringe(frontier, parent, G, t))
    if tr:
        tr.add(kind="fail", done=True, msg="Fringe boşaldı: ÇÖZÜM YOK.", closed=set(closed),
               fringe=_astar_fringe(frontier, parent, G, t))
    return {"path": None, "cost": None}
