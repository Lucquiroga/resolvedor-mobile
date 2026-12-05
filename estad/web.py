"""Datos para la app del celular (carpeta web/): catálogo, firmas, exámenes y diagnóstico (los escribe web/generar.py).

La app hace los cálculos con la traducción a JavaScript (web/js/). Estas funciones (resolver, resolver_examen,
resolver_yaml) dan el resultado de Python con el mismo formato, y web/grabar_casos.py las usa de referencia.
"""
from __future__ import annotations

import inspect
import json
import os

from . import meta, regresion
from .__main__ import MODULOS, TEMAS
from .core import RECHAZA, fmt
from .explicaciones import explicacion

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _texto_defecto(p) -> str:
    if p.default is inspect._empty or p.default is None:
        return ""
    if isinstance(p.default, bool):
        return "si" if p.default else "no"
    return str(p.default)


def catalogo() -> str:
    """Temas, cálculos y parámetros (con símbolo, ayuda, opciones y valor por defecto)."""
    temas = []
    for i, (nombre, _, _) in enumerate(TEMAS.values()):
        _, items = meta.funciones(i)
        calculos = []
        for visible, interno in items:
            params, func = meta.parametros(i, interno)
            fn = interno.split("→ ")[-1]
            calculos.append({
                "interno": interno,
                "nombre": visible,
                "doc": explicacion(func),
                "params": [{
                    "nombre": p.name,
                    "simbolo": meta.SIMBOLOS.get(p.name, p.name),
                    "obligatorio": p.default is inspect._empty,
                    "defecto": _texto_defecto(p),
                    "opciones": meta.OPCIONES_FUNCION.get((fn, p.name)) or meta.OPCIONES.get(p.name) or [],
                    "ayuda": meta.AYUDA.get(p.name, ""),
                    "dato": p.name in meta.DATOS,
                } for p in params],
            })
        temas.append({"nombre": nombre, "calculos": calculos})
    return json.dumps(temas, ensure_ascii=False)


def _a_dict(res) -> dict:
    if res.decision:
        tipo = "rechaza" if res.decision.startswith(RECHAZA) else "norechaza"
    else:
        tipo = "estima"
    valores = {k: v for k, v in res.valores.items() if not (isinstance(v, list) and v and isinstance(v[0], dict))}
    return {
        "titulo": res.titulo,
        "hipotesis": list(res.hipotesis),
        "riesgo": res.riesgo,
        "tablas": res.tablas,
        "critico": res.critico,
        "cr": res.cr,
        "rd": res.rd,
        "pasos": list(res.pasos),
        "conclusion": res.conclusion,
        "decision": res.decision or "",
        "tipo": tipo,
        "valores": [[meta.VALORES.get(k, k), fmt(v)] for k, v in valores.items()],
        "texto": str(res),
        "aviso": _aviso(res),
    }


def _aviso(res) -> str:
    """Si algún número salió nan o infinito, el resultado no sirve: la app lo marca para no copiarlo."""
    import math
    import re
    numeros = [v for v in res.valores.values() if isinstance(v, float)]
    if any(not math.isfinite(v) for v in numeros) or re.search(r"\b(nan|inf)\b", str(res)):
        return ("Algún valor salió «nan» o infinito: este resultado NO es confiable, no lo copies. "
                "Revisá los datos o resolvelo en la compu.")
    return ""


def _respuesta(fn) -> str:
    try:
        return json.dumps({"ok": True, "resultados": [_a_dict(r) for r in fn()]}, ensure_ascii=False, default=str)
    except Exception as e:  # noqa: BLE001
        return json.dumps({"ok": False, "error": str(e) or e.__class__.__name__}, ensure_ascii=False)


def resolver(tema: int, interno: str, textos_json: str) -> str:
    """Resuelve un cálculo con lo escrito en el formulario ({parámetro: texto})."""
    textos = json.loads(textos_json)
    return _respuesta(lambda: meta.resolver(int(tema), interno, textos))


# ---------- exámenes guardados (ejemplos/*.yaml) ----------

def _a_texto(v) -> str:
    """Valor del YAML → texto como se escribiría en el formulario (coma decimal, listas con espacios, filas con ;)."""
    if isinstance(v, bool):
        return "si" if v else "no"
    if isinstance(v, (int, float)):
        return repr(v).replace(".", ",")
    if isinstance(v, list):
        if v and isinstance(v[0], list):
            return "; ".join(_a_texto(f) for f in v)
        return " ".join(_a_texto(x) for x in v)
    return "" if v is None else str(v)


def _tema_de(modulo: str) -> int:
    mod = MODULOS[modulo]
    return [m for _, m, _ in TEMAS.values()].index(mod)


