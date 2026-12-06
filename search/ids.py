"""IDS — Iterative Deepening Search.
Derinlik sinirli DFS (LIFO yigin), yol uzerinde dongu kontrolu ile."""

from .common import fmt


def _ids_fringe(stack, limit):
    lines = [f"FRINGE (LIFO yığın, derinlik sınırı = {limit}; en üstteki önce seçilir):"]
    if not stack:
        lines.append("   (boş)")
    for i, (n, path, g) in enumerate(reversed(stack), 1):
        lines.append(f"  {i:>2}. {n:<3} derinlik={len(path) - 1}  g={fmt(g):>5}   yol: {'-'.join(path)}")
    return "\n".join(lines)


def ids(G, s, t, tr=None):
    max_limit = len(G.nodes) - 1        # basit yolun alabilecegi en buyuk derinlik
    for limit in range(max_limit + 1):
        stack = [(s, [s], 0)]
        expanded = set()
        cutoff = False
        if tr:
            tr.add(kind="init", msg=f"=== YENİ İTERASYON: derinlik sınırı = {limit} ===\n{s} yığına kondu.",
                   frontier={s}, closed=set(), fringe=_ids_fringe(stack, limit))
        while stack:
            n, path, g = stack.pop()
            d = len(path) - 1
            if tr:
                tr.add(kind="select", cur=n, curpath=path,
                       msg=f"SEÇİM: {n} yığından alındı (derinlik={d}, sınır={limit}).",
                       frontier={x[0] for x in stack}, closed=set(expanded), fringe=_ids_fringe(stack, limit))
            if n == t:
                if tr:
                    tr.add(kind="goal", cur=n, curpath=path, done=True, path=path, cost=g,
                           msg=f"HEDEF BULUNDU: {n} (derinlik {d}). Yol maliyeti = {fmt(g)}\n"
                               f"Not: IDS en az kenarlı yolu bulur, en ucuz yolu garanti etmez.",
                           frontier={x[0] for x in stack}, closed=set(expanded), fringe=_ids_fringe(stack, limit))
                return {"path": path, "cost": g, "limit": limit}
            children = [(m, c) for m, c in G.adj[n] if m not in path]
            if d == limit:
                if children:
                    cutoff = True
                if tr:
                    tr.add(kind="expand", cur=n, curpath=path,
                           msg=f"KESME: {n} derinlik sınırında ({limit}); genişletilmedi."
                               + (" (genişletilebilir ardılları var → cutoff)" if children else ""),
                           frontier={x[0] for x in stack}, closed=set(expanded), fringe=_ids_fringe(stack, limit))
                continue
            expanded.add(n)
            notes = []
            for m, c in reversed(children):     # alfabetik olarak ilk ardil yigin tepesinde olsun
                stack.append((m, path + [m], g + c))
            for m, c in children:
                notes.append(f"  {m}: yığına eklendi (derinlik={d + 1}, g={fmt(g + c)})")
            skipped = [m for m, _ in G.adj[n] if m in path]
            for m in skipped:
                notes.append(f"  {m}: mevcut yol üzerinde (döngü) → atlandı")
            if tr:
                tr.add(kind="expand", cur=n, succ=[m for m, _ in G.adj[n]], curpath=path,
                       msg=f"GENİŞLETME: {n} ardılları:\n" + "\n".join(notes or ["  (ardıl yok)"]),
                       frontier={x[0] for x in stack}, closed=set(expanded), fringe=_ids_fringe(stack, limit))
        if not cutoff:
            break
    if tr:
        tr.add(kind="fail", done=True, msg="Arama tamamlandı: ÇÖZÜM YOK.", fringe="FRINGE: (boş)")
    return {"path": None, "cost": None}
