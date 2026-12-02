from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.modelo import ModeloPL, Restriccion
from app.solver import resolver, fmt


def run():
    casos = [
        ("1. Maximización acotada única", ModeloPL('max',40,30,[Restriccion(2,1,'<=',40,'R1'),Restriccion(1,2,'<=',50,'R2'),Restriccion(1,0,'<=',15,'R3')],True,True), "optimo_unico"),
        ("2. Minimización acotada", ModeloPL('min',3,2,[Restriccion(1,1,'>=',4,'R1'),Restriccion(1,0,'>=',1,'R2'),Restriccion(0,1,'>=',1,'R3'),Restriccion(1,0,'<=',5,'R4'),Restriccion(0,1,'<=',5,'R5')],True,True), "optimo_unico"),
        ("3. Óptimos múltiples", ModeloPL('max',2,4,[Restriccion(1,2,'<=',8,'R1'),Restriccion(1,0,'<=',6,'R2'),Restriccion(0,1,'<=',4,'R3')],True,True), "optimos_multiples"),
        ("4. No factible", ModeloPL('max',1,1,[Restriccion(1,1,'<=',2,'R1'),Restriccion(1,1,'>=',5,'R2')],True,True), "no_factible"),
        ("5. Región no acotada (no acotado)", ModeloPL('max',1,1,[Restriccion(1,-1,'>=',1,'R1'),Restriccion(1,0,'>=',0,'R2')],True,True), "no_acotado"),
        ("6. Restricciones redundantes", ModeloPL('max',3,5,[Restriccion(1,0,'<=',4,'R1'),Restriccion(0,1,'<=',6,'R2'),Restriccion(1,1,'<=',12,'R3'),Restriccion(3,2,'<=',18,'R4')],True,True), "optimo_unico"),
        ("7. Óptimo no en ejes", ModeloPL('max',5,4,[Restriccion(6,4,'<=',24,'R1'),Restriccion(1,2,'<=',6,'R2'),Restriccion(-1,1,'<=',1,'R3'),Restriccion(0,1,'<=',2,'R4')],True,True), "optimo_unico"),
        ("8. Región no acotada con óptimo finito", ModeloPL('min',2,1,[Restriccion(1,1,'>=',5,'R1'),Restriccion(1,0,'>=',0,'R2'),Restriccion(0,1,'>=',0,'R3')],True,True), "optimo_unico"),
    ]

    resultados = []
    ok = True
    for nombre, modelo, esperado in casos:
        r = resolver(modelo)
        passed = r.estado == esperado
        ok = ok and passed
        resultados.append({
            "caso": nombre,
            "esperado": esperado,
            "obtenido": r.estado,
            "valor_optimo": r.valor_optimo,
            "optimos": [(fmt(e.punto.x), fmt(e.punto.y), fmt(e.z)) for e in r.optimos],
            "redundantes": r.redundantes,
            "region_acotada": r.region_acotada,
            "mensaje": r.mensaje,
            "ok": passed,
        })
        print(f"[{'OK' if passed else 'FAIL'}] {nombre}: {r.estado} (esperado {esperado})")

    out = Path(__file__).with_name("resultados_casos.json")
    out.write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nResultados guardados en {out}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(run())
