"""BDS — Bidirectional Search (iki yonlu UCS / Dijkstra).
Durma kosulu: min g_ileri + min g_geri >= en iyi bulusma maliyeti (mu)."""

from .common import INF, fmt, reconstruct_path as _path


def _bds_fringe(fF, fB, parF, parB, mu, meet):
    def block(title, fr, par, rev):
        rows = sorted(fr.items(), key=lambda kv: (kv[1], kv[0]))
        out = [title]
        if not rows:
            out.append("   (boş)")
        for i, (n, g) in enumerate(rows, 1):
            p = _path(par, n)
            if rev:
                p = p[::-1]
            out.append(f"  {i:>2}. {n:<3} g={fmt(g):>5}   yol: {'-'.join(p)}")
        return out
    lines = block("İLERİ FRINGE (kaynaktan, g'ye göre artan):", fF, parF, False)
    lines.append("")
    lines += block("GERİ FRINGE (hedeften, g'ye göre artan):", fB, parB, True)
    lines.append("")
    lines.append(f"En iyi buluşma maliyeti μ = {fmt(mu)}" + (f"  (buluşma düğümü: {meet})" if meet else ""))
    return "\n".join(lines)


def bds(G, s, t, tr=None):
    if s == t:
        if tr:
            tr.add(kind="goal", cur=s, done=True, path=[s], cost=0, msg="Kaynak = hedef.", fringe="")
        return {"path": [s], "cost": 0}
    gF, gB = {s: 0}, {t: 0}
    fF, fB = {s: 0}, {t: 0}
    parF, parB = {s: None}, {t: None}
    cF, cB = set(), set()
    mu, meet = INF, None

    def snap(**kw):
        tr.add(frontier=set(fF), frontier_b=set(fB), closed=set(cF), closed_b=set(cB),
               fringe=_bds_fringe(fF, fB, parF, parB, mu, meet), **kw)

    if tr:
        snap(kind="init", msg=f"İleri arama {s}'den, geri arama {t}'den başlıyor.")
    while fF and fB:
        topF = min(fF.values())
        topB = min(fB.values())
        if topF + topB >= mu:
            if tr:
                snap(kind="select", msg=f"DURMA KOŞULU: min g_ileri ({fmt(topF)}) + min g_geri ({fmt(topB)}) "
                                        f"= {fmt(topF + topB)} ≥ μ = {fmt(mu)}")
            break
        forward = topF <= topB
        fr, gS, gO, par, closed, side = (fF, gF, gB, parF, cF, "İLERİ") if forward else (fB, gB, gF, parB, cB, "GERİ")
        n = min(fr, key=lambda x: (fr[x], x))
        g = fr.pop(n)
        p = _path(par, n)
        cur_kw = {"cur": n, "curpath": p} if forward else {"cur_b": n, "curpath_b": p}
        if tr:
            snap(kind="select", msg=f"{side} SEÇİM: {n} (g={fmt(g)}) — en küçük g'ye sahip yön ve düğüm.", **cur_kw)
        closed.add(n)
        notes, succ = [], []
        for m, c in G.adj[n]:
            succ.append(m)
            ng = g + c
            if m in closed:
                notes.append(f"  {m}: bu yönde kapalı → atlandı")
                continue
            if m not in gS or ng < gS[m]:
                old = gS.get(m)
                gS[m] = ng
                fr[m] = ng
                par[m] = n
                notes.append(f"  {m}: " + ("eklendi" if old is None else f"g {fmt(old)} → güncellendi")
                             + f"  g={fmt(ng)}")
            else:
                notes.append(f"  {m}: g={fmt(ng)} ≥ {fmt(gS[m])} → değişiklik yok")
            if m in gO and gS[m] + gO[m] < mu:
                mu = gS[m] + gO[m]
                meet = m
                notes.append(f"     ↳ diğer yön {m}'ye ulaşmış: yeni μ = {fmt(gS[m])} + {fmt(gO[m])} = {fmt(mu)}")
        if tr:
            kw = {"succ": succ} if forward else {"succ_b": succ}
            snap(kind="expand", msg=f"{side} GENİŞLETME: {n}\n" + "\n".join(notes or ["  (ardıl yok)"]),
                 **cur_kw, **kw)
    if meet is None:
        if tr:
            snap(kind="fail", done=True, msg="İki arama buluşmadı: ÇÖZÜM YOK.")
        return {"path": None, "cost": None}
    path = _path(parF, meet) + _path(parB, meet)[::-1][1:]
    cost = G.path_cost(path)
    if tr:
        snap(kind="goal", done=True, path=path, cost=cost,
             msg=f"YOL BULUNDU (buluşma düğümü {meet}). Yol maliyeti = {fmt(cost)}")
    return {"path": path, "cost": cost, "meet": meet}
