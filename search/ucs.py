"""UCS — Uniform Cost Search (graf aramasi, hedef testi secimde)."""

from .common import fmt, reconstruct_path as _path


def _ucs_fringe(frontier, parent):
    rows = sorted(frontier.items(), key=lambda kv: (kv[1], kv[0]))
    lines = ["FRINGE (öncelik kuyruğu, g'ye göre artan):"]
    if not rows:
        lines.append("   (boş)")
    for i, (n, g) in enumerate(rows, 1):
        lines.append(f"  {i:>2}. {n:<3} g={fmt(g):>5}   yol: {'-'.join(_path(parent, n))}")
    return "\n".join(lines)


def ucs(G, s, t, tr=None):
    frontier = {s: 0}
    parent = {s: None}
    closed = set()
    if tr:
        tr.add(kind="init", msg=f"Başlangıç düğümü {s} fringe'e eklendi (g=0).",
               frontier=set(frontier), closed=set(), fringe=_ucs_fringe(frontier, parent))
    while frontier:
        n = min(frontier, key=lambda x: (frontier[x], x))
        g = frontier.pop(n)
        if tr:
            tr.add(kind="select", cur=n, curpath=_path(parent, n),
                   msg=f"SEÇİM: {n} fringe'den çıkarıldı (en küçük g = {fmt(g)}). Hedef testi yapılıyor.",
                   frontier=set(frontier), closed=set(closed), fringe=_ucs_fringe(frontier, parent))
        if n == t:
            p = _path(parent, n)
            if tr:
                tr.add(kind="goal", cur=n, curpath=p, done=True, path=p, cost=g,
                       msg=f"HEDEF BULUNDU: {n}. Yol maliyeti = {fmt(g)}",
                       frontier=set(frontier), closed=set(closed), fringe=_ucs_fringe(frontier, parent))
            return {"path": p, "cost": g}
        closed.add(n)
        notes, succ = [], []
        for m, c in G.adj[n]:
            succ.append(m)
            ng = g + c
            if m in closed:
                notes.append(f"  {m}: zaten genişletildi (kapalı liste) → atlandı")
            elif m not in frontier:
                frontier[m] = ng
                parent[m] = n
                notes.append(f"  {m}: fringe'e eklendi  g = {fmt(g)} + {fmt(c)} = {fmt(ng)}")
            elif ng < frontier[m]:
                notes.append(f"  {m}: daha ucuz yol bulundu, g {fmt(frontier[m])} → {fmt(ng)} güncellendi")
                frontier[m] = ng
                parent[m] = n
            else:
                notes.append(f"  {m}: yeni g={fmt(ng)} ≥ mevcut g={fmt(frontier[m])} → değişiklik yok")
        if tr:
            tr.add(kind="expand", cur=n, succ=succ, curpath=_path(parent, n),
                   msg=f"GENİŞLETME: {n} (g={fmt(g)}) ardılları inceleniyor:\n" + "\n".join(notes or ["  (ardıl yok)"]),
                   frontier=set(frontier), closed=set(closed), fringe=_ucs_fringe(frontier, parent))
    if tr:
        tr.add(kind="fail", done=True, msg="Fringe boşaldı: ÇÖZÜM YOK.", closed=set(closed),
               fringe=_ucs_fringe(frontier, parent))
    return {"path": None, "cost": None}
