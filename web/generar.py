"""Genera los JSON que usa la app del celular: catálogo de cálculos, firmas de las funciones (para
llamarlas desde JavaScript con nombres), exámenes guardados, el árbol del asistente de planteo y valores de referencia del diagnóstico
(scipy de la compu).

Correr después de agregar o cambiar una función, una opción o un YAML de ejemplos/:
    python web/generar.py
tests/test_web.py falla si estos JSON quedaron desactualizados.
"""
from __future__ import annotations

import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(RAIZ, "web")


def contenidos() -> dict[str, str]:
    sys.path.insert(0, RAIZ)
    from estad import planteo, web
    return {
        "planteo.json": json.dumps(planteo.arbol(), ensure_ascii=False, indent=1),
        "catalogo.json": json.dumps(json.loads(web.catalogo()), ensure_ascii=False, indent=1),
        "examenes.json": json.dumps(json.loads(web.examenes()), ensure_ascii=False, indent=1),
        "firmas.json": json.dumps(json.loads(web.firmas()), ensure_ascii=False, indent=1),
        "diagnostico.json": json.dumps(web.esperados_diagnostico(), ensure_ascii=False),
    }


def main():
    for nombre, texto in contenidos().items():
        with open(os.path.join(WEB, nombre), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(texto + "\n")
        print("escrito web/" + nombre)


if __name__ == "__main__":
    main()
