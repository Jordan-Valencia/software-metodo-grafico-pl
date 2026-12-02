from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Signo = Literal["<=", ">=", "="]
TipoOpt = Literal["max", "min"]


@dataclass
class Restriccion:
    a: float
    b: float
    signo: Signo
    c: float
    nombre: str = ""

    def etiqueta(self) -> str:
        izq = _fmt_lineal(self.a, self.b)
        return f"{izq} {self.signo} {_fmt_num(self.c)}"

    def como_igualdad(self) -> tuple[float, float, float]:
        return self.a, self.b, self.c


@dataclass
class ModeloPL:
    tipo: TipoOpt = "max"
    c1: float = 0.0
    c2: float = 0.0
    restricciones: list[Restriccion] = field(default_factory=list)
    x_ge_0: bool = True
    y_ge_0: bool = True

    def funcion_objetivo_str(self) -> str:
        pref = "Maximizar" if self.tipo == "max" else "Minimizar"
        return f"{pref}  Z = {_fmt_lineal(self.c1, self.c2, 'x', 'y')}"

    def validar(self) -> list[str]:
        errores: list[str] = []
        if self.c1 == 0 and self.c2 == 0:
            errores.append("La función objetivo no puede tener ambos coeficientes en cero.")
        for i, r in enumerate(self.restricciones, start=1):
            if r.a == 0 and r.b == 0:
                if not _satisface_constante(r):
                    errores.append(f"La restricción {i} es inconsistente: {r.etiqueta()}.")
                else:
                    errores.append(f"La restricción {i} es trivial o inválida: {r.etiqueta()}.")
            if r.signo not in ("<=", ">=", "="):
                errores.append(f"La restricción {i} tiene un signo inválido: {r.signo}.")
        return errores


def _fmt_num(v: float) -> str:
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return f"{v:.6g}"


def _fmt_lineal(a: float, b: float, vx: str = "x", vy: str = "y") -> str:
    partes: list[str] = []
    if abs(a) > 1e-12:
        if abs(a - 1) < 1e-12:
            partes.append(vx)
        elif abs(a + 1) < 1e-12:
            partes.append(f"-{vx}")
        else:
            partes.append(f"{_fmt_num(a)}{vx}")
    if abs(b) > 1e-12:
        signo = "+" if b > 0 and partes else ""
        coef = b
        if abs(coef - 1) < 1e-12:
            partes.append(f"{signo}{vy}")
        elif abs(coef + 1) < 1e-12:
            partes.append(f"-{vy}")
        else:
            partes.append(f"{signo}{_fmt_num(coef)}{vy}")
    return " + ".join(partes).replace("+ -", "- ") if partes else "0"


def _satisface_constante(r: Restriccion) -> bool:
    # 0 <= c, 0 >= c, 0 == c
    if r.signo == "<=":
        return 0 <= r.c + 1e-9
    if r.signo == ">=":
        return 0 + 1e-9 >= r.c - 0  # noqa
    return abs(r.c) <= 1e-9
