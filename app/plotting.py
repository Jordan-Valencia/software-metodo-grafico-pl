from __future__ import annotations

import io
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .modelo import ModeloPL, Restriccion
from .solver import ResultadoPL, fmt, satisface


def generar_grafica(modelo: ModeloPL, resultado: ResultadoPL) -> bytes:
    restricciones = list(modelo.restricciones)
    if modelo.x_ge_0:
        restricciones.append(Restriccion(1, 0, ">=", 0, "x >= 0"))
    if modelo.y_ge_0:
        restricciones.append(Restriccion(0, 1, ">=", 0, "y >= 0"))

    x_max, y_max = _limites(resultado, restricciones)
    xs = np.linspace(-0.05 * x_max, x_max, 600)
    ys = np.linspace(-0.05 * y_max, y_max, 600)
    X, Y = np.meshgrid(xs, ys)

    fig, ax = plt.subplots(figsize=(8.5, 6.8), dpi=140)
    ax.set_facecolor("#fbfdff")

    # Semiplanos por restricción (suave)
    for r in restricciones:
        Zr = r.a * X + r.b * Y
        if r.signo == "<=":
            mask = Zr <= r.c + 1e-8
        elif r.signo == ">=":
            mask = Zr >= r.c - 1e-8
        else:
            mask = np.abs(Zr - r.c) <= 1e-6
        ax.contourf(X, Y, mask.astype(int), levels=[0.5, 1.5], colors=["#93c5fd"], alpha=0.06)

    # Región factible
    if resultado.vertices:
        fact = np.ones_like(X, dtype=bool)
        for r in restricciones:
            Zr = r.a * X + r.b * Y
            if r.signo == "<=":
                fact &= Zr <= r.c + 1e-8
            elif r.signo == ">=":
                fact &= Zr >= r.c - 1e-8
            else:
                fact &= np.abs(Zr - r.c) <= 1e-6
        ax.contourf(X, Y, fact.astype(int), levels=[0.5, 1.5], colors=["#22c55e"], alpha=0.28)
        ax.contour(X, Y, fact.astype(int), levels=[0.5], colors=["#15803d"], linewidths=1.2)

    # Líneas de restricciones
    colores = plt.cm.tab10.colors
    for i, r in enumerate(modelo.restricciones):
        color = colores[i % len(colores)]
        _dibujar_recta(ax, r, x_max, y_max, color=color, label=f"R{i+1}: {r.etiqueta()}")

    # ejes/no-negatividad si aplican
    if modelo.x_ge_0:
        ax.axvline(0, color="#334155", linewidth=1.2, alpha=0.7)
    if modelo.y_ge_0:
        ax.axhline(0, color="#334155", linewidth=1.2, alpha=0.7)

    # Vértices
    for ev in resultado.evaluaciones:
        p = ev.punto
        ax.plot(p.x, p.y, "o", color="#1d4ed8", markersize=5)
        ax.annotate(f"({fmt(p.x)}, {fmt(p.y)})", (p.x, p.y), textcoords="offset points", xytext=(5, 5), fontsize=8, color="#1e3a8a")

    # Óptimos
    for ev in resultado.optimos:
        p = ev.punto
        ax.plot(p.x, p.y, "*", color="#dc2626", markersize=15, markeredgecolor="#7f1d1d", zorder=5)
        ax.annotate(f"Óptimo Z={fmt(ev.z)}", (p.x, p.y), textcoords="offset points", xytext=(8, -12), fontsize=9, color="#991b1b", weight="bold")

    # Recta objetivo en óptimo
    if resultado.optimos and (abs(modelo.c1) > 1e-12 or abs(modelo.c2) > 1e-12):
        z = resultado.valor_optimo or resultado.optimos[0].z
        r_obj = Restriccion(modelo.c1, modelo.c2, "=", z, "Z")
        _dibujar_recta(ax, r_obj, x_max, y_max, color="#dc2626", label=f"Z = {fmt(z)}", linestyle="--", linewidth=2.0)

    ax.set_xlim(-0.05 * x_max, x_max)
    ax.set_ylim(-0.05 * y_max, y_max)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("Método Gráfico - Programación Lineal")
    ax.grid(True, alpha=0.25, linestyle=":")
    ax.legend(loc="upper right", fontsize=7, framealpha=0.9)
    ax.set_aspect("auto")
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def _limites(resultado: ResultadoPL, restricciones: list[Restriccion]) -> tuple[float, float]:
    xs = [0.0, 1.0]
    ys = [0.0, 1.0]
    for ev in resultado.evaluaciones:
        xs.append(max(0.0, ev.punto.x))
        ys.append(max(0.0, ev.punto.y))
    for p in resultado.vertices:
        xs.append(max(0.0, p.x))
        ys.append(max(0.0, p.y))
    # incluir intercepciones con ejes
    for r in restricciones:
        if abs(r.a) > 1e-12:
            xs.append(max(0.0, r.c / r.a))
        if abs(r.b) > 1e-12:
            ys.append(max(0.0, r.c / r.b))
    x_max = max(xs)
    y_max = max(ys)
    # márgenes
    x_max = max(5.0, x_max * 1.25)
    y_max = max(5.0, y_max * 1.25)
    # evitar límites extremos absurdos
    x_max = min(x_max, 500.0)
    y_max = min(y_max, 500.0)
    return x_max, y_max


def _dibujar_recta(ax, r: Restriccion, x_max: float, y_max: float, color: str, label: str, linestyle: str = "-", linewidth: float = 1.6):
    a, b, c = r.a, r.b, r.c
    x_vals = np.array([-0.05 * x_max, x_max])
    if abs(b) > 1e-12:
        y_vals = (c - a * x_vals) / b
        ax.plot(x_vals, y_vals, color=color, linestyle=linestyle, linewidth=linewidth, label=label)
    elif abs(a) > 1e-12:
        x_line = c / a
        ax.axvline(x_line, color=color, linestyle=linestyle, linewidth=linewidth, label=label)
