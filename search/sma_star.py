"""SMA* — Simplified Memory-Bounded A* (Russell 1992; AIMA).
Bellekte en fazla `memory` dugum tutulur. Bellek dolunca en sigi ve en yuksek
f'li yaprak silinir, f degeri ebeveyne "unutulan" olarak yedeklenir."""

import itertools

from .common import INF, fmt


class _SNode:
    __slots__ = ("state", "parent", "g", "f", "depth", "children", "pending", "forgotten", "id")

    def __init__(self, state, parent, g, depth, nid):
        self.state, self.parent, self.g, self.depth, self.id = state, parent, g, depth, nid
        self.f = 0.0
        self.children = []
        self.pending = []
        self.forgotten = {}

    def path(self):
        out, n = [], self
        while n is not None:
            out.append(n.state)
            n = n.parent
        return out[::-1]


def _sma_fringe(queue, used, memory):
    rows = sorted(queue, key=lambda n: (n.f, -n.depth, n.id))
    lines = [f"FRINGE / OPEN (f'ye göre artan, eşitlikte derin olan önce)   Bellek: {used}/{memory} düğüm"]
    if not rows:
        lines.append("   (boş)")
    for i, n in enumerate(rows, 1):
        extra = ""
        if n.pending:
            extra += f"  üretilmemiş: {','.join(n.pending)}"
        if n.forgotten:
            extra += "  unutulan: {" + ", ".join(f"{k}:{fmt(v)}" for k, v in sorted(n.forgotten.items())) + "}"
        lines.append(f"  {i:>2}. {n.state:<3} g={fmt(n.g):>5}  f={fmt(n.f):>6}  d={n.depth}   yol: {'-'.join(n.path())}{extra}")
    return "\n".join(lines)


def sma_star(G, s, t, tr=None, memory=10, max_iter=100000):
    memory = max(2, int(memory))
    hh = lambda n: G.h(n, t)
    ids_ = itertools.count()
    root = _SNode(s, None, 0, 0, next(ids_))
    root.f = hh(s)
    root.pending = [m for m, _ in G.adj[s]]
    queue = [root]
    in_mem = [root]
    used = 1

    def snap(**kw):
        tr.add(frontier={n.state for n in queue},
               closed={n.state for n in in_mem if n not in queue},
               fringe=_sma_fringe(queue, used, memory), **kw)

    def backup(n):
        while n is not None and not n.pending:
            vals = [c.f for c in n.children] + list(n.forgotten.values())
            new = min(vals) if vals else INF
            if new == n.f:
                break
            n.f = new
            n = n.parent

    def remove_node(n):
        """Yaprak dugumu bellekten sil, f'sini ebeveyne yedekle."""
        nonlocal used
        if n in queue:
            queue.remove(n)
        in_mem.remove(n)
        used -= 1
        p = n.parent
        p.children.remove(n)
        p.forgotten[n.state] = min(n.f, p.forgotten.get(n.state, INF))
        if p not in queue:
            queue.append(p)

    if tr:
        snap(kind="init", msg=f"Kök {s} OPEN listesine eklendi (f = h = {hh(s):.1f}). Bellek sınırı = {memory} düğüm.")

    for _ in range(max_iter):
        if not queue:
            break
        best = min(queue, key=lambda n: (n.f, -n.depth, n.id))
        if best.f == INF:
            break
        if tr:
            snap(kind="select", cur=best.state, curpath=best.path(),
                 msg=f"SEÇİM: {best.state} (en düşük f = {fmt(best.f)}, derinlik {best.depth}).")
        if best.state == t:
            p = best.path()
            if tr:
                snap(kind="goal", cur=best.state, curpath=p, done=True, path=p, cost=best.g,
                     msg=f"HEDEF BULUNDU: {t}. Yol maliyeti = {fmt(best.g)}")
            return {"path": p, "cost": best.g}

        # --- bir sonraki ardili uret ---
        fval = None
        if best.pending:
            st = best.pending.pop(0)
            how = "yeni ardıl üretildi"
        elif best.forgotten:
            st = min(best.forgotten, key=lambda k: (best.forgotten[k], k))
            fval = best.forgotten.pop(st)
            how = f"daha önce unutulan ardıl yeniden üretildi (yedek f={fmt(fval)})"
        else:
            # cikmaz: ardili yok
            best.f = INF
            note = f"ÇIKMAZ: {best.state} için üretilecek ardıl yok → f = ∞"
            if best.parent is not None:
                remove_node(best)
                backup(best.parent)
                note += f"; düğüm bellekten silindi, ebeveyn {best.parent.state} güncellendi."
            if tr:
                snap(kind="expand", cur=best.state, curpath=best.path(), msg=note)
            continue

        path_states = best.path()
        child = _SNode(st, best, best.g + G.cost[(best.state, st)], best.depth + 1, next(ids_))
        child.pending = [m for m, _ in G.adj[st] if m not in path_states and m != st]
        if st != t and (child.depth >= memory - 1 or not child.pending):
            child.f = INF
            why = "bellek derinlik sınırında" if child.depth >= memory - 1 else "ardılı yok"
            fnote = f"f = ∞ ({why})"
        else:
            child.f = max(best.f, child.g + hh(st))
            fnote = f"f = max(f({best.state})={fmt(best.f)}, g+h={fmt(child.g)}+{hh(st):.1f}) = {fmt(child.f)}"
        if fval is not None and fval > child.f:
            child.f = fval
            fnote += f" → yedek değer {fmt(fval)}"
        best.children.append(child)
        queue.append(child)
        in_mem.append(child)
        used += 1
        notes = [f"GENİŞLETME: {best.state} → {st}: {how}.  g={fmt(child.g)}, {fnote}"]

        if not best.pending:
            old = best.f
            backup(best)
            if best.f != old:
                notes.append(f"  {best.state}'nin tüm ardılları üretildi: f {fmt(old)} → {fmt(best.f)} (yedekleme)")
            if not best.forgotten and best in queue:
                queue.remove(best)
                notes.append(f"  {best.state}'nin tüm ardılları bellekte → OPEN'dan çıkarıldı")

        while used > memory:
            leaves = [n for n in queue if not n.children and n is not root]
            worst = max(leaves, key=lambda n: (n.f, -n.depth, n.id))
            par = worst.parent
            remove_node(worst)
            backup(par)
            notes.append(f"  BELLEK DOLU: en kötü yaprak {worst.state} (f={fmt(worst.f)}, d={worst.depth}) silindi; "
                         f"f değeri {par.state}'ye unutulan olarak yedeklendi.")
        if tr:
            snap(kind="expand", cur=best.state, succ=[st], curpath=best.path(), msg="\n".join(notes))

    if tr:
        snap(kind="fail", done=True,
             msg=f"ÇÖZÜM YOK (bellek sınırı {memory} ile hedefe ulaşılamadı ya da yol yok).")
    return {"path": None, "cost": None}
