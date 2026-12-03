"""La app del celular (web/) usa JSON generados desde el paquete: tienen que estar al día."""
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "web"))

import generar  # noqa: E402

from estad import web  # noqa: E402


def test_json_de_la_app_al_dia():
    for nombre, texto in generar.contenidos().items():
        with open(os.path.join(RAIZ, "web", nombre), encoding="utf-8") as fh:
            assert fh.read() == texto + "\n", f"web/{nombre} está desactualizado: correr  python web/generar.py"


def test_examenes_cargados_en_el_formulario_dan_lo_mismo():
    """Cada problema guardado, cargado en el formulario como texto, da el mismo resultado que el YAML."""
    for ex in json.loads(web.examenes()):
        for p in ex["problemas"]:
            directo = json.loads(web.resolver_examen(ex["archivo"], p["indice"]))
            assert directo["ok"], (p["titulo"], directo)
            textos = [r["texto"] for r in directo["resultados"]]
            for c in p["cargas"]:
                r = json.loads(web.resolver(c["tema"], c["interno"], json.dumps(c["textos"])))
                assert r["ok"], (p["titulo"], c["interno"], r)
                assert r["resultados"][-1]["texto"] in textos, (p["titulo"], c["interno"])


def test_diagnostico_en_la_compu_da_todo_igual():
    with open(os.path.join(RAIZ, "web", "diagnostico.json"), encoding="utf-8") as fh:
        r = json.loads(web.diagnostico(fh.read()))
    assert r["total"] > 500 and r["distintos"] == []


def test_casos_de_la_version_javascript():
    """web/js/casos.json (lo graba web/grabar_casos.py) cubre todas las funciones de la app y los exámenes.
    web/pruebas.html los corre en el navegador contra web/js/ y exige el mismo resultado que Python."""
    with open(os.path.join(RAIZ, "web", "js", "casos.json"), encoding="utf-8") as fh:
        casos = json.load(fh)
    grabadas = {c["fn"] for c in casos}
    assert {"$examen", "$formulario"} <= grabadas
    for ex in json.loads(web.examenes()):
        for p in ex["problemas"]:
            assert any(c["fn"] == "$examen" and c["args"] == {"archivo": ex["archivo"], "indice": p["indice"]}
                       for c in casos), (ex["archivo"], p["titulo"])
    for archivo in ("core", "media", "varianza", "bernoulli", "comp_varianzas", "comp_medias", "chi2", "regresion",
                    "estad", "yaml"):
        assert os.path.exists(os.path.join(RAIZ, "web", "js", archivo + ".js")), archivo
