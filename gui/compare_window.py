"""Toplu karsilastirma penceresi (BDS haric bes algoritma)."""

import tkinter as tk
from tkinter import ttk

from search import fmt

COMPARE_ORDER = ["UCS", "IDS", "A*", "SMA*", "RBFS"]


class CompareWindow(tk.Toplevel):
    def __init__(self, master, results, source, goal, memory):
        """results: algoritma adi -> (sonuc, sure_saniye, tekrar_sayisi)"""
        super().__init__(master)
        self.title("Toplu Karşılaştırma")
        self.geometry("1000x360")

        ttk.Label(self, text=f"Kaynak: {source}    Hedef: {goal}    (SMA* bellek sınırı: {memory})",
                  font=("Segoe UI", 11, "bold"), padding=8).pack(anchor=tk.W)

        cols = ("alg", "path", "cost", "time")
        tv = ttk.Treeview(self, columns=cols, show="headings", height=5)
        for c, txt, w, anc in [("alg", "Algoritma", 90, tk.W), ("path", "Bulunan yol", 420, tk.W),
                               ("cost", "Toplam yol maliyeti", 170, tk.CENTER),
                               ("time", "Çalışma süresi (s)", 190, tk.CENTER)]:
            tv.heading(c, text=txt)
            tv.column(c, width=w, anchor=anc)
        for name in COMPARE_ORDER:
            res, sec, _reps = results[name]
            path = " → ".join(res["path"]) if res["path"] else "ÇÖZÜM YOK"
            cost = fmt(res["cost"]) if res["path"] else "—"
            tv.insert("", tk.END, values=(name, path, cost, f"{sec:.6f}"))
        tv.pack(fill=tk.BOTH, expand=True, padx=8)

        ttk.Label(self, wraplength=960, foreground="#555", padding=8,
                  text="Süreler, görselleştirme kaydı ve bekleme olmadan ölçülen saf algoritma süreleridir "
                       "(time.perf_counter). Çok kısa süreler için algoritma tekrar tekrar çalıştırılıp "
                       "tek çalıştırma başına ortalama verilmiştir.").pack(anchor=tk.W)
