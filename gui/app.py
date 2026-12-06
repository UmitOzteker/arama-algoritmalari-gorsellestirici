"""Ana pencere: kontroller, adim adim oynatma, fringe ve sonuc gosterimi."""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

from search import ALGORITHMS, Graph, Tracer, fmt, timed_run
from .compare_window import CompareWindow
from .graph_canvas import GraphCanvas

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_GRAPH = os.path.join(PROJECT_DIR, "data", "graph.json")


class App(tk.Tk):
    def __init__(self, graph_path=DEFAULT_GRAPH):
        super().__init__()
        self.title("Arama Algoritmaları — UCS, IDS, BDS, A*, SMA*, RBFS")
        self.geometry("1450x880")
        self.minsize(1100, 700)

        self.G = None
        self.steps = []
        self.idx = 0
        self.playing = False
        self.after_id = None
        self.run_result = None      # (algoritma, sonuc, sure, tekrar)
        self.results = {}           # algoritma -> (sonuc, sure, tekrar)

        self._build_ui()
        self.load_graph(graph_path)
        self.bind("<Right>", lambda e: self.next_step())
        self.bind("<Left>", lambda e: self.prev_step())
        self.bind("<space>", lambda e: self.toggle_play())

    # ------------------------------------------------------------------ UI --
    def _build_ui(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

        self._build_toolbar()
        self._build_result_bar()

        pw = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        pw.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        left = ttk.Frame(pw)
        self.canvas = GraphCanvas(left)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        pw.add(left, weight=3)

        right = ttk.Frame(pw)
        pw.add(right, weight=2)
        self._build_side_panel(right)

    def _build_toolbar(self):
        bar = ttk.Frame(self, padding=6)
        bar.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(bar, text="Algoritma:").pack(side=tk.LEFT)
        self.alg_var = tk.StringVar(value="UCS")
        ttk.Combobox(bar, textvariable=self.alg_var, values=list(ALGORITHMS), width=7,
                     state="readonly").pack(side=tk.LEFT, padx=(2, 10))

        ttk.Label(bar, text="Kaynak:").pack(side=tk.LEFT)
        self.src_var = tk.StringVar()
        self.src_cb = ttk.Combobox(bar, textvariable=self.src_var, width=5, state="readonly")
        self.src_cb.pack(side=tk.LEFT, padx=(2, 10))
        self.src_cb.bind("<<ComboboxSelected>>", lambda e: self.reset_view())

        ttk.Label(bar, text="Hedef:").pack(side=tk.LEFT)
        self.dst_var = tk.StringVar()
        self.dst_cb = ttk.Combobox(bar, textvariable=self.dst_var, width=5, state="readonly")
        self.dst_cb.pack(side=tk.LEFT, padx=(2, 10))
        self.dst_cb.bind("<<ComboboxSelected>>", lambda e: self.reset_view())

        ttk.Label(bar, text="SMA* bellek:").pack(side=tk.LEFT)
        self.mem_var = tk.IntVar(value=8)
        ttk.Spinbox(bar, from_=2, to=200, textvariable=self.mem_var, width=4).pack(side=tk.LEFT, padx=(2, 10))

        ttk.Button(bar, text="Çalıştır", command=self.run_selected).pack(side=tk.LEFT, padx=2)
        ttk.Separator(bar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6)
        ttk.Button(bar, text="Tümünü Çalıştır ve Karşılaştır", command=self.run_all).pack(side=tk.LEFT, padx=2)
        ttk.Button(bar, text="Graf Yükle…", command=self.ask_load).pack(side=tk.LEFT, padx=2)

        bar = ttk.Frame(self, padding=(6, 0, 6, 6))
        bar.pack(side=tk.TOP, fill=tk.X)
        ttk.Label(bar, text="Adım kontrolü:").pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(bar, text="⏮ Baş", width=6, command=lambda: self.goto(0)).pack(side=tk.LEFT)
        ttk.Button(bar, text="◀ Önceki", command=self.prev_step).pack(side=tk.LEFT, padx=2)
        self.play_btn = ttk.Button(bar, text="▶ Oynat", width=9, command=self.toggle_play)
        self.play_btn.pack(side=tk.LEFT, padx=2)
        ttk.Button(bar, text="Sonraki ▶", command=self.next_step).pack(side=tk.LEFT, padx=2)
        ttk.Button(bar, text="Son ⏭", width=6, command=lambda: self.goto(len(self.steps) - 1)).pack(side=tk.LEFT)
        ttk.Label(bar, text="  Hız (ms):").pack(side=tk.LEFT)
        self.speed_var = tk.IntVar(value=700)
        ttk.Scale(bar, from_=100, to=2000, variable=self.speed_var, length=160).pack(side=tk.LEFT)
        ttk.Label(bar, foreground="#666",
                  text="   (Görselleştirme beklemeleri çalışma süresine dahil edilmez · Kısayollar: ← → adım, Boşluk oynat)"
                  ).pack(side=tk.LEFT)

    def _build_result_bar(self):
        res = ttk.LabelFrame(self, text="Sonuç (algoritma tamamlandığında)", padding=6)
        res.pack(side=tk.BOTTOM, fill=tk.X, padx=6, pady=(0, 6))
        self.res_path = tk.StringVar(value="Bulunan yol: —")
        self.res_cost = tk.StringVar(value="Toplam yol maliyeti: —")
        self.res_time = tk.StringVar(value="Çalışma süresi: —")
        for var, px in [(self.res_path, 8), (self.res_cost, 20), (self.res_time, 20)]:
            ttk.Label(res, textvariable=var, font=("Segoe UI", 11, "bold")).pack(side=tk.LEFT, padx=px)

    def _build_side_panel(self, right):
        self.step_lbl = ttk.Label(right, text="Adım: —", font=("Segoe UI", 12, "bold"))
        self.step_lbl.pack(anchor=tk.W)

        ttk.Label(right, text="Bu adımda yapılan işlem:").pack(anchor=tk.W, pady=(4, 0))
        self.msg_txt = ScrolledText(right, height=9, font=("Consolas", 10), wrap=tk.WORD)
        self.msg_txt.pack(fill=tk.X)

        ttk.Label(right, text="Fringe (Frontier) listesi:").pack(anchor=tk.W, pady=(6, 0))
        self.fringe_txt = ScrolledText(right, height=14, font=("Consolas", 10), wrap=tk.NONE)
        self.fringe_txt.pack(fill=tk.BOTH, expand=True)

        ttk.Label(right, text="Adım geçmişi (tıklayarak bir adıma gidin):").pack(anchor=tk.W, pady=(6, 0))
        lf = ttk.Frame(right)
        lf.pack(fill=tk.BOTH, expand=True)
        self.hist = tk.Listbox(lf, height=8, font=("Consolas", 9), activestyle="none")
        sb = ttk.Scrollbar(lf, command=self.hist.yview)
        self.hist.configure(yscrollcommand=sb.set)
        self.hist.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.hist.bind("<<ListboxSelect>>", self._hist_click)

    # -------------------------------------------------------------- graf --
    def ask_load(self):
        p = filedialog.askopenfilename(title="Graf JSON dosyası seçin", initialdir=os.path.dirname(DEFAULT_GRAPH),
                                       filetypes=[("JSON", "*.json"), ("Tümü", "*.*")])
        if p:
            self.load_graph(p)

    def load_graph(self, path):
        try:
            G, s, t = Graph.from_json(path)
        except Exception as e:
            messagebox.showerror("Hata", f"Graf yüklenemedi:\n{e}")
            return
        self.G = G
        names = sorted(G.nodes)
        self.src_cb["values"] = names
        self.dst_cb["values"] = names
        self.src_var.set(s if s in G.nodes else names[0])
        self.dst_var.set(t if t in G.nodes else names[-1])
        bad = G.inadmissible_edges()
        if bad:
            messagebox.showwarning("Uyarı", "Bazı kenar maliyetleri kuş uçuşu mesafeden küçük; "
                                            "sezgisel kabul edilebilir olmayabilir:\n" +
                                   ", ".join(f"{u}-{v}" for u, v, _ in bad))
        self.results.clear()
        self.reset_view()

    def reset_view(self):
        self.stop_play()
        self.steps = []
        self.idx = 0
        self.run_result = None
        self.hist.delete(0, tk.END)
        self.step_lbl.config(text="Adım: —   (bir algoritma seçip 'Çalıştır'a basın)")
        self._set_text(self.msg_txt, "")
        self._set_text(self.fringe_txt, "")
        self._clear_result()
        self._redraw()

    # ------------------------------------------------------------ calisma --
    def _kw(self, name):
        if name == "SMA*":
            try:
                return {"memory": int(self.mem_var.get())}
            except (tk.TclError, ValueError):
                return {"memory": 8}
        return {}

    def run_selected(self):
        name = self.alg_var.get()
        s, t = self.src_var.get(), self.dst_var.get()
        self.reset_view()
        kw = self._kw(name)
        # 1) Sure olcumu: gorsellestirme kaydi OLMADAN, ayri bir calistirma
        res, sec, reps = timed_run(name, self.G, s, t, **kw)
        # 2) Gorsellestirme icin adim kaydi
        tr = Tracer()
        ALGORITHMS[name](self.G, s, t, tr, **kw)
        self.steps = tr.steps
        self.run_result = (name, res, sec, reps)
        self.results[name] = (res, sec, reps)
        for i, st in enumerate(self.steps):
            first = st.get("msg", "").split("\n")[0]
            self.hist.insert(tk.END, f"{i + 1:>4}. {first}")
        self.goto(0)

    def run_all(self):
        s, t = self.src_var.get(), self.dst_var.get()
        self.stop_play()
        for name in ALGORITHMS:
            self.results[name] = timed_run(name, self.G, s, t, **self._kw(name))
        CompareWindow(self, self.results, s, t, self._kw("SMA*")["memory"])

    # --------------------------------------------------------- oynatma --
    def goto(self, i):
        if not self.steps:
            return
        self.idx = max(0, min(i, len(self.steps) - 1))
        st = self.steps[self.idx]
        self.step_lbl.config(text=f"{self.run_result[0]}  —  Adım {self.idx + 1} / {len(self.steps)}")
        self._set_text(self.msg_txt, st.get("msg", ""))
        self._set_text(self.fringe_txt, st.get("fringe", ""))
        self.hist.selection_clear(0, tk.END)
        self.hist.selection_set(self.idx)
        self.hist.see(self.idx)
        if self.idx == len(self.steps) - 1:
            self._show_result()
        else:
            self._clear_result(running=True)
        self._redraw()

    def _redraw(self):
        st = self.steps[self.idx] if self.steps else None
        bds = self.run_result is not None and self.run_result[0] == "BDS"
        self.canvas.render(self.G, self.src_var.get(), self.dst_var.get(), st, show_bds_legend=bds)

    def _clear_result(self, running=False):
        self.res_path.set("Bulunan yol: (algoritma devam ediyor…)" if running else "Bulunan yol: —")
        self.res_cost.set("Toplam yol maliyeti: —")
        self.res_time.set("Çalışma süresi: —")

    def _show_result(self):
        _name, res, sec, _reps = self.run_result
        if res["path"]:
            self.res_path.set("Bulunan yol: " + " → ".join(res["path"]))
            self.res_cost.set(f"Toplam yol maliyeti: {fmt(res['cost'])}")
        else:
            self.res_path.set("Bulunan yol: ÇÖZÜM YOK — kaynaktan hedefe yol bulunamadı")
            self.res_cost.set("Toplam yol maliyeti: —")
        self.res_time.set(f"Çalışma süresi: {sec:.6f} s")

    def next_step(self):
        if self.steps and self.idx < len(self.steps) - 1:
            self.goto(self.idx + 1)
        else:
            self.stop_play()

    def prev_step(self):
        if self.steps:
            self.goto(self.idx - 1)

    def toggle_play(self):
        if self.playing:
            self.stop_play()
        elif self.steps:
            if self.idx >= len(self.steps) - 1:
                self.goto(0)
            self.playing = True
            self.play_btn.config(text="⏸ Durdur")
            self._tick()

    def _tick(self):
        if not self.playing:
            return
        self.next_step()
        if self.playing:
            self.after_id = self.after(int(self.speed_var.get()), self._tick)

    def stop_play(self):
        self.playing = False
        self.play_btn.config(text="▶ Oynat")
        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None

    def _hist_click(self, _e):
        sel = self.hist.curselection()
        if sel and sel[0] != self.idx:
            self.stop_play()
            self.goto(sel[0])

    @staticmethod
    def _set_text(w, txt):
        w.config(state=tk.NORMAL)
        w.delete("1.0", tk.END)
        w.insert("1.0", txt)
        w.config(state=tk.DISABLED)
