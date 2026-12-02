from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable
import math

from .modelo import ModeloPL, Restriccion


TOL = 1e-8


@dataclass
class Punto:
    x: float
    y: float

    def key(self) -> tuple[float, float]:
        return (round(self.x / TOL) * TOL, round(self.y / TOL) * TOL)

    def __str__(self) -> str:
        return f"({fmt(self.x)}, {fmt(self.y)})"


@dataclass
class EvaluacionVertice:
    punto: Punto
    z: float
    activas: list[str]


@dataclass
class ResultadoPL:
    estado: str
    mensaje: str
    vertices: list[Punto] = field(default_factory=list)
    evaluaciones: list[EvaluacionVertice] = field(default_factory=list)
    optimos: list[EvaluacionVertice] = field(default_factory=list)
    valor_optimo: float | None = None
    restricciones_activas: list[str] = field(default_factory=list)
    redundantes: list[str] = field(default_factory=list)
    no_acotado: bool = False
    region_acotada: bool = False


def fmt(v: float) -> str:
    if abs(v - round(v)) < 1e-7:
        return str(int(round(v)))
    s = f"{v:.8g}"
    return s


def casi_igual(a: float, b: float, tol: float = TOL) -> bool:
    return abs(a - b) <= tol


def resolver(modelo: ModeloPL) -> ResultadoPL:
    errores = modelo.validar()
    if errores:
        return ResultadoPL("error", " ".join(errores))

    restricciones = _restricciones_totales(modelo)

    intersecciones = _todas_intersecciones(restricciones)
    factibles = _filtrar_factibles(intersecciones, restricciones)
    vertices = _ordenar_vertices(_deduplicar_puntos(factibles))

    redundantes = _restricciones_redundantes(modelo)

    if not vertices:
        # Puede ser región no acotada sin vértices? en 2D con restricciones lineales típicas no,
        # pero manejamos el caso.
        region_acotada = _region_acotada_sin_vertices(restricciones)
        estado = "no_factible"
        msg = "No existe región factible: las restricciones no tienen puntos comunes."
        if not region_acotada and _existe_factible(restricciones):
            estado = "no_acotado"
            msg = "La región factible no tiene vértices y el problema puede ser no acotado o requerir análisis especial."
        return ResultadoPL(estado=estado, mensaje=msg, redundantes=redundantes, region_acotada=region_acotada, no_acotado=(estado=="no_acotado"))

    evaluaciones = [
        EvaluacionVertice(p, modelo.c1 * p.x + modelo.c2 * p.y, _restricciones_activas(p, restricciones))
        for p in vertices
    ]

    region_acotada = _es_acotada(vertices, restricciones)

    no_acotado, mensaje_acotado = _analizar_acotamiento(modelo, restricciones, evaluaciones, region_acotada)
    if no_acotado:
        return ResultadoPL(
            estado="no_acotado",
            mensaje=mensaje_acotado,
            vertices=vertices,
            evaluaciones=evaluaciones,
            redundantes=redundantes,
            no_acotado=True,
            region_acotada=region_acotada,
        )

    optimos = _seleccionar_optimos(evaluaciones, modelo.tipo, restricciones)
    valor_optimo = optimos[0].z if optimos else None
    restricciones_activas = sorted({a for ev in optimos for a in ev.activas})

    if len(optimos) == 1:
        ev = optimos[0]
        estado = "optimo_unico"
        tipo_txt = "máximo" if modelo.tipo == "max" else "mínimo"
        mensaje = (
            f"Solución óptima única: x = {fmt(ev.punto.x)}, y = {fmt(ev.punto.y)}, "
            f"Z {tipo_txt} = {fmt(ev.z)}."
        )
    else:
        estado = "optimos_multiples"
        tipo_txt = "máximo" if modelo.tipo == "max" else "mínimo"
        pts = "; ".join(str(ev.punto) for ev in optimos)
        mensaje = (
            f"Soluciones óptimas múltiples: Z {tipo_txt} = {fmt(valor_optimo or 0)} en {pts}. "
            "Todo punto del segmento/arista óptima entre estos vértices es óptimo."
        )

    if not region_acotada:
        mensaje += " La región factible no está acotada, pero el óptimo finito existe."

    return ResultadoPL(
        estado=estado,
        mensaje=mensaje,
        vertices=vertices,
        evaluaciones=evaluaciones,
        optimos=optimos,
        valor_optimo=valor_optimo,
        restricciones_activas=restricciones_activas,
        redundantes=redundantes,
        no_acotado=False,
        region_acotada=region_acotada,
    )


def _restricciones_totales(modelo: ModeloPL) -> list[Restriccion]:
    restricciones = list(modelo.restricciones)
    # dar nombres si faltan
    for i, r in enumerate(restricciones, start=1):
        if not r.nombre:
            r.nombre = f"R{i}"
    if modelo.x_ge_0:
        restricciones.append(Restriccion(1, 0, ">=", 0, "x >= 0"))
    if modelo.y_ge_0:
        restricciones.append(Restriccion(0, 1, ">=", 0, "y >= 0"))
    return restricciones


