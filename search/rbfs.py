"""RBFS — Recursive Best-First Search (AIMA)."""

from .common import INF, fmt


def _rbfs_fringe(stack):
    lines = ["ÖZYİNELEME YIĞINI (kökten en derine) ve BEKLEYEN ALTERNATİFLER:"]
    for i, fr in enumerate(stack):
        alts = sorted(fr["succ"], key=lambda x: (x[0], x[2]))
        alt_txt = ", ".join(f"{m}(f={fmt(f)})" for f, g, m in alts) if alts else "—"
        lines.append(f"  [{i}] {fr['node']:<3} g={fmt(fr['g']):>5}  f={fmt(fr['f']):>6}  f_limit={fmt(fr['limit']):>6}")
        lines.append(f"        ardıllar: {alt_txt}")
    if not stack:
        lines.append("   (boş)")
    return "\n".join(lines)


def rbfs(G, s, t, tr=None):
    hh = lambda n: G.h(n, t)
    stack = []

    def state_sets():
        on_path = {fr["node"] for fr in stack}
        alts = {m for fr in stack for _, _, m in fr["succ"]} - on_path
        return alts, on_path

    def snap(**kw):
        alts, on_path = state_sets()
        tr.add(frontier=alts, closed=on_path, fringe=_rbfs_fringe(stack), **kw)

    def rec(state, path, g, f, f_limit):
        frame = {"node": state, "g": g, "f": f, "limit": f_limit, "succ": []}
        stack.append(frame)
        if tr:
            snap(kind="select", cur=state, curpath=path,
                 msg=f"SEÇİM / ÇAĞRI: RBFS({state}, f_limit={fmt(f_limit)})  g={fmt(g)}, f={fmt(f)}")
        if state == t:
            return path, f
        succ = []
        for m, c in G.adj[state]:
            if m in path:
                continue
            ng = g + c
            succ.append([max(ng + hh(m), f), ng, m])
        frame["succ"] = succ
        if not succ:
            if tr:
                snap(kind="expand", cur=state, curpath=path, msg=f"ÇIKMAZ: {state} ardılı yok → f = ∞ ile geri dön.")
            stack.pop()
            return None, INF
        if tr:
            snap(kind="expand", cur=state, succ=[m for _, _, m in succ], curpath=path,
                 msg=f"GENİŞLETME: {state} ardılları (f = max(g+h, f({state}))):\n" +
                     "\n".join(f"  {m}: g={fmt(gg)}  h={hh(m):.1f}  f={fmt(ff)}" for ff, gg, m in succ))
        while True:
            succ.sort(key=lambda x: (x[0], x[2]))
            best = succ[0]
            if best[0] > f_limit or best[0] == INF:   # f=∞: bu alt agacta cozum yok
                if tr:
                    snap(kind="expand", cur=state, curpath=path,
                         msg=f"GERİ DÖNÜŞ: en iyi ardıl {best[2]} f={fmt(best[0])} > f_limit={fmt(f_limit)}.\n"
                             f"  {state}'nin f değeri {fmt(best[0])} olarak ebeveyne bildiriliyor.")
                stack.pop()
                return None, best[0]
            alt = succ[1][0] if len(succ) > 1 else INF
            res, best[0] = rec(best[2], path + [best[2]], best[1], best[0], min(f_limit, alt))
            if res is not None:
                return res, best[0]
            if tr:
                snap(kind="expand", cur=state, curpath=path,
                     msg=f"{best[2]} alt ağacından dönüldü; yedeklenen f({best[2]}) = {fmt(best[0])}. "
                         f"{state} için en iyi ardıl yeniden seçilecek.")

    res, _ = rec(s, [s], 0, hh(s), INF)
    if res is None:
        if tr:
            snap(kind="fail", done=True, msg="ÇÖZÜM YOK.")
        return {"path": None, "cost": None}
    cost = G.path_cost(res)
    if tr:
        snap(kind="goal", cur=t, curpath=res, done=True, path=res, cost=cost,
             msg=f"HEDEF BULUNDU: {t}. Yol maliyeti = {fmt(cost)}")
    return {"path": res, "cost": cost}
