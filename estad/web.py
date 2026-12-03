"""Puente entre la app web del celular (carpeta web/, corre en Pyodide) y el paquete.

Todas las funciones reciben y devuelven texto JSON, así JavaScript no toca objetos de Python.
Los cálculos son los mismos de la interfaz de escritorio: se resuelven con meta.resolver.
"""
from __future__ import annotations

import inspect
import json
import os

from . import meta, regresion
from .__main__ import MODULOS, TEMAS
from .core import RECHAZA, fmt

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
                "doc": inspect.getdoc(func) or "",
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
    }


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
            problemas.append({"indice": i, "titulo": p.get("titulo") or f"Problema {i + 1}", "cargas": cargas})
        salida.append({"archivo": nombre, "descripcion": primera.lstrip("# ") if primera.startswith("#") else "",
                       "problemas": problemas})
    return json.dumps(salida, ensure_ascii=False)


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