def _todas_intersecciones(restricciones: list[Restriccion]) -> list[Punto]:
    puntos: list[Punto] = []
    n = len(restricciones)
    for i in range(n):
        for j in range(i + 1, n):
            p = _intersectar(restricciones[i], restricciones[j])
            if p is not None:
                puntos.append(p)
    return puntos


def _intersectar(r1: Restriccion, r2: Restriccion) -> Punto | None:
    a1, b1, c1 = r1.a, r1.b, r1.c
    a2, b2, c2 = r2.a, r2.b, r2.c
    det = a1 * b2 - a2 * b1
    if abs(det) <= TOL:
        return None
    x = (c1 * b2 - c2 * b1) / det
    y = (a1 * c2 - a2 * c1) / det
    if not (math.isfinite(x) and math.isfinite(y)):
        return None
    if abs(x) > 1e9 or abs(y) > 1e9:
        return None
    return Punto(x, y)


def satisface(p: Punto, r: Restriccion, tol: float = TOL) -> bool:
    val = r.a * p.x + r.b * p.y
    if r.signo == "<=":
        return val <= r.c + tol
    if r.signo == ">=":
        return val >= r.c - tol
    return abs(val - r.c) <= tol


def es_activa(p: Punto, r: Restriccion, tol: float = 1e-7) -> bool:
    val = r.a * p.x + r.b * p.y
    return abs(val - r.c) <= tol * max(1.0, abs(r.c), abs(val))


def _filtrar_factibles(puntos: Iterable[Punto], restricciones: list[Restriccion]) -> list[Punto]:
    factibles: list[Punto] = []
    for p in puntos:
        if all(satisface(p, r) for r in restricciones):
            factibles.append(p)
    return factibles


def _deduplicar_puntos(puntos: list[Punto], tol: float = 1e-6) -> list[Punto]:
    unicos: list[Punto] = []
    for p in puntos:
        if not any(casi_igual(p.x, q.x, tol) and casi_igual(p.y, q.y, tol) for q in unicos):
            unicos.append(p)
    return unicos


def _ordenar_vertices(vertices: list[Punto]) -> list[Punto]:
    if len(vertices) <= 2:
        return sorted(vertices, key=lambda p: (p.x, p.y))
    cx = sum(p.x for p in vertices) / len(vertices)
    cy = sum(p.y for p in vertices) / len(vertices)
    return sorted(vertices, key=lambda p: math.atan2(p.y - cy, p.x - cx))


def _restricciones_activas(p: Punto, restricciones: list[Restriccion]) -> list[str]:
    activas = []
    for r in restricciones:
        if es_activa(p, r):
            nombre = r.nombre or r.etiqueta()
            activas.append(f"{nombre}: {r.etiqueta()}")
    return activas


def _seleccionar_optimos(evaluaciones: list[EvaluacionVertice], tipo: str, restricciones: list[Restriccion]) -> list[EvaluacionVertice]:
    if not evaluaciones:
        return []
    mejor = max(ev.z for ev in evaluaciones) if tipo == "max" else min(ev.z for ev in evaluaciones)
    optimos = [ev for ev in evaluaciones if casi_igual(ev.z, mejor, 1e-7)]
    if len(optimos) <= 1:
        return optimos

    # Quedarnos con vértices óptimos que estén en la frontera óptima real (adyacentes por arista factible)
    # y ordenar por ángulo para mostrar arista.
    pts = [ev.punto for ev in optimos]
    cx = sum(p.x for p in pts) / len(pts)
    cy = sum(p.y for p in pts) / len(pts)
    optimos.sort(key=lambda ev: math.atan2(ev.punto.y - cy, ev.punto.x - cx))

    # Si hay más de 2, intentar reducir a extremos de arista óptima cuando aplique
    if len(optimos) > 2:
        extremos = []
        for ev in optimos:
            # es extremo si no es combinación convexa estricta de otros óptimos con misma dirección? aproximar por vecinos
            extremos.append(ev)
        # mantener solo los que tengan menos de 2 vecinos colineales óptimos; fallback: todos
        filtrados = []
        for i, ev in enumerate(optimos):
            prev = optimos[i - 1].punto
            cur = ev.punto
            nxt = optimos[(i + 1) % len(optimos)].punto
            # colineal con vecinos => punto intermedio en arista
            cross = (cur.x - prev.x) * (nxt.y - prev.y) - (cur.y - prev.y) * (nxt.x - prev.x)
            if abs(cross) > 1e-6:
                filtrados.append(ev)
        if 1 < len(filtrados) <= len(optimos):
            optimos = filtrados
    return optimos


def _es_acotada(vertices: list[Punto], restricciones: list[Restriccion]) -> bool:
    if not vertices:
        return True
    dirs = _direcciones_candidatas(restricciones)
    for p in vertices:
        for dx, dy in dirs:
            if abs(dx) < TOL and abs(dy) < TOL:
                continue
            if _direccion_ilimitada(p, dx, dy, restricciones):
                return False
    return True