def _cargas(p: dict) -> list:
    """Cálculos del formulario que equivalen al problema, para poder cargarlo y cambiarle los números."""
    datos = p.get("datos", {}) or {}
    if p.get("funcion") == "simple":
        tema = _tema_de("regresion")
        cargas = [{"tema": tema, "interno": "simple → ajuste",
                   "textos": {k: _a_texto(v) for k, v in {**datos, **(p.get("ajuste") or {})}.items()}}]
        for ped in p.get("pedidos", []) or []:
            cargas.append({"tema": tema, "interno": f"simple → {ped['metodo']}",
                           "textos": {k: _a_texto(v) for k, v in {**datos, **(ped.get("args") or {})}.items()}})
        return cargas
    return [{"tema": _tema_de(p["tema"]), "interno": p["funcion"], "textos": {k: _a_texto(v) for k, v in datos.items()}}]


def _resolver_problema(p: dict) -> list:
    """Igual que `python -m estad resolver` (__main__.resolver), pero devolviendo los resultados."""
    if p.get("funcion") == "simple":
        m = regresion.Simple(**p["datos"])
        res = [m.ajuste(**(p.get("ajuste") or {}))]
        for ped in p.get("pedidos", []) or []:
            res.append(getattr(m, ped["metodo"])(**(ped.get("args") or {})))
        return res
    return [getattr(MODULOS[p["tema"]], p["funcion"])(**(p.get("datos") or {}))]


def _leer_yaml(texto: str) -> list:
    import yaml
    doc = yaml.safe_load(texto)
    return doc if isinstance(doc, list) else [doc]


def examenes() -> str:
    """Lista de archivos de ejemplos/ con sus problemas (título y cálculos para cargar en el formulario)."""
    carpeta = os.path.join(RAIZ, "ejemplos")
    salida = []
    for nombre in sorted(os.listdir(carpeta)) if os.path.isdir(carpeta) else []:
        if not nombre.endswith((".yaml", ".yml")):
            continue
        with open(os.path.join(carpeta, nombre), encoding="utf-8") as fh:
            texto = fh.read()
        primera = texto.lstrip().split("\n", 1)[0]
        problemas = []
        for i, p in enumerate(_leer_yaml(texto)):
            try:
                cargas = _cargas(p)
            except Exception:  # noqa: BLE001
                cargas = []
            problemas.append({"indice": i, "titulo": p.get("titulo") or f"Problema {i + 1}", "cargas": cargas,
                              "problema": p})
        salida.append({"archivo": nombre, "descripcion": primera.lstrip("# ") if primera.startswith("#") else "",
                       "problemas": problemas})
    return json.dumps(salida, ensure_ascii=False)


def firmas() -> str:
    """Parámetros (en orden) de cada función pública, para llamarlas desde JavaScript con nombres."""
    def lista(func):
        out = []
        for p in meta.firma(func):
            tipo = ("bool" if isinstance(p.default, bool) else
                    "str" if isinstance(p.default, str) or p.name in meta.OPCIONES else "otro")
            out.append({"n": p.name, "o": p.default is inspect._empty, "t": tipo})
        return out
    from . import core
    f = {}
    for nombre, mod in {"core": core, **MODULOS}.items():
        for fn_nombre, fn in vars(mod).items():
            if inspect.isfunction(fn) and fn.__module__ == mod.__name__ and not fn_nombre.startswith("_"):
                f[f"{nombre}.{fn_nombre}"] = lista(fn)
    f["regresion.Simple"] = lista(regresion.Simple.__init__)
    for m in meta.METODOS_SIMPLE:
        f[f"regresion.Simple.{m}"] = lista(getattr(regresion.Simple, m))
    return json.dumps(f, ensure_ascii=False)


def resolver_examen(archivo: str, indice: int) -> str:
    """Resuelve un problema guardado tal cual está en el YAML."""
    def correr():
        with open(os.path.join(RAIZ, "ejemplos", os.path.basename(archivo)), encoding="utf-8") as fh:
            p = _leer_yaml(fh.read())[int(indice)]
        return _resolver_problema(p)
    return _respuesta(correr)


def resolver_yaml(texto: str) -> str:
    """Resuelve un YAML pegado o abierto desde el celular (todos sus problemas, en orden)."""
    def correr():
        res = []
        for p in _leer_yaml(texto):
            r = _resolver_problema(p)
            if p.get("titulo"):
                r[0].titulo = f"{p['titulo']} — {r[0].titulo}"
            res.extend(r)
        return res
    return _respuesta(correr)


# ---------- diagnóstico: ¿el scipy de este celular da lo mismo que el de la compu? ----------

