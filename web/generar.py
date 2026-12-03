"""Genera los JSON que usa la app del celular: catálogo de cálculos, exámenes guardados y lista de archivos.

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


def archivos() -> list[str]:
    """Archivos que el worker copia al sistema de archivos de Pyodide (rutas relativas a la raíz)."""
    lista = sorted(f"estad/{n}" for n in os.listdir(os.path.join(RAIZ, "estad"))
                   if n.endswith(".py") and n != "gui.py")
    lista += sorted(f"ejemplos/{n}" for n in os.listdir(os.path.join(RAIZ, "ejemplos")) if n.endswith((".yaml", ".yml")))
    return lista


def contenidos() -> dict[str, str]:
    sys.path.insert(0, RAIZ)
    from estad import web
    return {
        "catalogo.json": json.dumps(json.loads(web.catalogo()), ensure_ascii=False, indent=1),
        "examenes.json": json.dumps(json.loads(web.examenes()), ensure_ascii=False, indent=1),
        "archivos.json": json.dumps(archivos(), ensure_ascii=False, indent=1),
    }


def main():
    for nombre, texto in contenidos().items():
        with open(os.path.join(WEB, nombre), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(texto + "\n")
        print("escrito web/" + nombre)


if __name__ == "__main__":
    main()
