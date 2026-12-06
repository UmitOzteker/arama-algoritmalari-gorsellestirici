"""Grafi ve algoritmanin o anki adimini cizen tuval (Canvas)."""

import tkinter as tk

from search import fmt
from . import theme as T


class GraphCanvas(tk.Canvas):
    R = 20  # dugum yaricapi

    def __init__(self, master, **kw):
        super().__init__(master, bg=T.C_CANVAS_BG, highlightthickness=1, highlightbackground="#bbb", **kw)
        self.G = None
        self.source = None
        self.goal = None
        self.step = {}
        self.show_bds_legend = False
        self._pos = {}
        self.bind("<Configure>", lambda e: self.redraw())

    def render(self, G, source, goal, step=None, show_bds_legend=False):
        self.G, self.source, self.goal = G, source, goal
        self.step = step or {}
        self.show_bds_legend = show_bds_legend
        self.redraw()

    # ---------------------------------------------------------------- yerlesim
    def _layout(self):
        W = max(self.winfo_width(), 200)
        H = max(self.winfo_height(), 200)
        xs = [p[0] for p in self.G.nodes.values()]
        ys = [p[1] for p in self.G.nodes.values()]
        pad_x, pad_top, pad_bot = 50, 50, 105
        sx = (W - 2 * pad_x) / max(max(xs) - min(xs), 1)
        sy = (H - pad_top - pad_bot) / max(max(ys) - min(ys), 1)
        sc = min(sx, sy)
        ox = (W - (max(xs) - min(xs)) * sc) / 2
        oy = pad_top + ((H - pad_top - pad_bot) - (max(ys) - min(ys)) * sc) / 2
        self._pos = {n: (ox + (x - min(xs)) * sc, oy + (y - min(ys)) * sc)
                     for n, (x, y) in self.G.nodes.items()}

    # ------------------------------------------------------------------- cizim
    def redraw(self):
        self.delete("all")
        if not self.G:
            return
        self._layout()
        st = self.step
        cur, cur_b = st.get("cur"), st.get("cur_b")
        succ, succ_b = set(st.get("succ", [])), set(st.get("succ_b", []))
        final = st.get("path") if st.get("done") else None

        def edges_of(p):
            return {frozenset((p[i], p[i + 1])) for i in range(len(p) - 1)} if p else set()

        edge_sets = {
            "cp": edges_of(st.get("curpath")),
            "cpb": edges_of(st.get("curpath_b")),
            "fp": edges_of(final),
            "ex": {frozenset((cur, m)) for m in succ} if cur else set(),
            "exb": {frozenset((cur_b, m)) for m in succ_b} if cur_b else set(),
        }
        self._draw_edges(edge_sets)
        self._draw_nodes(st, cur, cur_b, succ | succ_b, set(final or []))
        self._draw_legend()

    def _draw_edges(self, es):
        for u, v, w in self.G.edges:
            (x1, y1), (x2, y2) = self._pos[u], self._pos[v]
            e = frozenset((u, v))
            col, wid, dash = T.C_EDGE, 2, None
            if e in es["ex"]:
                col, wid, dash = T.C_SUCC_EDGE, 3, (6, 4)
            if e in es["exb"]:
                col, wid, dash = T.C_CUR_B, 3, (6, 4)
            if e in es["cp"]:
                col, wid, dash = T.C_CUR, 5, None
            if e in es["cpb"]:
                col, wid, dash = T.C_CUR_B, 5, None
            if e in es["fp"]:
                col, wid, dash = T.C_PATH, 6, None
            self.create_line(x1, y1, x2, y2, fill=col, width=wid, dash=dash)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            self.create_rectangle(mx - 13, my - 9, mx + 13, my + 9, fill="#ffffff", outline="#d0d0d0")
            self.create_text(mx, my, text=fmt(w), font=("Segoe UI", 9), fill="#333")

    def _node_fill(self, n, st, cur, cur_b, succ, path_nodes):
        if n == cur:
            return T.C_CUR
        if n == cur_b:
            return T.C_CUR_B
        if n in path_nodes:
            return T.C_PATH_NODE
        if n in succ:
            return T.C_SUCC
        if n in st.get("frontier", ()):
            return T.C_FRONTIER
        if n in st.get("frontier_b", ()):
            return T.C_FRONTIER_B
        if n in st.get("closed", ()):
            return T.C_CLOSED
        if n in st.get("closed_b", ()):
            return T.C_CLOSED_B
        return T.C_DEFAULT

    def _draw_nodes(self, st, cur, cur_b, succ, path_nodes):
        R, s, t = self.R, self.source, self.goal
        for n in self.G.nodes:
            x, y = self._pos[n]
            fill = self._node_fill(n, st, cur, cur_b, succ, path_nodes)
            outline, ow = "#333", 1.5
            if n == s:
                outline, ow = T.C_START, 4
            if n == t:
                outline, ow = T.C_GOAL, 4
                self.create_oval(x - R - 6, y - R - 6, x + R + 6, y + R + 6, outline=T.C_GOAL, width=2, dash=(3, 2))
            self.create_oval(x - R, y - R, x + R, y + R, fill=fill, outline=outline, width=ow)
            self.create_text(x, y, text=n, font=("Segoe UI", 12, "bold"))
            self.create_text(x, y + R + 10, text=f"h={self.G.h(n, t):.1f}", font=("Segoe UI", 8), fill="#555")
            if n == s:
                self.create_text(x, y - R - 12, text="KAYNAK", font=("Segoe UI", 8, "bold"), fill=T.C_START)
            if n == t:
                self.create_text(x, y - R - 14, text="HEDEF", font=("Segoe UI", 8, "bold"), fill=T.C_GOAL)

    def _draw_legend(self):
        H = self.winfo_height()
        items = [(T.C_CUR, "Seçilen düğüm"), (T.C_SUCC, "İncelenen ardıllar"), (T.C_FRONTIER, "Fringe'de"),
                 (T.C_CLOSED, "Genişletilmiş / kapalı"), (T.C_PATH_NODE, "Bulunan yol")]
        if self.show_bds_legend:
            items += [(T.C_CUR_B, "Geri seçilen (BDS)"), (T.C_FRONTIER_B, "Geri fringe (BDS)"),
                      (T.C_CLOSED_B, "Geri kapalı (BDS)")]
        per_row = 3
        rows = (len(items) + per_row - 1) // per_row
        x0, y0 = 12, H - 26 - rows * 22
        for i, (col, txt) in enumerate(items):
            xx = x0 + (i % per_row) * 175
            yy = y0 + (i // per_row) * 22
            self.create_rectangle(xx, yy, xx + 16, yy + 16, fill=col, outline="#333")
            self.create_text(xx + 22, yy + 8, text=txt, anchor=tk.W, font=("Segoe UI", 9))
        self.create_text(12, H - 14, anchor=tk.W, font=("Segoe UI", 9), fill="#555",
                         text="Yeşil çerçeve: kaynak | Kırmızı çift çerçeve: hedef | h: kuş uçuşu mesafe")