def _direcciones_candidatas(restricciones: list[Restriccion]):
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (2, 1), (1, 2)]
    for r in restricciones:
        dirs.append((-r.b, r.a))
        dirs.append((r.b, -r.a))
    # normalizar para estabilidad
    out = []
    seen = set()
    for dx, dy in dirs:
        n = math.hypot(dx, dy)
        if n < 1e-12:
            continue
        dx, dy = dx / n, dy / n
        k = (round(dx, 6), round(dy, 6))
        if k not in seen:
            seen.add(k)
            out.append((dx, dy))
    return out


def _direccion_ilimitada(p: Punto, dx: float, dy: float, restricciones: list[Restriccion]) -> bool:
    # Debe ser factible en p y no bloqueada por ninguna restricción al avanzar +inf.
    for r in restricciones:
        val = r.a * p.x + r.b * p.y
        deriv = r.a * dx + r.b * dy
        if r.signo == "<=":
            if val > r.c + 1e-7:
                return False
            if deriv > 1e-9:
                return False
            if val >= r.c - 1e-7 and deriv > 1e-9:
                return False
        elif r.signo == ">=":
            if val < r.c - 1e-7:
                return False
            if deriv < -1e-9:
                return False
            if val <= r.c + 1e-7 and deriv < -1e-9:
                return False
        else:  # ==
            if abs(val - r.c) > 1e-7:
                return False
            if abs(deriv) > 1e-9:
                return False
    # punto a t pequeño debe ser factible
    q = Punto(p.x + dx * 1e-5, p.y + dy * 1e-5)
    return all(satisface(q, r, 1e-6) for r in restricciones)


def _analizar_acotamiento(modelo: ModeloPL, restricciones: list[Restriccion], evaluaciones: list[EvaluacionVertice], region_acotada: bool):
    if region_acotada:
        return False, ""
    dirs = _direcciones_candidatas(restricciones)
    vertices = [ev.punto for ev in evaluaciones]
    for p in vertices:
        for dx, dy in dirs:
            if not _direccion_ilimitada(p, dx, dy, restricciones):
                continue
            mejora = modelo.c1 * dx + modelo.c2 * dy
            if modelo.tipo == "max" and mejora > 1e-9:
                return True, "Problema no acotado: la función objetivo puede crecer indefinidamente en la región factible."
            if modelo.tipo == "min" and mejora < -1e-9:
                return True, "Problema no acotado: la función objetivo puede disminuir indefinidamente en la región factible."
    return False, ""


def _restricciones_redundantes(modelo: ModeloPL) -> list[str]:
    base = _restricciones_totales(modelo)
    redundantes: list[str] = []
    # solo considerar las restricciones ingresadas por usuario; x>=0,y>=0 se reportan solo si estaban
    for idx, r in enumerate(base):
        otras = [x for k, x in enumerate(base) if k != idx]
        inter = _todas_intersecciones(otras)
        fact_otros = _filtrar_factibles(inter, otras)
        # para no acotadas, usar muestreo de direcciones desde puntos factibles
        es_red = False
        if fact_otros:
            if all(satisface(p, r) for p in fact_otros):
                # además verificar que no se crea factibilidad nueva por ausencia: aproximar con muestreo
                es_red = _redundante_por_muestreo(r, otras)
        else:
            # si sin r no hay vértices, difícil; usa muestreo
            es_red = _redundante_por_muestreo(r, otras)
        if es_red:
            redundantes.append(r.nombre or r.etiqueta())
    # dedup
    seen = set(); out=[]
    for n in redundantes:
        if n not in seen:
            seen.add(n); out.append(n)
    return out


def _redundante_por_muestreo(r: Restriccion, otras: list[Restriccion]) -> bool:
    # Muestrea puntos en la región de "otras" y verifica que todos cumplen r.
    puntos = _filtrar_factibles(_todas_intersecciones(otras), otras)
    if not puntos:
        return False
    # incluir centroides y puntos interiores aproximados
    muestra = list(puntos)
    cx = sum(p.x for p in puntos) / len(puntos)
    cy = sum(p.y for p in puntos) / len(puntos)
    muestra.append(Punto(cx, cy))
    for p in puntos[:20]:
        muestra.append(Punto(p.x + 0.001, p.y + 0.001))
        muestra.append(Punto(p.x - 0.001, p.y - 0.001))
    # prueba direcciones ilimitadas
    dirs = _direcciones_candidatas(otras)
    for p in puntos[:10]:
        for dx, dy in dirs[:20]:
            if _direccion_ilimitada(p, dx, dy, otras):
                for t in [0.1, 1, 10, 100]:
                    muestra.append(Punto(p.x + dx * t, p.y + dy * t))
    fact_muestra = [p for p in muestra if all(satisface(p, o) for o in otras)]
    if not fact_muestra:
        return False
    return all(satisface(p, r) for p in fact_muestra)


def _existe_factible(restricciones: list[Restriccion]) -> bool:
    pts = _filtrar_factibles(_todas_intersecciones(restricciones), restricciones)
    return len(pts) > 0


def _region_acotada_sin_vertices(restricciones: list[Restriccion]) -> bool:
    # Conservador: si no hallamos vértices, asumimos no acotada/no determinada.
    return False
