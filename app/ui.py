from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import numpy as np

from .modelo import ModeloPL, Restriccion
from .solver import resolver, ResultadoPL, fmt


# Paleta visual
BG = "#0b1220"
PANEL = "#111827"
CARD = "#ffffff"
CARD_ALT = "#f8fafc"
ACCENT = "#2563eb"
ACCENT2 = "#06b6d4"
OK = "#16a34a"
WARN = "#d97706"
BAD = "#dc2626"
TEXT = "#0f172a"
MUTED = "#64748b"


class MetodoGraficoApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Método Gráfico - Programación Lineal")
        self.root.geometry("1500x900")
        self.root.minsize(1250, 760)
        self.root.configure(bg=BG)

        self.tipo_var = tk.StringVar(value="max")
        self.c1_var = tk.StringVar(value="40")
        self.c2_var = tk.StringVar(value="30")
        self.xge0_var = tk.BooleanVar(value=True)
        self.yge0_var = tk.BooleanVar(value=True)
        self.status_var = tk.StringVar(value="Ingrese el modelo y presione Resolver.")
        self.estado_var = tk.StringVar(value="LISTO")
        self.z_var = tk.StringVar(value="Z = —")

        self.restricciones_rows: list[dict] = []
        self.resultado: ResultadoPL | None = None
        self._after_id = None
        self._anim_after = None
        self._pulse_after = None
        self._pulse_state = 0

        self._build_style()
        self._build_ui()
        self._cargar_ejemplo_inicial()
        self.resolver_modelo(animar=True)

    # ------------------------------------------------------------------
    # Estilo / UI
    # ------------------------------------------------------------------
    def _build_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TLabel", background=BG, foreground="#e2e8f0", font=("Segoe UI", 10))
        style.configure("Card.TLabelframe", background=CARD, foreground=TEXT)
        style.configure("Card.TLabelframe.Label", background=CARD, foreground=TEXT, font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=6)
        style.map("Accent.TButton", background=[("active", "#1d4ed8")])
        style.configure("Treeview", font=("Consolas", 9), rowheight=28, background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _build_ui(self):
        self._build_header()

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        left = tk.Frame(body, bg=BG, width=470)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left.pack_propagate(False)
        right = tk.Frame(body, bg=BG)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._build_left(left)
        self._build_right(right)

        self.status_bar = tk.Frame(self.root, bg="#1f2937", padx=12, pady=8)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_dot = tk.Label(self.status_bar, text="●", bg="#1f2937", fg=ACCENT2, font=("Segoe UI", 11))
        self.status_dot.pack(side=tk.LEFT)
        self.status_label = tk.Label(self.status_bar, textvariable=self.status_var, bg="#1f2937", fg="#e5e7eb",
                                     font=("Segoe UI", 10), anchor="w")
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

    def _build_header(self):
        header = tk.Frame(self.root, bg="#020617", padx=18, pady=14)
        header.pack(fill=tk.X)

        title_wrap = tk.Frame(header, bg="#020617")
        title_wrap.pack(side=tk.LEFT)
        tk.Label(title_wrap, text="Método Gráfico • Programación Lineal", bg="#020617", fg="white",
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(title_wrap, text="Visualiza restricciones, región factible, vértices y solución óptima en tiempo real",
                 bg="#020617", fg="#94a3b8", font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))

        badges = tk.Frame(header, bg="#020617")
        badges.pack(side=tk.RIGHT)
        self.badge_estado = self._badge(badges, "ESTADO", self.estado_var, "#1d4ed8")
        self.badge_estado.pack(side=tk.RIGHT, padx=6)
        self.badge_z = self._badge(badges, "OBJETIVO", self.z_var, "#0f766e")
        self.badge_z.pack(side=tk.RIGHT, padx=6)

    def _badge(self, parent, label, var, color):
        f = tk.Frame(parent, bg=color, padx=12, pady=8)
        tk.Label(f, text=label, bg=color, fg="#dbeafe", font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(f, textvariable=var, bg=color, fg="white", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        return f

    def _build_left(self, parent):
        # Objetivo
        obj = ttk.LabelFrame(parent, text=" 1. Función objetivo ", style="Card.TLabelframe", padding=12)
        obj.pack(fill=tk.X, pady=(0, 10))
        obj_inner = tk.Frame(obj, bg=CARD)
        obj_inner.pack(fill=tk.X)
        self._segmented(obj_inner)

        fo = tk.Frame(obj, bg=CARD)
        fo.pack(fill=tk.X, pady=(10, 0))
        tk.Label(fo, text="Z =", bg=CARD, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(side=tk.LEFT)
        self.e_c1 = self._entry(fo, self.c1_var, 8)
        self.e_c1.pack(side=tk.LEFT, padx=6)
        tk.Label(fo, text="x  +", bg=CARD, fg=TEXT, font=("Segoe UI", 11)).pack(side=tk.LEFT)
        self.e_c2 = self._entry(fo, self.c2_var, 8)
        self.e_c2.pack(side=tk.LEFT, padx=6)
        tk.Label(fo, text="y", bg=CARD, fg=TEXT, font=("Segoe UI", 11)).pack(side=tk.LEFT)
        for e in (self.e_c1, self.e_c2):
            e.bind("<KeyRelease>", lambda _e: self._auto_resolver())

        # Restricciones
        rest = ttk.LabelFrame(parent, text=" 2. Restricciones ", style="Card.TLabelframe", padding=12)
        rest.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        hdr = tk.Frame(rest, bg=CARD)
        hdr.pack(fill=tk.X, pady=(0, 4))
        for txt, w in [("a", 5), ("x + b", 5), ("y", 2), ("signo", 6), ("c", 7), ("", 3)]:
            tk.Label(hdr, text=txt, bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), width=w, anchor="w").pack(side=tk.LEFT, padx=1)

        canvas = tk.Canvas(rest, bg=CARD, highlightthickness=0, height=280)
        scroll = ttk.Scrollbar(rest, orient="vertical", command=canvas.yview)
        self.rows_frame = tk.Frame(canvas, bg=CARD)
        self.rows_frame.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.rows_frame, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        btns_r = tk.Frame(parent, bg=BG)
        btns_r.pack(fill=tk.X, pady=(0, 10))
        self._action_btn(btns_r, "+ Agregar restricción", self.agregar_restriccion, ACCENT).pack(side=tk.LEFT)
        self._action_btn(btns_r, "Eliminar última", self.eliminar_ultima_restriccion, "#475569").pack(side=tk.LEFT, padx=8)

        # Acciones
        cond = ttk.LabelFrame(parent, text=" 3. Condiciones y acciones ", style="Card.TLabelframe", padding=12)
        cond.pack(fill=tk.X)
        cframe = tk.Frame(cond, bg=CARD)
        cframe.pack(fill=tk.X)
        self._toggle(cframe, "x ≥ 0", self.xge0_var).pack(side=tk.LEFT)
        self._toggle(cframe, "y ≥ 0", self.yge0_var).pack(side=tk.LEFT, padx=12)
        tk.Label(cframe, text="(actualiza automáticamente)", bg=CARD, fg=MUTED, font=("Segoe UI", 8)).pack(side=tk.RIGHT)

        actions = tk.Frame(cond, bg=CARD)
        actions.pack(fill=tk.X, pady=(12, 0))
        self.btn_resolver = self._action_btn(actions, "▶ Resolver / Actualizar", lambda: self.resolver_modelo(animar=True), OK)
        self.btn_resolver.pack(side=tk.LEFT)
        self._action_btn(actions, "Limpiar", self.limpiar_modelo, "#64748b").pack(side=tk.LEFT, padx=8)
        self._action_btn(actions, "Ejemplo", self._cargar_ejemplo_inicial, "#0ea5e9").pack(side=tk.LEFT)

        actions2 = tk.Frame(cond, bg=CARD)
        actions2.pack(fill=tk.X, pady=(8, 0))
        self._action_btn(actions2, "Exportar PNG", self.exportar_png, "#334155").pack(side=tk.LEFT)
        self._action_btn(actions2, "Exportar TXT", self.exportar_txt, "#334155").pack(side=tk.LEFT, padx=8)

    def _segmented(self, parent):
        wrap = tk.Frame(parent, bg="#e2e8f0", padx=2, pady=2)
        wrap.pack(anchor="w")
        self.seg_buttons = {}
        for val, txt in [("max", "Maximizar"), ("min", "Minimizar")]:
            b = tk.Label(wrap, text=txt, padx=14, pady=6, font=("Segoe UI", 10, "bold"), cursor="hand2")
            b.pack(side=tk.LEFT)
            b.bind("<Button-1>", lambda _e, v=val: self._set_tipo(v))
            self.seg_buttons[val] = b
        self._refresh_segmented()

    def _set_tipo(self, val):
        self.tipo_var.set(val)
        self._refresh_segmented()
        self._auto_resolver()

    def _refresh_segmented(self):
        for val, b in self.seg_buttons.items():
            active = self.tipo_var.get() == val
            b.configure(bg=ACCENT if active else "#e2e8f0", fg="white" if active else "#334155")

    def _entry(self, parent, var, width):
        e = tk.Entry(parent, textvariable=var, width=width, font=("Segoe UI", 11),
                     relief="solid", bd=1, highlightthickness=2, highlightbackground="#cbd5e1",
                     highlightcolor=ACCENT, justify="center")
        return e

    def _action_btn(self, parent, text, cmd, color):
        b = tk.Button(parent, text=text, command=cmd, bg=color, fg="white", activebackground=color,
                      activeforeground="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=7,
                      cursor="hand2", bd=0)
        b.bind("<Enter>", lambda _e: b.configure(bg=self._lighten(color)))
        b.bind("<Leave>", lambda _e: b.configure(bg=color))
        return b

    def _toggle(self, parent, text, var):
        cb = tk.Checkbutton(parent, text=text, variable=var, command=self._auto_resolver, bg=CARD, fg=TEXT,
                            activebackground=CARD, selectcolor="white", font=("Segoe UI", 10, "bold"))
        return cb

    @staticmethod
    def _lighten(hex_color, amt=25):
        h = hex_color.lstrip('#')
        r, g, b = [int(h[i:i+2], 16) for i in (0, 2, 4)]
        r = min(255, r + amt); g = min(255, g + amt); b = min(255, b + amt)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _build_right(self, parent):
        top = tk.Frame(parent, bg=BG)
        top.pack(fill=tk.BOTH, expand=True)

        plot_frame = tk.Frame(top, bg=CARD, padx=10, pady=10, highlightthickness=1, highlightbackground="#334155")
        plot_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        plot_hdr = tk.Frame(plot_frame, bg=CARD)
        plot_hdr.pack(fill=tk.X, pady=(0, 6))
        tk.Label(plot_hdr, text="Representación gráfica", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(side=tk.LEFT)
        self.plot_hint = tk.Label(plot_hdr, text="región factible • vértices • óptimo", bg=CARD, fg=MUTED, font=("Segoe UI", 9))
        self.plot_hint.pack(side=tk.RIGHT)

        self.fig, self.ax = plt.subplots(figsize=(7.6, 6.2), dpi=100)
        self.fig.patch.set_facecolor("#ffffff")
        self.canvas_plot = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas_plot.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        res_frame = tk.Frame(top, bg=CARD, width=440, padx=10, pady=10, highlightthickness=1, highlightbackground="#334155")
        res_frame.pack(side=tk.LEFT, fill=tk.BOTH)
        res_frame.pack_propagate(False)
        tk.Label(res_frame, text="Resultados y explicación", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w")

        self.result_summary = tk.Frame(res_frame, bg="#eff6ff", padx=10, pady=10, highlightthickness=1, highlightbackground="#bfdbfe")
        self.result_summary.pack(fill=tk.X, pady=(8, 8))
        self.summary_title = tk.Label(self.result_summary, text="Sin resolver", bg="#eff6ff", fg="#1e3a8a", font=("Segoe UI", 11, "bold"), anchor="w")
        self.summary_title.pack(fill=tk.X)
        self.summary_detail = tk.Label(self.result_summary, text="Presiona resolver para ver el estado del modelo.", bg="#eff6ff", fg="#1e40af",
                                       font=("Segoe UI", 9), anchor="w", justify="left", wraplength=380)
        self.summary_detail.pack(fill=tk.X)

        self.result_text = tk.Text(res_frame, wrap="word", font=("Consolas", 9), bg=CARD_ALT, fg=TEXT, relief="flat", height=20, padx=8, pady=8)
        res_scroll = ttk.Scrollbar(res_frame, orient="vertical", command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=res_scroll.set)
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        res_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self._config_result_tags()

        bottom = tk.Frame(parent, bg=CARD, padx=10, pady=10, highlightthickness=1, highlightbackground="#334155")
        bottom.pack(fill=tk.BOTH, expand=False, pady=(10, 0))
        tk.Label(bottom, text="Vértices evaluados (factibles)", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))
        cols = ("punto", "z", "activas")
        self.tree = ttk.Treeview(bottom, columns=cols, show="headings", height=6)
        self.tree.heading("punto", text="Vértice (x, y)")
        self.tree.heading("z", text="Z")
        self.tree.heading("activas", text="Restricciones activas")
        self.tree.column("punto", width=150, anchor="center")
        self.tree.column("z", width=110, anchor="center")
        self.tree.column("activas", width=720)
        self.tree.tag_configure("optimo", background="#dcfce7")
        self.tree.tag_configure("normal", background="white")
        self.tree.pack(fill=tk.BOTH, expand=True)

    def _config_result_tags(self):
        self.result_text.tag_configure("title", font=("Consolas", 10, "bold"), foreground="#0f172a")
        self.result_text.tag_configure("ok", foreground=OK, font=("Consolas", 9, "bold"))
        self.result_text.tag_configure("bad", foreground=BAD, font=("Consolas", 9, "bold"))
        self.result_text.tag_configure("warn", foreground=WARN, font=("Consolas", 9, "bold"))
        self.result_text.tag_configure("muted", foreground=MUTED)
        self.result_text.tag_configure("highlight", background="#fef9c3")

    # ------------------------------------------------------------------
    # Restricciones
    # ------------------------------------------------------------------
    def agregar_restriccion(self, a="1", b="1", signo="<=", c="1"):
        row = tk.Frame(self.rows_frame, bg=CARD, pady=2)
        row.pack(fill=tk.X, pady=2)
        a_var = tk.StringVar(value=str(a))
        b_var = tk.StringVar(value=str(b))
        s_var = tk.StringVar(value=signo)
        c_var = tk.StringVar(value=str(c))

        ea = self._entry(row, a_var, 5); ea.pack(side=tk.LEFT, padx=1)
        tk.Label(row, text="x +", bg=CARD, fg=TEXT).pack(side=tk.LEFT)
        eb = self._entry(row, b_var, 5); eb.pack(side=tk.LEFT, padx=1)
        tk.Label(row, text="y", bg=CARD, fg=TEXT).pack(side=tk.LEFT, padx=(1, 4))
        cb = ttk.Combobox(row, textvariable=s_var, values=["<=", ">=", "="], width=4, state="readonly")
        cb.pack(side=tk.LEFT, padx=1)
        ec = self._entry(row, c_var, 7); ec.pack(side=tk.LEFT, padx=1)
        btn = tk.Button(row, text="✕", width=2, command=lambda r=row: self.eliminar_restriccion(r),
                        bg="#fee2e2", fg=BAD, relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold"))
        btn.pack(side=tk.LEFT, padx=4)

        item = {"frame": row, "a": a_var, "b": b_var, "signo": s_var, "c": c_var}
        self.restricciones_rows.append(item)
        for w in (ea, eb, ec):
            w.bind("<KeyRelease>", lambda _e: self._auto_resolver())
        cb.bind("<<ComboboxSelected>>", lambda _e: self._auto_resolver())
        self._flash_row(row)
        self._auto_resolver()

    def _flash_row(self, row, step=0):
        colors = ["#dbeafe", "#eff6ff", "#ffffff"]
        if step < len(colors):
            row.configure(bg=colors[step])
            for w in row.winfo_children():
                if isinstance(w, tk.Label):
                    w.configure(bg=colors[step])
            self.root.after(90, lambda: self._flash_row(row, step + 1))

    def eliminar_restriccion(self, frame):
        for i, item in enumerate(self.restricciones_rows):
            if item["frame"] is frame:
                item["frame"].destroy()
                self.restricciones_rows.pop(i)
                break
        self._auto_resolver()

    def eliminar_ultima_restriccion(self):
        if self.restricciones_rows:
            item = self.restricciones_rows.pop()
            item["frame"].destroy()
            self._auto_resolver()

    def limpiar_restricciones(self):
        for item in self.restricciones_rows:
            item["frame"].destroy()
        self.restricciones_rows.clear()

    # ------------------------------------------------------------------
    # Modelo / resolver
    # ------------------------------------------------------------------
    def leer_modelo(self, silencioso=False) -> ModeloPL | None:
        try:
            c1 = float(self.c1_var.get().replace(",", "."))
            c2 = float(self.c2_var.get().replace(",", "."))
        except ValueError:
            if not silencioso:
                self._set_estado("error", "Coeficientes inválidos en la función objetivo.")
            return None
        restricciones = []
        for idx, item in enumerate(self.restricciones_rows, start=1):
            try:
                a = float(item["a"].get().replace(",", "."))
                b = float(item["b"].get().replace(",", "."))
                c = float(item["c"].get().replace(",", "."))
            except ValueError:
                if not silencioso:
                    self._set_estado("error", f"La restricción {idx} tiene valores no numéricos.")
                return None
            restricciones.append(Restriccion(a, b, item["signo"].get(), c, nombre=f"R{idx}"))
        return ModeloPL(tipo=self.tipo_var.get(), c1=c1, c2=c2, restricciones=restricciones,
                        x_ge_0=self.xge0_var.get(), y_ge_0=self.yge0_var.get())

    def _auto_resolver(self):
        if self._after_id:
            self.root.after_cancel(self._after_id)
        self._after_id = self.root.after(450, lambda: self.resolver_modelo(animar=False, silencioso=True))

    def resolver_modelo(self, animar=False, silencioso=False):
        self._after_id = None
        modelo = self.leer_modelo(silencioso=silencioso)
        if modelo is None:
            return
        self.resultado = resolver(modelo)
        self._mostrar_resultado(modelo, self.resultado)
        self._dibujar(modelo, self.resultado, animar=animar)
        self._set_estado(self.resultado.estado, self.resultado.mensaje)

    # ------------------------------------------------------------------
    # Resultado / estado
    # ------------------------------------------------------------------
    def _set_estado(self, estado, mensaje):
        color = ACCENT2
        label = "LISTO"
        dot = ACCENT2
        if estado in ("optimo_unico", "optimos_multiples"):
            color, label, dot = OK, "ÓPTIMO", OK
        elif estado == "no_factible":
            color, label, dot = BAD, "NO FACTIBLE", BAD
        elif estado == "no_acotado":
            color, label, dot = WARN, "NO ACOTADO", WARN
        elif estado == "error":
            color, label, dot = BAD, "ERROR", BAD
        self.estado_var.set(label)
        self.status_var.set(mensaje)
        self.status_bar.configure(bg="#111827")
        self.status_dot.configure(bg="#111827", fg=dot)
        self.status_label.configure(bg="#111827", fg="#f8fafc")
        self.badge_estado.configure(bg=color)
        for w in self.badge_estado.winfo_children():
            w.configure(bg=color)
        self._flash_status(dot)

    def _flash_status(self, color, step=0):
        colors = [color, "#ffffff", color]
        if step < len(colors):
            self.status_dot.configure(fg=colors[step])
            self.root.after(120, lambda: self._flash_status(color, step + 1))

    def _mostrar_resultado(self, modelo: ModeloPL, r: ResultadoPL):
        if r.valor_optimo is not None:
            self.z_var.set(f"Z = {fmt(r.valor_optimo)}")
        else:
            self.z_var.set("Z = —")

        summary_bg = "#eff6ff"; title_fg = "#1e3a8a"; detail_fg = "#1e40af"; border = "#bfdbfe"
        title = "Modelo resuelto"
        if r.estado == "optimo_unico":
            ev = r.optimos[0]
            summary_bg, title_fg, detail_fg, border = "#f0fdf4", "#166534", "#166534", "#86efac"
            title = f"Óptimo único: ({fmt(ev.punto.x)}, {fmt(ev.punto.y)})"
        elif r.estado == "optimos_multiples":
            summary_bg, title_fg, detail_fg, border = "#ecfeff", "#155e75", "#155e75", "#67e8f9"
            title = f"Óptimos múltiples: Z = {fmt(r.valor_optimo or 0)}"
        elif r.estado == "no_factible":
            summary_bg, title_fg, detail_fg, border = "#fef2f2", "#991b1b", "#991b1b", "#fca5a5"
            title = "Sin región factible"
        elif r.estado == "no_acotado":
            summary_bg, title_fg, detail_fg, border = "#fffbeb", "#92400e", "#92400e", "#fcd34d"
            title = "Problema no acotado"
        elif r.estado == "error":
            summary_bg, title_fg, detail_fg, border = "#fef2f2", "#991b1b", "#991b1b", "#fca5a5"
            title = "Error en el modelo"

        self.result_summary.configure(bg=summary_bg, highlightbackground=border)
        self.summary_title.configure(text=title, bg=summary_bg, fg=title_fg)
        self.summary_detail.configure(text=r.mensaje, bg=summary_bg, fg=detail_fg)

        self.result_text.delete("1.0", tk.END)
        def w(txt, tag=None):
            if tag: self.result_text.insert(tk.END, txt, tag)
            else: self.result_text.insert(tk.END, txt)

        w(modelo.funcion_objetivo_str() + "\n", "title")
        w("Sujeto a:\n", "muted")
        for i, res in enumerate(modelo.restricciones, start=1):
            w(f"  R{i}: {res.etiqueta()}\n")
        if modelo.x_ge_0: w("  x >= 0\n")
        if modelo.y_ge_0: w("  y >= 0\n")
        w("\n")
        estado_tag = "ok" if r.estado in ("optimo_unico","optimos_multiples") else ("bad" if r.estado in ("no_factible","error") else "warn")
        w(f"Estado: {r.estado}\n", estado_tag)
        w(r.mensaje + "\n\n")

        if r.valor_optimo is not None:
            tipo_txt = "Máximo" if modelo.tipo == "max" else "Mínimo"
            w(f"{tipo_txt} Z = {fmt(r.valor_optimo)}\n", "highlight")
        if r.optimos:
            w("Punto(s) óptimo(s):\n", "title")
            for ev in r.optimos:
                w(f"  • ({fmt(ev.punto.x)}, {fmt(ev.punto.y)})  Z={fmt(ev.z)}\n", "ok")
        if r.restricciones_activas:
            w("\nRestricciones activas en óptimo:\n", "title")
            for a in r.restricciones_activas:
                w(f"  • {a}\n")
        if r.redundantes:
            w("\nRestricciones redundantes:\n", "title")
            for red in r.redundantes:
                w(f"  • {red}\n", "warn")
        w(f"\nRegión acotada: {'Sí' if r.region_acotada else 'No'}\n", "muted")

        for item in self.tree.get_children():
            self.tree.delete(item)
        opt_keys = {(fmt(ev.punto.x), fmt(ev.punto.y)) for ev in r.optimos}
        for ev in r.evaluaciones:
            key = (fmt(ev.punto.x), fmt(ev.punto.y))
            tag = "optimo" if key in opt_keys else "normal"
            self.tree.insert("", tk.END, values=(f"({fmt(ev.punto.x)}, {fmt(ev.punto.y)})", fmt(ev.z), "; ".join(ev.activas)), tags=(tag,))

    # ------------------------------------------------------------------
    # Gráfica con animación
    # ------------------------------------------------------------------
    def _dibujar(self, modelo: ModeloPL, resultado: ResultadoPL, animar=False):
        if self._anim_after:
            self.root.after_cancel(self._anim_after)
            self._anim_after = None
        if self._pulse_after:
            self.root.after_cancel(self._pulse_after)
            self._pulse_after = None
        # evitar redibujos idénticos
        key = (modelo.tipo, modelo.c1, modelo.c2, modelo.x_ge_0, modelo.y_ge_0,
               tuple((r.a,r.b,r.signo,r.c) for r in modelo.restricciones),
               resultado.estado, resultado.valor_optimo,
               tuple((fmt(ev.punto.x), fmt(ev.punto.y), fmt(ev.z)) for ev in resultado.optimos))
        if getattr(self, "_last_draw_key", None) == key and not animar:
            return
        self._last_draw_key = key

        self.ax.clear()
        self.ax.set_facecolor("#fcfcff")
        restricciones = list(modelo.restricciones)
        if modelo.x_ge_0:
            restricciones.append(Restriccion(1, 0, ">=", 0, "x >= 0"))
        if modelo.y_ge_0:
            restricciones.append(Restriccion(0, 1, ">=", 0, "y >= 0"))

        x_max, y_max = self._limites(resultado, restricciones)
        xs = np.linspace(-0.05 * x_max, x_max, 220)
        ys = np.linspace(-0.05 * y_max, y_max, 220)
        X, Y = np.meshgrid(xs, ys)

        fact = None
        if resultado.vertices or resultado.estado != "no_factible":
            fact = np.ones_like(X, dtype=bool)
            for r in restricciones:
                Zr = r.a * X + r.b * Y
                if r.signo == "<=":
                    fact &= Zr <= r.c + 1e-8
                elif r.signo == ">=":
                    fact &= Zr >= r.c - 1e-8
                else:
                    fact &= np.abs(Zr - r.c) <= 1e-6

        colores = plt.cm.tab10.colors
        lines = []
        for i, r in enumerate(modelo.restricciones):
            lines.append((r, colores[i % len(colores)], f"R{i+1}: {r.etiqueta()}", "-", 1.8))
        if modelo.x_ge_0:
            lines.append((Restriccion(1,0,">=",0,"x>=0"), "#475569", "x = 0", "-", 1.0))
        if modelo.y_ge_0:
            lines.append((Restriccion(0,1,">=",0,"y>=0"), "#475569", "y = 0", "-", 1.0))
        if resultado.optimos and (abs(modelo.c1) > 1e-12 or abs(modelo.c2) > 1e-12):
            z = resultado.valor_optimo if resultado.valor_optimo is not None else resultado.optimos[0].z
            lines.append((Restriccion(modelo.c1, modelo.c2, "=", z, "Z"), BAD, f"Z = {fmt(z)}", "--", 2.4))

        self._setup_axes(x_max, y_max)

        if not animar:
            self._draw_full(lines, fact, X, Y, resultado, x_max, y_max)
            return

        self._anim_state = {"lines": lines, "fact": fact, "X": X, "Y": Y, "resultado": resultado, "x_max": x_max, "y_max": y_max, "phase": 0, "line_i": 0, "vert_i": 0}
        self._anim_step()

    def _setup_axes(self, x_max, y_max):
        self.ax.set_xlim(-0.05 * x_max, x_max)
        self.ax.set_ylim(-0.05 * y_max, y_max)
        self.ax.set_xlabel("x", fontweight="bold")
        self.ax.set_ylabel("y", fontweight="bold")
        self.ax.set_title("Plano cartesiano: región factible y solución", fontsize=11, fontweight="bold", color="#0f172a")
        self.ax.grid(True, linestyle=":", alpha=0.35)
        self.ax.axhline(0, color="#94a3b8", linewidth=0.8)
        self.ax.axvline(0, color="#94a3b8", linewidth=0.8)

    def _anim_step(self):
        s = self._anim_state
        r: ResultadoPL = s["resultado"]
        if s["phase"] == 0:
            if s["fact"] is not None and r.vertices:
                self.ax.contourf(s["X"], s["Y"], s["fact"].astype(int), levels=[0.5, 1.5], colors=["#86efac"], alpha=0.35)
                self.ax.contour(s["X"], s["Y"], s["fact"].astype(int), levels=[0.5], colors=["#16a34a"], linewidths=1.3)
            self.canvas_plot.draw_idle()
            s["phase"] = 1
            self._anim_after = self.root.after(80, self._anim_step)
            return
        if s["phase"] == 1:
            if s["line_i"] < len(s["lines"]):
                rr, color, label, ls, lw = s["lines"][s["line_i"]]
                self._dibujar_recta(rr, s["x_max"], s["y_max"], color, label, ls, lw)
                self.canvas_plot.draw_idle()
                s["line_i"] += 1
                self._anim_after = self.root.after(60, self._anim_step)
                return
            self.ax.legend(loc="upper right", fontsize=7, framealpha=0.9)
            s["phase"] = 2
            self._anim_after = self.root.after(50, self._anim_step)
            return
        if s["phase"] == 2:
            # dibujar en lote para fluidez
            batch = 0
            while s["vert_i"] < len(r.evaluaciones) and batch < 3:
                ev = r.evaluaciones[s["vert_i"]]
                p = ev.punto
                self.ax.plot(p.x, p.y, "o", color="#2563eb", markersize=5, zorder=4)
                self.ax.annotate(f"({fmt(p.x)},{fmt(p.y)})", (p.x, p.y), textcoords="offset points", xytext=(4, 4), fontsize=7, color="#1e3a8a")
                s["vert_i"] += 1
                batch += 1
            self.canvas_plot.draw_idle()
            if s["vert_i"] < len(r.evaluaciones):
                self._anim_after = self.root.after(40, self._anim_step)
                return
            s["phase"] = 3
            self._anim_after = self.root.after(30, self._anim_step)
            return
        if s["phase"] == 3:
            self._draw_optimos(r)
            self.canvas_plot.draw_idle()
            self._start_pulse(r)
            return

    def _draw_full(self, lines, fact, X, Y, resultado, x_max, y_max):
        if fact is not None and resultado.vertices:
            self.ax.contourf(X, Y, fact.astype(int), levels=[0.5, 1.5], colors=["#86efac"], alpha=0.35)
            self.ax.contour(X, Y, fact.astype(int), levels=[0.5], colors=["#16a34a"], linewidths=1.3)
        for rr, color, label, ls, lw in lines:
            self._dibujar_recta(rr, x_max, y_max, color, label, ls, lw)
        for ev in resultado.evaluaciones:
            p = ev.punto
            self.ax.plot(p.x, p.y, "o", color="#2563eb", markersize=5, zorder=4)
            self.ax.annotate(f"({fmt(p.x)},{fmt(p.y)})", (p.x, p.y), textcoords="offset points", xytext=(4, 4), fontsize=7)
        self._draw_optimos(resultado)
        self.ax.legend(loc="upper right", fontsize=7, framealpha=0.9)
        self.canvas_plot.draw_idle()
        self._start_pulse(resultado)

    def _draw_optimos(self, resultado: ResultadoPL):
        self._opt_points = []
        for ev in resultado.optimos:
            p = ev.punto
            star, = self.ax.plot(p.x, p.y, marker="*", color=BAD, markersize=16, markeredgecolor="#7f1d1d", zorder=7)
            ann = self.ax.annotate(f"Óptimo\n({fmt(p.x)},{fmt(p.y)}) Z={fmt(ev.z)}", (p.x, p.y), textcoords="offset points",
                                   xytext=(8, -18), fontsize=8, color="#991b1b", fontweight="bold",
                                   bbox=dict(boxstyle="round,pad=0.3", fc="#fff1f2", ec="#fca5a5", alpha=0.95))
            self._opt_points.append((star, ann))

    def _start_pulse(self, resultado: ResultadoPL):
        if self._pulse_after:
            self.root.after_cancel(self._pulse_after)
            self._pulse_after = None
        if not resultado.optimos:
            return
        self._pulse_state = 0
        self._pulse_step()

    def _pulse_step(self):
        if not hasattr(self, "_opt_points") or not self._opt_points:
            return
        sizes = [16, 19, 22, 19]
        s = sizes[self._pulse_state % len(sizes)]
        for star, _ in self._opt_points:
            try:
                star.set_markersize(s)
            except Exception:
                return
        self._pulse_state += 1
        self.canvas_plot.draw_idle()
        self._pulse_after = self.root.after(350, self._pulse_step)

    def _dibujar_recta(self, r, x_max, y_max, color, label, linestyle="-", linewidth=1.7):
        a, b, c = r.a, r.b, r.c
        x_vals = np.array([-0.05 * x_max, x_max])
        if abs(b) > 1e-12:
            y_vals = (c - a * x_vals) / b
            self.ax.plot(x_vals, y_vals, color=color, linestyle=linestyle, linewidth=linewidth, label=label)
        elif abs(a) > 1e-12:
            self.ax.axvline(c / a, color=color, linestyle=linestyle, linewidth=linewidth, label=label)

    def _limites(self, resultado: ResultadoPL, restricciones):
        xs = [0.0, 5.0]
        ys = [0.0, 5.0]
        for ev in resultado.evaluaciones:
            xs.append(max(0, ev.punto.x)); ys.append(max(0, ev.punto.y))
        for p in resultado.vertices:
            xs.append(max(0, p.x)); ys.append(max(0, p.y))
        for r in restricciones:
            if abs(r.a) > 1e-12: xs.append(max(0, r.c / r.a))
            if abs(r.b) > 1e-12: ys.append(max(0, r.c / r.b))
        return min(max(xs) * 1.25, 500), min(max(ys) * 1.25, 500)

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------
    def limpiar_modelo(self):
        self.tipo_var.set("max")
        self.c1_var.set("0")
        self.c2_var.set("0")
        self.xge0_var.set(True)
        self.yge0_var.set(True)
        self._refresh_segmented()
        self.limpiar_restricciones()
        self.resultado = None
        self.z_var.set("Z = —")
        self.result_text.delete("1.0", tk.END)
        for item in self.tree.get_children():
            self.tree.delete(item)
        if self._pulse_after:
            self.root.after_cancel(self._pulse_after)
            self._pulse_after = None
        self.ax.clear(); self._setup_axes(10, 10); self.canvas_plot.draw_idle()
        self._set_estado("listo", "Modelo limpio. Ingrese nuevos datos.")

    def _cargar_ejemplo_inicial(self):
        self.limpiar_modelo()
        self.tipo_var.set("max")
        self.c1_var.set("40")
        self.c2_var.set("30")
        self.xge0_var.set(True)
        self.yge0_var.set(True)
        self._refresh_segmented()
        self.agregar_restriccion(2, 1, "<=", 40)
        self.agregar_restriccion(1, 2, "<=", 50)
        self.agregar_restriccion(1, 0, "<=", 15)
        self.resolver_modelo(animar=True)

    def exportar_png(self):
        if not self.resultado:
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")], initialfile="grafica_metodo_grafico.png")
        if not path:
            return
        self.fig.savefig(path, dpi=160, bbox_inches="tight")
        self._set_estado(self.resultado.estado, f"Gráfica exportada: {path}")

    def exportar_txt(self):
        if not self.resultado:
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Texto", "*.txt")], initialfile="resultado_metodo_grafico.txt")
        if not path:
            return
        content = self.result_text.get("1.0", tk.END)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        self._set_estado(self.resultado.estado, f"Resumen exportado: {path}")


def main():
    root = tk.Tk()
    MetodoGraficoApp(root)
    root.mainloop()
