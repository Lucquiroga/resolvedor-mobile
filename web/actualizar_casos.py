"""Vuelve a grabar en web/js/casos.json solo los casos de los módulos que cambiaron, sin correr toda la
suite de pytest (grabar_casos.py tarda cerca de una hora). Sirve cuando cambia el texto o el cálculo de
funciones que ya tienen casos grabados; si cambian las llamadas de los tests, hay que usar grabar_casos.py.

    python web/actualizar_casos.py media varianza
"""
from __future__ import annotations

import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import grabar_casos as G  # noqa: E402

RUTA = os.path.join(RAIZ, "web", "js", "casos.json")


def de_json(v):
    if isinstance(v, list):
        return [de_json(x) for x in v]
    if isinstance(v, dict):
        if "$float" in v:
            return float(v["$float"])
        if "$dict" in v:
            return {k: de_json(x) for k, x in v["$dict"]}
        return {k: de_json(x) for k, x in v.items()}
    return v


def main(modulos):
    casos = json.load(open(RUTA, encoding="utf-8"))
    cambiados = 0
    nuevos = []
    for c in casos:
        mod = c["fn"].split(".")[0]
        metodo = c["fn"].startswith("regresion.Simple.")
        if mod in modulos and (metodo or not c["fn"].startswith("regresion.Simple")):
            try:
                if metodo:  # se rearma el objeto con los argumentos con que se construyó al grabar
                    fn = getattr(G.MODULOS[mod].Simple(**de_json(c["init"])), c["fn"].rsplit(".", 1)[1])
                else:
                    fn = getattr(G.MODULOS[mod], c["fn"].split(".", 1)[1])
                salida = {"ok": G.a_json(fn(**de_json(c["args"])))}
            except Exception as e:  # noqa: BLE001
                salida = {"error": type(e).__name__, "mensaje": str(e)}
            nuevo = {"fn": c["fn"], "args": c["args"], **salida, **({"init": c["init"]} if metodo else {})}
            cambiados += nuevo != c
            nuevos.append(nuevo)
        elif c["fn"] in ("$examen", "$formulario"):
            continue  # se rehacen todos al final
        else:
            nuevos.append(c)
    G.casos.clear()
    G.examenes()
    nuevos.extend(G.casos)
    with open(RUTA, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(nuevos, fh, ensure_ascii=False)
    print(f"{cambiados} casos de {', '.join(modulos)} cambiaron; {len(G.casos)} de exámenes regrabados; total {len(nuevos)}.")


if __name__ == "__main__":
    main(sys.argv[1:])
