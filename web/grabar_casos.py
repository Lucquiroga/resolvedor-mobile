"""Graba los casos de prueba de la versión JavaScript a partir de la suite de pytest.

Corre todos los tests de tests/ con cada función pública del paquete envuelta: cada llamada que hace un
test (no las internas) se guarda con sus argumentos y el resultado completo de Python (texto que va a la
hoja, valores, decisión o error). Además agrega los exámenes guardados (ejemplos/*.yaml), tal cual y
cargados como texto en el formulario. web/pruebas.html corre todos estos casos contra web/js/ y exige el
mismo resultado.

    python web/grabar_casos.py        (tarda lo que tarda pytest, unos minutos)
"""
from __future__ import annotations

import functools
import inspect
import json
import math
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from estad import bernoulli, chi2, comp_medias, comp_varianzas, core, media, regresion, varianza  # noqa: E402
from estad.core import Resultado  # noqa: E402

MODULOS = {"core": core, "media": media, "varianza": varianza, "bernoulli": bernoulli,
           "comp_varianzas": comp_varianzas, "comp_medias": comp_medias, "chi2": chi2, "regresion": regresion}

casos: list[dict] = []
vistos: set[str] = set()
profundidad = 0


class NoSerializable(Exception):
    pass


def a_json(v):
    """Valor de Python → JSON, marcando floats e ints (en JS son lo mismo, pero se imprimen distinto)."""
    import numpy as np
    if isinstance(v, Resultado):
        return {"$resultado": {"texto": str(v), "valores": a_json(v.valores), "decision": v.decision,
                               "titulo": v.titulo}}
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if v is None or isinstance(v, str):
        return v
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        v = float(v)
        if math.isnan(v):
            return {"$float": "nan"}
        if math.isinf(v):
            return {"$float": "inf" if v > 0 else "-inf"}
        return {"$float": v} if v == int(v) and abs(v) < 2 ** 53 else v
    if isinstance(v, (list, tuple, np.ndarray)):
        return [a_json(x) for x in (v.tolist() if isinstance(v, np.ndarray) else v)]
    if isinstance(v, dict):
        return {"$dict": [[str(k), a_json(x)] for k, x in v.items()]}
    raise NoSerializable(type(v).__name__)


def grabar(nombre, firma, args, kwargs, fn, metodo_de=None):
    global profundidad
    if profundidad > 0:
        return fn(*args, **kwargs)
    profundidad += 1
    try:
        try:
            ligado = firma.bind(*args, **kwargs)
            ligado.apply_defaults()
            argumentos = {k: a_json(v) for k, v in ligado.arguments.items() if k != "self"}
        except (NoSerializable, TypeError):
            argumentos = None  # p. ej. funciones que reciben otra función: no se graban
        try:
            res = fn(*args, **kwargs)
            salida = {"ok": a_json(res)}
        except NoSerializable:
            return res
        except Exception as e:  # noqa: BLE001
            salida = {"error": type(e).__name__, "mensaje": str(e)}
            if argumentos is not None:
                guardar(nombre, argumentos, salida, metodo_de)
            raise
        if argumentos is not None:
            guardar(nombre, argumentos, salida, metodo_de)
        return res
    finally:
        profundidad -= 1


def guardar(nombre, argumentos, salida, metodo_de):
    caso = {"fn": nombre, "args": argumentos, **salida}
    if metodo_de is not None:
        caso["init"] = metodo_de
    clave = json.dumps(caso, sort_keys=True, ensure_ascii=False)
    if clave not in vistos:
        vistos.add(clave)
        casos.append(caso)


def envolver_funcion(mod_nombre, mod, nombre, fn):
    firma = inspect.signature(fn)

    @functools.wraps(fn)
    def w(*a, **k):
        return grabar(f"{mod_nombre}.{nombre}", firma, a, k, fn)
    return w


def parchear():
    # Funciones de cada módulo (también donde otros módulos las importaron: from .core import Fb)
    originales = {}
    for mn, mod in MODULOS.items():
        for nombre, fn in list(vars(mod).items()):
            if inspect.isfunction(fn) and fn.__module__ == mod.__name__:
                originales[(mn, nombre)] = fn
    for (mn, nombre), fn in originales.items():
        w = envolver_funcion(mn, MODULOS[mn], nombre, fn)
        for mod in MODULOS.values():
            if vars(mod).get(nombre) is fn:
                setattr(mod, nombre, w)

    # Clase Simple: se graba cada método con los argumentos con que se construyó el objeto
    S = regresion.Simple
    init_orig = S.__init__
    firma_init = inspect.signature(init_orig)

    @functools.wraps(init_orig)
    def init(self, *a, **k):
        ligado = firma_init.bind(self, *a, **k)
        ligado.apply_defaults()
        try:
            self._grabacion = {k_: a_json(v) for k_, v in ligado.arguments.items() if k_ != "self"}
        except NoSerializable:
            self._grabacion = None
        if profundidad == 0:
            # el constructor solo (puede dar error, p. ej. log de valores ≤ 0)
            return grabar_constructor(self, a, k)
        return init_orig(self, *a, **k)

    def grabar_constructor(self, a, k):
        global profundidad
        profundidad += 1
        try:
            init_orig(self, *a, **k)
        except Exception as e:  # noqa: BLE001
            if self._grabacion is not None:
                guardar("regresion.Simple", {}, {"error": type(e).__name__, "mensaje": str(e)}, self._grabacion)
            raise
        finally:
            profundidad -= 1

    S.__init__ = init
    for nombre in ("ajuste", "ic_rho", "ic_b1", "ensayo_b1", "intervalo_y"):
        fn = getattr(S, nombre)
        firma = inspect.signature(fn)

        def hacer(fn=fn, firma=firma, nombre=nombre):
            @functools.wraps(fn)
            def w(self, *a, **k):
                if getattr(self, "_grabacion", None) is None:
                    return fn(self, *a, **k)
                return grabar(f"regresion.Simple.{nombre}", firma, (self, *a), k, fn, metodo_de=self._grabacion)
            return w
        setattr(S, nombre, hacer())


def _salida_web(r):
    if r.get("ok"):
        return {"ok": [x["texto"] for x in r["resultados"]]}
    print("AVISO: un examen dio error:", r)
    return {"error": "web", "mensaje": r.get("error", "")}


def examenes():
    """Los exámenes guardados: tal cual (YAML) y cargados en el formulario como texto."""
    from estad import web
    global profundidad
    profundidad += 1  # lo interno no se graba
    try:
        for ex in json.loads(web.examenes()):
            for p in ex["problemas"]:
                r = json.loads(web.resolver_examen(ex["archivo"], p["indice"]))
                casos.append({"fn": "$examen", "args": {"archivo": ex["archivo"], "indice": p["indice"]},
                              **_salida_web(r)})
                for c in p["cargas"]:
                    r = json.loads(web.resolver(c["tema"], c["interno"], json.dumps(c["textos"])))
                    casos.append({"fn": "$formulario", "args": c, **_salida_web(r)})
    finally:
        profundidad -= 1


def main():
    import pytest
    parchear()
    codigo = pytest.main(["-q", "-p", "no:cacheprovider", os.path.join(RAIZ, "tests"),
                          "--deselect", "tests/test_web.py::test_json_de_la_app_al_dia"])
    examenes()
    salida = os.path.join(RAIZ, "web", "js", "casos.json")
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    with open(salida, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(casos, fh, ensure_ascii=False)
    print(f"{len(casos)} casos grabados en web/js/casos.json (pytest terminó con código {int(codigo)})")


if __name__ == "__main__":
    main()