def _grilla():
    """[(etiqueta, función)] con las distribuciones que usa el paquete, en valores típicos de examen."""
    from scipy import special as sp
    from scipy import stats as st

    from . import core
    g = []
    ps = [0.005, 0.01, 0.025, 0.05, 0.1, 0.2, 0.5, 0.8, 0.9, 0.95, 0.975, 0.99, 0.995]
    for p in ps:
        g.append((f"Z({p})", lambda p=p: st.norm.ppf(p)))
    for v in [1, 2, 3, 5, 9, 14, 15, 20, 29, 30, 60, 120]:
        for p in [0.9, 0.95, 0.975, 0.99, 0.995]:
            g.append((f"t({p};{v})", lambda p=p, v=v: st.t.ppf(p, v)))
        for p in [0.005, 0.025, 0.05, 0.1, 0.9, 0.95, 0.975, 0.995]:
            g.append((f"χ²({p};{v})", lambda p=p, v=v: st.chi2.ppf(p, v)))
    for v in [200, 400, 1000]:
        g.append((f"χ²(0,95;{v})", lambda v=v: st.chi2.ppf(0.95, v)))
    for v1, v2 in [(1, 10), (4, 9), (9, 4), (10, 15), (20, 30), (60, 120), (30, 30)]:
        for p in [0.9, 0.95, 0.975, 0.99]:
            g.append((f"F({p};{v1};{v2})", lambda p=p, v1=v1, v2=v2: st.f.ppf(p, v1, v2)))
    for x in [-3, -1.96, -1, 0, 1, 1.645, 2.5]:
        g.append((f"Φ({x})", lambda x=x: st.norm.cdf(x)))
        g.append((f"Ft({x};12)", lambda x=x: st.t.cdf(x, 12)))
    for x, v in [(3.84, 1), (11.07, 5), (30, 20), (150, 120)]:
        g.append((f"Fχ²({x};{v})", lambda x=x, v=v: st.chi2.cdf(x, v)))
    for x, a, b in [(2.0, 10, 15), (0.5, 4, 9), (3.5, 20, 30)]:
        g.append((f"FF({x};{a};{b})", lambda x=x, a=a, b=b: st.f.cdf(x, a, b)))
    for x, k, lam in [(1.0, 2.0, 1.5), (5.0, 3.3, 0.7), (40.0, 9.0, 0.3)]:
        g.append((f"Gamma({x};{k};{lam})", lambda x=x, k=k, lam=lam: st.gamma.cdf(x, k, scale=1 / lam)))
    for n, p in [(10, 0.1), (20, 0.5), (50, 0.07), (100, 0.1), (200, 0.8), (500, 0.02), (739, 0.11), (1043, 0.14),
                 (2258, 0.01), (3667, 0.12)]:
        media = int(n * p)
        for r in sorted({0, 1, max(0, media - 5), media, min(n, media + 5), n - 2, n - 1, n}):
            if 0 <= r <= n:
                g.append((f"binom.cdf({r};{n};{p})", lambda r=r, n=n, p=p: st.binom.cdf(r, n, p)))
                g.append((f"binom.sf({r};{n};{p})", lambda r=r, n=n, p=p: st.binom.sf(r, n, p)))
                g.append((f"Fb({r}/{n};{p}) app", lambda r=r, n=n, p=p: core.Fb(r, n, p)))
                g.append((f"Gb({r}/{n};{p}) app", lambda r=r, n=n, p=p: core.Gb(r, n, p)))
    for m in [0.5, 2.5, 7, 20, 60]:
        for r in [0, 1, int(m), int(m) + 3, int(3 * m) + 5]:
            g.append((f"poisson.cdf({r};{m})", lambda r=r, m=m: st.poisson.cdf(r, m)))
            g.append((f"poisson.sf({r};{m})", lambda r=r, m=m: st.poisson.sf(r, m)))
            g.append((f"Fp({r};{m}) app", lambda r=r, m=m: core.Fp(r, m)))
    for a, b, x in [(2, 3, 0.4), (10, 190, 0.05), (146, 55, 0.8)]:
        g.append((f"betainc({a};{b};{x})", lambda a=a, b=b, x=x: sp.betainc(a, b, x)))
    return g


def _calcular_grilla() -> list:
    out = []
    for etiqueta, f in _grilla():
        try:
            v = float(f())
        except Exception as e:  # noqa: BLE001
            v = f"error: {e}"
        out.append([etiqueta, v])
    return out


def esperados_diagnostico() -> list:
    """Valores de referencia (los calcula la compu con `python web/generar.py`), con 12 cifras."""
    return [[e, float(f"{v:.12g}") if isinstance(v, float) else v] for e, v in _calcular_grilla()]


def diagnostico(esperados_json: str) -> str:
    """Compara el scipy de este dispositivo con los valores de la compu. Devuelve las diferencias."""
    import math
    import scipy
    esperados = dict((e, v) for e, v in json.loads(esperados_json))
    distintos = []
    actuales = _calcular_grilla()
    for etiqueta, v in actuales:
        ref = esperados.get(etiqueta)
        if ref is None:
            continue
        bien = (isinstance(v, float) and isinstance(ref, float) and math.isfinite(v)
                and abs(v - ref) <= 1e-9 * max(abs(ref), 1e-12) + 1e-14)
        if not bien:
            distintos.append([etiqueta, str(v), str(ref)])
    return json.dumps({"total": len(actuales), "distintos": distintos, "scipy": scipy.__version__},
                      ensure_ascii=False)
